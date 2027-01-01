"""Final pass on a rendered master: subscribe/bell overlays with click+bell sound, and burned English
subtitles for foreign-language archive sound.

usage: python3 post_cta.py <episode dir> <master.mov> <out.mp4> [--preview SECONDS]

Reads from the episode's desk_plan.py: CTA = [(beat_id, "subscribe", "bell"), ...] word cues, and
SUBS = {reel: [(t0, t1, text), ...]} (times relative to the archive clip start); and from
audio/beat_times.json the beat start times and word timings written by desk_plan.py.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ep, master, out = sys.argv[1], sys.argv[2], sys.argv[3]
preview = float(sys.argv[sys.argv.index("--preview") + 1]) if "--preview" in sys.argv else None
sys.path.insert(0, ep)
import desk_plan as P  # noqa: E402

bt = json.load(open(f"{ep}/audio/beat_times.json"))
work = os.path.join(os.path.dirname(os.path.abspath(out)), "post")
os.makedirs(work, exist_ok=True)


def word_t(beat, word, after=0.0):
    for w, t in bt[str(beat)]["words"]:
        if w == word and t >= after:
            return t
    raise SystemExit(f"word {word!r} not in beat {beat}")


# ---- subscribe overlays ----
ctas = []
for beat, w_sub, w_bell in getattr(P, "CTA", []):
    b = bt[str(beat)]
    if isinstance(w_sub, (int, float)):   # visual-only call: cue times in seconds from the beat start
        ts = b["start"] + w_sub
        tb = b["start"] + w_bell
    else:
        ts = word_t(beat, w_sub) + 0.25
        tb = word_t(beat, w_bell, ts) + 0.25
    start = max(b["start"], ts - 2.0)
    end = min(b["start"] + b["dur"] + 1.0, b["start"] + b["dur"] + P.GAP - 0.2, tb + 3.2)
    dur = round(end - start, 2)
    mov, wav = f"{work}/cta_{beat}.mov", f"{work}/cta_{beat}.wav"
    subprocess.run([sys.executable, f"{HERE}/cta.py", mov, str(dur), str(round(ts - start, 2)), str(round(tb - start, 2))], check=True)
    subprocess.run([sys.executable, f"{HERE}/cta.py", "--sound", wav, str(dur), str(round(ts - start, 2)), str(round(tb - start, 2))], check=True)
    ctas.append((round(start, 3), mov, wav))
    print(f"CTA beat {beat}: {start:.2f}-{end:.2f}s, subscribe click {ts:.2f}s, bell {tb:.2f}s")


# ---- subtitles (ASS) ----
def ts_ass(t):
    h, m = int(t // 3600), int(t % 3600 // 60)
    return f"{h}:{m:02d}:{t % 60:05.2f}"


ev = []
for k, v in bt.items():
    if "s" not in k:
        continue
    beat, n = k.split("s")
    reel = P.SYNC[int(beat)][int(n)][0]
    for t0, t1, text in getattr(P, "SUBS", {}).get(reel, []):
        ev.append(f"Dialogue: 0,{ts_ass(v['start'] + t0)},{ts_ass(v['start'] + t1)},Sub,,0,0,0,,{text}")
ass = f"{work}/subs.ass"
open(ass, "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter,46,&H00FFFFFF,&H00FFFFFF,&H60000000,&H60000000,1,0,0,0,100,100,0,0,3,10,0,2,180,180,70,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")
print(len(ev), "subtitle lines")

# ---- composite ----
cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", master]
for start, mov, wav in ctas:
    cmd += ["-itsoffset", str(start), "-i", mov]
for start, mov, wav in ctas:
    cmd += ["-i", wav]
fc, last = [], "0:v"
for i, (start, _, _) in enumerate(ctas):
    # 25% larger, scaled about the button/bell centre (960, 928)
    fc.append(f"[{i + 1}:v]scale=2400:1350[o{i}];[{last}][o{i}]overlay=x=-240:y=-232:eof_action=pass:format=auto[v{i}]")
    last = f"v{i}"
fc.append(f"[{last}]ass={ass}:fontsdir=/home/user/Bukky-1/tools/desk/fonts[vout]")
amix = ["[0:a]"]
for i, (start, _, _) in enumerate(ctas):
    ms = int(start * 1000)
    fc.append(f"[{len(ctas) + 1 + i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[s{i}]")
    amix.append(f"[s{i}]")
fc.append("".join(amix) + f"amix=inputs={len(amix)}:normalize=0:duration=first[aout]")
cmd += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]"]
if preview:
    cmd += ["-t", str(preview)]
cmd += ["-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", out]
subprocess.run(cmd, check=True)
print("POST_DONE", out)

"""Voice-over via Google AI Studio TTS, batched to save daily quota.

usage: python3 tools/gtts_vo.py videos/<ep> <first_id> <last_id> [model] [voice]

Sends beats first..last in ONE request, separated by long pauses, saves the raw
batch to audio/gtts/batch_<first>_<last>.wav (re-used if present, so a re-run
costs no quota), then cuts it at the N-1 longest silences into
audio/beats/beat_NNN.mp3. The API key is injected by the network proxy.
"""
import base64, json, os, re, subprocess, sys, urllib.request, urllib.error

ep = sys.argv[1]
if "," in sys.argv[2]:
    ids = [int(v) for v in sys.argv[2].split(",")]; tag = "ids_" + "_".join(f"{v:03d}" for v in ids)
else:
    ids = list(range(int(sys.argv[2]), int(sys.argv[3]) + 1)); tag = f"{ids[0]:03d}_{ids[-1]:03d}"
model = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != "-" else "gemini-3.8-flash-lite-tts"
voice = sys.argv[5] if len(sys.argv) > 5 else "Orus"
beats = [x for x in json.load(open(f"{ep}/beats.json")) if x["id"] in ids]
os.makedirs(f"{ep}/audio/gtts", exist_ok=True)
os.makedirs(f"{ep}/audio/beats", exist_ok=True)
raw = f"{ep}/audio/gtts/batch_{tag}.wav"

STYLE_EN = ("You are the narrator of an English-language history documentary. Read the user's text aloud in English, "
            "calm, confident, measured pace, no extra emotion. Read ONLY the text itself. "
            "Between paragraphs make a clear pause of about two seconds.")
STYLE = ("You are the narrator of a Ukrainian history documentary. Read the user's text aloud in Ukrainian, "
         "calm, confident, measured pace, no extra emotion. Read ONLY the text itself. "
         "Between paragraphs make a clear pause of about two seconds.")

if not os.path.exists(raw):
    text = "\n\n".join(x["text"].strip() for x in beats)
    body = {"contents": [{"role": "user", "parts": [{"text": text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": "dummy"})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=900))
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode()[-2500:]); sys.exit(1)
    part = d["candidates"][0]["content"]["parts"][0]["inlineData"]
    pcm = base64.b64decode(part["data"])
    fmt = [] if "wav" in part["mimeType"] else ["-f", "s16le", "-ar", "24000", "-ac", "1"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *fmt, "-i", "-", "-ar", "24000", "-ac", "1", raw],
                   input=pcm, check=True)
    print("saved", raw, part["mimeType"])

dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", raw],
                           capture_output=True, text=True).stdout)
log = subprocess.run(["ffmpeg", "-i", raw, "-af", "silencedetect=noise=-40dB:d=0.35", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
gaps = [(e - s, s, e) for s, e in zip(starts, ends) if s > 0.05 and e < dur - 0.05]
need = len(beats) - 1
top = sorted(gaps, reverse=True)
print(f"duration {dur:.1f}s, gaps {len(gaps)}, need {need} cuts")
print("longest:", [round(g[0], 2) for g in top[:need + 3]])
if len(top) < need:
    print("NOT ENOUGH PAUSES"); sys.exit(2)
if len(top) > need and top[need - 1][0] - top[need][0] < 0.25:
    print(f"WARNING: weak separation {top[need-1][0]:.2f} vs {top[need][0]:.2f}")
cuts = sorted(top[:need], key=lambda g: g[1])
bounds = [0.0] + [(s + e) / 2 for _, s, e in cuts] + [dur]
for i, x in enumerate(beats):
    s, e = bounds[i], bounds[i + 1]
    out = f"{ep}/audio/beats/beat_{x['id']:03d}.mp3"
    # trim the shared silence: keep 0.15 s lead-in/out
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s:.3f}", "-to", f"{e:.3f}", "-i", raw,
                    "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15,"
                           "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.25,areverse",
                    "-ar", "44100", "-b:a", "128k", out], check=True)
    print(f"beat {x['id']:03d} {e - s:6.1f}s  {x['text'][:50]}")

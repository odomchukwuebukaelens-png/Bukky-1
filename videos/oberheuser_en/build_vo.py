"""Join the beat recordings into one narration track with short pauses, and splice in the archive-sound clips.

usage: python3 videos/oberheuser_en/build_vo.py
writes audio/vo.wav, audio/beat_times.json ({id: start}, plus 'sync' keys) and audio/sync_intervals.json
"""
import json, os, re, subprocess
import numpy as np

EP = os.path.dirname(os.path.abspath(__file__))
SR = 48000
R = "/home/user/footage/ober/raw/"
# All USHMM / NARA film, "[Use: Open Download] Public Domain", sound.
SYNC = {6: [("7s0", R + "FV0020_RG602210.mp4", 350.9, 426.3)],    # Telford Taylor opening, 9 Dec 1946: 'The victims of these crimes...'
        51: [("51s0", R + "FV0015_RG602364.mp4", 29.5, 57.6)],    # cross-examination, 8 Apr 1947: 'five or six lethal injections?' - 'Nein.'
        53: [("53s0", R + "FV0015_RG602364.mp4", 100.9, 133.6)],  # the euthanasia question and her answer
        54: [("54s0", R + "FV0015_RG602364.mp4", 186.4, 249.2)],  # the medal exchange
        59: [("59s0", R + "FV0016_RG602365.mp4", 262.4, 309.0)],  # her final statement, 19 Jul 1947
        64: [("64s0", R + "FV0881_RG602300.mp4", 70.8, 106.3)]}   # her sentence, 20 Aug 1947
LEAD, GAP, GAP_LONG = 0.5, 0.9, 1.5


def load(p, a=None, b=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"]
    if a is not None:
        cmd += ["-ss", str(a), "-to", str(b)]
    cmd += ["-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()


beats = json.load(open(f"{EP}/beats.json"))
parts, t, times, sync = [np.zeros(int(LEAD * SR), np.float32)], LEAD, {}, []
for b in beats:
    x = load(f"{EP}/audio/beats/beat_{b['id']:03d}.mp3")
    wj = f"{EP}/audio/beats/beat_{b['id']:03d}.json"
    words = []
    if os.path.exists(wj):
        for w in json.load(open(wj))[0]["words"]:
            if w.get("type") == "word":
                words.append([re.sub(r"[^\w'-]", "", w["text"].lower()), round(t + w["start"], 3)])
    times[str(b["id"])] = {"start": round(t, 3), "dur": round(len(x) / SR, 3), "words": words}
    parts.append(x); t += len(x) / SR
    g = GAP_LONG if b["type"] in ("card", "quote", "cta") else GAP
    parts.append(np.zeros(int(g * SR), np.float32)); t += g
    for key, src, a, z in SYNC.get(b["id"], []):
        s = load(src, a, z)
        n = int(0.15 * SR); s[:n] *= np.linspace(0, 1, n); s[-n:] *= np.linspace(1, 0, n)
        times[key] = {"start": round(t, 3), "dur": round(len(s) / SR, 3)}; sync.append([round(t, 3), round(t + len(s) / SR, 3)])
        parts.append(s); t += len(s) / SR
        parts.append(np.zeros(int(0.6 * SR), np.float32)); t += 0.6
parts.append(np.zeros(int(2.5 * SR), np.float32)); t += 2.5
vo = np.concatenate(parts)
os.makedirs(f"{EP}/audio", exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                "-c:a", "pcm_s16le", f"{EP}/audio/vo.wav"], input=vo.tobytes(), check=True)
times["total"] = round(t, 3)
json.dump(times, open(f"{EP}/audio/beat_times.json", "w"), indent=0)
json.dump(sync, open(f"{EP}/audio/sync_intervals.json", "w"))
print(f"total {t:.1f}s = {t / 60:.2f} min; sync {sync}")

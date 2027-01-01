"""Join the beat recordings into one narration track with short pauses, and splice in the archive-sound clips.

usage: python3 videos/koch_en/build_vo.py
writes audio/vo.wav, audio/beat_times.json ({id: start}, plus 'sync' keys) and audio/sync_intervals.json
"""
import json, os, re, subprocess
import numpy as np

EP = os.path.dirname(os.path.abspath(__file__))
SR = 48000
R = "/home/user/footage/koch/raw/"
# All USHMM / NARA film, "[Use: Open Download] Public Domain", sound.
SYNC = {8: [("8s0", R + "FV2531_RG603628.mp4", 19.3, 27.9),     # Welt im Film 117: 'Unter Vorsitz von General Kiel ... alle 31 schuldig'
            ("8s1", R + "FV2531_RG603628.mp4", 57.9, 67.0)],    # '... Ilse Koch ... wurde zu lebenslaenglich im Zuchthaus verurteilt'
        36: [("36s0", R + "FV2277_RG602421.mp4", 152.6, 206.2)], # Thomas Dodd at the IMT, 13 Dec 1945: the Pfaffenberger preamble
        49: [("49s0", R + "FV2531_RG603628.mp4", 218.3, 227.0)]} # Welt im Film 112: 'Ilse Koch bestritt im Kreuzverhoer alle ... Anklagepunkte'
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

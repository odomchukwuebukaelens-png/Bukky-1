"""Join the beat recordings into one narration track with short pauses, and splice in the archive-sound clips.

usage: python3 videos/mengele_en/build_vo.py
writes audio/vo.wav, audio/beat_times.json ({id: start}, plus 'sync' keys) and audio/sync_intervals.json
"""
import json, os, re, subprocess
import numpy as np

EP = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TRIAL = "/home/user/footage/eich/raw/1961-04-13_Eichmann_trial.mp4"            # Universal Newsreel, 13 April 1961 (public domain)
NV = "/home/user/footage/mandl/gen/1946-10-08_21_Nazi_Chiefs_Guilty.mpeg"     # Universal Newsreel, 8 October 1946 (public domain)
PAR = "/home/user/footage/meng/gen/gov.archives.arc.47001.mpeg"               # "Paraguay", Office of the Coordinator of Inter-American Affairs, 1945 (PD)
BR = "/home/user/footage/meng/gen/BrazilSo1948_edit.mp4"                      # "Brazil: South American Medley", 1948 (Internet Archive, public domain)
# original sound, played with its own film
SYNC = {24: [("24s0", NV, 213.3, 230.9)],     # "Sir Geoffrey Lawrence pronounces sentence ... death by hanging" (Göring, Nuremberg)
        44: [("44s0", PAR, 306.9, 318.2)],    # "On the east bank of the Paraguay River lies Asunción, capital of Paraguay..."
        51: [("51s0", TRIAL, 30.5, 48.0)],    # "...after 15 years in hiding, and one year after his sensational abduction from Argentina..."
        54: [("54s0", BR, 380.8, 393.8)]}     # "São Paulo is really the commercial and industrial center ... of all South America"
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

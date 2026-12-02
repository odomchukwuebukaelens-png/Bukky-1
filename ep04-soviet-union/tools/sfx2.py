"""Mix the sound-effects track from build/info.json cues: [name, t, dur?, gain?]. usage: python3 -I tools/sfx2.py"""
import json, wave, numpy as np
RATE = 44100
GAIN = {"whoosh": 0.30, "pop": 0.22, "hit": 0.35, "tick": 0.16, "stamp": 0.5, "march": 0.45, "gallop": 0.45, "fire": 0.45, "crowd": 0.45,
        "riot": 0.5, "murmur": 0.35, "wind": 0.4, "waves": 0.35, "creak": 0.4, "paper": 0.5, "page": 0.5, "coins": 0.45, "drum": 0.4,
        "bugle": 0.35, "heart": 0.55, "thunder": 0.45, "sword": 0.55, "gong": 0.45, "bell": 0.45, "toll": 0.5, "train": 0.45, "whistle": 0.35,
        "morse": 0.3, "typing": 0.35, "chains": 0.5, "gunshot": 0.4, "steps_snow": 0.45, "rowing": 0.4, "trucks": 0.4, "explosion": 0.5,
        "cannon": 0.55, "applause": 0.35, "punch": 0.5, "battle": 0.55, "volley": 0.5, "mourn": 0.6,
        "plane": 0.4, "heli": 0.4, "siren": 0.35, "radio": 0.35, "beep": 0.35, "countdown": 0.45, "tank": 0.45, "mg": 0.45}
def load(n):
    with wave.open(f"build/sfx/{n}.wav") as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        return a if w.getnchannels() == 1 else a.reshape(-1, w.getnchannels()).mean(1)
info = json.load(open("build/info.json"))
N = int((info["duration"] + 2) * RATE); track = np.zeros(N, np.float32); clips = {}; last = {}
for c in sorted(info["sfx"], key=lambda c: c[1]):
    name, t = c[0], c[1]; dur = c[2] if len(c) > 2 and c[2] else None; g = (c[3] if len(c) > 3 and c[3] else 1.0) * GAIN.get(name, 0.4)
    if name not in clips:
        try: clips[name] = load(name)
        except FileNotFoundError: print("missing sfx", name); clips[name] = None
    clip = clips[name]
    if clip is None or (t - last.get(name, -9) < (0.35 if not dur else 0.1)): continue
    last[name] = t
    if dur:
        n = int(dur * RATE); reps = int(np.ceil(n / len(clip))); x = np.tile(clip, reps)[:n].copy()
        f = min(int(0.5 * RATE), n // 3); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    else: x = clip
    s0 = max(0, int(t * RATE) - (int(0.25 * RATE) if name == "whoosh" else 0)); e = min(N, s0 + len(x))
    track[s0:e] += x[:e - s0] * g
peak = np.abs(track).max(); track = np.tanh(track * 1.1) if peak > 0.95 else track
with wave.open("build/sfx.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes((np.clip(track, -1, 1) * 32767).astype(np.int16).tobytes())
print("sfx cues:", len(info["sfx"]), "peak", round(float(peak), 2))

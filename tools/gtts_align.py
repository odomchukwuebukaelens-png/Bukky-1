"""Cut a batched TTS recording into beats by aligning a whisper transcript to the script.

usage: python3 tools/gtts_align.py videos/<ep> <first_id> <last_id>

Reads audio/gtts/batch_<first>_<last>.wav, writes audio/beats/beat_NNN.mp3 and
beat_NNN.json (word timings in the same shape as the old service).
"""
import difflib, json, os, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

ep = sys.argv[1]
if "," in sys.argv[2]:
    ids = [int(v) for v in sys.argv[2].split(",")]; tag = "ids_" + "_".join(f"{v:03d}" for v in ids)
else:
    ids = list(range(int(sys.argv[2]), int(sys.argv[3]) + 1)); tag = f"{ids[0]:03d}_{ids[-1]:03d}"
beats = [x for x in json.load(open(f"{ep}/beats.json")) if x["id"] in ids]
raw = f"{ep}/audio/gtts/batch_{tag}.wav"
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", raw, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
dur = len(audio) / 16000

def norm(w):
    return re.sub(r"[^\w']", "", w.lower().replace("’", "'").replace("ʼ", "'"))

model = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = model.transcribe(audio, language=os.environ.get("VLANG", "uk"), word_timestamps=True, beam_size=5)
hw = [(norm(w.word), w.start, w.end) for s in segs for w in s.words if norm(w.word)]

sw = []  # (beat index, display word, normalized)
for i, x in enumerate(beats):
    for w in x["text"].split():
        if norm(w):
            sw.append((i, w, norm(w)))

sm = difflib.SequenceMatcher(None, [w[2] for w in sw], [h[0] for h in hw], autojunk=False)
st = [None] * len(sw)
for blk in sm.get_matching_blocks():
    for k in range(blk.size):
        st[blk.a + k] = (hw[blk.b + k][1], hw[blk.b + k][2])
matched = sum(1 for t in st if t)
print(f"words: script {len(sw)}, heard {len(hw)}, matched {matched} ({matched / len(sw):.0%})")

# interpolate unmatched words between known neighbours
known = [k for k, t in enumerate(st) if t]
for k in range(len(st)):
    if st[k]:
        continue
    p = max([j for j in known if j < k], default=None)
    n = min([j for j in known if j > k], default=None)
    t0 = st[p][1] if p is not None else 0.0
    t1 = st[n][0] if n is not None else dur
    lo = p if p is not None else -1
    hi = n if n is not None else len(st)
    f0 = (k - lo) / (hi - lo)
    f1 = (k - lo + 1) / (hi - lo)
    st[k] = (t0 + (t1 - t0) * f0, t0 + (t1 - t0) * f1)

# beat boundaries: midpoint of the gap between last word of beat i and first word of beat i+1
first = {}
last = {}
for k, (i, _, _) in enumerate(sw):
    first.setdefault(i, k)
    last[i] = k
bounds = [0.0]
for i in range(len(beats) - 1):
    e, s = st[last[i]][1], st[first[i + 1]][0]
    bounds.append((e + s) / 2 if s > e else s)
bounds.append(dur)

for i, x in enumerate(beats):
    s, e = bounds[i], bounds[i + 1]
    s0 = max(0.0, st[first[i]][0] - 0.15)
    e0 = min(dur, st[last[i]][1] + 0.25)
    s0, e0 = max(s, s0), min(e, e0)
    out = f"{ep}/audio/beats/beat_{x['id']:03d}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s0:.3f}", "-to", f"{e0:.3f}", "-i", raw,
                    "-ar", "44100", "-b:a", "128k", out + ".mp3"], check=True)
    words = []
    for k in range(first[i], last[i] + 1):
        t0, t1 = st[k]
        if words:
            words.append({"text": " ", "start": round(words[-1]["end"], 3), "end": round(t0 - s0, 3), "type": "spacing"})
        words.append({"text": sw[k][1], "start": round(max(0, t0 - s0), 3), "end": round(max(0, t1 - s0), 3), "type": "word"})
    json.dump([{"language_code": os.environ.get("VLANG", "uk"), "language_probability": 1, "text": x["text"], "words": words}],
              open(out + ".json", "w"), ensure_ascii=False)
    nm = sum(1 for k in range(first[i], last[i] + 1) if k in set(known))
    print(f"beat {x['id']:03d} {e0 - s0:6.1f}s match {nm}/{last[i] - first[i] + 1}  {x['text'][:40]}")

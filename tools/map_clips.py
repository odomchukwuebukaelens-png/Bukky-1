"""Render full-screen map-animation clips for beats marked `@mapanim m=<id>`.

usage: map_clips.py <video_dir> [ids...]
Needs: <video_dir>/maps/scenes.js (window.buildScenes with one segment per map id),
       per-beat word timings audio/beats/beat_NNN.json (ai33 transcript) and audio/wav/*.wav.
Writes <video_dir>/media/footage_src/map_<id>.mp4 (colour, 1920x1080, silent).
"""
import json, os, subprocess, sys
GAP, LEAD = float(os.environ.get("GAP", "0.32")), 0.6           # must match build_timeline.py
ENG = "/home/user/Bukky-1/maps/engine"
vid = sys.argv[1]; only = set(sys.argv[2:])
beats = json.load(open(f"{vid}/beats.json", encoding="utf-8"))
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
t = LEAD; starts = []
for b in beats:
    starts.append(t); t += dur(f"{vid}/audio/wav/beat_{b['id']:03d}.wav") + GAP
groups = {}
for b in beats:
    if b["type"] == "mapanim": groups.setdefault(b["params"]["m"], []).append(b["id"])
mp = f"{vid}/maps"; os.makedirs(f"{mp}/tools", exist_ok=True); os.makedirs(f"{mp}/build", exist_ok=True)
for f in ["engine2.html", "fx2.js", "toons.json", "icons", "node_modules", "tiles", "tiles_s2"]:
    if not os.path.lexists(f"{mp}/{f}"): os.symlink(f"{ENG}/{f}", f"{mp}/{f}")
for f in ["render.js", "chk.js"]:
    subprocess.run(["cp", f"{ENG}/tools/{f}", f"{mp}/tools/{f}"])
segs = []
for m, ids in groups.items():
    a = starts[ids[0]]; last = ids[-1]
    e = starts[last + 1] if last + 1 < len(starts) else t
    words = []
    for i in ids:
        js = f"{vid}/audio/beats/beat_{i:03d}.json"
        if not os.path.exists(js): sys.exit(f"missing word timings {js}")
        for seg in json.load(open(js, encoding="utf-8")):
            for w in seg.get("words", []):
                if w.get("type", "word") == "word":
                    words.append({"w": w["text"].strip(), "t0": round(starts[i] + w["start"], 3), "t1": round(starts[i] + w["end"], 3)})
    segs.append({"id": m, "start": round(a, 3), "end": round(e, 3), "words": words, "beats": ids})
json.dump({"duration": round(t, 3), "segments": segs}, open(f"{mp}/timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
os.makedirs(f"{vid}/media/footage_src", exist_ok=True)
for s in segs:
    if only and s["id"] not in only: continue
    out = os.path.abspath(f"{vid}/media/footage_src/map_{s['id']}.mp4")
    env = dict(os.environ, W="1920", H="1080", ENGINE="engine2.html", SCENES="scenes.js")
    r = subprocess.run(["node", "tools/render.js", "chunk", str(s["start"]), str(s["end"] + 0.6), out], cwd=mp, env=env, capture_output=True, text=True)
    print(s["id"], round(s["end"] - s["start"], 1), "s", "OK" if os.path.exists(out) else "FAIL " + r.stdout[-400:] + r.stderr[-400:], flush=True)

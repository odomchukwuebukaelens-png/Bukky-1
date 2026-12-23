#!/usr/bin/env python3
"""Write the beat table (time | narration | hero element | on-screen text | camera action)
for a built desk-world timeline.  usage: python3 tools/beat_table.py videos/<ep>
Narration per shot comes from the word timings of each beat's voiceover."""
import json, os, sys, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ep = sys.argv[1].rstrip("/")
tl = json.load(open(f"{ROOT}/engine/public/data/timeline.json"))
beats = json.load(open(f"{ep}/beats.json"))
fp = json.load(open(f"{ep}/footage_plan.json")) if os.path.exists(f"{ep}/footage_plan.json") else {}
# beat start times on the timeline = first scene whose id prefix matches
words = []  # (abs_time, word)
bstart = {}
for sc in tl["scenes"]:
    bid = int(str(sc["id"]).split("_")[0].rstrip("abcdefgh")) if re.match(r"^\d+", str(sc["id"])) else None
    if bid is not None and bid not in bstart:
        bstart[bid] = sc["start"]
for b in beats:
    wj = f"{ep}/audio/beats/beat_{b['id']:03d}.json"
    if b["id"] in bstart and os.path.exists(wj):
        try:
            for w in json.load(open(wj))[0]["words"]:
                if w.get("type") == "word":
                    words.append((bstart[b["id"]] + w["start"], w["text"]))
        except Exception:
            pass
def say(a, b):
    t = " ".join(w for s, w in words if a <= s < b)
    return t if len(t) < 160 else t[:157] + "..."
def fmt(t): return f"{int(t // 60):02d}:{t % 60:04.1f}"
def hero(sc):
    m = sc.get("media", "") or ""
    base = re.sub(r"^\d+[a-z]?_", "", os.path.basename(m))
    if sc["type"] == "foot":
        return "Archive film: " + re.sub(r"_clip_.*", "", re.sub(r"^golda_en_", "", base))[:40] + " " + re.sub(r".*_clip_[^_]+_([A-Za-z0-9]+)_(\d+)_.*", r"(\1 @\2)", base)
    if sc["type"] == "map": return "Map: " + sc["params"].get("map", "")
    return "Photo print: " + re.sub(r"\.(jpg|png)$", "", base)
def text(sc):
    p = sc["params"]
    parts = [p.get("name") if sc["type"] == "spot" else p.get("cap"), p.get("orig"), p.get("sub")]
    return " / ".join(x for x in parts if x) or "None"
def cam(sc, prev):
    k = {"foot": "film strip", "map": "map sheet"}.get(sc["type"], "print")
    move = f"Eased move from the {prev} to the {k}"
    if sc["type"] == "foot": return move + ", push into the frame until it fills the screen, slow push-in"
    if sc["type"] == "spot": return move + ", then push in on the face as the spotlight closes"
    if sc["type"] == "map": return move + ", dive into the map, map animation plays"
    a = sc.get("aspect", 1.3)
    return move + (", explore across the wide print" if a > 1.55 and not sc["params"].get("cap") else ", slow drift and push-in")
dates = {round(d["start"], 1): d["text"] for d in tl.get("dates", [])}
rows = ["| Time | Narration | Hero element | On-screen text | Animation / camera action |", "|---|---|---|---|---|"]
prev = "desk"
seen = set()
for i, sc in enumerate(tl["scenes"]):
    a = sc["start"]; b = a + sc["dur"]
    t = text(sc)
    if t in seen: t = "None (already shown)"
    elif t != "None": seen.add(t)
    dt = [v for k, v in dates.items() if a <= k < b]
    if dt: t = (t + " / " if t != "None" else "") + "date tag: " + "; ".join(dt)
    rows.append(f"| {fmt(a)} | {say(a, b).replace('|', '/')} | {hero(sc)} | {t} | {cam(sc, prev)} |")
    prev = {"foot": "film strip", "map": "map sheet"}.get(sc["type"], "print")
open(f"{ep}/beat_table.md", "w").write(f"# Beat table: {os.path.basename(ep)}\n\nOne continuous camera journey over a documentary desk. "
    f"{len(tl['scenes'])} shots, total {fmt(tl['total'])}. Times are taken from the voiceover word timings.\n\n" + "\n".join(rows) + "\n")
print("beat table:", len(rows) - 2, "rows ->", f"{ep}/beat_table.md")

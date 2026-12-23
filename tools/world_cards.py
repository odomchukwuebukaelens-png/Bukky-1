#!/usr/bin/env python3
"""Turn shots that have no picture into typographic hero cards (desk-world mode).
usage: python3 tools/world_cards.py videos/<ep>   (after build_timeline.py)
videos/<ep>/cards.json maps beat id -> [[title, subtitle], ...]."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ep = sys.argv[1].rstrip("/")
cards = {int(k): v for k, v in json.load(open(f"{ep}/cards.json")).items()}
p = f"{ROOT}/engine/public/data/timeline.json"
tl = json.load(open(p))
use, left = {}, []
for sc in tl["scenes"]:
    if sc.get("media") or sc.get("type") == "map":
        continue
    m = re.match(r"^(\d+)", str(sc["id"]))
    b = int(m.group(1)) if m else None
    if b in cards:
        k = use.get(b, 0); use[b] = k + 1
        t, s = cards[b][k % len(cards[b])]
        sc["type"] = "card"; sc["params"] = {"title": t, "sub": s}; sc["aspect"] = 1.5
    else:
        left.append(sc["id"])
# merge back-to-back shots of the same photograph into one longer hero shot
merged, out = 0, []
for sc in tl["scenes"]:
    pv = out[-1] if out else None
    if pv and sc.get("media") and sc["media"] == pv.get("media") and not sc["media"].endswith(".mp4") and sc["type"] == pv["type"]:
        pv["dur"] = round(sc["start"] + sc["dur"] - pv["start"], 3); merged += 1
        continue
    out.append(sc)
tl["scenes"] = out
json.dump(tl, open(p, "w"), ensure_ascii=False, indent=1)
print("merged duplicate prints:", merged)
print("cards:", sum(use.values()), "| still without picture:", left)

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
    if sc.get("media"):
        continue
    m = re.match(r"^(\d+)", str(sc["id"]))
    b = int(m.group(1)) if m else None
    if b in cards:
        k = use.get(b, 0); use[b] = k + 1
        t, s = cards[b][k % len(cards[b])]
        sc["type"] = "card"; sc["params"] = {"title": t, "sub": s}; sc["aspect"] = 1.5
    else:
        left.append(sc["id"])
json.dump(tl, open(p, "w"), ensure_ascii=False, indent=1)
print("cards:", sum(use.values()), "| still without picture:", left)

"""Search the Library of Congress picture catalogue and build a numbered contact sheet per query.
usage: loc_find.py outdir 'key=query' ...   -> outdir/<key>_sheet.jpg and outdir/<key>.json (candidates)"""
import sys, json, os, urllib.request, urllib.parse, io, time
import numpy as np, cv2
UA = {"User-Agent": "DocBot/1.0 (educational video research)"}
def get(u, t=40):
    for k in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
        except Exception as e:
            err = e; time.sleep(3 + 4 * k)
    raise err
out = sys.argv[1]
for arg in sys.argv[2:]:
    key, q = arg.split("=", 1)
    try:
        d = json.loads(get("https://www.loc.gov/pictures/search/?" + urllib.parse.urlencode({"q": q, "fo": "json", "c": 24})))
    except Exception as e:
        print(key, "search failed", e); continue
    cands, tiles = [], []
    for r in d.get("results", []):
        th = r.get("image", {}).get("full") or ""
        if "notdigitized" in th or not th:
            continue
        try:
            im = cv2.imdecode(np.frombuffer(get(th.replace("_150px", "_150px")), np.uint8), 1)
        except Exception:
            continue
        if im is None: continue
        n = len(cands)
        cands.append({"n": n, "title": r.get("title"), "thumb": th, "item": r.get("links", {}).get("item"), "pk": r.get("pk")})
        im = cv2.resize(im, (200, int(200 * im.shape[0] / im.shape[1])))[:200]
        tile = np.full((220, 200, 3), 255, np.uint8); tile[20:20 + im.shape[0]] = im
        cv2.putText(tile, str(n), (4, 16), 0, 0.55, (0, 0, 255), 2); tiles.append(tile)
        if len(cands) >= 16: break
    if not tiles:
        print(key, "no images"); continue
    while len(tiles) % 8: tiles.append(np.full((220, 200, 3), 255, np.uint8))
    sheet = np.vstack([np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles), 8)])
    cv2.putText(sheet, key, (5, sheet.shape[0] - 5), 0, 0.6, (255, 0, 0), 2)
    cv2.imwrite(f"{out}/{key}_sheet.jpg", sheet); json.dump(cands, open(f"{out}/{key}.json", "w"), indent=0)
    print(key, len(cands)); time.sleep(1)

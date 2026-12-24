"""Fetch public-domain photos from Library of Congress collections (Bain, Harris & Ewing, National Photo Co, FSA/OWI, cph).
usage: loc_fetch.py <queries.json {key: query}> <outdir>  -> writes outdir/loc.json {key:[{file,title,page,license,artist}]}"""
import json, sys, os, re, time, urllib.request, urllib.parse
from PIL import Image
UA = {"User-Agent": "DocBot/1.0 (educational video research)"}
OK = re.compile(r"/pnp/(ggbain|hec|npcc|cph|fsa|fsac|owi|matpc|det|ds|pga|stereo)/")
CRED = {"ggbain": "Bain News Service / Library of Congress", "hec": "Harris & Ewing / Library of Congress",
        "npcc": "National Photo Company / Library of Congress", "matpc": "Matson Photo Service / Library of Congress"}
def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as f: return f.read()
        except Exception as e: err = e; time.sleep(3 + 5 * i)
    raise err
qs = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
cp = f"{out}/loc.json"; res = json.load(open(cp)) if os.path.exists(cp) else {}
for key, q in qs.items():
    if res.get(key): continue
    d = json.loads(get("https://www.loc.gov/photos/?" + urllib.parse.urlencode({"q": q, "fo": "json", "c": 25})))
    got = []
    for r in d.get("results", []):
        urls = r.get("image_url") or []
        if not urls: continue
        u = urls[-1].split("#")[0]
        m = OK.search(u)
        if not m: continue
        big = re.sub(r"_\d+px\.jpg$", "v.jpg", u)
        if not big.endswith("v.jpg"): big = re.sub(r"(t|r)\.(gif|jpg)$", "v.jpg", big)
        fn = f"loc_{re.sub(r'[^A-Za-z0-9]+', '_', key)[:40]}_{len(got)}.jpg"
        try:
            open(f"{out}/{fn}", "wb").write(get(big))
            with Image.open(f"{out}/{fn}") as im:
                im.verify()
            with Image.open(f"{out}/{fn}") as im:
                if min(im.size) < 400: os.remove(f"{out}/{fn}"); continue
        except Exception:
            if os.path.exists(f"{out}/{fn}"): os.remove(f"{out}/{fn}")
            continue
        got.append({"file": fn, "title": r.get("title", "")[:150], "page": r.get("id") or r.get("url"),
                    "license": "Public domain (no known restrictions)", "artist": CRED.get(m.group(1), "Library of Congress")})
        if len(got) >= 3: break
        time.sleep(0.5)
    res[key] = got; print(len(got), key, "|", q, flush=True)
    json.dump(res, open(cp, "w"), ensure_ascii=False, indent=1)

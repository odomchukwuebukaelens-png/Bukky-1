"""Batch image fetch from Wikipedia articles (few API calls, many images).

usage: fetch_articles.py <article_map.json> <beats.json> [more beats.json] -- <outdir>
Writes <outdir>/art_search.json : {query: [candidates...]} (rotated so repeated
subjects get different pictures).
"""
import json, os, re, sys, time, urllib.parse, urllib.request
from collections import defaultdict
from PIL import Image

UA = {"User-Agent": "RahunokIstoriiBot/0.1 (history documentary research)"}
API = "https://en.wikipedia.org/w/api.php"
SKIP = re.compile(r"(flag|coat_of_arms|escudo|logo|icon|symbol|signature|firma|wiki|commons|edit|question|crystal|nuvola|"
                  r"red_pencil|ambox|portal|padlock|disambig|stub|map|locator|location|\.svg|\.gif|\.webm|\.ogv|\.tif)", re.I)

def get(url, tries=8):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as f:
                return f.read()
        except Exception as e:
            err = e; time.sleep(4 + 6 * i)
    raise err

def api(params):
    params = {"format": "json", "formatversion": "2", **params}
    return json.loads(get(API + "?" + urllib.parse.urlencode(params)))

def valid(p):
    try:
        with Image.open(p) as im:
            im.verify()
        return True
    except Exception:
        return False

i = sys.argv.index("--")
amap = json.load(open(sys.argv[1], encoding="utf-8"))
beats = [b for f in sys.argv[2:i] for b in json.load(open(f, encoding="utf-8"))]
outdir = sys.argv[i + 1]
os.makedirs(outdir, exist_ok=True)

order = []                      # queries in order of appearance
for b in beats:
    q = b.get("params", {}).get("q")
    if q and q in amap and q not in order:
        order.append(q)
titles = sorted({amap[q] for q in order})

# 1) lead image + all images per article
lead, imgs, resolved = {}, defaultdict(list), {}
for k in range(0, len(titles), 40):
    chunk = titles[k:k + 40]
    cont = {}
    while True:
        d = api({"action": "query", "titles": "|".join(chunk), "redirects": 1, "prop": "pageimages|images",
                 "piprop": "name", "imlimit": "max", **cont})
        for r in d["query"].get("redirects", []) + d["query"].get("normalized", []):
            resolved[r["from"]] = r["to"]
        for p in d["query"]["pages"]:
            if p.get("pageimage"):
                lead[p["title"]] = "File:" + p["pageimage"].replace("_", " ")
            for im in p.get("images", []):
                imgs[p["title"]].append(im["title"])
        if "continue" in d:
            cont = {k2: v for k2, v in d["continue"].items()}
            time.sleep(1)
        else:
            break
    time.sleep(1)

def final(t):
    seen = set()
    while t in resolved and t not in seen:
        seen.add(t); t = resolved[t]
    return t

per_article = {}
for t in titles:
    ft = final(t)
    files = []
    if ft in lead:
        files.append(lead[ft])
    files += [f for f in imgs.get(ft, []) if not SKIP.search(f) and f not in files]
    per_article[t] = files[:8]

# 2) imageinfo in batches
allfiles = sorted({f for v in per_article.values() for f in v})
info = {}
for k in range(0, len(allfiles), 45):
    d = api({"action": "query", "titles": "|".join(allfiles[k:k + 45]), "prop": "imageinfo",
             "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 1280})
    norm = {n["to"]: n["from"] for n in d["query"].get("normalized", [])}
    for p in d["query"]["pages"]:
        if "imageinfo" not in p:
            continue
        ii = p["imageinfo"][0]; md = ii.get("extmetadata", {})
        if ii.get("mime") not in ("image/jpeg", "image/png") or min(ii.get("width", 0), ii.get("height", 0)) < 350:
            continue
        lic = re.sub("<[^>]+>", "", md.get("LicenseShortName", {}).get("value", "?"))
        if re.search(r"fair use|non-free", lic, re.I):
            continue
        info[p["title"]] = {"title": p["title"], "page": ii.get("descriptionurl"), "thumb": ii.get("thumburl") or ii["url"],
                            "license": lic, "artist": re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "?"))[:120],
                            "src": "article"}
    time.sleep(1)

# 3) build per-query candidate lists (rotate for repeated articles) and download
uses = defaultdict(int)
need = defaultdict(int)
for q in order:
    need[amap[q]] += 1
out = {}
cp = f"{outdir}/art_search.json"
for q in order:
    t = amap[q]
    c = [dict(info[f]) for f in per_article.get(t, []) if f in info]
    if not c:
        out[q] = []; print(0, q, "->", t, flush=True); continue
    r = uses[t] % len(c); uses[t] += 1
    c = c[r:] + c[:r]
    for j, cand in enumerate(c[:2]):
        fn = f"{outdir}/art_{re.sub(r'[^A-Za-z0-9]+', '_', cand['title'][5:])[:60]}.jpg"
        if not (os.path.exists(fn) and valid(fn)):
            try:
                open(fn, "wb").write(get(cand["thumb"]))
                if not valid(fn):
                    os.remove(fn); continue
            except Exception as e:
                print("dl fail", q, e, flush=True); continue
            time.sleep(0.8)
        cand["file"] = os.path.basename(fn)
    out[q] = c
    json.dump(out, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len([x for x in c if x.get("file")]), q, "->", t, flush=True)
json.dump(out, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("DONE")

"""Fallback image source: lead images of matching Wikipedia articles (en + es), with licence info.

usage: fetch_wp.py <beats.json> [more beats.json ...] -- <outdir>
"""
import json, os, re, sys, time, urllib.parse, urllib.request
from PIL import Image

UA = {"User-Agent": "RahunokIstoriiBot/0.1 (history documentary research)"}

def get(url, tries=5):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as f:
                return f.read()
        except Exception as e:
            err = e; time.sleep(3 + 6 * i)
    raise err

def valid(p):
    try:
        with Image.open(p) as im:
            im.verify()
        return True
    except Exception:
        return False

def wp_search(q, lang):
    api = f"https://{lang}.wikipedia.org/w/api.php"
    params = {"action": "query", "format": "json", "generator": "search", "gsrsearch": q, "gsrlimit": 4,
              "prop": "pageimages", "piprop": "name", "pilicense": "any"}
    d = json.loads(get(api + "?" + urllib.parse.urlencode(params)))
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    names = [p["pageimage"] for p in pages if p.get("pageimage")]
    if not names:
        return []
    params = {"action": "query", "format": "json", "titles": "|".join("File:" + n for n in names[:3]),
              "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 1280}
    d = json.loads(get(api + "?" + urllib.parse.urlencode(params)))
    out = []
    by = {p["title"]: p for p in d.get("query", {}).get("pages", {}).values()}
    for n in names[:3]:
        p = by.get("File:" + n.replace("_", " "))
        if not p or "imageinfo" not in p:
            continue
        ii = p["imageinfo"][0]; md = ii.get("extmetadata", {})
        if ii.get("mime") not in ("image/jpeg", "image/png"):
            continue
        if min(ii.get("width", 0), ii.get("height", 0)) < 300:
            continue
        out.append({"title": p["title"], "page": ii.get("descriptionurl"), "thumb": ii.get("thumburl") or ii["url"],
                    "license": re.sub("<[^>]+>", "", md.get("LicenseShortName", {}).get("value", "?")),
                    "artist": re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "?"))[:120], "src": lang})
    return out

if __name__ == "__main__":
    i = sys.argv.index("--")
    files, outdir = sys.argv[1:i], sys.argv[i + 1]
    os.makedirs(outdir, exist_ok=True)
    qs = []
    for f in files:
        for b in json.load(open(f, encoding="utf-8")):
            q = b.get("params", {}).get("q")
            if q and q not in qs:
                qs.append(q)
    cp = f"{outdir}/wp_search.json"
    cache = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
    for q in qs:
        if q in cache:
            continue
        res = []
        for lang in ("en", "es"):
            try:
                res += wp_search(q, lang)
            except Exception as e:
                print("search fail", lang, q, e, flush=True)
            time.sleep(1.0)
        for k, r in enumerate(res[:2]):
            fn = f"{outdir}/wp_{re.sub(r'[^A-Za-z0-9]+', '_', q)[:50]}_{k}.jpg"
            if not (os.path.exists(fn) and valid(fn)):
                try:
                    open(fn, "wb").write(get(r["thumb"]))
                    if not valid(fn):
                        os.remove(fn); continue
                except Exception as e:
                    print("dl fail", q, e, flush=True); continue
                time.sleep(1.0)
            r["file"] = os.path.basename(fn)
        cache[q] = res
        json.dump(cache, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(len([r for r in res if r.get("file")]), q, flush=True)

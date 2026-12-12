"""Search Wikimedia Commons for each photo/case beat, download candidates + licence info."""
import json, os, sys, re, urllib.request, urllib.parse, concurrent.futures as cf, time
NDL = int(os.environ.get("NDL", "1"))
PAUSE = float(os.environ.get("PAUSE", "3"))
UA = {"User-Agent": "RahunokIstoriiBot/0.1 (history documentary research)"}
API = "https://commons.wikimedia.org/w/api.php"

def valid(path):
    try:
        from PIL import Image
        with Image.open(path) as im:
            im.verify()
        return True
    except Exception:
        return False

def get(url):
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as f:
                return f.read()
        except Exception as e:
            time.sleep(5 + 10 * i); err = e
    raise err

def search(q, n=6):
    params = {"action": "query", "format": "json", "generator": "search",
              "gsrsearch": f"{q} filetype:bitmap", "gsrnamespace": 6, "gsrlimit": n,
              "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 960}
    d = json.loads(get(API + "?" + urllib.parse.urlencode(params)))
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    out = []
    for p in pages:
        ii = p["imageinfo"][0]; md = ii.get("extmetadata", {})
        if ii.get("mime") not in ("image/jpeg", "image/png", "image/tiff"):
            continue
        out.append({"title": p["title"], "page": ii.get("descriptionurl"),
                    "thumb": ii.get("thumburl") or ii["url"], "w": ii.get("width"), "h": ii.get("height"),
                    "license": re.sub("<[^>]+>", "", md.get("LicenseShortName", {}).get("value", "?")),
                    "artist": re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "?"))[:120]})
    return out

if __name__ == "__main__":
    beats = json.load(open(sys.argv[1], encoding="utf-8")); outdir = sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    queries = sorted({b["params"]["q"] for b in beats if "q" in b.get("params", {})})
    cache_path = f"{outdir}/search.json"
    cache = json.load(open(cache_path)) if os.path.exists(cache_path) else {}
    def work(q):
        have = [r for r in cache.get(q, []) if r.get("file") and os.path.exists(f"{outdir}/{r['file']}") and valid(f"{outdir}/{r['file']}")]
        if q in cache and (len(have) >= NDL or (len(cache[q]) == len(have) and cache.get("__full__", {}).get(q))):
            return q, cache[q]
        time.sleep(PAUSE)
        res = search(q)
        if not res and len(q.split()) > 2:   # relax query
            res = search(" ".join(q.split()[:2]))
        for i, r in enumerate(res[:NDL]):
            fn = f"{outdir}/{re.sub(r'[^A-Za-z0-9]+', '_', q)[:50]}_{i}.jpg"
            if not (os.path.exists(fn) and valid(fn)):
                time.sleep(PAUSE)
                try:
                    open(fn, "wb").write(get(r["thumb"]))
                    if not valid(fn): os.remove(fn); print("bad img", q); continue
                except Exception as e: print("dl fail", q, e); continue
            r["file"] = os.path.basename(fn)
        if all(r.get("file") for r in res[:NDL]): cache.setdefault("__full__", {})[q] = True
        return q, res
    with cf.ThreadPoolExecutor(1) as ex:
        for q, res in ex.map(work, queries):
            cache[q] = res
            print(len(res), q, flush=True)
            json.dump(cache, open(cache_path, "w"), ensure_ascii=False, indent=1)
    json.dump(cache, open(cache_path, "w"), ensure_ascii=False, indent=1)

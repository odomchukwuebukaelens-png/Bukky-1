"""Polite Wikimedia Commons fetcher with back-off. Keeps PD / CC0 / CC BY / CC BY-SA files only.
usage: python3 -I tools/find_commons.py queries.json outdir"""
import json, sys, os, time, subprocess, urllib.parse, re

UA = "MapHistoryDoc/1.0 (educational history video; contact via github odomchukwuebukaelens-png)"
OK = re.compile(r"public domain|^pd|cc0|cc[- ]by(-sa)?", re.I)

def fetch(url, out=None, tries=8):
    delay = 6
    for _ in range(tries):
        args = ["curl", "-sSL", "--max-time", "60", "-A", UA, "-w", "\n%{http_code}", url]
        if out: args = ["curl", "-sSL", "--max-time", "90", "-A", UA, "-o", out, "-w", "%{http_code}", url]
        p = subprocess.run(args, capture_output=True, text=True)
        code = p.stdout.strip().rsplit("\n", 1)[-1]
        if code == "200": return p.stdout.rsplit("\n", 1)[0] if not out else True
        time.sleep(delay); delay = min(delay * 1.6, 60)
    return None

if __name__ == "__main__":
    Q = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    mp = f"{out}/meta.json"; meta = json.load(open(mp)) if os.path.exists(mp) else {}
    for key, q in Q.items():
        if meta.get(key): continue
        api = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
            "action": "query", "generator": "search", "gsrsearch": q, "gsrnamespace": 6, "gsrlimit": 6,
            "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 900, "format": "json"})
        body = fetch(api)
        if not body: print(key, "API FAIL", flush=True); continue
        try: pages = sorted(json.loads(body).get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
        except Exception: print(key, "bad json", flush=True); continue
        meta[key] = []
        for p in pages:
            if len(meta[key]) >= 3: break
            ii = (p.get("imageinfo") or [{}])[0]; em = ii.get("extmetadata", {})
            lic = em.get("LicenseShortName", {}).get("value", "")
            if not OK.search(lic) or not ii.get("thumburl") or not p["title"].lower().endswith((".jpg", ".jpeg", ".png")): continue
            f = f"{out}/{key}_{len(meta[key])}.jpg"
            if not fetch(ii["thumburl"], f): continue
            artist = re.sub("<[^>]+>", "", em.get("Artist", {}).get("value", ""))[:120]
            meta[key].append({"file": f, "title": p["title"], "license": lic, "artist": artist, "page": ii.get("descriptionurl")})
            time.sleep(3)
        print(key, len(meta[key]), [m["title"][5:55] for m in meta[key]], flush=True)
        json.dump(meta, open(mp, "w"), indent=1)
        time.sleep(4)
    print("COMMONS_DONE", flush=True)

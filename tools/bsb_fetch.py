"""Fetch CC0 sound effects from BigSoundBank (bigsoundbank.com, all sounds CC0).
usage: python3 -I tools/bsb_fetch.py outdir per_query query1 query2 ...
Writes outdir/<id>.mp3 and appends to outdir/catalog.json (id, title, desc, length, query)."""
import sys, os, re, json, time, html, subprocess, urllib.parse
out, per = sys.argv[1], int(sys.argv[2]); qs = sys.argv[3:]
os.makedirs(out, exist_ok=True); cp = f"{out}/catalog.json"
cat = json.load(open(cp)) if os.path.exists(cp) else {}
def get(url, dest=None):
    a = ["curl", "-sL", "-m", "60", "-A", "Mozilla/5.0 (educational video project)"]
    if dest: a += ["-o", dest]
    p = subprocess.run(a + [url], capture_output=True, text=not dest)
    return p.stdout if not dest else os.path.exists(dest) and os.path.getsize(dest) > 1000
for q in qs:
    page = get("https://bigsoundbank.com/search?q=" + urllib.parse.quote(q))
    items = re.findall(r"<h2[^>]*><a href='/([^']+)-s(\d+)\.html'>(.*?)<span class=\"numero\">&nbsp;#?(\d*)</span>.*?</h2>.*?<div>(.*?)<a href='/categories.html'>.*?Length: ([0-9:]+)", page, re.S)
    n = 0
    for slug, sid, title, num, desc, length in items:
        if n >= per: break
        n += 1
        if sid in cat: continue
        f = f"{out}/{sid}.mp3"
        if get(f"https://bigsoundbank.com/UPLOAD/mp3/{sid}.mp3", f):
            cat[sid] = {"title": html.unescape(re.sub('<[^>]+>', '', title)).strip() + (f" #{num}" if num else ""),
                        "desc": html.unescape(re.sub('<[^>]+>', '', desc)).strip()[:200], "length": length, "query": q}
        time.sleep(0.6)
    print(q, len(items), "found,", n, "taken", flush=True)
    json.dump(cat, open(cp, "w"), indent=1, ensure_ascii=False)
    time.sleep(1.5)
print("TOTAL", len(cat))

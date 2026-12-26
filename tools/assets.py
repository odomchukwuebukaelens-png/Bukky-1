"""Fetch the real source images for cut-outs and record their rights.
assets.json: {key: {"loc": "<sheetkey>:<n>" | "film": path, "t": sec | "file": path, "desc": str, "model": "human"|"general", "crop": [..]}}
usage: assets.py <episode_dir> <outdir>   -> <outdir>/<key>.jpg, <outdir>/rights.json, <outdir>/cut_sheet.jpg"""
import sys, json, os, subprocess, urllib.request, time
EP, OUT = sys.argv[1], sys.argv[2]
LOC = os.path.join(os.path.dirname(OUT.rstrip("/")), "loc")
UA = {"User-Agent": "DocBot/1.0 (educational video research)"}
def get(u, t=60):
    for k in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
        except Exception as e:
            err = e; time.sleep(3 + 5 * k)
    raise err
os.makedirs(OUT, exist_ok=True)
spec = json.load(open(f"{EP}/assets.json"))
rp = f"{OUT}/rights.json"
rights = json.load(open(rp)) if os.path.exists(rp) else {}
for key, a in spec.items():
    dst = f"{OUT}/{key}.jpg"
    if os.path.exists(dst) and key in rights:
        continue
    try:
        if "loc" in a:
            sk, n = a["loc"].rsplit(":", 1)
            c = json.load(open(f"{LOC}/{sk}.json"))[int(n)]
            d = json.loads(get(c["item"] + "?fo=json"))
            res = d.get("resources") or [{}]
            url = None
            for u in (res[0].get("large"), res[0].get("medium"), c["thumb"].replace("_150px", "v")):
                if not u: continue
                try:
                    blob = get(u)
                    if len(blob) > 5000 and blob[:2] in (b'\xff\xd8', b'\x89P', b'GI'):
                        url = u; break
                except Exception:
                    pass
            if not url: raise RuntimeError("no image bytes")
            open(dst, "wb").write(blob)
            rights[key] = {"source": c["item"], "title": c["title"][:200], "rights": d["item"].get("rights_information", "")[:300]}
        elif "film" in a:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a["t"]), "-i", a["film"], "-frames:v", "1",
                            "-vf", "scale=iw*2:ih*2:flags=lanczos,unsharp=5:5:0.6", "-q:v", "2", dst], check=True)
            rights[key] = {"source": f"{os.path.basename(a['film'])} @ {a['t']} s", "rights": a.get("rights", "public domain film (see sources.md)")}
        elif "file" in a:
            subprocess.run(["cp", a["file"], dst], check=True)
            rights[key] = {"source": a.get("source", a["file"]), "rights": a.get("rights", "")}
        print("ok", key)
    except Exception as e:
        print("FAIL", key, e)
    json.dump(rights, open(rp, "w"), indent=1)

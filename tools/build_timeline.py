"""Assemble timeline.json for the Remotion engine.

- concatenates per-beat VO with a short gap -> engine/public/audio/vo.mp3
- picks a photo per photo/case beat (Commons search cache), copies into engine/public/media
- cuts footage clips per footage_plan.json -> engine/public/media/clips
- writes engine/public/data/timeline.json and a credits/sources list
"""
import json, os, re, shutil, subprocess, sys
from collections import defaultdict
from PIL import Image

GAP = float(os.environ.get("GAP", "0.32"))  # silence between beats (s)
LEAD = 0.6          # silence before first beat
TAIL = 2.5          # hold after last beat

vid = sys.argv[1]                       # e.g. videos/argentina
eng = sys.argv[2]                       # e.g. engine
pub = f"{eng}/public"
beats = json.load(open(f"{vid}/beats.json", encoding="utf-8"))
search = json.load(open(f"{vid}/media/photos/search.json", encoding="utf-8")) if os.path.exists(f"{vid}/media/photos/search.json") else {}
artsearch = json.load(open(f"{vid}/media/photos/art_search.json", encoding="utf-8")) if os.path.exists(f"{vid}/media/photos/art_search.json") else {}
wpsearch = json.load(open(f"{vid}/media/photos/wp_search.json", encoding="utf-8")) if os.path.exists(f"{vid}/media/photos/wp_search.json") else {}
fplan = json.load(open(f"{vid}/footage_plan.json", encoding="utf-8"))
overrides = json.load(open(f"{vid}/photo_overrides.json", encoding="utf-8")) if os.path.exists(f"{vid}/photo_overrides.json") else {}
for d in ("audio", "media/photos", "media/clips", "data"):
    os.makedirs(f"{pub}/{d}", exist_ok=True)

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

# ---- audio
durs = [dur(f"{vid}/audio/beats/beat_{b['id']:03d}.mp3") for b in beats]
lst = f"{vid}/audio/concat.txt"
silence = f"{vid}/audio/gap.wav"
lead = f"{vid}/audio/lead.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(GAP), silence], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(LEAD), lead], check=True)
# normalise each beat to wav first (consistent format for concat)
os.makedirs(f"{vid}/audio/wav", exist_ok=True)
with open(lst, "w") as f:
    f.write(f"file '{os.path.abspath(lead)}'\n")
    for b in beats:
        w = f"{vid}/audio/wav/beat_{b['id']:03d}.wav"
        if not os.path.exists(w):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{vid}/audio/beats/beat_{b['id']:03d}.mp3", "-ar", "44100", "-ac", "1", w], check=True)
        f.write(f"file '{os.path.abspath(w)}'\nfile '{os.path.abspath(silence)}'\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", "-b:a", "192k", f"{pub}/audio/vo.mp3"], check=True)

# real durations of wavs (mp3 padding differs slightly)
durs = [dur(f"{vid}/audio/wav/beat_{b['id']:03d}.wav") for b in beats]
t = LEAD
starts = []
for d in durs:
    starts.append(t); t += d + GAP
total = t + TAIL

# ---- photos
used = defaultdict(int)
credits = []
def valid(path):
    try:
        with Image.open(path) as im:
            im.verify()
        return True
    except Exception:
        return False


def candidates(q):
    seen, out = set(), []
    for c in artsearch.get(q, []) + search.get(q, []) + wpsearch.get(q, []):
        f = c.get("file")
        if not f or c.get("title") in seen:
            continue
        if os.path.exists(f"{vid}/media/photos/{f}") and valid(f"{vid}/media/photos/{f}"):
            seen.add(c.get("title")); out.append(c)
    return out

def pick_photo(b):
    key = str(b["id"])
    if key in overrides:
        o = overrides[key]
        if o.get("skip"):
            return None, None
        src = f"{vid}/media/photos/{o['file']}"
        return src, o
    q = b["params"].get("q")
    cands = candidates(q)
    if not cands:
        return None, None
    c = cands[used[q] % len(cands)]; used[q] += 1
    return f"{vid}/media/photos/{c['file']}", c

broll = json.load(open(f"{vid}/broll.json", encoding="utf-8")) if os.path.exists(f"{vid}/broll.json") else {}
SPLIT = float(os.environ.get("SPLIT", "7.0"))

def cropdetect(src, t):
    out = subprocess.run(["ffmpeg", "-ss", str(t), "-i", src, "-t", "4", "-vf", "cropdetect=24:2:0", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    m = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", out)
    return m[-1] if m else None

def make_clip(key, src, t, length, cropb=0, color=False):
    srcp = f"{vid}/media/footage_src/{src}"
    out = f"media/clips/{os.path.basename(os.path.normpath(vid))}_clip_{key}_{re.sub(r'[^A-Za-z0-9]', '', src)[:12]}_{int(t*10)}_{int(cropb*100)}_{int(os.path.getmtime(srcp)) % 100000}.mp4"
    if not os.path.exists(f"{pub}/{out}"):
        vf = ""
        cd = None if color else cropdetect(srcp, t)
        if cd:
            w, h, x, y = map(int, cd)
            vf += f"crop={w}:{h}:{x}:{y},"
        if cropb:
            vf += f"crop=iw:ih*{1-cropb}:0:0,"
        vf += "scale=1920:-2:flags=lanczos,format=yuv420p" if color else "scale=1280:-2:flags=lanczos,format=gray,format=yuv420p"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", srcp, "-t", str(length + 1.0), "-an", "-vf", vf,
                        "-r", "30", "-c:v", "libx264", "-crf", "18", "-preset", "fast", f"{pub}/{out}"], check=True)
    w, h = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                                              "-of", "csv=p=0", f"{pub}/{out}"]).decode().strip().split(","))
    credits.append({"clip": key, "footage": src, "at": t})
    return out, round(w / h, 3)

def attach_photo(sc, src, meta, key):
    name = f"media/photos/{key}_{os.path.basename(src)}"
    shutil.copy(src, f"{pub}/{name}")
    sc["media"] = name
    with Image.open(src) as im:
        sc["aspect"] = round(im.width / im.height, 3)
    credits.append({"beat": key, "title": meta.get("title"), "page": meta.get("page"),
                    "license": meta.get("license"), "artist": meta.get("artist")})

def search_photo(q):
    cands = candidates(q)
    if not cands:
        return None, None
    c = cands[used[q] % len(cands)]; used[q] += 1
    return f"{vid}/media/photos/{c['file']}", c

scenes = []
missing = []
for b, s, d in zip(beats, starts, durs):
    sc = {"id": b["id"], "type": b["type"], "params": dict(b["params"]), "start": round(s, 3)}
    nxt = starts[b["id"] + 1] if b["id"] + 1 < len(starts) else total
    sc["dur"] = round(nxt - s, 3)
    if b["type"] == "mapanim":
        m = b["params"]["m"]; grp = [x["id"] for x in beats if x["type"] == "mapanim" and x["params"].get("m") == m]
        clip = f"{vid}/media/footage_src/map_{m}.mp4"
        if os.path.exists(clip):
            off = round(starts[b["id"]] - starts[grp[0]], 3)
            sc["type"] = "foot"; sc["params"] = {"full": "1", "map": "1"}
            sc["media"], sc["aspect"] = make_clip(f"{b['id']:03d}", f"map_{m}.mp4", off, sc["dur"], 0, color=True)
        else:
            sc["type"] = "say"; sc["params"] = {"t": b["text"].split(".")[0].upper()[:60]}
            missing.append(b["id"])
        scenes.append(sc)
        continue
    if str(b["id"]) in fplan:
        sc["type"] = "foot"
    if b["type"] == "foot" and str(b["id"]) not in fplan:
        sc["type"] = "photo"
    if sc["type"] in ("photo", "case", "spot", "quote"):
        src, meta = pick_photo(b)
        if src:
            attach_photo(sc, src, meta, f"{b['id']:03d}")
        else:
            missing.append(b["id"])
            p = b["params"]
            if sc["type"] in ("case", "quote"):
                pass
            elif p.get("cap"):
                sc["type"], sc["params"] = "title", {"a": p["cap"].upper() + (f" · {p['orig'].upper()}" if p.get("orig") else ""), "b": p.get("sub", "").upper()}
            else:
                sc["type"], sc["params"] = "say", {"t": (p.get("corner") or p.get("tag") or "").upper() or b["text"].split(".")[0].upper()[:60]}
    if sc["type"] == "foot":
        fp = fplan[str(b["id"])]
        sc["media"], sc["aspect"] = make_clip(f"{b['id']:03d}", fp["src"], fp["t"], sc["dur"], fp.get("cropb", 0))
        if "tag" in fp:
            if fp["tag"]:
                sc["params"]["tag"] = fp["tag"]
            else:
                sc["params"].pop("tag", None)

    # ---- split long beats so the picture changes every ~5-6 s
    if sc["dur"] > SPLIT:
        first = round(sc["dur"] * 0.5, 3)
        sub = {"id": f"{b['id']}b", "type": "photo", "params": {}, "start": round(sc["start"] + first, 3),
               "dur": round(sc["dur"] - first, 3)}
        ok = False
        if sc["params"].get("full"): sub["params"]["full"] = "1"
        br = broll.get(str(b["id"]))
        if sc["type"] == "foot" and not (br and ("foot" in br or "file" in br)):
            fp = fplan[str(b["id"])]
            sub["type"] = "foot"
            sub["media"], sub["aspect"] = make_clip(f"{b['id']:03d}b", fp["src"], fp.get("t2", fp["t"] + first + 3), sub["dur"], fp.get("cropb", 0))
            ok = True
        elif br and "foot" in br:
            sub["type"] = "foot"
            sub["media"], sub["aspect"] = make_clip(f"{b['id']:03d}b", br["foot"][0], br["foot"][1], sub["dur"], br.get("cropb", 0))
            ok = True
        elif br and "file" in br:
            attach_photo(sub, f"{vid}/media/photos/{br['file']}", br, f"{b['id']:03d}b"); ok = True
            if br.get("closeup"): sub["params"]["closeup"] = "1"
        elif overrides.get(f"{b['id']}b", {}).get("file"):
            o = overrides[f"{b['id']}b"]
            attach_photo(sub, f"{vid}/media/photos/{o['file']}", o, f"{b['id']:03d}b"); ok = True
        elif overrides.get(f"{b['id']}b", {}).get("skip"):
            if sc["type"] in ("photo", "case") and sc.get("media"):
                sub["media"], sub["aspect"] = sc["media"], sc.get("aspect", 1.33)
                sub["params"]["closeup"] = "1"; ok = True
        elif br and "q" in br:
            src, meta = search_photo(br["q"])
            if src:
                attach_photo(sub, src, meta, f"{b['id']:03d}b"); ok = True
        elif sc["type"] in ("photo", "case", "spot") and sc.get("media"):
            q = b["params"].get("q")
            src, meta = search_photo(q) if q else (None, None)
            if src and not sc["media"].endswith(os.path.basename(src)):
                attach_photo(sub, src, meta, f"{b['id']:03d}b")
                if b["params"].get("cap") or b["params"].get("name"):
                    sub["params"]["cap"] = b["params"].get("cap") or b["params"].get("name").title()
            else:   # close-up of the same picture
                sub["media"], sub["aspect"] = sc["media"], sc.get("aspect", 1.33)
                sub["params"]["closeup"] = "1"
            ok = True
        if ok:
            total_d = sc["dur"]
            parts = [sc, sub]
            for n, extra in enumerate((br or {}).get("more", [])):
                ex = {"id": f"{b['id']}{'cdefghijkl'[n]}", "type": "photo", "params": {}, "start": 0, "dur": 0}
                key = f"{b['id']:03d}{'cdefghijkl'[n]}"
                if "foot" in extra:
                    ex["type"] = "foot"
                    ex["media"], ex["aspect"] = make_clip(key, extra["foot"][0], extra["foot"][1], total_d / (len(br["more"]) + 2) + 0.5, extra.get("cropb", 0))
                elif "file" in extra:
                    attach_photo(ex, f"{vid}/media/photos/{extra['file']}", extra, key)
                    if extra.get("closeup"): ex["params"]["closeup"] = "1"
                else:
                    continue
                parts.append(ex)
            seg = round(total_d / len(parts), 3)
            for k, part in enumerate(parts):
                part["start"] = round(sc["start"] + k * seg, 3)
                part["dur"] = seg if k < len(parts) - 1 else round(total_d - seg * (len(parts) - 1), 3)
            scenes.extend(parts)
            continue
    scenes.append(sc)

# ---- corner date overlays: beat params date=A;B  (optional dat=anchor1;anchor2 and dnote=n1;n2)
# Start time = beat start + share of the narration before the anchor word (prefix match), else +0.4 s.
DATE_HOLD = 4.5
CORNERS = ["tl", "tr", "br", "bl"]
dates, ci = [], 0
def scene_at(t):
    for x in scenes:
        if x["start"] <= t < x["start"] + x["dur"]:
            return x
    return None
for b, s, d in zip(beats, starts, durs):
    p = b["params"]
    if not p.get("date"):
        continue
    texts = [x.strip() for x in p["date"].split(";")]
    anchors = [x.strip().lower() for x in p.get("dat", "").split(";")] if p.get("dat") else []
    notes = [x.strip() for x in p.get("dnote", "").split(";")] if p.get("dnote") else []
    low = b["text"].lower()
    for k, txt in enumerate(texts):
        st = s + 0.4
        wj = f"{vid}/audio/beats/beat_{b['id']:03d}.json"
        wt = None
        if k < len(anchors) and anchors[k] and os.path.exists(wj):
            try:
                ws = [w for w in json.load(open(wj, encoding="utf-8"))[0]["words"] if w.get("type") == "word"]
                hit = [w for w in ws if w["text"].lower().strip("«»\"'.,:;!?—-").startswith(anchors[k].split()[0])]
                wt = hit[0]["start"] if hit else None
            except Exception:
                wt = None
        if wt is not None:
            st = s + wt - 0.15
        elif k < len(anchors) and anchors[k]:
            m = re.search(r"(?<!\w)" + re.escape(anchors[k]), low)
            if m:
                st = s + d * m.start() / max(1, len(low)) - 0.2
            else:
                print("date anchor not found:", b["id"], anchors[k])
        if dates and st < dates[-1]["start"] + dates[-1]["dur"] + 0.3:
            st = dates[-1]["start"] + dates[-1]["dur"] + 0.3
        # show only while it is being talked about: wipe at the next visual change (min 2.8 s, max DATE_HOLD)
        end = st + DATE_HOLD
        for x in scenes:
            if st + 2.8 <= x["start"] < end:
                end = x["start"] + 0.2; break
        item = {"start": round(st, 3), "dur": round(end - st, 3), "text": txt}
        if k < len(notes) and notes[k]:
            item["note"] = notes[k]
        # avoid bottom-left when a full-frame caption sits there
        for _ in range(4):
            c = CORNERS[ci % 4]; ci += 1
            sc_ = scene_at(st + 1)
            if c == "bl" and sc_ and sc_["params"].get("full") and sc_["params"].get("cap"):
                continue
            break
        item["corner"] = c
        dates.append(item)

tl = {"total": round(total, 3), "vo": "audio/vo.mp3", "scenes": scenes, "fullscreen": os.environ.get("FULLSCREEN", "1") == "1", "lang": os.environ.get("VLANG", "uk"), "world": os.environ.get("WORLD", "0") == "1"}
if dates:
    tl["dates"] = dates
    print("date overlays:", len(dates))
if os.path.exists(f"{pub}/audio/music.mp3"):
    tl["music"] = "audio/music.mp3"; tl["musicVolume"] = 1.0
json.dump(tl, open(f"{pub}/data/timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(credits, open(f"{vid}/credits.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
gaps = [sc["dur"] for sc in scenes]
print(f"total {total/60:.2f} min, {len(scenes)} scenes, mean {sum(gaps)/len(gaps):.2f}s, max {max(gaps):.2f}s, >7s: {sum(g>7 for g in gaps)}")
print("missing photos:", missing)
print("unsplit long:", [x["id"] for x in scenes if x["dur"] > SPLIT])

# ---- drop cached clips/photos that this timeline does not use (every render copies public/ in full)
_refs = set(re.findall(r'media/(?:clips|photos)/[^"]+', open(f"{pub}/data/timeline.json", encoding="utf-8").read()))
for _d in ("media/clips", "media/photos"):
    for _f in os.listdir(f"{pub}/{_d}"):
        if f"{_d}/{_f}" not in _refs:
            os.remove(f"{pub}/{_d}/{_f}")

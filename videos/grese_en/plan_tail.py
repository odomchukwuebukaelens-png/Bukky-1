# ---------------- timing ----------------
def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def norm(w):
    return re.sub(r"[^\w]", "", w.lower().replace("’", "'"))


def main():
    beats = [b for b in json.load(open(EP + "/beats.json")) if b["id"] <= HOOK]
    t = LEAD
    info = []
    for b in beats:
        if b["id"] in SKIP:
            continue
        a = f"{EP}/audio/beats/beat_{b['id']:03d}.mp3"
        d = dur(a)
        ws = json.load(open(a[:-4] + ".json"))[0]["words"]
        words = [(norm(w["text"]), t + w["start"]) for w in ws if w.get("type", "word") == "word" and norm(w["text"])]
        info.append(dict(id=b["id"], text=b["text"], start=t, dur=d, audio=a, words=words))
        t += d + {0: 0.6, 1: 0.6}.get(b["id"], GAP)   # tighter cold open
        for n, (reel, i0, i1, what, *vis) in enumerate(SYNC.get(b["id"], [])):
            info.append(dict(id=f"{b['id']}s{n}", text="[archive sound] " + what, start=t, dur=i1 - i0, words=[],
                             audio=f"{AUD}{reel}.wav", sync=(reel, i0, i1, what), vis=vis))
            t += (i1 - i0) + GAP
    total = t + 1.2

    def wt(bi, word, after=0.0):
        if word is None:
            PROBLEMS.append(f"beat {bi['id']}: shot without an 'on' word")
            return after + 2.0
        k = norm(word)
        for w, tt in bi["words"]:
            if tt >= after - 1e-6 and (w == k or w.startswith(k)):
                return tt
        PROBLEMS.append(f"beat {bi['id']}: word {word!r} not found after +{after - bi['start']:.1f}s :: {bi['text']}")
        return after + 0.7

    shots = []
    used_photo, used_page = set(), set()
    for k, bi in enumerate(info):
        if bi.get("sync"):
            reel, i0, i1, what = bi["sync"]
            end = bi["start"] + bi["dur"] + 0.1
            t0 = bi["start"] - 0.1
            shots.append({"kind": "film", "seg": f"sync_{reel}_{i0}", "t0": round(t0, 3), "t1": round(end, 3), "beat": bi["id"],
                          "src": SYNC_SRC[reel] or "", "ss": round(i0 - (bi["start"] - t0), 2), "desc": what, "sync": True,
                          "fill": 1.12, "tr": "cut"})
            if bi.get("vis"):                     # picture from another reel (the reel's own picture is unusable here)
                vsrc, vss, vdesc = bi["vis"]
                shots[-1].update(src=vsrc, ss=vss, desc=vdesc + " | sound: " + what)
            continue
        plan = PLAN[bi["id"]]
        nxt = info[k + 1] if k + 1 < len(info) else None
        end = (nxt["start"] - (0.1 if nxt.get("sync") else 0.05)) if nxt else total
        starts = []
        cur = bi["start"] - (GAP * 0.6 if k else LEAD)
        if k and info[k - 1].get("sync"):
            cur = shots[-1]["t1"]
        for j, s in enumerate(plan):
            if j == 0:
                starts.append(max(0.0, cur))
            else:
                starts.append(wt(bi, s["on"], starts[-1] + 0.6) - 0.08)
        for j, s in enumerate(plan):
            s = json.loads(json.dumps(s))
            t0, t1 = starts[j], (starts[j + 1] if j + 1 < len(plan) else end)
            if t1 - t0 < 1.2:
                PROBLEMS.append(f"beat {bi['id']} shot {j} too short ({t1 - t0:.2f}s)")
            s["t0"], s["t1"], s["beat"] = round(t0, 3), round(t1, 3), bi["id"]
            # resolve word times to shot-relative "at"
            for m in s.get("marks", []):
                m["at"] = round(wt(bi, m.pop("on"), t0) - t0, 3)
            if s.get("reveal"):
                rv = s["reveal"]
                rv["at"] = round(wt(bi, rv.pop("on"), t0) - t0 - 0.2, 3)
                for p in rv["phrases"]:
                    p["at"] = round(max(rv["at"] + 0.95, wt(bi, p.pop("on"), t0) - t0), 3)
            if s.get("focus"):
                s["focus"]["at"] = round(wt(bi, s["focus"].pop("on"), t0) - t0 - 0.3, 3) if s["focus"].get("on") else 0.6
            vs = []
            for v in s.get("views", []):
                vs.append({"box": v["box"], "at": 0 if v["on"] is None else round(wt(bi, v["on"], t0) - t0 - 0.3, 3)})
            if vs:
                s["views"] = vs
            for key in ("spots", "pins", "routes"):
                for p in s.get(key, []):
                    o = p.pop("on")
                    p["at"] = 0.22 if (o is None and key == "spots" and k) else (0.0 if o is None else round(wt(bi, o, t0) - t0, 3))
            if s["kind"] == "board":
                last = t0
                for p in s["pieces"]:
                    o = p.pop("on", None)
                    p["at"] = 0.0 if o is None else round(max(0.0, wt(bi, o, last) - t0 - 0.1), 3)
                    last = max(last, t0 + p["at"])
                for st in s["strings"]:
                    st["at"] = round(wt(bi, st.pop("on"), t0) - t0 + 0.15 * (st["b"] % 9), 3)
            if s["kind"] == "film":
                reel, a, b, desc = SEG[s["seg"]]
                need = t1 - t0 + 0.3
                ss = cursor[s["seg"]]
                if ss + need > b + 0.6:
                    PROBLEMS.append(f"beat {bi['id']}: film {s['seg']} needs {need:.1f}s, has {b - ss:.1f}s")
                cursor[s["seg"]] = ss + need
                s["src"], s["ss"], s["desc"] = reel, round(ss, 2), desc
                if j and plan[j - 1]["kind"] == "film":
                    s["tr"] = "cut"
            if s["kind"] == "photo":
                n_ = sum(1 for x in shots if x.get("photo") == s["photo"])
                assert n_ < PHOTO_OK.get(s["photo"], 1), f"photo {s['photo']} used too often"
                used_photo.add(s["photo"])
            if s["kind"] == "doc":
                if not s.get("cont"):
                    assert s["page"] not in used_page, f"page {s['page']} used twice"
                else:
                    assert shots and shots[-1].get("page") == s["page"], f"continuation of {s['page']} not adjacent"
                    s["tr"] = "cut"
                used_page.add(s["page"])
            s.pop("on", None)
            shots.append(s)
    if PROBLEMS:
        raise SystemExit("\n".join(PROBLEMS))
    if HOOK >= 85:                                  # closing card: where the archive film comes from
        import copy
        tpl = copy.deepcopy(next(x for x in shots if x["kind"] == "type"))
        tpl.update(lines=["ARCHIVE FILM: U.S. NATIONAL ARCHIVES,", "U.S. ARMY SIGNAL CORPS, UNIVERSAL NEWSREEL", "PHOTOGRAPHS: BRITISH ARMY (IWM), U.S. ARMY", "RECORD: UNWCC LAW REPORTS, VOL. II, 1947"],
                   marks=[], size=84, t0=round(total - 0.6, 3), t1=round(total + 11.0, 3), beat="end", tr="glide")
        shots[-1]["t1"] = tpl["t0"]
        shots.append(tpl)
        total += 11.0
    # no overlapping film ranges across the whole video
    rng = {}
    for s in shots:
        if s["kind"] == "film":
            rng.setdefault(s["src"], []).append((s["ss"], s["ss"] + s["t1"] - s["t0"]))
    for src, rs in rng.items():
        rs.sort()
        for (a0, a1), (b0, b1) in zip(rs, rs[1:]):
            assert b0 >= a1 - 0.05, f"overlapping film in {src}: {a0}-{a1} / {b0}-{b1}"
    json.dump({"duration": round(total, 2), "shots": shots}, open(EP + "/desk_shots.json", "w"), indent=0)
    json.dump([[round(bi["start"], 3), round(bi["start"] + bi["dur"], 3)] for bi in info if bi.get("sync")],
              open(EP + "/audio/sync_intervals.json", "w"))
    json.dump({str(bi["id"]): dict(start=round(bi["start"], 3), dur=round(bi["dur"], 3), words=bi["words"]) for bi in info},
              open(EP + "/audio/beat_times.json", "w"))
    # VO track
    lst = EP + "/audio/desk_vo_list.txt"
    with open(lst, "w") as f:
        for bi in info:
            f.write(f"file '{bi['audio']}'\ninpoint 0\n")
    filt = []
    inputs = []
    for n, bi in enumerate(info):
        inputs += ["-i", bi["audio"]]
        pre = ""
        if bi.get("sync"):
            _, i0, i1, _ = bi["sync"]
            pre = f"atrim={i0}:{i1},asetpts=PTS-STARTPTS,afade=t=in:d=0.25,afade=t=out:st={i1 - i0 - 0.35}:d=0.35,"
        filt.append(f"[{n}:a]{pre}aresample=48000,adelay={int(bi['start'] * 1000)}|{int(bi['start'] * 1000)}[a{n}]")
    filt.append("".join(f"[a{n}]" for n in range(len(info))) + f"amix=inputs={len(info)}:normalize=0,apad,atrim=0:{total}[out]")
    open(EP + "/audio/desk_vo_filter.txt", "w").write(";\n".join(filt))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y"] + inputs + ["-filter_complex_script", EP + "/audio/desk_vo_filter.txt",
                    "-map", "[out]", "-ac", "1", EP + "/audio/desk_vo.wav"], check=True)
    # stats + beat table
    kinds = {}
    for s in shots:
        kinds[s["kind"]] = kinds.get(s["kind"], 0) + s["t1"] - s["t0"]
    lens = [s["t1"] - s["t0"] for s in shots]
    print(f"{len(shots)} shots, {total / 60:.2f} min, mean shot {sum(lens) / len(lens):.1f}s, max {max(lens):.1f}s")
    print({k: f"{v / total * 100:.0f}%" for k, v in kinds.items()})
    rows = ["| # | time | beat | kind | visual | line |", "|---|---|---|---|---|---|"]
    for n, s in enumerate(shots):
        bi = next((b for b in info if b["id"] == s["beat"]), {"text": "(closing card, music)"})
        vis = {"film": lambda: s.get("desc", ""), "photo": lambda: s["photo"], "doc": lambda: "document: " + s["page"],
               "map": lambda: "map " + ", ".join(x["label"] for x in s["spots"] + s["pins"] if x["label"]),
               "type": lambda: " / ".join(l for l in s["lines"] if l), "board": lambda: "board: " + " | ".join((p.get("text") or p.get("type")).replace(chr(10), " ") for p in s["pieces"]), "number": lambda: s["text"] + " " + s["kicker"], "match": lambda: "text match cut: the word Fuehrer across 4 NCA pages"}[s["kind"]]()
        mm, ss = divmod(int(s["t0"]), 60)
        rows.append(f"| {n} | {mm}:{ss:02d} | {s['beat']} | {s['kind']} | {vis[:70]} | {bi['text'][:60]}... |")
    open(EP + "/beat_table.md", "w").write("# Beat table: Why Was Irma Grese Hanged at Just 22?\n\n" + "\n".join(rows) + "\n")


if __name__ == "__main__":
    main()

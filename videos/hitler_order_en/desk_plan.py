"""Shot plan for 'Did Hitler Ever Sign an Order for the Holocaust?' (desk engine).

Rules enforced here (the build stops if one breaks):
- no stretch of film is used twice (each catalogue segment is consumed, never rewound)
- no photo or document page is used twice (a page may continue, uncut, into the next beat only)
- every shot starts on a word of the line it illustrates
Writes desk_shots.json, desk_vo.wav, beat_table.md.
"""
import json
import os
import re
import subprocess
import sys

EP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, EP)
from seg_catalog import SEG  # noqa: E402
from ocrfind import find  # noqa: E402

GAP = 0.55
LEAD = 0.5
SRC = ""
DOC = "/home/user/footage/hitler/docs/"
PH = "/home/user/footage/hitler/photos/"
HOOK = int(os.environ.get("HOOK", "999"))
cursor = {k: v[1] for k, v in SEG.items()}
PROBLEMS = []

# boxes set by hand on labelled check grids (OCR cannot read these lines)
MAN = {}


def B(page, phrase):
    if phrase in MAN.get(page, {}):
        return MAN[page][phrase]
    return find(page, phrase)


def around(b, mx=0.2, my=0.09):
    return [round(max(0, b[0] - mx), 4), round(max(0, b[1] - my), 4), round(min(1, b[2] + mx), 4), round(min(1, b[3] + my), 4)]


def V(page, phrase, mx=0.2, my=0.09):
    return around(B(page, phrase), mx, my)


# ---------------- shot constructors ----------------
def F(seg, on=None, marks=(), **kw):
    return dict(kind="film", seg=seg, on=on, marks=[dict(type=t, box=b, on=o) for t, b, o in marks], **kw)


def P(name, on=None, focus=None, focus_on=None):
    s = dict(kind="photo", src=PH + name + ".jpg", photo=name, on=on)
    if focus:
        s["focus"] = {"box": focus, "on": focus_on}
    return s


def T(lines, on=None, marks=(), size=64):
    return dict(kind="type", lines=lines, on=on, size=size,
                marks=[dict(type=t, words=w, on=o) for t, w, o in marks])


def N(text, kicker="", on=None):
    if len(text) > 9:                    # long figures read better as a typed card
        return T([text, kicker] if kicker else [text], on=on, size=84)
    return dict(kind="number", text=text, kicker=kicker, on=on)


def M(view, on=None, spots=(), pins=(), routes=()):
    return dict(kind="map", view=view, on=on,
                spots=[dict(id=i, label=l, on=o) for i, l, o in spots],
                pins=[dict(ll=ll, label=l, on=o, dx=(d[0] if d else 1)) for ll, l, o, *d in pins],
                routes=[dict(pts=p, on=o, dur=d) for p, o, d in routes])


def Dc(page, on=None, views=((None, None),), marks=(), cont=False, fill=0.9):
    """views: (box | phrase | None, word); marks: (type, phrase | box, word)"""
    def bx(b):
        return B(page, b) if isinstance(b, str) else b
    s = dict(kind="doc", src=f"{DOC}{page}.png", page=page, on=on, fill=fill,
             views=[dict(box=(V(page, b) if isinstance(b, str) else b), on=o) for b, o in views],
             marks=[dict(type=t, box=bx(b), on=o) for t, b, o in marks])
    if cont:
        s["cont"] = True
    return s



def Bd(pieces, strings=(), on=None):
    """assembly board: pieces dicts may carry on=word; strings (a, b, word)"""
    return dict(kind="board", on=on, w=2400, h=1350, pieces=list(pieces),
                strings=[dict(a=a, b=b, on=o, dur=0.7) for a, b, o in strings])


def X(n, text, x, y, w=0.2, on=None, rot=0):
    return dict(type="type", text=text, x=x, y=y, w=w, rot=rot, on=on, pin=True)


from seg_catalog import R1  # noqa: E402
# ---------------- places ----------------
DE, PL, SK, RU, US = "276", "616", "703", "643", "840"
BERLIN, BRATISLAVA, AUSCHWITZ, MOSCOW, WASH = [13.40, 52.52], [17.11, 48.15], [19.20, 50.03], [37.62, 55.75], [-77.04, 38.90]
EUR = [-11, 35, 42, 62]

HIT = dict(type="cutout", src=PH + "hitler42.png", crop=[0, 0, 1, 0.8], x=0.5, y=0.5, w=0.3, rot=-1.5, pin=True)

# ---------------- the plan: beat id -> shots ----------------
PLAN = {
    # ---- cold open
    0: [M([4, 46, 24, 56], pins=[(BERLIN, "Berlin", "Berlin")], spots=[(DE, "GERMANY", None)]),
        T(["KURFÜRSTENSTRASSE 116", "BERLIN", "summer 1942"], on="Kurfürstenstrasse", size=80),
        T(["TWO SS OFFICERS", "ONE OFFICE"], on="office", marks=[("underline", "ONE OFFICE", "argument")], size=96)],
    1: [T(["DIETER WISLICENY", "SS officer, Jewish affairs", "Slovakia"], marks=[("underline", "Slovakia", "Slovakia")], size=78),
        F("ei_stand", on="other", marks=[("circle", [0.36, 0.04, 0.62, 0.42], "Eichmann")])],
    2: [M(EUR, pins=[(BRATISLAVA, "Slovakia", "Jews"), (AUSCHWITZ, "Poland", "Poland", -1)], spots=[(PL, "POLAND", "Poland")],
          routes=[([BRATISLAVA, [18.2, 49.2], AUSCHWITZ], "sent", 1.6)]),
        T(["\"WHY?\"", "\"MOST OF THESE JEWS", "WERE NO LONGER ALIVE\"", "- Wisliceny's testimony, 1946"], on="tells",
          marks=[("underline", "LONGER ALIVE", "alive")], size=72),
        Dc("imt4_358", on="asks", views=(("I asked him who had given such instructions", None),),
           marks=[("underline", "I asked him who had given such instructions", "order")])],
    3: [Dc("imt4_358", cont=True, views=(("took a small volume of documents from his safe", None), ("The Fiihrer had ordered the final solution of the Jewish question", "Führer")),
           marks=[("underline", "took a small volume of documents from his safe", "volume"), ("circle", "signed by Himmler himself", "Himmler"),
                  ("highlight", "The Fiihrer had ordered the final solution of the Jewish question", "Führer")])],
    4: [M([-85, 22, 48, 64], pins=[(BERLIN, "Berlin", "Berlin"), (MOSCOW, "Moscow", "Moscow"), (WASH, "Washington", "Washington")]),
        T(["THE LETTER:", "NEVER FOUND"], on="archive", marks=[("circle", "NEVER FOUND", "world")], size=110)],
    5: [Dc("630ps", views=((None, None), ([0.04, 0.64, 0.95, 0.88], "order")),
           marks=[("highlight", "On letterhead A. Hitler", "letterhead"), ("circle", "signed: A. HITLE", "name"),
                  ("underline", "Berlin 1 Sept 1939", "exists")]),
        T(["PRINTED BY THE", "U.S. GOVERNMENT", "1946"], on="read", marks=[("underline", "U.S. GOVERNMENT", "government")], size=88)],
    6: [T(["THAT ORDER:", "the \"incurable\"", "NOT JEWS"], marks=[("circle", "NOT JEWS", "Jews")], size=96),
        N("6,000,000", "JEWS MURDERED", on="six"),
        Bd([dict(HIT, w=0.42, y=0.45), dict(type="stamp", text="NO SIGNED PAGE", x=0.5, y=0.86, w=0.5, rot=-6, on="signature")], on="no")],
    7: [T(["DID HITLER EVER SIGN", "AN ORDER FOR", "THE HOLOCAUST?"], marks=[("highlight", "SIGN", "sign")], size=96),
        F("ga_speech", on="What"),
        T(["NO SIGNED ORDER?", "THEN WHO GAVE IT?"], on="if", marks=[("underline", "WHO GAVE IT?", "who")], size=96)],
    8: [F("r1_palace"), F("r1_indict", on="open"), F("r1_jackson", on="read"),
        F("en_defend", on="front")],
    9: [Bd([X(1, "EXHIBIT 01\nA LAW", 0.13, 0.15, on="law", rot=2), X(2, "EXHIBIT 02\nA SPEECH", 0.37, 0.12, on="speech", rot=-2),
            X(3, "EXHIBIT 03\nA LETTER", 0.63, 0.12, on="letter", rot=1.5), X(4, "EXHIBIT 04\nA DIARY", 0.87, 0.15, on="diary", rot=-1),
            X(5, "EXHIBIT 05\nMINUTES", 0.12, 0.5, on="minutes", rot=-2.5),
            X(6, "EXHIBIT 06\nA CONVERSATION\nIN A CASTLE", 0.88, 0.5, w=0.24, on="conversation", rot=2),
            X(7, "EXHIBIT 07\nA SECRET SPEECH", 0.15, 0.84, w=0.24, on="secret", rot=1.5), X(8, "EXHIBIT 08\nA WILL", 0.38, 0.88, on="will", rot=-1),
            X(9, "EXHIBITS 09-10\nTWO MEN IN\nA WITNESS BOX", 0.85, 0.84, w=0.24, on="men", rot=-2),
            dict(HIT, on="Hitler's"),
            dict(type="stamp", text="CLOSEST TO A SIGNED ORDER?", x=0.61, y=0.93, w=0.24, rot=-5, mustard=True, on="closest")],
           strings=[(9, j, "Hitler's") for j in range(9)])],
    10: [T(["WHAT THE FILES PROVE", "WHAT THEY DO NOT PROVE", "WHY THE PAGE IS MISSING"],
           marks=[("underline", "FILES PROVE", "prove"), ("circle", "NOT", "not"), ("highlight", "MISSING", "missing")], size=80)],
}

# ---------------- archive sound (native audio, no narration) ----------------
AUD = "/home/user/footage/hitler/aud/"
SYNC = {
    8: [("r1", 216.9, 231.5, "Robert H. Jackson, opening statement, Nuremberg, 21 Nov 1945: 'The wrongs which we seek to condemn and punish...'")],
}
SYNC_SRC = {"r1": R1}
SKIP = set()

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
        t += d + GAP
        for n, (reel, i0, i1, what) in enumerate(SYNC.get(b["id"], [])):
            info.append(dict(id=f"{b['id']}s{n}", text="[archive sound] " + what, start=t, dur=i1 - i0, words=[],
                             audio=f"{AUD}{reel}.wav", sync=(reel, i0, i1, what)))
            t += (i1 - i0) + GAP
    total = t + 1.2

    def wt(bi, word, after=0.0):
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
            end = info[k + 1]["start"] - 0.05 if k + 1 < len(info) else total
            t0 = bi["start"] - GAP * 0.6
            shots.append({"kind": "film", "seg": f"sync_{reel}_{i0}", "t0": round(t0, 3), "t1": round(end, 3), "beat": bi["id"],
                          "src": SYNC_SRC[reel], "ss": round(i0 - (bi["start"] - t0), 2), "desc": what, "sync": True,
                          "fill": 1.12, "tr": "cut"})
            continue
        plan = PLAN[bi["id"]]
        end = info[k + 1]["start"] - 0.05 if k + 1 < len(info) else total
        starts = []
        cur = bi["start"] - (GAP * 0.6 if k else LEAD)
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
                assert s["photo"] not in used_photo, f"photo {s['photo']} used twice"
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
        bi = next(b for b in info if b["id"] == s["beat"])
        vis = {"film": lambda: s.get("desc", ""), "photo": lambda: s["photo"], "doc": lambda: "document: " + s["page"],
               "map": lambda: "map " + ", ".join(x["label"] for x in s["spots"] + s["pins"] if x["label"]),
               "type": lambda: " / ".join(l for l in s["lines"] if l), "board": lambda: "board: " + " | ".join((p.get("text") or p.get("type")).replace(chr(10), " ") for p in s["pieces"]), "number": lambda: s["text"] + " " + s["kicker"]}[s["kind"]]()
        mm, ss = divmod(int(s["t0"]), 60)
        rows.append(f"| {n} | {mm}:{ss:02d} | {s['beat']} | {s['kind']} | {vis[:70]} | {bi['text'][:60]}... |")
    open(EP + "/beat_table.md", "w").write("# Beat table: Did Hitler Ever Sign an Order for the Holocaust?\n\n" + "\n".join(rows) + "\n")


if __name__ == "__main__":
    main()

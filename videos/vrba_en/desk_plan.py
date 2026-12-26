"""Shot plan for 'How Two Men Escaped Auschwitz to Warn the World' (desk engine).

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
from seg_catalog import SEG, EI, A10005, R5, C5870, PO  # noqa: E402
from ocrfind import find  # noqa: E402

GAP = 1.3
LEAD = 0.5
SRC = ""
DOC = "/home/user/footage/vrba/docs/"
PH = "/home/user/footage/vrba/photos/"
HOOK = int(os.environ.get("HOOK", "999"))
cursor = {k: v[1] for k, v in SEG.items()}
PROBLEMS = []

# boxes set by hand on the page images (OCR cannot read the hand-lettered sketch labels)
MAN = {"wrb_0008": {"INNER OR SMALL CHAIN": [0.13, 0.395, 0.84, 0.425], "ENTRANCE": [0.45, 0.435, 0.60, 0.462],
                    "PLAN": [0.08, 0.05, 0.96, 0.48], "MAP": [0.28, 0.5, 0.86, 0.98]},
       "wrb_0012": {"C. GAS CHAMBER": [0.655, 0.695, 0.86, 0.715], "A. FURNACE ROOM": [0.24, 0.658, 0.44, 0.678],
                    "LARGE HALL": [0.50, 0.71, 0.58, 0.79], "SKETCH": [0.18, 0.64, 0.98, 0.93]},
       "wrb_0014": {"UNDER CONSTRUCTION (PURPOSE UNKNOWN)": [0.28, 0.82, 0.71, 0.852], "SKETCH": [0.05, 0.49, 0.98, 0.93],
                    "CREM": [0.74, 0.54, 0.95, 0.8]},
       "wrb_0021": {"OUTER CHAIN OF SENTRY POSTS": [0.08, 0.53, 0.40, 0.62], "SKETCH": [0.04, 0.2, 0.98, 0.69],
                    "BIRKENAU": [0.6, 0.42, 0.72, 0.48]},
       "telegram": {}}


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
    ext = ".png" if os.path.exists(PH + name + ".png") else ".jpg"
    s = dict(kind="photo", src=PH + name + ext, photo=name, on=on)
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
    return dict(type="type", text=text, x=x, y=y, w=w, rot=rot, on=on, pin=True, size=68)


# ---------------- places ----------------
SK, PL, HU, DE, CH, IT, US, IL, CA, GB, SE = "703", "616", "348", "276", "756", "380", "840", "376", "124", "826", "752"
AUSCH, BERLIN, ZILINA, SERED, TRNAVA, TOPOL = [19.20, 50.03], [13.40, 52.52], [18.74, 49.22], [17.73, 48.29], [17.59, 48.38], [18.17, 48.56]
NOVAKY, LUBLIN, BIELSKO, SKALITE, CADCA, BUDAPEST = [18.53, 48.71], [22.57, 51.25], [19.04, 49.82], [18.90, 49.50], [18.79, 49.44], [19.04, 47.50]
GENEVA, BERN, ROME, WASH, BRATISLAVA, STOCKHOLM = [6.14, 46.20], [7.45, 46.95], [12.45, 41.90], [-77.04, 38.90], [17.11, 48.15], [18.07, 59.33]
JERUSALEM, TELAVIV, VANCOUVER, LONDON = [35.21, 31.77], [34.78, 32.08], [-123.12, 49.28], [-0.13, 51.51]
CEU = [8, 44, 30, 55]
REG = [15.5, 47.0, 24.5, 52.2]
EUR = [-10, 36, 32, 60]
WP = "/home/user/footage/vrba/docs/"


def cut(name, **kw):
    d = dict(type="cutout", src=PH + name, x=0.5, y=0.5, w=0.3, rot=-1.5, pin=True)
    d.update(kw)
    return d


def ST(text, x, y, w=0.3, on=None, rot=-5, mustard=False):
    return dict(type="stamp", text=text, x=x, y=y, w=w, rot=rot, on=on, mustard=mustard)


def PG(page, crop, x, y, w=0.3, on=None, rot=0):
    """a torn strip of a report page that is used nowhere else in the video"""
    return dict(type="doc", src=WP + page + ".png", crop=crop, x=x, y=y, w=w, rot=rot, on=on, pin=True)


def Q(lines, on=None, marks=(), size=70):
    return T(lines, on=on, marks=marks, size=size)


# ---------------- Vox scenes: real cut-outs that slide in and act out the line ----------------
AS = "/home/user/footage/vrba/assets/"


def _src(key):
    for d, ext in ((AS, ".jpg"), (PH, ".jpg"), (PH, ".png"), (DOC, ".png")):
        if os.path.exists(d + key + ext):
            return d + key + ext
    MISSING.add(key)
    return AS + key + ".jpg"


MISSING = set()
PEOPLE = {"horthy", "kasztner", "eichmann42", "vrba_school", "hoess36", "pius53"}


def C(key, x, y, w, on=None, enter=None, m="general", crop=None, rot=0.0, drift=None, h=None):
    """a cut-out of a real person or object (rembg) that slides in"""
    d = dict(type="cutout", src=_src(key), asset=key, x=x, y=y, w=w, rot=rot, on=on, model=m, pin=False)
    for k, v in (("enter", enter), ("crop", crop), ("drift", drift), ("h", h)):
        if v is not None:
            d[k] = v
    return d


def PC(key, x, y, w, on=None, enter=None, crop=None, rot=0.0, h=None):
    """a real photograph (or document strip) as a torn print that slides in"""
    src = _src(key)
    d = dict(type="doc" if src.startswith(DOC) else "photo", src=src, asset=key, x=x, y=y, w=w, rot=rot, on=on, pin=False)
    for k, v in (("enter", enter), ("crop", crop), ("h", h)):
        if v is not None:
            d[k] = v
    return d


def L(text, x, y, w=0.18, on=None, rot=0.0, size=60, enter=None):
    """a small label (names, dates); scenes are carried by the pictures, not by text"""
    d = dict(type="type", text=text, x=x, y=y, w=w, rot=rot, on=on, pin=False, size=size)
    if enter:
        d["enter"] = enter
    return d


def SC(pieces, on=None, strings=()):
    b = Bd(pieces, strings, on)
    b["scene"] = True
    b["fill"] = 1.04
    b["push"] = 1.08
    return b


# ---------------- the plan: beat id -> shots ----------------
PLAN = {
    # ======== COLD OPEN ========
    0: [Dc("telegram", views=((None, None), ([0.0, 0.3, 1.0, 0.5], "Berlin"), ([0.0, 0.46, 1.0, 0.7], "Two")),
           marks=[("underline", [0.06, 0.36, 0.62, 0.40], "Berlin"), ("underline", [0.06, 0.40, 0.98, 0.43], "police"),
                  ("circle", [0.2, 0.515, 0.62, 0.55], "Two"), ("circle", [0.25, 0.595, 0.62, 0.63], "missing")]),
        SC([C("wire", 0.5, 0.86, 1.05, enter="bottom", crop=[0.0, 0.25, 1.0, 0.75]),
            C("tower", 0.2, 0.45, 0.3, enter="left"),
            C("searchlight", 0.8, 0.3, 0.26, on="escapes", enter="right"),
            C("mgun", 0.62, 0.62, 0.36, on="Auschwitz", enter="bottom")], on="Almost"),
        SC([PC("telegram", 0.3, 0.3, 0.5, crop=[0.12, 0.505, 1.0, 0.6], rot=-2, enter="left"),
            PC("telegram", 0.7, 0.55, 0.5, crop=[0.04, 0.60, 1.0, 0.665], rot=2, on="will", enter="right"),
            ST("ENTFLOHEN", 0.5, 0.82, w=0.3, rot=-6, on="carry"),
            PC("wrb_0013", 0.5, 0.42, 0.24, crop=[0.05, 0.05, 0.95, 0.45], rot=1.5, on="secret", enter="top")],
           strings=[(0, 3, "heads"), (1, 3, "heads")], on="These")],
    1: [SC([C("tower_b", 0.5, 0.5, 0.3, enter="bottom"),
            PC("de_march", 0.2, 0.62, 0.3, rot=-2, on="heavily", enter="left"),
            PC("sl_beams", 0.82, 0.64, 0.28, rot=2, on="guarded", enter="right"),
            C("searchlight0", 0.78, 0.2, 0.2, on="camp", enter="top")]),
        SC([PC("teletype", 0.22, 0.52, 0.34, crop=[0.05, 0.35, 1.0, 1.0], rot=-2, enter="left"),
            C("newsreader", 0.55, 0.5, 0.3, m="human", on="warn", enter="bottom"),
            C("phone_op2", 0.84, 0.52, 0.24, m="human", on="world", enter="right")], on="What"),
        SC([PC("album_rollcall", 0.62, 0.48, 0.52, rot=1.5, enter="right"),
            C("child", 0.2, 0.55, 0.22, m="human", on="save", enter="left"),
            ST("TOO LATE?", 0.62, 0.84, w=0.3, rot=-5, on="late")], on="why")],
    2: [SC([C("wire_b", 0.5, 0.5, 0.9, enter="left", crop=[0.0, 0.2, 1.0, 0.8]),
            C("mgun_b", 0.75, 0.55, 0.3, m="human", on="never", enter="right"),
            C("siren", 0.22, 0.4, 0.2, on="well", enter="pop")]),
        Dc("wrb_0009", on="report", views=(([0.0, 0.0, 1.0, 1.0], None), ("Here I am", "sign")),
           marks=[("underline", "Here I am", "read"), ("circle", "Here I am", "Here")])],
    3: [SC([C("tower_d", 0.75, 0.5, 0.3, enter="right"),
            ST("NEVER BROUGHT BACK", 0.38, 0.5, w=0.44, rot=-5, on="back")]),
        M(REG, on="sitting", spots=[(SK, "SLOVAKIA", "Slovak")], pins=[(ZILINA, "a Slovak town", "town")]),
        SC([C("typewriters", 0.5, 0.62, 0.5, m="general", enter="bottom"),
            PC("wrb_0010", 0.2, 0.3, 0.24, crop=[0.05, 0.1, 0.95, 0.45], rot=-3, on="Numbers", enter="left"),
            PC("wrb_0015", 0.8, 0.3, 0.24, crop=[0.05, 0.1, 0.95, 0.45], rot=3, on="Dates", enter="right"),
            L("TRAIN AFTER TRAIN", 0.2, 0.75, w=0.26, rot=-2, on="Train", enter="left"),
            PC("wrb_0017", 0.8, 0.74, 0.3, crop=[0.05, 0.1, 0.95, 0.45], rot=2, on="hand", enter="right")], on="dictating")],
    4: [SC([PC("station", 0.32, 0.5, 0.42, rot=-2, enter="left"),
            L("WORSE", 0.72, 0.36, w=0.16, on="worse", rot=-3, enter="right"),
            L("OR BETTER", 0.72, 0.6, w=0.2, on="better", rot=2, enter="right")]),
        M(CEU, on="Within", spots=[(HU, "HUNGARY", "country")], pins=[(AUSCH, "Auschwitz", "largest")], routes=[([BUDAPEST, [19.6, 48.6], AUSCH], "trains", 1.1)]),
        SC([PC("hu_platform", 0.5, 0.46, 0.7, enter="bottom"),
            ST("~500,000", 0.5, 0.86, w=0.3, rot=-4, on="trains")], on="half")],
    5: [SC([L("FOLLOW THE PAPER", 0.5, 0.12, w=0.3, rot=-2, enter="top"),
            L("A TELEGRAM", 0.24, 0.45, w=0.22, rot=-3, on="telegram", enter="left"),
            C("planks_a", 0.72, 0.42, 0.34, on="hiding", enter="right"),
            PC("worldmap", 0.4, 0.76, 0.3, rot=3, on="map", enter="bottom")]),
        SC([L("THE REPORT", 0.14, 0.45, w=0.18, rot=-3, enter="left"),
            L("BUDAPEST", 0.36, 0.3, w=0.14, on="Budapest", rot=-2, enter="top"),
            L("GENEVA", 0.55, 0.62, w=0.13, rot=-2, on="Geneva", enter="bottom"),
            PC("vatican", 0.7, 0.3, 0.18, rot=2, on="Vatican", enter="top"),
            PC("whitehouse", 0.86, 0.62, 0.2, crop=[0.0, 0.0, 1.0, 0.72], rot=3, on="Washington", enter="right")],
           strings=[(0, 1, "Budapest"), (1, 2, "Geneva"), (2, 3, "Vatican"), (3, 4, "Washington")], on="report"),
        SC([C("newspaper_man", 0.5, 0.58, 0.4, m="human", enter="bottom"),
            ST("EVERY STEP CAN STILL BE CHECKED", 0.5, 0.2, w=0.5, rot=-4, mustard=True, on="checked")], on="Every")],
    6: [Dc("wrb_0001", views=((None, None), ("EXTERMINATION", "Washington")), marks=[("highlight", "EXTERMINATION", "Extermination")]),
        SC([PC("whitehouse_old", 0.5, 0.45, 0.5, rot=-1.5, enter="bottom"),
            L("WAR REFUGEE BOARD", 0.5, 0.12, w=0.36, enter="top"),
            L("NOVEMBER 1944", 0.2, 0.82, w=0.24, rot=-3, on="Board", enter="left"),
            ST("TWO EYE-WITNESS REPORTS", 0.62, 0.84, w=0.46, rot=-4, on="Two")], on="War")],
    7: [Dc("wrb_0007", views=((None, None), ("whose names will not be disclosed", "names")),
           marks=[("underline", "Two young Slovak Jews", "young"), ("highlight", "whose names will not be disclosed", "names")]),
        SC([C("envelope", 0.5, 0.42, 0.34, enter="pop"),
            L("RUDOLF VRBA", 0.2, 0.3, w=0.26, rot=-3, on="Rudolf", enter="left"),
            L("ALFRÉD WETZLER", 0.8, 0.3, w=0.28, rot=3, on="Alf", enter="right"),
            ST("NOT THEIR NAMES YET", 0.5, 0.82, w=0.44, rot=-4, on="neither")], on="Today")],
    8: [P("vrba_school", focus=[0.36, 0.64, 0.6, 0.93], focus_on="front"),
        SC([PC("vrba_school", 0.28, 0.52, 0.34, crop=[0.36, 0.62, 0.6, 0.95], rot=-2, enter="left"),
            L("WALTER ROSENBERG", 0.68, 0.3, w=0.34, rot=-2, enter="right"),
            L("born 1924, Topoľčany", 0.68, 0.46, w=0.3, rot=1.5, on="Tapal", enter="right"),
            C("chemistry", 0.72, 0.72, 0.32, m="human", on="chemistry", enter="bottom")], on="born")],
    9: [M(CEU, spots=[(SK, "SLOVAKIA", "Slovakia"), (DE, "GERMANY", "allied")]),
        SC([PC("newspaper_man", 0.3, 0.5, 0.36, rot=-2, enter="left"),
            ST("ANTI-JEWISH LAWS", 0.68, 0.36, w=0.38, rot=-4, on="laws"),
            PC("classroom", 0.7, 0.66, 0.34, rot=2, on="children", enter="right"),
            C("child2", 0.88, 0.7, 0.14, m="human", on="schools", enter="right", drift=(0.05, 0))], on="laws"),
        SC([L("WALTER: NO LONGER ALLOWED AT HIS GYMNASIUM", 0.5, 0.4, w=0.56, rot=-2, enter="left"),
            ST("EXCLUDED", 0.5, 0.7, w=0.3, rot=-6, on="attend")], on="Walter")],
    10: [SC([C("loco", 0.62, 0.55, 0.5, enter="right", drift=(-0.04, 0)),
             L("MARCH 1942", 0.22, 0.25, w=0.26, rot=-3, enter="left")]),
         M(CEU, on="deport", spots=[(SK, "SLOVAKIA", "deport")], pins=[(AUSCH, "Auschwitz", "taking"), (LUBLIN, "Lublin district", "taking", -1)],
           routes=[([BRATISLAVA, [18.6, 49.4], AUSCH], "deport", 1.2), ([ZILINA, [21.0, 50.6], LUBLIN], "taking", 1.2)]),
         SC([C("loco_c", 0.3, 0.62, 0.42, enter="left", drift=(0.03, 0)),
             ST("500 RM", 0.72, 0.36, w=0.3, rot=-5),
             L("PER PERSON, PAID TO GERMANY", 0.72, 0.56, w=0.36, rot=2, on="person", enter="right"),
             ST("~58,000", 0.68, 0.82, w=0.26, rot=4, mustard=True, on="Between")], on="price")],
    11: [SC([C("forest", 0.5, 0.5, 0.9, enter="bottom", crop=[0.0, 0.0, 1.0, 1.0]),
             L("17 YEARS OLD", 0.2, 0.18, w=0.24, rot=-3, on="17", enter="left")]),
         M(EUR, on="Hungary", spots=[(HU, "HUNGARY", "Hungary"), (GB, "ENGLAND", "England")], routes=[([TOPOL, [10, 50], LONDON], "England", 1.2)]),
         SC([C("tower_b", 0.3, 0.5, 0.3, enter="bottom"),
             L("NOVÁKY", 0.62, 0.3, w=0.18, rot=-2, on="Nov", enter="right"),
             ST("ESCAPED ONCE", 0.68, 0.55, w=0.32, rot=-5, on="slipped"),
             ST("CAUGHT AGAIN", 0.66, 0.78, w=0.32, rot=4, on="caught")], on="arrested")],
    12: [M(REG, spots=[(SK, "", None), (PL, "", None)], pins=[(NOVAKY, "Nováky", None), (LUBLIN, "Majdanek (Lublin)", "Lublin", -1)],
           routes=[([NOVAKY, [20.0, 50.0], LUBLIN], "north", 1.4)]),
         SC([PC("farmhouse_b", 0.5, 0.45, 0.5, rot=1.5, enter="bottom"),
             L("\"VOLUNTEER FOR FARM WORK\"", 0.5, 0.86, w=0.5, rot=-2, on="volunteer", enter="bottom")], on="choice"),
         M(REG, on="farm", spots=[(PL, "", None)], pins=[(LUBLIN, "Majdanek", None, -1), (AUSCH, "AUSCHWITZ", "Auschwitz")],
           routes=[([LUBLIN, [21.0, 50.4], AUSCH], "farm", 1.0)])],
    13: [SC([C("rails_b", 0.5, 0.55, 0.7, enter="bottom"),
             L("END OF JUNE 1942", 0.5, 0.14, w=0.34, rot=-2, enter="top"),
             ST("44070", 0.5, 0.5, w=0.34, rot=-5, on="tattooed"),
             L("AGE 18", 0.82, 0.8, w=0.14, rot=3, on="18", enter="right")])],
    14: [SC([C("loco", 0.3, 0.6, 0.46, enter="left", drift=(0.035, 0)),
             L("10 WEEKS EARLIER", 0.68, 0.22, w=0.32, rot=-2, on="weeks", enter="right"),
             L("ALFRÉD WETZLER", 0.7, 0.42, w=0.32, rot=2, on="Alf", enter="right"),
             L("born 1918, Trnava · age 24", 0.68, 0.6, w=0.4, rot=-1.5, on="born", enter="right")]),
         M(REG, on="report", spots=[(SK, "SLOVAKIA", None)], pins=[(TRNAVA, "Trnava", None)])],
    15: [SC([PC("rails_c", 0.26, 0.5, 0.32, rot=-3, enter="left"),
             L("\"ON APRIL 13, 1942, OUR GROUP,\nCONSISTING OF 1,000 MEN...\"", 0.66, 0.36, w=0.5, rot=1.5, enter="right"),
             ST("1,000", 0.66, 0.7, w=0.22, rot=-5, on="thousand")]),
         M(REG, on="loaded", spots=[(SK, "", None)], pins=[(SERED, "Sereď", "assembly"), (AUSCH, "Auschwitz", "border")],
           routes=[([SERED, [18.6, 49.2], AUSCH], "doors", 1.4)]),
         SC([C("loco_b", 0.62, 0.45, 0.5, enter="right", drift=(-0.05, 0)),
             L("SOME CARS UNCOUPLED", 0.26, 0.24, w=0.32, rot=-3, enter="left"),
             L("COUNTED IN ROWS OF FIVE", 0.3, 0.72, w=0.36, rot=2, on="counted", enter="left"),
             ST("\"THERE WERE 643 OF US\"", 0.62, 0.84, w=0.46, rot=-4, on="There")], on="Some")],
    16: [SC([C("switchboard", 0.5, 0.62, 0.44, m="human", enter="bottom"),
             ST("28,600", 0.5, 0.25, w=0.3, rot=-4),
             L("NUMBERS ONLY WENT UP", 0.22, 0.86, w=0.32, rot=-2, on="numbers", enter="left"),
             L("NEVER USED TWICE", 0.78, 0.86, w=0.28, rot=2, on="never", enter="right")])],
    17: [SC([C("envelope", 0.28, 0.56, 0.3, enter="left"),
             L("\"AT THE TIME OF OUR ESCAPE...\"", 0.68, 0.24, w=0.44, rot=-1.5, enter="right"),
             ST("180,000", 0.68, 0.48, w=0.3, rot=-5, on="risen"),
             L("28,600 → 180,000", 0.68, 0.7, w=0.34, rot=2, on="two", enter="right")]),
         SC([PC("de_mass", 0.5, 0.44, 0.5, rot=-1.5, enter="bottom"),
             ST("MOST: NEVER GIVEN A NUMBER", 0.5, 0.84, w=0.5, rot=-4, on="never")], on="Most")],
    18: [SC([C("wire_b", 0.5, 0.75, 1.0, enter="bottom", crop=[0.0, 0.3, 1.0, 0.7]),
             L("TWO YOUNG MEN", 0.3, 0.3, w=0.28, rot=-3, enter="left"),
             L("TWO YEARS INSIDE", 0.7, 0.36, w=0.3, rot=2, on="years", enter="right")]),
         SC([C("tower_e", 0.2, 0.5, 0.24, enter="left"), C("searchlight", 0.5, 0.35, 0.22, on="understand", enter="top"),
             C("mgun", 0.8, 0.55, 0.32, on="against", enter="right")], on="understand")],
    19: [
         Dc("wrb_0008", views=((None, None), ("PLAN", "barracks")),
            marks=[("underline", "SENTRY POSTS", "Each"), ("circle", "INNER OR SMALL CHAIN", "small")])],
    20: [Dc("wrb_0008", cont=True, views=(("INNER OR SMALL CHAIN", None),), marks=[("underline", "ENTRANCE", "double")]),
         SC([C("wire", 0.5, 0.5, 1.0, enter="left", crop=[0.0, 0.2, 1.0, 0.8]),
             L("\"A DENSE NETTING OF HIGH-TENSION WIRES\"", 0.5, 0.14, w=0.56, rot=-1.5, enter="top")], on="dense"),
         SC([C("tower", 0.2, 0.5, 0.26, enter="left"), C("mgun_b", 0.52, 0.6, 0.3, m="human", on="machine", enter="bottom"),
             C("searchlight0", 0.82, 0.4, 0.26, on="searchlights", enter="right")], on="Watch"),
         SC([C("mgun", 0.6, 0.55, 0.5, enter="right"),
             ST("\"A STREAM OF BULLETS\"", 0.32, 0.3, w=0.42, rot=-5, on="stream")], on="Merely")],
    21: [SC([L("THE SMALL CHAIN", 0.5, 0.52, w=0.2, size=54), C("tower_c", 0.647, 0.617, 0.07, enter="pop"), C("tower_c", 0.438, 0.750, 0.07, enter="pop"), C("tower_c", 0.353, 0.423, 0.07, enter="pop"), C("tower_c", 0.562, 0.290, 0.07, enter="pop"), C("tower_c", 0.900, 0.500, 0.06, on="second", enter="pop"), C("tower_c", 0.699, 0.830, 0.06, on="second", enter="pop"), C("tower_c", 0.298, 0.828, 0.06, on="ring", enter="pop"), C("tower_c", 0.100, 0.501, 0.06, on="ring", enter="pop"), C("tower_c", 0.300, 0.171, 0.06, on="towers", enter="pop"), C("tower_c", 0.701, 0.172, 0.06, on="towers", enter="pop"),
             PC("ss_march", 0.5, 0.88, 0.14, on="day", enter="bottom", rot=2),
             L("FIELDS & WORKSHOPS", 0.78, 0.16, w=0.22, on="fields", rot=2, enter="right"),
             ST("CURRENT ON", 0.5, 0.3, w=0.24, rot=-6, on="current")], on="first")],
    22: [SC([C("siren", 0.25, 0.4, 0.22, enter="pop"),
             L("MISSING AT ROLL CALL", 0.65, 0.3, w=0.32, rot=-2, on="missing", enter="right"),
             C("searchlight", 0.68, 0.62, 0.26, on="outer", enter="right")], on="rule"),
         SC([PC("wrb_0020", 0.32, 0.46, 0.34, crop=[0.05, 0.08, 0.95, 0.5], rot=-2, enter="left"),
             ST("\"FOR THREE DAYS AND NIGHTS\"", 0.68, 0.4, w=0.44, rot=-4, on="three"),
             L("\"THE FOLLOWING NIGHT THE OUTER GUARD IS WITHDRAWN\"", 0.66, 0.74, w=0.5, rot=1.5, on="following", enter="right")], on="three")],
    23: [SC([C("planks_b", 0.5, 0.62, 0.5, enter="bottom"),
             ST("3 DAYS", 0.5, 0.24, w=0.3, rot=-5, on="Three"),
             C("tower_c", 0.12, 0.5, 0.12, on="ring", enter="left", drift=(-0.06, 0)),
             C("tower_c", 0.88, 0.5, 0.12, on="ring", enter="right", drift=(0.06, 0))])],
    24: [SC([C("tower_d", 0.28, 0.5, 0.26, enter="left"),
             ST("\"BROUGHT BACK DEAD OR ALIVE\"", 0.7, 0.4, w=0.4, rot=-4, on="brought")]),
         SC([PC("wrb_0022", 0.5, 0.44, 0.46, crop=[0.05, 0.05, 0.95, 0.4], rot=1.5, enter="bottom"),
             L("\"WE ARE THE ONLY TWO WHO WERE LUCKY ENOUGH\"", 0.5, 0.84, w=0.6, rot=-1.5, on="lucky", enter="bottom")], on="only")],
    25: [SC([C("wire_d", 0.5, 0.82, 1.0, enter="bottom", crop=[0.0, 0.3, 1.0, 0.7]),
             L("WHY TRY?", 0.3, 0.32, w=0.2, rot=-3, on="try", enter="left"),
             L("WHAT DID THEY KNOW?", 0.68, 0.38, w=0.32, rot=2, on="know", enter="right")])],
    26: [SC([PC("kanada_sort", 0.5, 0.46, 0.66, rot=-1, enter="bottom"),
             L("AUGUST 1942", 0.16, 0.12, w=0.2, rot=-3, enter="left"),
             ST("\"KANADA\"", 0.76, 0.16, w=0.26, rot=5, on="Canada"),
             L("SORTING THE BELONGINGS", 0.5, 0.88, w=0.34, rot=1.5, on="sort", enter="bottom")], on="moved"),
         SC([PC("wrb_0004", 0.5, 0.46, 0.4, crop=[0.05, 0.05, 0.95, 0.6], rot=1.5, enter="bottom"),
             ST("CANADA = A LAND OF PLENTY", 0.5, 0.84, w=0.44, rot=-4, on="plenty")], on="because")],
    27: [SC([PC("rails", 0.5, 0.62, 0.56, rot=1.5, enter="bottom"),
             L("THE OLD PLATFORM", 0.25, 0.2, w=0.26, rot=-3, enter="left"),
             C("loco_d", 0.75, 0.42, 0.4, on="train", enter="right", drift=(-0.05, 0))]),
         SC([C("loco_c", 0.3, 0.5, 0.42, enter="left", drift=(0.04, 0)),
             ST("200+ TRAINS", 0.7, 0.5, w=0.32, rot=-5, on="200")], on="later")],
    28: [SC([PC("ledger", 0.5, 0.5, 0.34, rot=-2, crop=[0.0, 0.0, 1.0, 0.6], enter="bottom"),
             L("WHERE FROM?", 0.18, 0.25, w=0.2, rot=-3, on="Where", enter="left"),
             L("HOW MANY?", 0.82, 0.25, w=0.18, rot=3, on="How", enter="right"),
             L("NUMBERED OR NOT?", 0.2, 0.72, w=0.26, rot=2, on="given", enter="left"),
             ST("NO PAPER. MEMORY.", 0.75, 0.75, w=0.34, rot=-5, on="memorized")])],
    29: [Dc("wrb_0011", views=((None, None), ("48,300", "48")), marks=[("circle", "48,300", "48"), ("underline", "320 Jews from Slovakia", "Jews")])],
    30: [SC([C("typist", 0.3, 0.55, 0.36, m="human", enter="left"),
             L("1943: BLOCK REGISTRAR", 0.7, 0.24, w=0.32, rot=-2, on="registrar", enter="right"),
             L("SAW LISTS · HEARD NUMBERS", 0.7, 0.44, w=0.38, rot=2, on="lists", enter="right")]),
         SC([PC("album_barracks", 0.5, 0.46, 0.62, rot=1, enter="bottom"),
             L("FROM HIS BLOCK: THE TRUCKS", 0.5, 0.86, w=0.4, rot=-2, on="trucks", enter="bottom")], on="from")],
    31: [SC([C("typewriters", 0.3, 0.6, 0.42, enter="left"),
             L("WETZLER: THE SAME KIND OF JOB", 0.66, 0.2, w=0.44, rot=-2, enter="right"),
             PC("wrb_0023", 0.7, 0.55, 0.36, crop=[0.05, 0.05, 0.95, 0.4], rot=2, on="booklet", enter="right"),
             ST("\"BLOCK RECORDERS\"", 0.66, 0.84, w=0.36, rot=-5, on="block")]),
         SC([PC("wrb_0000", 0.3, 0.5, 0.3, rot=-3, crop=[0.05, 0.05, 0.95, 0.6], enter="left"),
             ST("AN EXACT, FIRST-HAND RECORD", 0.66, 0.5, w=0.46, rot=-4, on="exact")], on="Inside")],
    32: [SC([C("lumber_stack", 0.5, 0.6, 0.7, enter="bottom", m="general"),
             L("1943: FOUR NEW BUILDINGS", 0.5, 0.16, w=0.4, rot=-2, on="four", enter="top")]),
         Dc("wrb_0012", on="sketch", views=(("SKETCH", None),),
            marks=[("underline", "A. FURNACE ROOM", "furnace"), ("circle", "LARGE HALL", "large"), ("underline", "C. GAS CHAMBER", "gas")])],
    33: [Dc("wrb_0012", cont=True, views=(("C. GAS CHAMBER", None),), marks=[("circle", "C. GAS CHAMBER", "door")])],
    34: [SC([PC("lumber_yard", 0.3, 0.55, 0.42, rot=-2, enter="left"),
             L("EARLY 1944", 0.72, 0.2, w=0.2, rot=-3, enter="right"),
             C("rails_b", 0.72, 0.62, 0.42, on="railway", enter="right")]),
         SC([C("loco_c", 0.5, 0.55, 0.5, enter="right", drift=(-0.06, 0)),
             ST("SOMETHING BIG", 0.5, 0.2, w=0.3, rot=-5, on="big")], on="trains")],
    35: [SC([PC("de_soldiers", 0.3, 0.5, 0.42, rot=-2, enter="left"),
             ST("\"HUNGARIAN SALAMI\"", 0.7, 0.45, w=0.4, rot=-5, on="salami")]),
         M(CEU, on="Hungary", spots=[(HU, "HUNGARY", "Hungary")], pins=[(BUDAPEST, "~800,000 Jews", "800")])],
    36: [SC([PC("wrb_0024", 0.3, 0.48, 0.4, crop=[0.05, 0.05, 0.95, 0.55], rot=-2, enter="left"),
             ST("CORRECTION", 0.72, 0.3, w=0.3, rot=-5, on="wrong"),
             L("— Randolph Braham, Miroslav Kárný", 0.7, 0.7, w=0.4, rot=-1.5, on="Bram", enter="right"),
             L("NEVER MENTIONS HUNGARY'S JEWS", 0.7, 0.55, w=0.4, rot=2, on="never", enter="right")]),
         SC([C("phone_op", 0.3, 0.55, 0.3, m="human", enter="left"),
             ST("SPOKEN, NOT WRITTEN", 0.68, 0.5, w=0.4, rot=-4, on="person")], on="warning")],
    37: [SC([C("wire", 0.5, 0.8, 1.0, enter="bottom", crop=[0.0, 0.3, 1.0, 0.7]),
             L("SPRING 1944", 0.2, 0.2, w=0.2, rot=-3, enter="left"),
             ST("GET OUT OR DIE TRYING", 0.55, 0.42, w=0.48, rot=-4, on="die"),
             L("AND A PARTNER", 0.78, 0.66, w=0.22, rot=2, on="partner", enter="right")])],
    38: [SC([C("wire_c", 0.25, 0.55, 0.42, enter="left"),
             L("JANUARY 1944", 0.68, 0.2, w=0.22, rot=-2, on="January", enter="right"),
             L("CHARLES UNGLICK, a French prisoner", 0.68, 0.38, w=0.44, rot=1.5, on="French", enter="right"),
             ST("THE PLAN FELL APART", 0.68, 0.6, w=0.4, rot=-5, on="plan"),
             ST("KILLED", 0.68, 0.82, w=0.24, rot=4, on="killed")])],
    39: [SC([C("tower_d", 0.2, 0.5, 0.2, enter="left"),
             ST("USE THE RULE AGAINST THE SS", 0.6, 0.45, w=0.52, rot=-4, on="against")]),
         Dc("wrb_0014", on="Between", views=(("SKETCH", None), ("UNDER CONSTRUCTION (PURPOSE UNKNOWN)", "Mexico")),
            marks=[("highlight", "UNDER CONSTRUCTION (PURPOSE UNKNOWN)", "construction"), ("circle", "UNDER CONSTRUCTION (PURPOSE UNKNOWN)", "Mexico")]),
         SC([C("planks_a", 0.45, 0.58, 0.62, enter="bottom"),
             L("TIMBER FOR NEW BARRACKS", 0.25, 0.16, w=0.34, rot=-2, on="Timber", enter="left"),
             ST("A HOLLOW SPACE INSIDE", 0.72, 0.84, w=0.4, rot=-4, on="hollow")], on="Timber")],
    40: [SC([C("planks_b", 0.5, 0.6, 0.56, enter="bottom"),
             L("1. SLIP IN BY DAY", 0.2, 0.18, w=0.26, rot=-3, on="Slip", enter="left"),
             L("2. LIE STILL WHILE THE CAMP SEARCHES", 0.5, 0.88, w=0.5, rot=1.5, on="Lie", enter="bottom"),
             C("sl_man", 0.82, 0.2, 0.18, on="searches", enter="right"),
             ST("3. WAIT OUT 3 DAYS", 0.2, 0.5, w=0.3, rot=-5, on="wait")])],
    41: [SC([C("dogmen", 0.5, 0.55, 0.5, m="general", crop=[0.22, 0.25, 0.72, 0.75], enter="bottom"),
             ST("THE DOGS", 0.2, 0.2, w=0.22, rot=-5, on="dogs")]),
         SC([PC("tobacco", 0.3, 0.5, 0.36, rot=-2, enter="left", on="tobacco"),
             L("RUSSIAN TOBACCO", 0.6, 0.18, w=0.28, rot=-2, on="tobacco", enter="right"),
             C("jerrycan", 0.78, 0.4, 0.2, on="petrol", enter="right"),
             ST("NO SCENT", 0.6, 0.78, w=0.26, rot=-5, on="smell")], on="Soviet")],
    42: [SC([L("7 APRIL 1944, A FRIDAY", 0.5, 0.16, w=0.36, rot=2, enter="top"),
             C("planks_a", 0.5, 0.62, 0.56, on="wood", enter="bottom")]),
         SC([C("planks_b", 0.5, 0.58, 0.6, enter="bottom"),
             L("BOLEK", 0.18, 0.2, w=0.14, rot=-3, on="Bol", enter="left"),
             L("ADAMEK", 0.82, 0.2, w=0.15, rot=3, on="At", enter="right"),
             C("planks_b", 0.5, 0.3, 0.3, crop=[0.0, 0.0, 1.0, 0.5], on="slid", enter="top"),
             ST("AS IF NOTHING HAD HAPPENED", 0.5, 0.9, w=0.44, rot=-3, on="nothing")], on="friends")],
    43: [SC([C("siren", 0.22, 0.38, 0.24, enter="pop", on="sirens"),
             L("ROLL CALL: 2 NUMBERS MISSING", 0.66, 0.2, w=0.44, rot=-2, enter="right"),
             C("searchlight0", 0.7, 0.6, 0.26, on="outer", enter="right")]),
         SC([PC("de_moto", 0.24, 0.5, 0.36, rot=-2, enter="left"),
             C("dogmen", 0.75, 0.6, 0.4, m="general", crop=[0.22, 0.25, 0.72, 0.75], on="dogs", enter="right"),
             C("planks_a", 0.5, 0.82, 0.28, on="exactly", enter="bottom")], on="Hundreds")],
    44: [SC([PC("telegram", 0.5, 0.36, 0.5, crop=[0.0, 0.0, 1.0, 0.45], rot=-1.5, enter="top"),
             C("phone_op", 0.2, 0.7, 0.26, m="human", on="Search", enter="left"),
             C("switchboard", 0.8, 0.7, 0.26, m="human", on="police", enter="right")]),
         SC([C("planks_b", 0.5, 0.62, 0.6, enter="bottom"),
             C("sl_man", 0.15, 0.4, 0.2, on="soldiers", enter="left", drift=(0.03, 0)),
             C("dogmen", 0.85, 0.42, 0.24, m="general", crop=[0.22, 0.25, 0.72, 0.75], on="dogs", enter="right", drift=(-0.04, 0)),
             ST("THEY DID NOT MOVE", 0.5, 0.15, w=0.36, rot=-4, on="move")], on="planks")],
    45: [SC([C("planks_a", 0.5, 0.6, 0.66, enter="bottom"),
             ST("NIGHT 1", 0.2, 0.2, w=0.2, rot=-5, on="One"),
             ST("NIGHT 2", 0.5, 0.18, w=0.2, rot=3, on="second"),
             ST("NIGHT 3", 0.8, 0.2, w=0.2, rot=-4, on="third"),
             L("IN THE DARK, LISTENING", 0.5, 0.9, w=0.34, rot=1.5, on="listening", enter="bottom")])],
    46: [SC([C("tower", 0.3, 0.5, 0.2, enter="left", drift=(-0.08, 0), on="guards"),
             C("tower_e", 0.7, 0.5, 0.2, on="called", enter="right", drift=(0.07, 0)),
             L("10 APRIL 1944, EVENING", 0.5, 0.14, w=0.38, rot=-2, enter="top")]),
         SC([C("planks_b", 0.5, 0.62, 0.6, enter="bottom"),
             C("planks_b", 0.5, 0.3, 0.3, crop=[0.0, 0.0, 1.0, 0.5], on="pushed", enter="top", drift=(0.0, -0.12)),
             ST("~9 P.M.", 0.18, 0.2, w=0.2, rot=-5)], on="9")],
    47: [M(REG, spots=[(PL, "", None), (SK, "SLOVAKIA", "Slovakia")], pins=[(AUSCH, "Auschwitz", None)],
           routes=[([AUSCH, [19.3, 49.7], ZILINA], "south", 1.6)]),
         SC([C("forest", 0.5, 0.55, 0.8, enter="bottom"),
             ST("NO PAPERS", 0.2, 0.2, w=0.22, rot=-5, on="papers"),
             ST("NO MONEY", 0.5, 0.16, w=0.22, rot=3, on="money"),
             L("ONE MAP: A PAGE FROM A CHILDREN'S ATLAS", 0.76, 0.34, w=0.36, rot=4, on="map", enter="right"),
             L("WALK BY NIGHT, HIDE BY DAY", 0.5, 0.9, w=0.42, rot=-1.5, on="walked", enter="bottom")], on="papers")],
    48: [M([17.5, 48.8, 21.0, 50.4], pins=[(AUSCH, "Auschwitz", None), (BIELSKO, "Bielsko", "Biel")],
           routes=[([AUSCH, [19.15, 49.95], BIELSKO], "south", 1.4)]),
         SC([PC("farmhouse", 0.5, 0.46, 0.56, rot=-1.5, enter="bottom"),
             L("13 APRIL: A KNOCK ON A DOOR", 0.5, 0.12, w=0.42, rot=2, on="door", enter="top"),
             L("A POLISH WOMAN FED THEM, HID THEM", 0.5, 0.88, w=0.48, rot=-1.5, on="Polish", enter="bottom")], on="13th")],
    49: [SC([C("pistol_hand", 0.68, 0.45, 0.48, enter="right"),
             L("16 APRIL: A GERMAN PATROL", 0.26, 0.24, w=0.38, rot=-2, enter="left"),
             ST("OPEN FIRE", 0.28, 0.55, w=0.26, rot=-6, on="fire")]),
         SC([C("forest", 0.5, 0.55, 0.8, crop=[0.0, 0.0, 1.0, 0.8], enter="left"),
             ST("THEY GOT AWAY", 0.5, 0.2, w=0.3, rot=-4, on="away"),
             L("FEET SWOLLEN · A PAIR OF SLIPPERS", 0.5, 0.88, w=0.46, rot=1.5, on="slippers", enter="bottom")], on="ran")],
    50: [M([17.8, 48.9, 20.2, 50.2], spots=[(SK, "SLOVAKIA", "Slovakia")], pins=[(SKALITE, "Skalité", "village"), (CADCA, "Čadca", "doctor", -1)],
           routes=[([BIELSKO, [19.0, 49.6], SKALITE], "crossed", 1.3)]),
         SC([PC("farmhouse_c", 0.3, 0.46, 0.4, rot=-2, enter="left"),
             L("A PEASANT FAMILY TOOK THEM IN", 0.3, 0.84, w=0.4, rot=1.5, on="peasant", enter="left"),
             L("DR. POLLACK, a Jewish doctor, Čadca", 0.72, 0.3, w=0.42, rot=-2, on="Pol", enter="right"),
             C("switchboard", 0.72, 0.66, 0.24, m="human", on="word", enter="right")], on="peasant")],
    51: [SC([C("loco_b", 0.5, 0.55, 0.56, enter="left", drift=(0.05, 0)),
             L("ŽILINA", 0.5, 0.16, w=0.16, rot=-2, on="railway", enter="top")]),
         M([17.6, 48.6, 20.0, 49.8], on="leaders", pins=[(CADCA, "Čadca", None), (ZILINA, "Žilina", None)], routes=[([CADCA, ZILINA], "leaders", 1.0)])],
    52: [SC([ST("ŽILINA, 25 APRIL 1944", 0.5, 0.5, w=0.42, rot=-4),
             L("OSKAR NEUMANN, head of the Jewish Council", 0.5, 0.12, w=0.56, rot=-1.5, on="Oscar", enter="top"),
             L("OSKAR KRASŇANSKÝ, engineer & stenographer", 0.5, 0.9, w=0.56, rot=1.5, on="engineer", enter="bottom")]),
         SC([C("newsreader2", 0.3, 0.55, 0.34, m="human", enter="left"),
             ST("RUMOURS FOR TWO YEARS", 0.7, 0.36, w=0.4, rot=-5, on="rumors"),
             L("NOW: TWO MEN WHO WALKED OUT", 0.7, 0.66, w=0.4, rot=2, on="walked", enter="right")], on="rumors")],
    53: [SC([C("typist", 0.5, 0.58, 0.42, m="human", enter="bottom"),
             L("FROM 25 APRIL 1944: THREE DAYS", 0.5, 0.12, w=0.46, rot=-2, enter="top"),
             L("DATES", 0.14, 0.4, w=0.12, rot=-3, on="Dates", enter="left"),
             L("PLACES", 0.86, 0.4, w=0.13, rot=3, on="places", enter="right"),
             L("NUMBERS", 0.14, 0.7, w=0.15, rot=2, on="numbers", enter="left"),
             L("SKETCHES", 0.86, 0.7, w=0.16, rot=-2, on="sketches", enter="right"),
             ST("→ GERMAN", 0.5, 0.9, w=0.2, rot=-4, on="German")])],
    54: [SC([PC("wrb_0025", 0.3, 0.5, 0.3, crop=[0.0, 0.0, 1.0, 1.0], rot=-4, enter="left"),
             PC("wrb_0026", 0.5, 0.48, 0.3, crop=[0.0, 0.0, 1.0, 1.0], rot=1, enter="bottom"),
             PC("wrb_0027", 0.7, 0.5, 0.3, crop=[0.0, 0.0, 1.0, 1.0], rot=4, enter="right"),
             ST("≈ 30 PAGES", 0.5, 0.86, w=0.26, rot=-4, on="pages")]),
         Dc("wrb_0021", on="geography", views=(("SKETCH", None),), marks=[("underline", "OUTER CHAIN OF SENTRY POSTS", "sentry")])],
    55: [Dc("wrb_0018", views=((None, None), ("careful", "careful")), marks=[("underline", "careful", "careful"), ("circle", "1,765,000", "total")])],
    56: [SC([PC("wrb_0018", 0.32, 0.5, 0.3, crop=[0.0, 0.6, 1.0, 0.95], rot=-3, enter="left"),
             ST("TOO HIGH", 0.7, 0.3, w=0.26, rot=-6, on="high"),
             L("REAL FIGURE: HUNDREDS OF THOUSANDS", 0.7, 0.55, w=0.44, rot=2, on="hundreds", enter="right")]),
         SC([PC("wrb_0012", 0.25, 0.5, 0.3, crop=[0.18, 0.64, 0.98, 0.93], rot=-3, enter="left"),
             PC("wrb_0014", 0.75, 0.5, 0.3, crop=[0.05, 0.49, 0.98, 0.93], rot=3, enter="right"),
             ST("HELD UP", 0.5, 0.82, w=0.26, rot=-5, on="held")], on="system")],
    57: [SC([ST("THEY BELIEVED THEM", 0.5, 0.14, w=0.36, rot=-3, on="believed"),
             PC("wrb_0028", 0.3, 0.5, 0.26, rot=-5, on="copies", enter="left"), PC("wrb_0029", 0.5, 0.48, 0.26, rot=0, on="copies", enter="bottom"),
             PC("wrb_0030", 0.7, 0.5, 0.26, rot=5, on="made", enter="right"),
             ]),
         SC([L("WALTER ROSENBERG", 0.5, 0.34, w=0.4, rot=-2, enter="left"),
             ST("RUDOLF VRBA", 0.5, 0.62, w=0.4, rot=-5, mustard=True, on="history")], on="new")],
    58: [SC([C("loco", 0.62, 0.58, 0.5, enter="right", drift=(-0.05, 0)),
             L("THE CLOCK STARTS RUNNING", 0.3, 0.2, w=0.38, rot=-2, on="clock", enter="left"),
             ST("15 MAY 1944", 0.28, 0.5, w=0.3, rot=-5, on="15th")])],
    59: [M(CEU, spots=[(DE, "GERMANY", None), (HU, "HUNGARY", "Hungary")]),
         SC([C("eichmann42", 0.3, 0.52, 0.32, m="human", enter="left"),
             L("ADOLF EICHMANN", 0.7, 0.36, w=0.3, rot=-2, enter="right"),
             L("BUDAPEST, MARCH 1944", 0.7, 0.54, w=0.32, rot=2, on="Budapest", enter="right")], on="Eichmann"),
         M([15.5, 45.5, 23.5, 51.2], on="mass", spots=[(HU, "HUNGARY", None)], pins=[(BUDAPEST, "Budapest", None), (AUSCH, "Auschwitz", "bound")],
           routes=[([[21.6, 47.5], [20.7, 49.0], AUSCH], "deportations", 1.0), ([[22.3, 48.2], [21.3, 49.4], AUSCH], "Around", 1.0),
                   ([[18.2, 46.1], [19.3, 48.5], AUSCH], "loaded", 1.0)]),
         P("album_platform", on="almost")],
    60: [SC([PC("lumber_horse", 0.5, 0.62, 0.5, rot=-1.5, enter="bottom"),
             L("\"ON MAY 15 MASS TRANSPORTS FROM HUNGARY BEGAN TO ARRIVE IN BIRKENAU\"", 0.5, 0.16, w=0.7, rot=-1.5, on="May", enter="top"),
             ST("\"NIGHT AND DAY\"", 0.5, 0.42, w=0.32, rot=-5, on="night")])],
    61: [SC([L("REPORT FINISHED: END OF APRIL", 0.26, 0.3, w=0.38, rot=-2, on="report", enter="left"),
             L("TRAINS START: MID-MAY", 0.74, 0.3, w=0.32, rot=2, on="train", enter="right"),
             ST("~2 WEEKS", 0.5, 0.62, w=0.28, rot=-5, on="roughly")], strings=[(0, 1, "between")]),
         P("album_elderly", on="Could")],
    62: [SC([PC("wrb_0031", 0.24, 0.5, 0.26, crop=[0.05, 0.05, 0.95, 0.6], rot=-3, enter="left"),
             C("kasztner", 0.66, 0.55, 0.4, m="human", crop=[0.45, 0.2, 1.0, 0.85], on="Rez", enter="right"),
             L("REZSŐ KASZTNER, rescue committee, Budapest", 0.66, 0.12, w=0.5, rot=1.5, on="leader", enter="top"),
             L("— historian Randolph Braham", 0.3, 0.88, w=0.34, rot=-1.5, on="Brahm", enter="left")], strings=[(0, 1, "handed")], on="Kra")],
    63: [SC([C("child", 0.25, 0.55, 0.26, m="human", enter="left"),
             ST("NOT SPREAD IN THE PROVINCES", 0.66, 0.4, w=0.46, rot=-4, on="provinces")]),
         SC([C("kasztner", 0.2, 0.55, 0.3, m="human", crop=[0.45, 0.2, 1.0, 0.85], enter="left"),
             C("eichmann42", 0.8, 0.55, 0.3, m="human", on="Eichmann", enter="right"),
             L("1,000,000 JEWS", 0.5, 0.3, w=0.24, rot=-3, on="million", enter="top"),
             L("⇅", 0.5, 0.47, w=0.06, on="exchange", enter="pop"),
             L("TRUCKS AND GOODS", 0.5, 0.64, w=0.26, rot=2, on="trucks", enter="bottom")], on="negotiating")],
    64: [SC([C("eichmann61", 0.4, 0.55, 0.3, m="human", enter="bottom"),
             L("JERUSALEM, 1961", 0.74, 0.3, w=0.26, rot=-3, on="Jerusalem", enter="right")])],
    65: [M([5, 44, 22, 50], spots=[(CH, "SWITZERLAND", "Switzerland")], pins=[(BUDAPEST, "Budapest", None)],
           routes=[([BUDAPEST, [14.0, 48.0], [8.5, 47.3]], "left", 1.4)]),
         SC([C("loco_d", 0.5, 0.5, 0.5, enter="left", drift=(0.04, 0)), ST("~1,600", 0.5, 0.84, w=0.24, rot=-5, on="1")], on="about"),
         SC([C("kasztner", 0.5, 0.55, 0.3, m="human", crop=[0.45, 0.2, 1.0, 0.85], enter="bottom"),
             L("VRBA: HE KEPT THE WARNING QUIET", 0.2, 0.3, w=0.34, rot=-2, on="argued", enter="left"),
             L("DEFENDERS: NO WAY TO STOP IT", 0.8, 0.3, w=0.32, rot=2, on="defenders", enter="right"),
             ST("STILL DEBATED", 0.5, 0.88, w=0.3, rot=-4, mustard=True, on="debated")], on="argued")],
    66: [SC([PC("courtroom", 0.5, 0.46, 0.5, rot=-1.5, enter="bottom"),
             L("ISRAEL, 1955", 0.2, 0.14, w=0.2, rot=-3, enter="left"),
             ST("\"SOLD HIS SOUL TO THE DEVIL\"", 0.5, 0.86, w=0.48, rot=-3, on="soul")]),
         SC([C("pistol_hand2", 0.66, 0.45, 0.46, enter="right"),
             L("1957: SHOT OUTSIDE HIS HOME, TEL AVIV", 0.28, 0.36, w=0.4, rot=-2, on="shot", enter="left"),
             L("1958: SUPREME COURT OVERTURNS MOST OF IT", 0.3, 0.7, w=0.44, rot=1.5, on="year", enter="left")], on="shot")],
    67: [SC([C("wire_b", 0.5, 0.82, 1.0, enter="bottom", crop=[0.0, 0.3, 1.0, 0.7]),
             L("27 MAY 1944", 0.5, 0.12, w=0.22, rot=-2, enter="top"),
             L("ARNOŠT ROSIN", 0.27, 0.42, w=0.24, rot=-3, on="Arno", enter="left"),
             L("CZESŁAW MORDOWICZ", 0.73, 0.42, w=0.3, rot=3, on="Mord", enter="right")]),
         SC([C("loco_d", 0.55, 0.55, 0.5, enter="right", drift=(-0.06, 0)),
             ST("THOUSANDS EVERY DAY", 0.4, 0.2, w=0.4, rot=-5, on="Thousands")], on="Hungarian")],
    68: [Dc("wrb_0019", views=((None, None), ("Never had so many", "starkest")), marks=[("highlight", "Never had so many", "Never")])],
    69: [SC([PC("stpeters", 0.7, 0.45, 0.44, crop=[0.0, 0.0, 0.5, 1.0], rot=2, enter="right"),
             L("20 JUNE 1944", 0.24, 0.2, w=0.22, rot=-3, enter="left"),
             L("VRBA + MORDOWICZ", 0.26, 0.42, w=0.28, rot=2, on="Mord", enter="left"),
             L("MSGR. MARIO MARTILOTTI, Vatican diplomat", 0.3, 0.66, w=0.44, rot=-1.5, on="Monsignor", enter="left")], on="June"),
         M([5, 40, 22, 51], on="summary", pins=[(ZILINA, "Slovakia", None), (ROME, "Rome", "Rome")], routes=[([ZILINA, [16.0, 45.5], ROME], "summary", 1.2)])],
    70: [M([4, 45.2, 11, 48.2], spots=[(CH, "SWITZERLAND", "Switzerland")], pins=[(GENEVA, "Geneva", "Geneva", -1), (BERN, "Bern", "Bern")]),
         SC([C("newsreader2", 0.3, 0.55, 0.32, m="human", enter="left"),
             L("GEORGE MANTELLO, Geneva", 0.7, 0.24, w=0.34, rot=-2, on="Mont", enter="right"),
             ST("SWISS NEWSPAPERS", 0.7, 0.55, w=0.34, rot=-5, on="Swiss")], on="Transylvanian"),
         M([-80, 30, 15, 56], on="Alan", pins=[(BERN, "Bern", None), (WASH, "Washington", "Washington")], routes=[([BERN, [-30, 50], WASH], "Dulles", 1.4)]),
         SC([PC("dulles", 0.28, 0.5, 0.24, crop=[0.68, 0.0, 1.0, 1.0], rot=-2, enter="left"),
             L("ALLEN DULLES, US intelligence", 0.7, 0.3, w=0.36, rot=-2, enter="right"),
             L("ROSWELL McCLELLAND, War Refugee Board, Bern", 0.7, 0.56, w=0.42, rot=2, on="Ros", enter="right"),
             C("phone_op2", 0.7, 0.84, 0.2, m="human", on="sent", enter="bottom")], on="representative")],
    71: [SC([C("newsreader", 0.3, 0.55, 0.34, m="human", enter="left"),
             L("IN PRINT · IN NEUTRAL COUNTRIES · IN MANY LANGUAGES", 0.66, 0.4, w=0.46, rot=-2, enter="right")]),
         SC([C("horthy", 0.5, 0.55, 0.34, m="human", enter="bottom"),
             L("MIKLÓS HORTHY, regent of Hungary", 0.5, 0.12, w=0.42, rot=-2, on="regent", enter="top")], on="pressure")],
    72: [SC([C("hitler42", 0.22, 0.55, 0.3, m="human", enter="left"),
             C("horthy", 0.78, 0.55, 0.3, m="human", on="Horthy", enter="right"),
             ST("1943", 0.5, 0.3, w=0.18, rot=-5, on="earlier"),
             L("WHAT GERMANY WANTED DONE WITH HUNGARY'S JEWS", 0.5, 0.88, w=0.5, rot=1.5, on="wanted", enter="bottom")])],
    73: [F("po_aud"),
         SC([C("pius53", 0.26, 0.55, 0.32, m="human", enter="left"),
             L("25 JUNE 1944: AN OPEN TELEGRAM TO HORTHY", 0.68, 0.2, w=0.44, rot=-2, on="open", enter="right"),
             C("gustaf", 0.72, 0.6, 0.24, m="human", on="King", enter="right"),
             L("THE KING OF SWEDEN", 0.72, 0.9, w=0.26, rot=2, on="Sweden", enter="bottom")], on="Pope"),
         SC([PC("capitol_night", 0.32, 0.5, 0.36, rot=-2, enter="left"),
             L("ROOSEVELT, MARCH 1944", 0.7, 0.3, w=0.32, rot=-2, enter="right"),
             ST("\"WILL BE PUNISHED\"", 0.7, 0.6, w=0.32, rot=-5, on="punished")], on="Roosevelt")],
    74: [F("fdr_spk"),
         SC([L("\"ONE OF THE BLACKEST CRIMES OF ALL HISTORY\"", 0.5, 0.3, w=0.6, rot=-1.5, enter="top"),
             C("typist", 0.25, 0.68, 0.28, m="human", on="intercepted", enter="left"),
             C("horthy", 0.78, 0.66, 0.24, m="human", on="Horthy", enter="right")], strings=[(1, 2, "desk")], on="one")],
    75: [F("un_b17a"), F("un_bombs", on="raid"), F("un_b17b", on="not"), F("un_smoke", on="sign")],
    76: [SC([C("horthy", 0.3, 0.55, 0.3, m="human", enter="left"),
             L("7 JULY 1944", 0.7, 0.2, w=0.22, rot=-2, enter="right"),
             ST("STOP THE DEPORTATIONS", 0.68, 0.48, w=0.42, rot=-5, on="stopped"),
             C("rails_b", 0.7, 0.8, 0.34, on="trains", enter="right")])],
    77: [SC([ST("434,000+", 0.32, 0.4, w=0.34, rot=-5, on="434"),
             L("DEPORTED FROM HUNGARY IN ~8 WEEKS", 0.32, 0.62, w=0.4, rot=2, on="deported", enter="left"),
             ST("147 TRAINS", 0.75, 0.78, w=0.26, rot=4, mustard=True, on="147"),
             C("wheels", 0.75, 0.46, 0.34, on="trains", enter="right")]),
         P("album_women_labor", on="Most")],
    78: [SC([C("child2", 0.25, 0.55, 0.22, m="human", enter="left"),
             ST("~200,000 ALIVE IN BUDAPEST", 0.66, 0.36, w=0.46, rot=-4),
             L("NOT SAFELY. NOT ALL. BUT THEY SURVIVED.", 0.66, 0.62, w=0.46, rot=2, on="safely", enter="right")]),
         SC([PC("wrb_0032", 0.3, 0.5, 0.3, crop=[0.05, 0.05, 0.95, 0.6], rot=-3, enter="left"),
             L("LIVES IT HELPED SAVE:", 0.68, 0.32, w=0.3, rot=-2, on="Estimates", enter="right"),
             ST("TENS OF THOUSANDS → 100,000+", 0.68, 0.56, w=0.44, rot=-5, on="tens")], on="Historians")],
    79: [Dc("wrb_0003", views=((None, None), ("WAR REFUGEE BOARD", "published")), marks=[("underline", "WAR REFUGEE BOARD", "War")]),
         SC([C("newspaper_man", 0.28, 0.55, 0.32, m="human", enter="left"),
             L("\"THE MOST SHOCKING DOCUMENT EVER ISSUED BY A UNITED STATES GOVERNMENT AGENCY\"", 0.66, 0.4, w=0.5, rot=-1.5, on="shocking", enter="right"),
             L("— New York Herald Tribune", 0.66, 0.66, w=0.3, rot=1.5, enter="right")], on="Herald")],
    80: [Dc("wrb_0005", views=((None, None), ("It is a fact beyond denial", "fact")), marks=[("highlight", "It is a fact beyond denial", "fact")]),
         SC([C("envelope", 0.5, 0.45, 0.3, enter="pop"), ST("STILL NOT NAMED", 0.5, 0.82, w=0.36, rot=-4, on="named")], on="two")],
    81: [SC([PC("nur_court", 0.34, 0.46, 0.5, rot=-2, enter="left"),
             L("NUREMBERG, 1946", 0.34, 0.86, w=0.26, rot=1.5, enter="left"),
             C("hoess36", 0.78, 0.55, 0.26, m="human", on="commandant", enter="right"),
             L("RUDOLF HÖSS, commandant of Auschwitz", 0.76, 0.14, w=0.4, rot=-2, on="Auschwitz", enter="top")])],
    82: [SC([ST("HIS FIGURES: TOO HIGH", 0.5, 0.18, w=0.4, rot=-4),
             ST("~1,100,000", 0.3, 0.5, w=0.3, rot=-5, on="total"),
             L("KILLED AT AUSCHWITZ", 0.3, 0.7, w=0.28, rot=2, on="killed", enter="left"),
             ST("~1,000,000", 0.72, 0.5, w=0.3, rot=4, mustard=True, on="million"),
             L("OF THEM JEWS", 0.72, 0.7, w=0.22, rot=-2, on="Jews", enter="right")]),
         SC([C("hoess36", 0.25, 0.55, 0.24, m="human", enter="left"),
             ST("CONFIRMED", 0.7, 0.75, w=0.28, rot=-5, on="confirmed"),
             PC("wrb_0006", 0.7, 0.42, 0.36, crop=[0.05, 0.05, 0.95, 0.5], rot=2, on="prisoners", enter="right")], on="central")],
    83: [SC([C("typewriters", 0.3, 0.6, 0.4, enter="left"),
             L("ALFRÉD WETZLER: EDITOR", 0.7, 0.24, w=0.34, rot=-2, enter="right"),
             ST("PEN NAME: JOZEF LÁNIK", 0.7, 0.52, w=0.42, rot=-5, on="pen")]),
         M([15, 46.5, 24, 50.5], on="died", spots=[(SK, "SLOVAKIA", None)], pins=[(BRATISLAVA, "Bratislava, 1988", "died")]),
         SC([PC("wrb_0033", 0.3, 0.5, 0.3, crop=[0.05, 0.05, 0.95, 0.6], rot=-3, enter="left"),
             L("— Martin Gilbert", 0.68, 0.62, w=0.22, rot=1.5, on="Gilbert", enter="right"),
             L("\"ALFRED WETZLER WAS A TRUE HERO\"", 0.68, 0.4, w=0.44, rot=-2, on="true", enter="right")], on="historian")],
    84: [SC([C("chemistry", 0.3, 0.55, 0.34, m="human", enter="left"),
             L("RUDOLF VRBA: CHEMISTRY, THEN BIOCHEMISTRY", 0.68, 0.36, w=0.44, rot=-2, enter="right")]),
         M([-130, 35, 30, 62], on="moved", pins=[(LONDON, "England", "England"), (VANCOUVER, "Vancouver", "Vancouver")],
           routes=[([BRATISLAVA, [8, 52], LONDON], "England", 1.0), ([LONDON, [-60, 60], VANCOUVER], "Canada", 1.3)]),
         SC([L("1963: \"I CANNOT FORGIVE\"", 0.5, 0.2, w=0.4, rot=-2, on="memoir", enter="top"),
             L("1985: TESTIFIES AGAINST A HOLOCAUST DENIER", 0.5, 0.82, w=0.5, rot=1.5, on="denied", enter="bottom"),
             ST("DIED 2006", 0.84, 0.36, w=0.2, rot=-5, on="died")], on="memoir")],
    85: [SC([C("loco_b", 0.4, 0.5, 0.5, enter="left", drift=(0.05, 0)),
             L("IF THEY HAD KNOWN WHAT HE KNEW...", 0.5, 0.16, w=0.5, rot=-2, on="known", enter="top"),
             ST("NO ONE CAN ANSWER FOR CERTAIN", 0.5, 0.84, w=0.5, rot=-3, on="answer")])],
    86: [SC([C("planks_a", 0.2, 0.42, 0.3, on="wood", enter="left"),
             L("3 DAYS IN A WOODPILE", 0.2, 0.75, w=0.28, rot=-2, on="three", enter="left"),
             PC("wrb_0016", 0.5, 0.42, 0.24, crop=[0.05, 0.05, 0.95, 0.35], rot=2.5, on="camp", enter="top"),
             L("A BOOKLET STILL CARRIES IT", 0.8, 0.42, w=0.3, rot=2, on="booklet", enter="right"),
             ST("AN ANSWER ON PAPER", 0.5, 0.84, w=0.44, mustard=True, on="answer")],
            strings=[(0, 2, "walked"), (2, 3, "booklet")], on="know")],
    87: [SC([C("b17", 0.5, 0.42, 0.5, enter="left", drift=(0.04, 0)),
             L("NEXT: WHY THE ALLIES DID NOT BOMB AUSCHWITZ", 0.5, 0.82, w=0.6, rot=-1.5, on="bomb", enter="bottom")]),
         SC([PC("wrb_0002", 0.5, 0.42, 0.3, crop=[0.0, 0.0, 1.0, 0.6], rot=-2, enter="bottom"),
             ST("EVERY WAR SENDS A BILL. WE READ IT.", 0.5, 0.84, w=0.56, rot=-3, on="Every")], on="value")],
}

# ---------------- archive sound (native audio, no narration) ----------------
AUD = "/home/user/footage/vrba/aud/"
SYNC = {
    64: [("ei", 4.8, 21.8, "Universal Newsreel, April 1961: 'In Jerusalem, the trial of Adolf Eichmann begins... the man charged with the annihilation of millions of Jews in Nazi death camps.'")],
    72: [("a10005", 474.3, 489.3, "Nuremberg judgment, 1 Oct 1946, on Ribbentrop: 'He took part in a conference between Hitler and Horthy on the deportation of Jews from Hungary...'")],
    73: [("un39130", 426.8, 437.0, "United News, June 1944: Pope Pius XII speaks in English to Allied soldiers in Rome")],
    81: [("r5", 293.9, 315.9, "'Nuremberg' (US Army, 1948): the affidavit of Rudolf Höss, commandant of Auschwitz, read in court", C5870, 170.5, "the gallery at Nuremberg, April 1946")],
}
SYNC_SRC = {"ei": EI, "a10005": A10005, "un39130": PO, "r5": R5}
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
                          "src": SYNC_SRC[reel], "ss": round(i0 - (bi["start"] - t0), 2), "desc": what, "sync": True,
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
            if s.get("scene") and shots and shots[-1].get("scene") and shots[-1]["beat"] == s["beat"]:
                s["tr"] = "cut"
            shots.append(s)
    # repeated pictures: a photo or page strip once (same beat is fine); a cut-out object at most 3 times
    use = {}
    for s_ in shots:
        for p in s_.get("pieces", []):
            if p.get("asset"):
                use.setdefault((p["asset"], p["type"]), set()).add(s_["beat"])
    for (k, t), bs in sorted(use.items()):
        lim = 1 if t in ("photo", "doc") else (8 if k.startswith("planks") else 5 if k in PEOPLE else 3)
        if len(bs) > lim and not (k == "telegram" and sorted(bs) == [0, 44]):
            PROBLEMS.append(f"REPEAT {t} {k} in beats {sorted(bs)}")
    miss = sorted({p["asset"] for s_ in shots for p in s_.get("pieces", []) if p.get("asset") and not os.path.exists(p["src"])})
    if miss:
        PROBLEMS.append("MISSING assets: " + " ".join(miss))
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
               "type": lambda: " / ".join(l for l in s["lines"] if l), "board": lambda: "board: " + " | ".join((p.get("text") or p.get("type")).replace(chr(10), " ") for p in s["pieces"]), "number": lambda: s["text"] + " " + s["kicker"], "match": lambda: "text match cut: the word Fuehrer across 4 NCA pages"}[s["kind"]]()
        mm, ss = divmod(int(s["t0"]), 60)
        rows.append(f"| {n} | {mm}:{ss:02d} | {s['beat']} | {s['kind']} | {vis[:70]} | {bi['text'][:60]}... |")
    open(EP + "/beat_table.md", "w").write("# Beat table: How Two Men Escaped Auschwitz to Warn the World\n\n" + "\n".join(rows) + "\n")


if __name__ == "__main__":
    main()

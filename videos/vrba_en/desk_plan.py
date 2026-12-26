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


# ---------------- the plan: beat id -> shots ----------------
PLAN = {
    # ======== COLD OPEN ========
    0: [Dc("telegram", views=((None, None), ([0.0, 0.3, 1.0, 0.5], "Berlin"), ([0.0, 0.46, 1.0, 0.7], "Two")),
           marks=[("underline", [0.06, 0.36, 0.62, 0.40], "Berlin"), ("underline", [0.06, 0.40, 0.98, 0.43], "police"),
                  ("circle", [0.2, 0.515, 0.62, 0.55], "Two"), ("circle", [0.25, 0.595, 0.62, 0.63], "missing")]),
        T(["ALMOST NO ONE", "ESCAPES FROM AUSCHWITZ"], on="Almost", marks=[("underline", "NO ONE", "no")], size=90),
        T(["THESE TWO WILL."], on="These", marks=[("highlight", "WILL.", "will")], size=130),
        T(["THE CAMP'S DARKEST SECRET", "IN THEIR HEADS"], on="carry", marks=[("underline", "IN THEIR HEADS", "heads")], size=86)],
    1: [T(["HOW DID TWO MEN ESCAPE", "THE MOST HEAVILY GUARDED", "CAMP IN EUROPE?"], marks=[("circle", "ESCAPE", "escape")], size=86),
        T(["WHAT DID THEY", "WARN THE WORLD ABOUT?"], on="What", marks=[("underline", "WARN THE WORLD", "warn")], size=96),
        Bd([dict(type="type", text="SAVED SOME", x=0.27, y=0.4, w=0.34, rot=-2, size=80, enter="left"),
            dict(type="type", text="TOO LATE FOR\nSO MANY", x=0.73, y=0.45, w=0.36, rot=2, size=80, on="late", enter="right"),
            ST("WHY?", 0.5, 0.8, w=0.22, rot=-6, on="others")], on="why")],
    2: [T(["ESCAPES ALMOST", "NEVER ENDED WELL"], marks=[("underline", "NEVER", "never")], size=100),
        Dc("wrb_0009", on="report", views=(([0.0, 0.0, 1.0, 1.0], None), ("Here I am", "sign")),
           marks=[("underline", "Here I am", "read"), ("circle", "Here I am", "Here")]),
        T(["CAUGHT ALIVE:", "HANGED BEFORE THE CAMP"], on="caught", size=84),
        T(["FOUND DEAD:", "SEATED AT THE GATE", "WITH A SIGN"], on="found", marks=[("underline", "WITH A SIGN", "holding")], size=84),
        T(["\"HERE I AM.\""], on="sign", marks=[("circle", "\"HERE I AM.\"", "Here")], size=140)],
    3: [T(["NEVER", "BROUGHT BACK"], marks=[("circle", "NEVER", "never")], size=120),
        N("17", "DAYS LATER", on="days"),
        M(REG, on="sitting", spots=[(SK, "SLOVAKIA", "Slovak")], pins=[(ZILINA, "a Slovak town", "town")]),
        Bd([X(1, "NUMBERS", 0.2, 0.3, on="Numbers", rot=-3), X(2, "DATES", 0.45, 0.22, on="Dates", rot=2),
            X(3, "TRAIN AFTER TRAIN", 0.74, 0.32, w=0.3, on="Train", rot=-1.5),
            X(4, "A HAND-DRAWN PLAN", 0.5, 0.72, w=0.34, on="hand", rot=1.5)], on="Numbers")],
    4: [T(["TIMING"], marks=[("underline", "TIMING", "timing")], size=150),
        T(["IN 3 WEEKS:", "THE LARGEST DEPORTATION", "IN THE CAMP'S HISTORY"], on="Within", marks=[("highlight", "LARGEST", "largest")], size=82),
        N("~500,000", "PEOPLE, ONE COUNTRY", on="half"),
        M(CEU, on="country", spots=[(HU, "HUNGARY", "country")], pins=[(AUSCH, "Auschwitz", "trains")], routes=[([BUDAPEST, [19.6, 48.6], AUSCH], "trains", 1.1)])],
    5: [Bd([dict(type="type", text="FOLLOW THE PAPER", x=0.5, y=0.13, w=0.42, rot=-1, size=70, enter="top"),
            X(1, "A TELEGRAM", 0.14, 0.36, on="telegram", rot=-3),
            X(2, "A HIDING PLACE", 0.37, 0.3, on="hiding", rot=2),
            X(3, "A PAGE FROM\nA CHILDREN'S ATLAS", 0.62, 0.36, w=0.24, on="map", rot=-1.5),
            PG("wrb_0013", [0.05, 0.05, 0.95, 0.4], 0.86, 0.38, w=0.2, on="report", rot=3),
            X(5, "BUDAPEST", 0.12, 0.72, w=0.16, on="Budapest", rot=2),
            X(6, "GENEVA", 0.33, 0.78, w=0.16, on="Geneva", rot=-2),
            X(7, "THE VATICAN", 0.55, 0.72, w=0.18, on="Vatican", rot=1.5),
            X(8, "WASHINGTON", 0.78, 0.78, w=0.2, on="Washington", rot=-1),
            ST("EVERY STEP CAN BE CHECKED", 0.5, 0.93, w=0.42, mustard=True, on="checked")],
           strings=[(4, 5, "Budapest"), (5, 6, "Geneva"), (6, 7, "Vatican"), (7, 8, "Washington")])],
    6: [Dc("wrb_0001", views=((None, None), ("EXTERMINATION", "title")), marks=[("highlight", "EXTERMINATION", "Extermination")]),
        T(["WAR REFUGEE BOARD", "Washington, November 1944", "an office of the President"], on="War", marks=[("underline", "WAR REFUGEE BOARD", "War")], size=78),
        T(["\"THE GERMAN EXTERMINATION CAMPS", "OF AUSCHWITZ AND BIRKENAU\""], on="plain", size=72),
        T(["\"TWO EYE-WITNESS", "REPORTS\""], on="Two", marks=[("circle", "EYE-WITNESS", "Eye")], size=110)],
    7: [Dc("wrb_0007", views=((None, None), ("whose names will not be disclosed", "names")),
           marks=[("underline", "Two young Slovak Jews", "young"), ("highlight", "whose names will not be disclosed", "names")]),
        Bd([X(1, "RUDOLF VRBA", 0.3, 0.4, w=0.3, rot=-2, on="Rudolf"), X(2, "ALFRÉD WETZLER", 0.7, 0.4, w=0.32, rot=2, on="Alf"),
            ST("NOT THEIR NAMES YET", 0.5, 0.78, w=0.44, rot=-4, on="neither")], on="Today")],
    8: [P("vrba_school", focus=[0.36, 0.64, 0.6, 0.93], focus_on="front"),
        T(["WALTER ROSENBERG", "born 1924, Topoľčany"], on="born", marks=[("underline", "WALTER ROSENBERG", "born")], size=88),
        T(["HE LIKED CHEMISTRY.", "HE WANTED TO STUDY."], on="liked", marks=[("circle", "STUDY.", "study")], size=86)],
    9: [M(CEU, spots=[(SK, "SLOVAKIA", "Slovakia"), (DE, "GERMANY", "allied")]),
        T(["ANTI-JEWISH LAWS", "OF ITS OWN"], on="laws", marks=[("underline", "OF ITS OWN", "own")], size=96),
        T(["JEWISH CHILDREN", "PUSHED OUT OF SCHOOLS"], on="children", size=86),
        Bd([X(1, "WALTER\nNO LONGER ALLOWED\nAT HIS GYMNASIUM", 0.5, 0.42, w=0.4, rot=-1.5, on="Walter"),
            ST("EXCLUDED", 0.5, 0.82, w=0.3, rot=-6, on="attend")], on="Walter")],
    10: [T(["MARCH 1942"], marks=[("underline", "MARCH 1942", "March")], size=140),
         M(CEU, on="deport", spots=[(SK, "SLOVAKIA", "deport")], pins=[(AUSCH, "Auschwitz", "taking"), (LUBLIN, "Lublin district", "taking", -1)],
           routes=[([BRATISLAVA, [18.6, 49.4], AUSCH], "deport", 1.2), ([ZILINA, [21.0, 50.6], LUBLIN], "taking", 1.2)]),
         N("500 RM", "PER PERSON, PAID TO GERMANY", on="price"),
         N("~58,000", "SLOVAK JEWS, MARCH–OCT 1942", on="Between")],
    11: [T(["17 YEARS OLD.", "HE TRIED TO RUN."], marks=[("underline", "RUN.", "run")], size=100),
         M(EUR, on="Hungary", spots=[(HU, "HUNGARY", "Hungary"), (GB, "ENGLAND", "England")], routes=[([TOPOL, [10, 50], LONDON], "England", 1.2)]),
         T(["ARRESTED AT THE BORDER", "→ NOVÁKY CAMP"], on="arrested", marks=[("circle", "NOVÁKY", "camp")], size=86),
         T(["ESCAPED ONCE.", "CAUGHT AGAIN."], on="slipped", marks=[("underline", "CAUGHT AGAIN.", "caught")], size=100)],
    12: [M(REG, spots=[(SK, "", None), (PL, "", None)], pins=[(NOVAKY, "Nováky", None), (LUBLIN, "Majdanek (Lublin)", "Lublin", -1)],
           routes=[([NOVAKY, [20.0, 50.0], LUBLIN], "north", 1.4)]),
         T(["\"VOLUNTEER", "FOR FARM WORK\""], on="choice", marks=[("highlight", "FARM WORK", "farm")], size=100),
         M(REG, on="farm", spots=[(PL, "", None)], pins=[(LUBLIN, "Majdanek", None, -1), (AUSCH, "AUSCHWITZ", "Auschwitz")],
           routes=[([LUBLIN, [21.0, 50.4], AUSCH], "farm", 1.0)])],
    13: [T(["END OF JUNE 1942"], size=130),
         N("44070", "HIS PRISONER NUMBER", on="tattooed"),
         T(["HE WAS EIGHTEEN."], on="was", marks=[("underline", "EIGHTEEN.", "18")], size=120)],
    14: [T(["THE OTHER MAN", "10 WEEKS EARLIER"], marks=[("underline", "10 WEEKS", "weeks")], size=100),
         Bd([X(1, "ALFRÉD WETZLER", 0.5, 0.3, w=0.4, rot=-1.5, on="Alf"),
             X(2, "born 1918, Trnava", 0.36, 0.58, w=0.3, rot=2, on="born"), X(3, "age 24", 0.68, 0.62, w=0.16, rot=-2, on="24")], on="Alf"),
         T(["HIS JOURNEY,", "IN A FEW FLAT SENTENCES"], on="report", size=86)],
    15: [T(["\"ON APRIL 13, 1942,", "OUR GROUP, CONSISTING OF", "1,000 MEN...\""], marks=[("underline", "1,000 MEN", "thousand")], size=76),
         M(REG, on="loaded", spots=[(SK, "", None)], pins=[(SERED, "Sereď", "assembly"), (AUSCH, "Auschwitz", "border")],
           routes=[([SERED, [18.6, 49.2], AUSCH], "doors", 1.4)]),
         T(["SOME CARS", "UNCOUPLED ON THE WAY"], on="Some", marks=[("circle", "UNCOUPLED", "uncoupled")], size=90),
         T(["COUNTED IN ROWS OF FIVE"], on="counted", size=100),
         Q(["\"THERE WERE", "643 OF US.\""], on="There", marks=[("circle", "643", "There")], size=130)],
    16: [N("28,600", "WETZLER'S GROUP STARTS HERE"),
         T(["THE KEY TO", "EVERYTHING"], on="key", marks=[("circle", "EVERYTHING", "everything")], size=120),
         T(["NUMBERS ONLY WENT UP.", "NEVER USED TWICE."], on="numbers", marks=[("underline", "ONLY WENT UP.", "up"), ("underline", "NEVER USED TWICE.", "never")], size=84)],
    17: [Q(["\"AT THE TIME", "OF OUR ESCAPE...\""], size=110),
         Q(["\"...THE NUMBER HAD RISEN", "UP TO 180,000\""], on="number", marks=[("circle", "180,000", "risen")], size=96),
         T(["28,600 → 180,000"], on="two", marks=[("underline", "180,000", "counter")], size=120),
         T(["ONLY THE", "REGISTERED"], on="only", marks=[("underline", "REGISTERED", "registered")], size=120),
         T(["MOST WERE NEVER", "GIVEN A NUMBER"], on="Most", marks=[("circle", "NEVER", "never")], size=100)],
    18: [T(["TWO YOUNG MEN.", "TWO YEARS INSIDE."], marks=[("underline", "TWO YEARS", "years")], size=100),
         T(["WHAT THEY WERE", "UP AGAINST"], on="what", marks=[("circle", "UP AGAINST", "against")], size=110)],
    19: [T(["A ROUGH GROUND PLAN", "drawn from memory"], marks=[("underline", "drawn from memory", "memory")], size=96),
         Dc("wrb_0008", on="shows", views=((None, None), ("PLAN", "barracks")),
            marks=[("underline", "SENTRY POSTS", "Each"), ("circle", "INNER OR SMALL CHAIN", "small")])],
    20: [Dc("wrb_0008", cont=True, views=(("INNER OR SMALL CHAIN", None),), marks=[("underline", "ENTRANCE", "double")]),
         Q(["\"A DENSE NETTING OF", "HIGH-TENSION WIRES\""], on="dense", marks=[("highlight", "HIGH-TENSION", "high")], size=96),
         T(["TOWERS EVERY 150 M", "MACHINE GUNS · SEARCHLIGHTS"], on="Watch", marks=[("underline", "MACHINE GUNS", "machine")], size=80),
         Q(["\"ANSWERED BY", "A STREAM OF BULLETS\""], on="Merely", marks=[("circle", "BULLETS", "bullets")], size=100)],
    21: [Bd([dict(type="type", text="THE SMALL CHAIN", x=0.5, y=0.5, w=0.3, rot=-1, size=60),
             dict(type="type", text="THE BIG OR OUTER CHAIN\n~2 km out", x=0.5, y=0.12, w=0.42, rot=1.5, size=60, on="second", enter="top"),
             X(3, "BY DAY:\nguards move out", 0.15, 0.4, w=0.22, rot=-2, on="day"),
             X(4, "FIELDS &\nWORKSHOPS", 0.85, 0.42, w=0.2, rot=2, on="fields"),
             X(5, "AT NIGHT:\neveryone back inside", 0.17, 0.82, w=0.28, rot=1.5, on="night"),
             ST("CURRENT ON", 0.78, 0.84, w=0.28, rot=-6, on="current")],
            strings=[(0, 1, "second"), (2, 1, "day"), (4, 0, "night")], on="first")],
    22: [T(["THE RULE", "THAT MATTERS"], marks=[("underline", "THAT MATTERS", "matters")], size=120),
         T(["MISSING AT ROLL CALL", "→ SIRENS", "→ OUTER CHAIN STAYS UP"], on="missing", marks=[("underline", "SIRENS", "sirens")], size=80),
         Q(["\"FOR THREE DAYS", "AND NIGHTS\""], on="three", marks=[("circle", "THREE DAYS", "three")], size=120),
         Q(["\"THE FOLLOWING NIGHT", "THE OUTER GUARD", "IS WITHDRAWN\""], on="following", marks=[("highlight", "WITHDRAWN", "withdrawn")], size=86)],
    23: [T(["READ THAT AGAIN."], size=120),
         N("3", "DAYS", on="Three"),
         T(["3 FULL DAYS", "WITHOUT BEING FOUND"], on="If", marks=[("underline", "WITHOUT BEING FOUND", "found")], size=96),
         T(["→ THE RING OPENS", "BY ITSELF"], on="ring", marks=[("circle", "OPENS", "open")], size=110)],
    24: [T(["ALMOST NO ONE", "MANAGED IT"], marks=[("underline", "NO ONE", "no")], size=110),
         Q(["\"BROUGHT BACK", "DEAD OR ALIVE\""], on="brought", marks=[("circle", "DEAD OR ALIVE", "dead")], size=110),
         Q(["\"WE ARE THE ONLY TWO", "WHO WERE LUCKY ENOUGH", "TO SAVE OURSELVES\""], on="only", marks=[("highlight", "ONLY TWO", "only")], size=80)],
    25: [T(["WHY WOULD THEY", "EVEN TRY?"], on=None, marks=[("circle", "TRY?", "try")], size=120),
         T(["WHAT DID", "THEY KNOW?"], on="What", marks=[("underline", "KNOW?", "know")], size=120),
         T(["WHAT THEY DID", "INSIDE THE CAMP"], on="inside", size=100)],
    26: [T(["AUGUST 1942"], size=130),
         T(["\"KANADA\""], on="called", marks=[("circle", "\"KANADA\"", "Canada")], size=150),
         T(["SORTING WHAT PEOPLE", "BROUGHT ON THE TRAINS"], on="sort", marks=[("underline", "BROUGHT", "brought")], size=86),
         T(["\"CANADA\":", "A LAND OF PLENTY"], on="because", marks=[("underline", "A LAND OF PLENTY", "plenty")], size=110)],
    27: [T(["THE OLD RAILWAY PLATFORM", "between Auschwitz and Birkenau"], marks=[("underline", "PLATFORM", "platform")], size=80),
         T(["THE DOORS OPEN.", "THE SELECTIONS."], on="saw", marks=[("underline", "SELECTIONS.", "selections")], size=96),
         N("200+", "TRAINS HE SAID HE SAW", on="least")],
    28: [T(["HE STARTED", "TO COUNT."], marks=[("circle", "COUNT.", "count")], size=130),
         Bd([X(1, "WHERE FROM?", 0.2, 0.3, rot=-2, on="Where"), X(2, "HOW MANY?", 0.5, 0.24, rot=1.5, on="How"),
             X(3, "NUMBERED?", 0.8, 0.32, rot=-1, on="numbers"), X(4, "NOT NUMBERED?", 0.36, 0.66, w=0.26, rot=2, on="not"),
             ST("NO PAPER. MEMORY.", 0.68, 0.8, w=0.38, rot=-5, on="memorized")], on="Where")],
    29: [Dc("wrb_0011", views=((None, None), ("48,300", "48")), marks=[("circle", "48,300", "48"), ("underline", "320 Jews from Slovakia", "Jews")]),
         T(["≈ 70 GIRLS ADMITTED.", "THE REST: KILLED."], on="About", marks=[("underline", "THE REST", "rest")], size=90)],
    30: [T(["1943: A NEW JOB"], size=120),
         T(["REGISTRAR", "block clerk, Birkenau"], on="registrar", marks=[("circle", "REGISTRAR", "registrar")], size=110),
         Bd([X(1, "MOVED MORE FREELY", 0.28, 0.3, w=0.3, rot=-2, on="move"), X(2, "SAW LISTS", 0.72, 0.28, rot=2, on="lists"),
             X(3, "HEARD NUMBERS", 0.3, 0.68, w=0.26, rot=1.5, on="numbers"), X(4, "SAW THE TRUCKS", 0.72, 0.7, w=0.26, rot=-1.5, on="trucks")], on="move")],
    31: [T(["WETZLER:", "THE SAME KIND OF JOB"], marks=[("underline", "SAME", "same")], size=100),
         Q(["\"SINCE THE TWO HAD", "HELD POSTS AS", "BLOCK RECORDERS\""], on="since", marks=[("highlight", "BLOCK RECORDERS", "block")], size=86),
         T(["AN EXACT,", "FIRST-HAND RECORD"], on="exact", marks=[("underline", "FIRST-HAND", "first")], size=110)],
    32: [T(["SOMETHING ELSE"], size=130),
         T(["1943: FOUR NEW", "BUILDINGS IN BIRKENAU"], on="four", marks=[("underline", "FOUR", "four")], size=90),
         Dc("wrb_0012", on="sketch", views=(("SKETCH", None),),
            marks=[("underline", "A. FURNACE ROOM", "furnace"), ("circle", "LARGE HALL", "large"), ("underline", "C. GAS CHAMBER", "gas")])],
    33: [T(["WE WILL NOT SHOW", "WHAT HAPPENED INSIDE."], size=96),
         T(["THEY KNEW WHERE", "EVERY DOOR WAS."], on="two", marks=[("underline", "EVERY DOOR", "door")], size=100)],
    34: [T(["EARLY 1944:", "CONSTRUCTION"], marks=[("underline", "CONSTRUCTION", "construction")], size=110),
         T(["A NEW RAIL LINE", "INTO BIRKENAU", "TO THE CREMATORIA"], on="railway", marks=[("circle", "INTO BIRKENAU", "right")], size=86),
         T(["SOMETHING BIG", "WAS BEING PREPARED."], on="Something", marks=[("underline", "BIG", "big")], size=100)],
    35: [T(["\"HUNGARIAN SALAMI\""], on=None, marks=[("circle", "SALAMI", "salami")], size=120),
         M(CEU, on="Hungary", spots=[(HU, "HUNGARY", "Hungary")], pins=[(BUDAPEST, "Budapest", "last")]),
         N("~800,000", "JEWS IN HUNGARY", on="800")],
    36: [Bd([dict(type="type", text="WHAT MANY RETELLINGS GET WRONG", x=0.5, y=0.3, w=0.6, rot=-1, size=66),
                           ST("CORRECTION", 0.5, 0.66, w=0.4, rot=-5, on="wrong")]),
         T(["THE REPORT NEVER MENTIONS", "HUNGARY'S JEWS"], on="report", marks=[("circle", "NEVER", "never")], size=84),
         T(["HISTORIANS:", "RANDOLPH BRAHAM", "MIROSLAV KÁRNÝ"], on="Historians", size=86),
         T(["THE WARNING ABOUT HUNGARY:", "SPOKEN, NOT WRITTEN"], on="warning", marks=[("underline", "SPOKEN", "person")], size=80)],
    37: [T(["SPRING 1944"], size=130),
         T(["GET OUT", "OR DIE TRYING"], on="get", marks=[("circle", "OR DIE TRYING", "die")], size=120),
         T(["A PARTNER", "WHO DECIDED THE SAME"], on="partner", size=96)],
    38: [T(["THEY HAD WATCHED", "OTHERS TRY"], size=110),
         T(["JANUARY 1944", "CHARLES UNGLICK", "a French prisoner"], on="January", marks=[("underline", "CHARLES UNGLICK", "French")], size=86),
         T(["THE PLAN FELL APART."], on="plan", size=100),
         Bd([dict(type="type", text="UNGLICK TRIED ALONE", x=0.5, y=0.35, w=0.46, rot=-1.5, size=70),
                                                ST("KILLED", 0.5, 0.7, w=0.32, rot=-6, on="killed")], on="without")],
    39: [T(["USE THE RULE", "AGAINST THE SS"], marks=[("underline", "AGAINST THE SS", "against")], size=110),
         Dc("wrb_0014", on="Between", views=(("SKETCH", None), ("UNDER CONSTRUCTION (PURPOSE UNKNOWN)", "Mexico")),
            marks=[("highlight", "UNDER CONSTRUCTION (PURPOSE UNKNOWN)", "construction")]),
         T(["\"MEXICO\""], on="Mexico", marks=[("circle", "\"MEXICO\"", "Mexico")], size=150),
         Bd([X(1, "TIMBER FOR\nNEW BARRACKS", 0.3, 0.32, w=0.3, rot=-2, on="Timber"),
             X(2, "A HOLLOW SPACE\nINSIDE THE PILE", 0.66, 0.6, w=0.34, rot=1.5, on="hollow")], on="Timber")],
    40: [T(["SIMPLE.", "TERRIFYING."], marks=[("underline", "TERRIFYING.", "terrifying")], size=130),
         Bd([X(1, "1. SLIP INTO THE\nWOODPILE BY DAY", 0.22, 0.3, w=0.32, rot=-2, on="Slip"),
             X(2, "2. LIE THERE WHILE\nTHE CAMP SEARCHES", 0.6, 0.45, w=0.34, rot=1.5, on="Lie"),
             X(3, "3. WAIT OUT\nTHE 3 DAYS", 0.3, 0.75, w=0.3, rot=-1, on="wait")], strings=[(0, 1, "Lie"), (1, 2, "wait")], on="Slip")],
    41: [T(["THE DOGS"], marks=[("circle", "DOGS", "dogs")], size=150),
         T(["A SOVIET PRISONER OF WAR", "GAVE THEM THE ANSWER"], on="Soviet", size=84),
         Bd([X(1, "RUSSIAN TOBACCO", 0.3, 0.3, w=0.3, rot=-2, on="tobacco"), X(2, "+ PETROL", 0.7, 0.34, w=0.24, rot=2, on="petrol"),
             ST("NO SCENT", 0.5, 0.72, w=0.3, rot=-5, on="smell")], on="tobacco")],
    42: [T(["7 APRIL 1944", "a Friday"], marks=[("underline", "a Friday", "Friday")], size=120),
         T(["THEY WALK", "TO THE WOODPILE"], on="walked", size=110),
         Bd([X(1, "BOLEK", 0.3, 0.32, w=0.2, rot=-2, on="Bol"), X(2, "ADAMEK", 0.7, 0.32, w=0.22, rot=2, on="At"),
             X(3, "THE PLANKS SLIDE\nBACK INTO PLACE", 0.5, 0.68, w=0.36, rot=-1, on="slid")], on="friends"),
         T(["AS IF NOTHING", "HAD HAPPENED"], on="back", marks=[("underline", "NOTHING", "nothing")], size=110)],
    43: [T(["EVENING ROLL CALL:", "2 NUMBERS MISSING"], marks=[("circle", "MISSING", "missing")], size=96),
         T(["SIRENS.", "THE OUTER RING STAYS UP."], on="sirens", marks=[("underline", "STAYS UP.", "outer")], size=96),
         T(["HUNDREDS OF SS", "AND DOGS SEARCH"], on="Hundreds", marks=[("underline", "DOGS", "dogs")], size=110)],
    44: [Q(["8 APRIL 1944", "GESTAPO AUSCHWITZ → BERLIN", "2 PRISONERS ESCAPED"], marks=[("underline", "GESTAPO", "telegram")], size=84),
         M(REG, on="Search", spots=[(PL, "", None)], pins=[(AUSCH, "Auschwitz", "police")], routes=[([AUSCH, [18.0, 51.2]], "notices", 0.8), ([AUSCH, [21.0, 50.6]], "notices", 0.8)]),
         T(["SOLDIERS AND DOGS", "PASSING CLOSE BY"], on="soldiers", size=96),
         T(["THEY DID NOT MOVE.", "THEY DID NOT SPEAK."], on="did", marks=[("underline", "SPEAK.", "speak")], size=96)],
    45: [N("1", "NIGHT"), N("3", "NIGHTS", on="third"),
         T(["IN THE DARK,", "LISTENING."], on="lay", marks=[("underline", "LISTENING.", "listening")], size=120)],
    46: [T(["10 APRIL 1944", "evening"], size=120),
         T(["THE OUTER CHAIN", "IS CALLED OFF"], on="guards", marks=[("circle", "CALLED OFF", "called")], size=110),
         T(["~9 P.M.:", "THEY CLIMB OUT"], on="9", marks=[("underline", "CLIMB OUT", "climbed")], size=110)],
    47: [M(REG, spots=[(PL, "", None), (SK, "SLOVAKIA", "Slovakia")], pins=[(AUSCH, "Auschwitz", None)],
           routes=[([AUSCH, [19.3, 49.7], ZILINA], "south", 1.6)]),
         T(["≈130 KM", "MOUNTAINS · A GUARDED BORDER"], on="130", marks=[("underline", "GUARDED BORDER", "guarded")], size=86),
         Bd([X(1, "NO PAPERS", 0.2, 0.3, rot=-2, on="papers"), X(2, "NO MONEY", 0.5, 0.25, rot=1.5, on="money"),
             X(3, "ONE MAP:\nA PAGE FROM A\nCHILDREN'S ATLAS", 0.78, 0.4, w=0.28, rot=-1, on="map")], on="papers"),
         T(["WALK BY NIGHT.", "HIDE BY DAY."], on="walked", marks=[("underline", "HIDE", "hid")], size=110)],
    48: [M([17.5, 48.8, 21.0, 50.4], pins=[(AUSCH, "Auschwitz", None), (BIELSKO, "Bielsko", "Biel")],
           routes=[([AUSCH, [19.15, 49.95], BIELSKO], "south", 1.4)]),
         T(["13 APRIL:", "A KNOCK ON A DOOR"], on="13th", marks=[("circle", "A DOOR", "door")], size=100),
         T(["A POLISH WOMAN", "FED THEM. HID THEM."], on="Polish", marks=[("underline", "HID THEM.", "hid")], size=96)],
    49: [T(["16 APRIL:", "A GERMAN PATROL OPENS FIRE"], marks=[("underline", "OPENS FIRE", "fire")], size=86),
         T(["THEY GOT AWAY."], on="ran", size=120),
         T(["FEET SO SWOLLEN", "HE COULD BARELY", "PUT ON HIS SHOES"], on="feet", size=86),
         T(["A PAIR OF", "SLIPPERS"], on="Polish", marks=[("circle", "SLIPPERS", "slippers")], size=120)],
    50: [M([17.8, 48.9, 20.2, 50.2], spots=[(SK, "SLOVAKIA", "Slovakia")], pins=[(SKALITE, "Skalité", "village"), (CADCA, "Čadca", "doctor", -1)],
           routes=[([BIELSKO, [19.0, 49.6], SKALITE], "crossed", 1.3)]),
         T(["A PEASANT FAMILY", "TOOK THEM IN"], on="peasant", size=96),
         T(["DR. POLLACK", "a Jewish doctor, Čadca"], on="doctor", marks=[("underline", "DR. POLLACK", "Pol")], size=96),
         T(["→ THE JEWISH LEADERSHIP", "IN SLOVAKIA"], on="word", size=90)],
    51: [M([17.6, 48.6, 20.0, 49.8], pins=[(CADCA, "Čadca", None), (ZILINA, "Žilina", "railway")], routes=[([CADCA, ZILINA], "train", 1.0)]),
         T(["BEFORE THE LEADERS OF", "SLOVAKIA'S JEWISH COMMUNITY"], on="leaders", marks=[("underline", "LEADERS", "leaders")], size=84)],
    52: [Bd([X(1, "OSKAR NEUMANN\nhead of the Jewish Council", 0.3, 0.3, w=0.36, rot=-2, on="Oscar"),
             X(2, "OSKAR KRASŇANSKÝ\nengineer, stenographer", 0.7, 0.36, w=0.36, rot=2, on="engineer")], on=None),
         T(["RUMOURS", "FOR TWO YEARS"], on="rumors", marks=[("circle", "RUMOURS", "rumors")], size=110),
         T(["NOW: TWO MEN", "WHO WALKED OUT"], on="Now", marks=[("underline", "WALKED OUT", "walked")], size=110)],
    53: [T(["25 APRIL 1944"], size=140),
         T(["3 DAYS OF", "QUESTIONS"], on="questioned", marks=[("underline", "QUESTIONS", "questioned")], size=120),
         Bd([X(1, "DATES", 0.2, 0.3, rot=-2, on="Dates"), X(2, "PLACES", 0.5, 0.26, rot=1.5, on="places"),
             X(3, "NUMBERS", 0.8, 0.3, rot=-1, on="numbers"), X(4, "SKETCHES", 0.5, 0.65, w=0.24, rot=2, on="sketches")], on="Dates"),
         T(["TAKEN DOWN,", "TRANSLATED INTO GERMAN"], on="took", marks=[("underline", "GERMAN", "German")], size=96)],
    54: [T(["≈ 30 PAGES"], size=150),
         Dc("wrb_0021", on="geography", views=(("SKETCH", None),), marks=[("underline", "OUTER CHAIN OF SENTRY POSTS", "sentry")]),
         Bd([X(1, "THE NUMBERING SYSTEM", 0.3, 0.28, w=0.36, rot=-2, on="numbering"), X(2, "THE SELECTIONS", 0.72, 0.3, w=0.3, rot=2, on="selections"),
             X(3, "TRANSPORTS,\nMONTH BY MONTH", 0.3, 0.68, w=0.3, rot=1.5, on="listed"),
             X(4, "SKETCHES OF THE\nGAS CHAMBERS", 0.72, 0.7, w=0.32, rot=-1.5, on="sketches")], on="numbering")],
    55: [Dc("wrb_0018", views=((None, None), ("careful", "careful")), marks=[("underline", "careful", "careful")]),
         Bd([X(1, "POLAND", 0.15, 0.3, w=0.16, rot=-2, on="Poland"), X(2, "HOLLAND", 0.38, 0.26, w=0.16, rot=1.5, on="Holland"),
             X(3, "GREECE", 0.62, 0.3, w=0.16, rot=-1, on="Greece"), X(4, "FRANCE", 0.85, 0.26, w=0.16, rot=2, on="France"),
             X(5, "BELGIUM", 0.3, 0.6, w=0.16, rot=1, on="Belgium"), X(6, "GERMANY", 0.7, 0.6, w=0.16, rot=-2, on="Germany")], on="Poland"),
         N("1,765,000", "\"APPROXIMATELY\"", on="total")],
    56: [T(["TOO HIGH."], marks=[("circle", "TOO HIGH.", "high")], size=150),
         T(["REAL NUMBER FOR THAT PERIOD:", "HUNDREDS OF THOUSANDS"], on="Historians", marks=[("underline", "HUNDREDS OF THOUSANDS", "hundreds")], size=80),
         Bd([X(1, "THE SYSTEM", 0.22, 0.32, rot=-2, on="system"), X(2, "THE BUILDINGS", 0.5, 0.26, w=0.24, rot=1.5, on="buildings"),
             X(3, "THE METHOD", 0.78, 0.32, rot=-1, on="method"), ST("HELD UP", 0.5, 0.72, w=0.3, rot=-5, on="held")], on="system")],
    57: [T(["THE LEADERS", "BELIEVED THEM"], marks=[("underline", "BELIEVED", "believed")], size=110),
         T(["COPIES WERE MADE."], on="Copies", size=120),
         Bd([X(1, "WALTER ROSENBERG", 0.5, 0.3, w=0.42, rot=-2), ST("RUDOLF VRBA", 0.5, 0.68, w=0.44, rot=-4, mustard=True, on="history")], on="new")],
    58: [T(["TO THE PEOPLE", "WHO COULD ACT"], marks=[("underline", "ACT", "act")], size=110),
         T(["THE CLOCK STARTS", "RUNNING FAST"], on="clock", marks=[("circle", "FAST", "fast")], size=110),
         T(["15 MAY 1944:", "THE TRAINS FROM HUNGARY"], on="Because", marks=[("underline", "HUNGARY", "Hungary")], size=96)],
    59: [M(CEU, spots=[(DE, "GERMANY", None), (HU, "HUNGARY", "Hungary")]),
         F("ei_box", on="Eichmann"),
         M([15.5, 45.5, 23.5, 51.2], on="mass", spots=[(HU, "HUNGARY", None)], pins=[(BUDAPEST, "Budapest", None), (AUSCH, "Auschwitz", "bound")],
           routes=[([[21.6, 47.5], [20.7, 49.0], AUSCH], "deportations", 1.0), ([[22.3, 48.2], [21.3, 49.4], AUSCH], "Around", 1.0),
                   ([[18.2, 46.1], [19.3, 48.5], AUSCH], "loaded", 1.0)]),
         P("album_platform", on="almost")],
    60: [T(["THE OTHER END"], size=130),
         Q(["\"ON MAY 15 MASS TRANSPORTS", "FROM HUNGARY BEGAN TO ARRIVE", "IN BIRKENAU\""], on="On", marks=[("highlight", "ON MAY 15", "May")], size=78),
         Q(["\"COMPLETED IN GREAT HASTE,", "THE CREWS WORKING", "NIGHT AND DAY\""], on="completed", marks=[("underline", "NIGHT AND DAY", "night")], size=84)],
    61: [T(["THE MOMENT VRBA", "NEVER FORGAVE"], marks=[("circle", "NEVER FORGAVE", "forgave")], size=100),
         Bd([X(1, "REPORT FINISHED\nend of April", 0.25, 0.35, w=0.3, rot=-2, on="report"),
             X(2, "TRAINS START\nmid-May", 0.75, 0.35, w=0.28, rot=2, on="train"),
             ST("~2 WEEKS", 0.5, 0.72, w=0.3, rot=-5, on="roughly")], strings=[(0, 1, "between")], on="report"),
         P("album_barracks", on="Could")],
    62: [T(["A COPY REACHED", "BUDAPEST EARLY"], marks=[("underline", "EARLY", "early")], size=110),
         Bd([X(1, "KRASŇANSKÝ", 0.25, 0.35, w=0.28, rot=-2), X(2, "REZSŐ KASZTNER\nJewish rescue committee", 0.72, 0.38, w=0.36, rot=2, on="Rez")],
            strings=[(0, 1, "handed")], on="handed"),
         T(["EARLY MAY: KASZTNER HAS IT", "— historian Randolph Braham"], on="early", marks=[("underline", "HAS IT", "had")], size=80),
         T(["HUNGARIAN TRANSLATION", "→ LEADERS, OFFICIALS"], on="Hungarian", size=90)],
    63: [T(["NOT SPREAD", "IN THE PROVINCES"], marks=[("circle", "NOT", "not")], size=110),
         P("album_elderly", on="very"),
         T(["NEGOTIATING", "DIRECTLY WITH EICHMANN"], on="negotiating", marks=[("underline", "EICHMANN", "Eichmann")], size=96),
         T(["\"1,000,000 JEWS", "FOR TRUCKS AND GOODS\""], on="dangled", marks=[("circle", "TRUCKS", "trucks")], size=96)],
    64: [T(["JERUSALEM, 1961"], marks=[("underline", "1961", "Jerusalem")], size=130)],
    65: [T(["ONE RESULT"], size=140),
         M([5, 44, 22, 50], on="June", spots=[(CH, "SWITZERLAND", "Switzerland")], pins=[(BUDAPEST, "Budapest", None)],
           routes=[([BUDAPEST, [14.0, 48.0], [8.5, 47.3]], "left", 1.4)]),
         N("~1,600", "JEWS ON THE TRAIN", on="about"),
         Bd([X(1, "VRBA: HE KEPT THE\nWARNING QUIET", 0.27, 0.35, w=0.36, rot=-2, on="argued"),
             X(2, "DEFENDERS: NO WAY\nTO STOP IT", 0.73, 0.35, w=0.34, rot=2, on="defenders"),
             ST("STILL DEBATED", 0.5, 0.75, w=0.34, rot=-4, mustard=True, on="debated")], on="argued")],
    66: [T(["A COURTROOM", "IN ISRAEL"], marks=[("underline", "ISRAEL", "Israel")], size=120),
         Q(["1955:", "\"SOLD HIS SOUL", "TO THE DEVIL\""], on="judge", marks=[("circle", "SOUL", "soul")], size=96),
         T(["1957: SHOT OUTSIDE", "HIS HOME, TEL AVIV"], on="shot", size=90),
         T(["1958: SUPREME COURT", "OVERTURNS MOST OF IT"], on="year", marks=[("underline", "OVERTURNS", "overturned")], size=86)],
    67: [T(["27 MAY 1944"], size=140),
         Bd([X(1, "ARNOŠT ROSIN", 0.3, 0.32, w=0.3, rot=-2, on="Arno"), X(2, "CZESŁAW MORDOWICZ", 0.7, 0.36, w=0.34, rot=2, on="Cz")], on="two"),
         T(["THE TRANSPORTS", "WERE ALREADY ARRIVING"], on="Hungarian", marks=[("underline", "ALREADY", "already")], size=96),
         T(["THOUSANDS", "EVERY DAY"], on="Thousands", marks=[("circle", "EVERY DAY", "every")], size=130)],
    68: [Dc("wrb_0019", views=((None, None), ("Never had so many", "starkest")), marks=[("highlight", "Never had so many", "Never")])],
    69: [T(["JUNE 1944:", "THE REPORT BREAKS OUT"], marks=[("underline", "BREAKS OUT", "broke")], size=100),
         Bd([X(1, "20 JUNE 1944", 0.5, 0.16, w=0.3, rot=-1), X(2, "VRBA + MORDOWICZ", 0.27, 0.45, w=0.32, rot=-2, on="Mord"),
             X(3, "MSGR. MARIO MARTILOTTI\nVatican diplomat", 0.73, 0.45, w=0.36, rot=2, on="Monsignor")], strings=[(1, 2, "met")], on="20th"),
         M([5, 40, 22, 51], on="summary", pins=[(ZILINA, "Slovakia", None), (ROME, "Rome", "Rome")], routes=[([ZILINA, [16.0, 45.5], ROME], "summary", 1.2)])],
    70: [M([4, 45.2, 11, 48.2], spots=[(CH, "SWITZERLAND", "Switzerland")], pins=[(GENEVA, "Geneva", "Geneva", -1), (BERN, "Bern", "Bern")]),
         T(["GEORGE MANTELLO", "diplomat for El Salvador, Geneva"], on="Transylvanian", marks=[("underline", "GEORGE MANTELLO", "Mont")], size=84),
         T(["SWISS NEWSPAPERS PRINT", "THE STORY OF AUSCHWITZ"], on="Swiss", marks=[("underline", "AUSCHWITZ", "Auschwitz")], size=84),
         M([-80, 30, 15, 56], on="Alan", pins=[(BERN, "Bern", None), (WASH, "Washington", "Washington")], routes=[([BERN, [-30, 50], WASH], "Dulles", 1.4)]),
         Bd([X(1, "ALLEN DULLES\nUS intelligence", 0.28, 0.35, w=0.32, rot=-2), X(2, "ROSWELL McCLELLAND\nWar Refugee Board, Bern", 0.72, 0.38, w=0.38, rot=2, on="Ros")], on="Ros")],
    71: [T(["IN PRINT.", "IN NEUTRAL COUNTRIES.", "IN MANY LANGUAGES."], marks=[("underline", "MANY LANGUAGES.", "languages")], size=86),
         T(["THE PRESSURE LANDS", "ON ONE MAN"], on="pressure", size=100),
         T(["MIKLÓS HORTHY", "regent of Hungary"], on="regent", marks=[("circle", "MIKLÓS HORTHY", "Hor")], size=110)],
    72: [T(["A YEAR EARLIER:", "HITLER AND HORTHY"], marks=[("underline", "HITLER AND HORTHY", "meeting")], size=100)],
    73: [F("po_aud"),
         T(["25 JUNE 1944", "THE POPE TO HORTHY:", "AN OPEN TELEGRAM"], on="open", marks=[("underline", "OPEN TELEGRAM", "telegram")], size=84),
         M(EUR, on="King", spots=[(SE, "SWEDEN", "Sweden")], pins=[(STOCKHOLM, "the King of Sweden", "King")]),
         T(["ROOSEVELT, MARCH:", "THEY WILL BE PUNISHED"], on="Roosevelt", marks=[("circle", "PUNISHED", "punished")], size=90)],
    74: [F("fdr_spk"),
         Q(["\"ONE OF THE BLACKEST", "CRIMES OF ALL HISTORY\""], on="one", marks=[("highlight", "BLACKEST", "blackest")], size=100),
         T(["INTERCEPTED TELEGRAMS", "CITING THE AUSCHWITZ REPORT"], on="intercepted", marks=[("underline", "AUSCHWITZ REPORT", "report")], size=80),
         T(["→ HUNGARY'S PRIME MINISTER", "→ HORTHY"], on="desk", marks=[("circle", "HORTHY", "Hor")], size=90)],
    75: [F("un_b17a"), F("un_bombs", on="raid"), F("un_b17b", on="not"), F("un_smoke", on="sign")],
    76: [T(["7 JULY 1944"], size=150),
         T(["HORTHY:", "STOP THE DEPORTATIONS"], on="ordered", marks=[("underline", "STOP", "stopped")], size=110),
         T(["THE TRAINS", "STOP RUNNING"], on="Within", marks=[("circle", "STOP", "stopped")], size=120)],
    77: [T(["ALMOST", "TOO LATE"], marks=[("circle", "TOO LATE", "late")], size=140),
         N("434,000+", "JEWS DEPORTED FROM HUNGARY", on="eight"),
         N("147", "TRAINS", on="147"),
         P("album_women_labor", on="Most")],
    78: [N("~200,000", "JEWS STILL ALIVE IN BUDAPEST"),
         T(["NOT SAFELY.", "NOT ALL.", "BUT THEY SURVIVED."], on="Not", marks=[("underline", "SURVIVED.", "survived")], size=96),
         T(["HOW MUCH WAS", "DUE TO THE REPORT?"], on="Historians", marks=[("circle", "THE REPORT?", "report")], size=96),
         T(["LIVES SAVED:", "TENS OF THOUSANDS", "TO 100,000+"], on="Estimates", marks=[("underline", "TENS OF THOUSANDS", "tens")], size=90)],
    79: [Dc("wrb_0003", views=((None, None), ("WAR REFUGEE BOARD", "published")), marks=[("underline", "WAR REFUGEE BOARD", "War")]),
         Q(["\"THE MOST SHOCKING DOCUMENT", "EVER ISSUED BY A UNITED STATES", "GOVERNMENT AGENCY\"", "— New York Herald Tribune"], on="Herald",
           marks=[("highlight", "MOST SHOCKING", "shocking")], size=70)],
    80: [Dc("wrb_0005", views=((None, None), ("It is a fact beyond denial", "fact")), marks=[("highlight", "It is a fact beyond denial", "fact")]),
         T(["STILL", "NOT NAMED."], on="two", marks=[("circle", "NOT NAMED.", "named")], size=130)],
    81: [T(["NUREMBERG, 1946"], marks=[("underline", "NUREMBERG", "Nuremberg")], size=130),
         T(["THE COMMANDANT", "OF AUSCHWITZ"], on="commandant", size=110)],
    82: [T(["HIS FIGURES:", "TOO HIGH"], marks=[("circle", "TOO HIGH", "high")], size=120),
         N("~1,100,000", "KILLED AT AUSCHWITZ", on="total"),
         N("~1,000,000", "OF THEM JEWS", on="million"),
         T(["WHAT TWO PRISONERS", "SAID IN APRIL 1944"], on="central", marks=[("underline", "TWO PRISONERS", "two")], size=90)],
    83: [T(["ALFRÉD WETZLER"], marks=[("underline", "WETZLER", "Wetz")], size=130),
         T(["PEN NAME:", "JOZEF LÁNIK"], on="pen", marks=[("circle", "JOZEF LÁNIK", "pen")], size=110),
         M([15, 46.5, 24, 50.5], on="died", spots=[(SK, "SLOVAKIA", None)], pins=[(BRATISLAVA, "Bratislava, 1988", "died")]),
         Q(["\"ALFRED WETZLER", "WAS A TRUE HERO\"", "— Martin Gilbert"], on="historian", marks=[("underline", "TRUE HERO", "true")], size=90)],
    84: [T(["RUDOLF VRBA"], marks=[("underline", "VRBA", "studied")], size=140),
         M([-130, 35, 30, 62], on="moved", pins=[(LONDON, "England", "England"), (VANCOUVER, "Vancouver", "Vancouver")],
           routes=[([BRATISLAVA, [8, 52], LONDON], "England", 1.0), ([LONDON, [-60, 60], VANCOUVER], "Canada", 1.3)]),
         T(["1963:", "\"I CANNOT FORGIVE\""], on="memoir", marks=[("circle", "I CANNOT FORGIVE", "forgive")], size=100),
         T(["1985: TESTIFIES AGAINST", "A HOLOCAUST DENIER"], on="testified", marks=[("underline", "HOLOCAUST DENIER", "denied")], size=84),
         T(["DIED 2006"], on="died", size=130)],
    85: [T(["THE SAME QUESTION"], size=120),
         T(["IF THEY HAD KNOWN", "WHAT HE KNEW..."], on="people", marks=[("underline", "WHAT HE KNEW", "knew")], size=100),
         T(["NO ONE CAN ANSWER", "FOR CERTAIN."], on="answer", marks=[("circle", "FOR CERTAIN.", "certain")], size=100)],
    86: [Bd([dict(type="type", text="WHAT WE KNOW", x=0.5, y=0.12, w=0.3, rot=-1, size=70, enter="top"),
             X(1, "3 DAYS\nIN A WOODPILE", 0.2, 0.38, w=0.26, rot=-2, on="wood"),
             X(2, "A CAMP\nIN THEIR HEADS", 0.5, 0.34, w=0.26, rot=1.5, on="camp"),
             PG("wrb_0016", [0.05, 0.05, 0.95, 0.35], 0.8, 0.4, w=0.22, on="booklet", rot=2.5),
             ST("AN ANSWER ON PAPER", 0.5, 0.82, w=0.46, mustard=True, on="answer")],
            strings=[(1, 2, "walked"), (2, 3, "booklet"), (3, 4, "answer")])],
    87: [T(["NEXT: WHY THE ALLIES", "DID NOT BOMB AUSCHWITZ"], marks=[("underline", "DID NOT BOMB", "bomb")], size=90),
         T(["STORIES BUILT FROM", "THE ORIGINAL DOCUMENTS"], on="value", marks=[("underline", "ORIGINAL DOCUMENTS", "original")], size=90),
         T(["EVERY WAR SENDS A BILL.", "WE READ IT."], on="Every", marks=[("circle", "WE READ IT.", "read")], size=100)],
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
               "type": lambda: " / ".join(l for l in s["lines"] if l), "board": lambda: "board: " + " | ".join((p.get("text") or p.get("type")).replace(chr(10), " ") for p in s["pieces"]), "number": lambda: s["text"] + " " + s["kicker"], "match": lambda: "text match cut: the word Fuehrer across 4 NCA pages"}[s["kind"]]()
        mm, ss = divmod(int(s["t0"]), 60)
        rows.append(f"| {n} | {mm}:{ss:02d} | {s['beat']} | {s['kind']} | {vis[:70]} | {bi['text'][:60]}... |")
    open(EP + "/beat_table.md", "w").write("# Beat table: How Two Men Escaped Auschwitz to Warn the World\n\n" + "\n".join(rows) + "\n")


if __name__ == "__main__":
    main()

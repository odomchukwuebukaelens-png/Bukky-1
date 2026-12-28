"""Shot plan for 'What Rudolf Höss Told the Nuremberg Psychologist' (desk engine, Stalin/Doctors' Plot style:
archive film first, photographs, typed cards with pencil marks, map animations).

Rules enforced here (the build stops if one breaks):
- no stretch of film is used twice (each catalogue segment is consumed, never rewound)
- no photo is used twice, except the cell-block photo (prison system, then the storeroom beat, different framing)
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

GAP = 1.5
LEAD = 0.5
DOC = "/home/user/footage/hoess/photos/"
PH = "/home/user/footage/hoess/photos/"
HOOK = int(os.environ.get("HOOK", "999"))
cursor = {k: v[1] for k, v in SEG.items()}
PROBLEMS = []
PHOTO_OK = {}
MAN = {}


def find(page, phrase):
    raise KeyError(phrase)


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
    s = dict(kind="doc", src=f"{DOC}{page}" + (".png" if os.path.exists(f"{DOC}{page}.png") else ".jpg"), page=page, on=on, fill=fill,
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




def ST(text, x, y, w=0.3, on=None, rot=-5, mustard=False):
    return dict(type="stamp", text=text, x=x, y=y, w=w, rot=rot, on=on, mustard=mustard)



# ---------------- places ----------------
DE, PL, IQ, PS, DK = "276", "616", "368", "275", "208"
BERLIN, NBG, BADEN = [13.40, 52.52], [11.08, 49.45], [8.24, 48.76]
GOTTRUPEL, FLENSBURG = [9.33, 54.79], [9.44, 54.79]
AUSCHWITZ, WARSAW, WADOWICE, KRAKOW = [19.20, 50.03], [21.01, 52.23], [19.49, 49.88], [19.94, 50.06]
BAGHDAD, KUT, JERUSALEM = [44.37, 33.31], [45.82, 32.51], [35.21, 31.77]
GER = [5, 46.5, 17, 55.5]
NGER = [7.0, 52.8, 13.0, 55.6]
CEU = [4, 45, 24, 56]
ME = [28, 28, 50, 39]
PLV = [12.5, 48.3, 25.5, 55.0]
SPL = [17.5, 49.3, 21.5, 51.0]


# ---------------- the plan: beat id -> shots ----------------
PLAN = {
    # ---- cold open ----
    0: [F("j_facade"), P("cell_nbg", on="cell", focus=[0.2, 0.1, 0.8, 0.8], focus_on="psychologist"),
        T(["IS HE NORMAL?"], on="guesses", marks=[("circle", "IS HE NORMAL?", "normal")], size=130),
        T(["\"I AM ENTIRELY NORMAL.\""], on="entirely", marks=[("underline", "\"I AM ENTIRELY NORMAL.\"", "normal")], size=120)],
    1: [F("u_box"), T(["COMMANDANT OF AUSCHWITZ", "MAY 1940 - DECEMBER 1943"], on="commandant", size=96),
        T(["HOW MANY", "IN A SINGLE DAY"], on="killed", marks=[("underline", "IN A SINGLE DAY", "day")], size=120),
        T(["LIKE A", "BUILDING PROJECT"], on="tone", size=130)],
    2: [T(["WHAT DID RUDOLF HÖSS", "TELL THE NUREMBERG", "PSYCHOLOGIST?"],
          marks=[("underline", "PSYCHOLOGIST?", "psychologist")], size=110),
        P("aer_main2", on="largest", focus=[0.2, 0.05, 0.85, 0.7], focus_on="insist"),
        T(["\"PERFECTLY ORDINARY\""], on="ordinary", size=130),
        T(["ONE YEAR LATER:", "A POLISH PRISON CELL"], on="Polish", marks=[("underline", "A POLISH PRISON CELL", "write")], size=100)],
    3: [P("gil_hess", focus=[0.62, 0.05, 1.0, 0.95], focus_on="notes"),
        Bd([X(1, "3 CONVERSATIONS\nIN A CELL", 0.24, 0.42, w=0.3, rot=-2),
            X(2, "1 MORNING\nIN COURT", 0.55, 0.36, w=0.28, rot=1.5, on="courtroom"),
            X(3, "THE LAST\nLETTERS", 0.8, 0.52, w=0.26, rot=-1, on="letters")], on="three")],
    4: [P("block_main2", focus=[0.1, 0.1, 0.9, 0.9], focus_on="door"),
        P("jail46", on="channel", focus=[0.0, 0.1, 1.0, 0.9], focus_on="watch")],
    # ---- the capture ----
    5: [T(["MARCH 1946"], size=150),
        M([6.0, 52.6, 13.5, 56.2], on="Schleswig", spots=[(DE, "GERMANY", None)], pins=[(FLENSBURG, "Flensburg", "far")]),
        T(["\"FRANZ LANG\"", "FARM WORKER"], on="Franz", marks=[("circle", "\"FRANZ LANG\"", "papers")], size=110)],
    6: [T(["FRANZ LANG", "WAS NOT HIS NAME"], marks=[("underline", "WAS NOT HIS NAME", "name")], size=110),
        T(["HANNS ALEXANDER", "GERMAN-BORN JEW", "BRITISH ARMY, 1940"], on="Hanns",
          marks=[("underline", "GERMAN-BORN JEW", "Jew")], size=96),
        T(["WAR CRIMES", "INVESTIGATION TEAM"], on="officer", size=110)],
    7: [Bd([X(1, "THE WIFE", 0.26, 0.4, w=0.24, rot=-2), X(2, "THE CHILDREN", 0.56, 0.34, w=0.26, rot=1.5, on="children"),
            ST("ACCOUNTS DIFFER", 0.5, 0.7, w=0.34, on="differ"), X(3, "THE ADDRESS", 0.8, 0.5, w=0.24, rot=-1, on="address")],
           strings=[(0, 3, "address")], on="trail")],
    8: [T(["11 MARCH 1946"], size=150),
        M([8.0, 53.9, 11.2, 55.3], on="farm", spots=[(DE, "GERMANY", None)], pins=[(GOTTRUPEL, "Gottrupel", "Gottrupel")]),
        T(["\"JUST A GARDENER\""], on="gardener", marks=[("circle", "\"JUST A GARDENER\"", "ring")], size=120)],
    9: [T(["INSIDE THE RING:"], size=120),
        T(["RUDOLF HÖSS"], on="Rudolf", marks=[("circle", "RUDOLF HÖSS", "Höss")], size=150),
        T(["AXE HANDLES"], on="axe", size=140)],
    10: [T(["\"MISTREATED BY", "MY BRITISH CAPTORS\"", "- HÖSS, LATER"], on="mistreated", size=100),
         T(["FIRST STATEMENT:", "\"UNDER DURESS\""], on="duress", marks=[("underline", "\"UNDER DURESS\"", "duress")], size=110),
         F("w_wide", on="American")],
    # ---- Nuremberg ----
    11: [F("x_wide"), F("v_goering", on="Göring"), F("v_dockrow", on="Kaltenbrunner")],
    12: [F("y_wide"), F("x_box", on="witness"), F("u_lect", on="defence")],
    13: [F("j_drill"),
         P("guard_chk", on="ninth", focus=[0.2, 0.1, 0.9, 0.8], focus_on="door"),
         T(["9 APRIL 1946"], on="opened", size=150)],
    14: [P("gil_dock", focus=[0.55, 0.0, 1.0, 1.0], focus_on="Gilbert"),
         T(["GUSTAVE GILBERT", "US ARMY PSYCHOLOGIST"], on="psychologist", size=100),
         P("gil_recess", on="talked", focus=[0.4, 0.0, 1.0, 0.95], focus_on="breaks")],
    15: [T(["NUREMBERG DIARY", "G. M. GILBERT, 1947"], marks=[("underline", "NUREMBERG DIARY", "Diary")], size=110),
         Bd([X(1, "GILBERT'S\nDIARY", 0.24, 0.42, w=0.28, rot=-2),
             X(2, "TRIAL\nTRANSCRIPT", 0.52, 0.36, w=0.28, rot=1.5, on="transcript"),
             X(3, "HÖSS'S OWN\nWRITINGS", 0.8, 0.5, w=0.26, rot=-1, on="himself"),
             ST("NOTHING ADDED", 0.5, 0.76, w=0.36, on="Nothing")], on="Everything")],
    16: [T(["\"HOESS'S CELL:", "EXAMINED RUDOLF HOESS...", "COMMANDANT OF THE AUSCHWITZ", "CONCENTRATION CAMP\""],
           marks=[("underline", "EXAMINED RUDOLF HOESS...", "Examined")], size=84),
         P("cell_empty", on="tests", focus=[0.2, 0.15, 0.9, 0.9], focus_on="talked")],
    17: [T(["MAY 1940 - DECEMBER 1943"], size=110),
         T(["\"ABOUT 2,500,000\"", "- GILBERT'S NOTE"], on="two", marks=[("circle", "\"ABOUT 2,500,000\"", "number")], size=110)],
    18: [F("v_goer2"), T(["GÖRING'S QUESTION:", "\"TECHNICALLY POSSIBLE?\""], on="technically",
                          marks=[("underline", "\"TECHNICALLY POSSIBLE?\"", "technically")], size=100)],
    19: [T(["\"TECHNICALLY?\""], size=150),
         T(["\"THAT WASN'T SO HARD.\""], on="That", marks=[("underline", "\"THAT WASN'T SO HARD.\"", "hard")], size=120)],
    20: [P("aer_birk2", focus=[0.2, 0.2, 0.8, 0.8], focus_on="hour"),
         N("10,000", "IN ONE DAY", on="ten")],
    21: [T(["\"THE KILLING ITSELF", "TOOK THE LEAST TIME.\""], on="killing",
           marks=[("underline", "TOOK THE LEAST TIME.\"", "least")], size=110),
         P("aer_complex", on="burning", focus=[0.3, 0.2, 0.8, 0.7], focus_on="showers")],
    22: [T(["\"QUIET, APATHETIC,", "MATTER-OF-FACT\""], on="quiet",
           marks=[("circle", "MATTER-OF-FACT\"", "matter")], size=120)],
    # ---- the order ----
    23: [P("gil_schirach", focus=[0.0, 0.0, 1.0, 0.9], focus_on="else"),
         T(["NOT HOW.", "WHY."], on="Why", marks=[("circle", "WHY.", "Why")], size=150)],
    24: [T(["SUMMER 1941"], size=150),
         T(["\"THE FÜHRER HAS ORDERED", "THE ENDLÖSUNG...\""], on="Führer", marks=[("underline", "THE ENDLÖSUNG...\"", "Endlösung")], size=110),
         P("aer_main3", on="Auschwitz", focus=[0.2, 0.2, 0.8, 0.8], focus_on="hard")],
    25: [T(["\"I COULD ONLY", "SAY JAWOHL!\""], on="nothing", marks=[("underline", "SAY JAWOHL!\"", "Jawohl")], size=130),
         T(["\"THAT IS THE", "WAY IT WAS.\""], on="execute", size=120)],
    26: [T(["\"GUESS YOU CANNOT", "UNDERSTAND OUR WORLD.\""], on="Guess",
           marks=[("underline", "UNDERSTAND OUR WORLD.\"", "world")], size=110)],
    27: [T(["\"THEY WILL HAVE A TRIAL", "AND HANG ME, NATURALLY.\""], on="Why",
           marks=[("underline", "AND HANG ME, NATURALLY.\"", "naturally")], size=100),
         T(["\"NO CONSEQUENCES", "TO CONSIDER.\""], on="consequences", size=120)],
    28: [T(["\"BUT, WHAT ABOUT", "THE HUMAN-?\""], on="But", size=130),
         T(["\"THAT JUST DIDN'T", "ENTER INTO IT.\""], on="That", marks=[("circle", "ENTER INTO IT.\"", "enter")], size=130)],
    29: [F("v_court"), F("y_dock2", on="Göring"),
         T(["\"EXTREMELY", "UNCOMFORTABLE\""], on="extremely", size=130)],
    30: [F("w_court"), T(["\"SOMEBODY ELSE WOULD", "HAVE DONE IT ANYWAY.\""], on="somebody",
                          marks=[("underline", "HAVE DONE IT ANYWAY.\"", "anyway")], size=104)],
    # ---- who he was ----
    31: [M(GER, on="born", spots=[(DE, "GERMANY", None)], pins=[(BADEN, "Baden-Baden", "Baden")]),
         T(["FATHER'S PLAN:", "THE PRIESTHOOD"], on="priest", marks=[("underline", "THE PRIESTHOOD", "priest")], size=110)],
    32: [T(["1914 - 1918"], size=150),
         M(ME, on="Middle", spots=[(IQ, "IRAQ", None), (PS, "PALESTINE", "Palestine")],
           pins=[(BAGHDAD, "Baghdad", "Baghdad", -1), (KUT, "Kut", "Kut")]),
         N("17", "YOUNGEST NCO", on="seventeen")],
    33: [T(["FREIKORPS"], size=150), T(["1923: WALTHER KADOW", "BEATEN TO DEATH"], on="Kadow", size=100),
         T(["10 YEARS", "OUT IN 1928"], on="ten", size=120)],
    34: [T(["1929: HEDWIG HENSEL", "5 CHILDREN"], size=110), T(["1934: THE SS"], on="SS", size=140),
         T(["DACHAU"], on="Dachau", size=150)],
    35: [Bd([X(1, "DACHAU\nBLOCK LEADER", 0.18, 0.36, w=0.24, rot=-2),
             X(2, "CLERK", 0.38, 0.52, w=0.18, rot=1, on="clerk"),
             X(3, "PRISONERS'\nPROPERTY", 0.5, 0.3, w=0.24, rot=-1, on="property"),
             X(4, "1938\nSACHSENHAUSEN", 0.66, 0.56, w=0.26, rot=1.5, on="Sachsenhausen"),
             X(5, "MAY 1940\nAUSCHWITZ", 0.85, 0.36, w=0.24, rot=-1.5, on="1940")],
            strings=[(0, 1, "clerk"), (1, 2, "property"), (2, 3, "Sachsenhausen"), (3, 4, "1940")])],
    36: [M(PLV, spots=[(PL, "POLAND", None), (DE, "GERMANY", None)], pins=[(AUSCHWITZ, "Auschwitz", "Auschwitz")]),
         T(["TRANSPORT.", "ISOLATION."], on="transport", marks=[("underline", "ISOLATION.", "isolation")], size=130)],
    37: [P("aer_main", focus=[0.15, 0.15, 0.85, 0.85], focus_on="photographed"),
         T(["THE MAIN CAMP", "AUSCHWITZ I"], on="main", size=120)],
    38: [P("aer_birk", focus=[0.05, 0.05, 0.95, 0.95], focus_on="Birkenau"),
         T(["\"DEEP IN THE WOODS\"", "\"A PROHIBITED AREA\""], on="woods", size=100),
         P("aer_complex2", on="cleared", focus=[0.1, 0.1, 0.9, 0.9], focus_on="passes")],
    39: [T(["4 WEEKS LATER:", "ADOLF EICHMANN"], marks=[("underline", "ADOLF EICHMANN", "Eichmann")], size=110),
         P("aer_main45", on="details", focus=[0.2, 0.2, 0.8, 0.8], focus_on="instructions")],
    40: [T(["A VILLA AT THE CAMP"], size=120),
         T(["5 CHILDREN", "THE YOUNGEST BORN AT", "AUSCHWITZ, NOV 1943"], on="youngest", size=96)],
    # ---- 12 April ----
    41: [P("cell_int", focus=[0.1, 0.1, 0.9, 0.9], focus_on="tests"),
         T(["12 APRIL 1946"], on="first", size=150),
         T(["\"...IF MY THOUGHTS AND", "HABITS ARE NORMAL.\""], on="suppose", size=104)],
    42: [T(["\"I AM ENTIRELY NORMAL.\""], on="entirely", marks=[("underline", "\"I AM ENTIRELY NORMAL.\"", "normal")], size=120),
         T(["\"...I LED A NORMAL", "FAMILY LIFE\""], on="family", size=120)],
    43: [T(["\"I NEVER HAD", "A FRIEND\""], on="friend", size=130),
         T(["\"PRESENT, BUT", "NOT SPIRITUALLY\""], on="present", marks=[("underline", "NOT SPIRITUALLY\"", "spiritually")], size=120)],
    44: [P("wit_ex2", focus=[0.1, 0.1, 0.9, 0.9], focus_on="hiding"),
         T(["\"ALONE WITH THE", "HORSES IN THE FIELD\""], on="alone", size=110)],
    45: [T(["WERE THEY GUILTY?"], marks=[("circle", "WERE THEY GUILTY?", "guilty")], size=140),
         T(["DID THEY DESERVE IT?"], on="deserved", size=130)],
    46: [T(["\"WE SS MEN WERE NOT", "SUPPOSED TO THINK", "ABOUT THESE THINGS\""], on="SS",
           marks=[("underline", "ABOUT THESE THINGS\"", "think")], size=104),
         T(["\"TAKEN FOR GRANTED\""], on="granted", size=130)],
    47: [T(["\"WE JUST NEVER", "HEARD ANYTHING ELSE\""], on="never", size=120),
         F("z_sturmer", on="Stürmer"), T(["\"PROTECT GERMANY", "FROM THE JEWS\""], on="training", size=110)],
    48: [T(["\"MAYBE IT WAS", "NOT QUITE RIGHT\""], on="started", marks=[("underline", "NOT QUITE RIGHT\"", "right")], size=120),
         T(["DID HIMMLER", "BELIEVE IT?"], on="Himmler", size=130)],
    49: [T(["\"THAT REALLY", "DIDN'T MATTER.\""], on="anyway", size=130),
         T(["\"SOMEBODY ELSE WOULD", "HAVE DONE JUST AS WELL\""], on="somebody",
           marks=[("underline", "HAVE DONE JUST AS WELL\"", "well")], size=104)],
    50: [T(["\"NOT ALWAYS", "A PLEASURE\""], on="pleasure", size=130),
         T(["\"IT JUST SEEMED", "A NECESSITY.\""], on="seemed", marks=[("circle", "A NECESSITY.\"", "necessity")], size=120)],
    51: [P("block_sec", focus=[0.2, 0.1, 0.9, 0.9], focus_on="judgement"),
         T(["\"TOO MUCH APATHY", "TO LEAVE ANY SUGGESTION", "OF REMORSE\""], on="apathy",
           marks=[("underline", "OF REMORSE\"", "remorse")], size=96)],
    52: [T(["\"INTELLECTUALLY NORMAL\""], on="intellectually", marks=[("underline", "\"INTELLECTUALLY NORMAL\"", "normal")], size=120),
         T(["\"SCHIZOID APATHY,", "INSENSITIVITY AND", "LACK OF EMPATHY\""], on="schizoid", size=104)],
    53: [T(["NOT A MADMAN."], size=140), T(["A MAN WHO DID NOT", "FEEL WHAT HE HAD DONE"], on="scored", size=110)],
    # ---- 15 April: the courtroom ----
    54: [T(["MONDAY", "15 APRIL 1946"], size=130), F("j_march", on="taken"), F("x_court", on="courtroom"), F("y_bench", on="oath")],
    55: [F("v_pros"), F("u_room2", on="film"), F("u_lect3", on="Rudolf")],
    56: [F("u_lect2"), T(["\"YOUR STATEMENTS WILL HAVE", "FAR-REACHING SIGNIFICANCE\""], on="Witness", size=96),
         F("u_def", on="secret")],
    57: [F("c_tables"), T(["\"HUNDREDS OF THOUSANDS\"", "- \"YES.\""], on="hundreds", size=110),
         T(["\"MEN, WOMEN AND CHILDREN?\"", "- \"YES.\""], on="Men", size=104),
         T(["A SECRET REICH MATTER"], on="secret", marks=[("underline", "A SECRET REICH MATTER", "secret")], size=120)],
    58: [T(["\"NOT UNTIL", "THE END OF 1942\""], on="not", marks=[("circle", "THE END OF 1942\"", "1942")], size=130),
         F("v_court2", on="Kauffmann")],
    59: [F("w_press"), T(["\"MY ONLY BREACH", "OF THE PROMISE\""], on="only", size=120)],
    60: [F("x_table"),
         N("2,000", "PEOPLE PER TRAIN", on="two"), T(["2 SS DOCTORS", "DECIDED WHO WOULD WORK"], on="doctors", size=104)],
    61: [F("c_bench"), T(["\"DID YOU YOURSELF", "EVER FEEL PITY?\""], on="pity", size=110),
         T(["\"YES.\""], on="Yes", size=150),
         T(["\"THE STRICT ORDER\""], on="argument", marks=[("underline", "\"THE STRICT ORDER\"", "order")], size=130)],
    62: [F("w_press2"), T(["\"TORTURED?\""], on="tortured", size=150)],
    63: [T(["\"TREATED SEVERELY\""], size=130),
         T(["\"EXCESSES BY", "INDIVIDUALS\""], on="individuals", size=120), F("v_bench", on="prosecution")],
    64: [P("amen", focus=[0.3, 0.0, 1.0, 0.9], focus_on="Amen"),
         T(["AFFIDAVIT, 5 APRIL 1946", "DOCUMENT 3868-PS"], on="affidavit", size=100),
         T(["\"VOLUNTARILY?\" - \"YES.\""], on="voluntarily", size=110)],
    65: [F("u_lect4"), T(["\"AT LEAST 2,500,000\""], on="least", marks=[("circle", "\"AT LEAST 2,500,000\"", "two")], size=120),
         T(["\"ABOUT 3,000,000\"", "IN ALL"], on="three", size=120)],
    66: [F("u_wide2"), T(["\"IS THAT ALL TRUE", "AND CORRECT, WITNESS?\""], on="Is", size=110),
         T(["\"YES.\""], on="Yes", size=160)],
    67: [T(["\"I UNDERSTAND ENGLISH", "AS IT IS WRITTEN ABOVE.\""], on="understand",
           marks=[("underline", "AS IT IS WRITTEN ABOVE.\"", "written")], size=100)],
    68: [F("u_room"), F("c_dock", on="dock"),
         T(["\"IN GLOOMY SILENCE\""], on="gloomy", size=130)],
    69: [F("v_dockrow"), T(["\"THE LOW POINT OF", "THE ENTIRE TRIAL\""], on="low",
                            marks=[("underline", "THE ENTIRE TRIAL\"", "trial")], size=110),
         T(["\"...FOR A THOUSAND YEARS\""], on="thousand", size=110)],
    70: [F("y_dock"), T(["\"NOT A PRUSSIAN\""], on="Prussian", size=140)],
    71: [F("x_box"), T(["OCTOBER 1946:", "KALTENBRUNNER", "SENTENCED TO DEATH"], on="October", size=100)],
    # ---- 16 April ----
    72: [P("guard_cell", focus=[0.1, 0.05, 0.9, 0.95], focus_on="cell"),
         T(["16 APRIL 1946"], on="sixteenth", size=150),
         T(["NOT THE ORDER.", "THE BELIEF."], on="belief", marks=[("underline", "THE BELIEF.", "belief")], size=130)],
    73: [Bd([X(1, "GOEBBELS\nDAS REICH", 0.22, 0.38, w=0.26, rot=-2),
             X(2, "ROSENBERG", 0.48, 0.32, w=0.22, rot=1.5, on="Rosenberg"),
             X(3, "MEIN KAMPF", 0.74, 0.4, w=0.24, rot=-1, on="Mein"),
             X(4, "SS PAMPHLETS", 0.36, 0.64, w=0.26, rot=1, on="pamphlets"),
             X(5, "DER STÜRMER:\n\"TOO SUPERFICIAL\"", 0.68, 0.66, w=0.3, rot=-1.5, on="superficial")])],
    74: [T(["\"AN OLD FANATIC", "NATIONAL SOCIALIST\""], on="old", size=120),
         T(["\"JUST AS A CATHOLIC", "BELIEVES IN HIS", "CHURCH DOGMA\""], on="Catholic",
           marks=[("underline", "CHURCH DOGMA\"", "dogma")], size=104)],
    75: [T(["NOTHING NEW"], size=140),
         T(["\"...ONLY THAT I WAS TO BE", "THE ONE TO CARRY IT OUT,", "FRIGHTENED ME AT FIRST\""], on="problem", size=96)],
    76: [T(["HIS FATHER:", "\"VERY STRICT", "AND FANATICAL\""], on="father", size=110),
         T(["PUNISHED", "WITH PRAYER"], on="prayer", marks=[("circle", "WITH PRAYER", "prayer")], size=130)],
    77: [T(["\"A KIND OF HIGHER BEING", "THAT I COULD NEVER", "APPROACH\""], on="My", size=100),
         T(["1922: LEAVES", "THE CHURCH"], on="broke", size=120)],
    # ---- the number ----
    78: [T(["2,500,000"], marks=[("circle", "2,500,000", "half")], size=170),
         T(["FAR TOO HIGH"], on="far", size=150)],
    79: [T(["HÖSS'S OWN LIST:", "1,130,000"], on="list", marks=[("underline", "1,130,000", "thirty")], size=120),
         T(["\"I REGARD A TOTAL OF", "2.5 MILLION AS", "FAR TOO HIGH\""], on="regard", size=100)],
    80: [T(["AUSCHWITZ MEMORIAL:", "ABOUT 1,100,000 KILLED"], marks=[("underline", "ABOUT 1,100,000 KILLED", "point")], size=110),
         T(["ABOUT 1,000,000", "OF THEM JEWS"], on="Jews", size=120)],
    # ---- Poland ----
    81: [F("j_guards"), T(["25 MAY 1946"], on="twenty", size=150),
         M(CEU, on="Polish", spots=[(PL, "POLAND", None), (DE, "GERMANY", None)],
           pins=[(NBG, "Nuremberg", "Polish"), (WARSAW, "Warsaw", "trial")],
           routes=[([NBG, WARSAW], "stand", 1.6)])],
    82: [T(["\"COMMANDANT OF AUSCHWITZ\"", "HIS OWN LIFE STORY"], on="account", size=104)],
    83: [T(["\"STILL A", "NATIONAL SOCIALIST\""], on="National", size=130),
         T(["\"...CANNOT SIMPLY", "THROW IT AWAY.\""], on="throw", size=120)],
    84: [T(["PROFESSOR BATAWIA", "POLISH PRISON PSYCHIATRIST"], on="Batawia", size=100),
         T(["\"PROFOUNDLY SHOCKED\""], on="profoundly", marks=[("underline", "\"PROFOUNDLY SHOCKED\"", "shocked")], size=130)],
    85: [T(["HITLER: SUICIDE", "HIMMLER: SUICIDE"], size=120),
         T(["\"UNABLE TO...", "DENY WHAT HAD", "HAPPENED\""], on="unable", size=110)],
    86: [M(PLV, spots=[(PL, "POLAND", None)], pins=[(WARSAW, "Warsaw", "Warsaw")]),
         T(["11 - 29 MARCH 1947", "SUPREME NATIONAL TRIBUNAL"], on="trial", size=96),
         T(["2 APRIL 1947:", "DEATH BY HANGING"], on="second", marks=[("underline", "DEATH BY HANGING", "hanging")], size=110)],
    87: [T(["NO APPEAL"], size=150),
         M(SPL, on="Wadowice", spots=[(PL, "POLAND", None)], pins=[(WADOWICE, "Wadowice", "Wadowice"), (AUSCHWITZ, "Auschwitz", "Auschwitz")]),
         T(["\"A PRIEST\""], on="priest", size=150)],
    88: [P("cell_door", focus=[0.1, 0.0, 0.9, 1.0], focus_on="end"),
         T(["NEXT IN THIS SERIES:", "A CAMP GUARD HANGED AT 22", "THE MAN WHO ORGANISED THE TRAINS"], on="Next", size=86)],
    89: [T(["10 APRIL 1947"], on="tenth", size=150),
         T(["FATHER WŁADYSŁAW LOHN SJ"], on="Lohn", size=110),
         T(["27 JESUITS IN AUSCHWITZ", "12 DIED THERE"], on="twenty", marks=[("underline", "12 DIED THERE", "Twelve")], size=104)],
    90: [T(["CONFESSION"], on="confession", size=150),
         T(["HOLY COMMUNION"], on="Communion", size=140)],
    91: [T(["11 APRIL 1947", "LETTER TO HIS WIFE"], size=110),
         T(["\"...BASED ON COMPLETELY", "WRONG PREMISES\""], on="based", marks=[("underline", "WRONG PREMISES\"", "wrong")], size=110)],
    92: [T(["\"LEARN TO THINK AND", "JUDGE FOR YOURSELF\""], on="Learn", size=110),
         T(["\"THE BIGGEST MISTAKE", "OF MY LIFE...\""], on="biggest", marks=[("underline", "OF MY LIFE...\"", "life")], size=110)],
    93: [T(["12 APRIL 1947", "TO THE STATE PROSECUTOR"], size=104),
         T(["\"MY CONSCIENCE", "COMPELS ME...\""], on="conscience", size=120),
         T(["\"I HAVE SINNED GRAVELY", "AGAINST HUMANITY.\""], on="sinned", size=104)],
    94: [T(["\"UNSPEAKABLE SUFFERING\""], on="unspeakable", size=120),
         T(["\"MAY THE LORD GOD", "FORGIVE ONE DAY", "WHAT I HAVE DONE.\""], on="May", size=104)],
    95: [T(["WHAT IS MISSING?"], marks=[("circle", "WHAT IS MISSING?", "missing")], size=140),
         T(["HUMANITY. POLAND.", "NOT ONE WORD", "ABOUT THE JEWS."], on="humanity", marks=[("underline", "ABOUT THE JEWS.", "Jews")], size=110)],
    96: [M(SPL, spots=[(PL, "POLAND", None)], pins=[(AUSCHWITZ, "Auschwitz", "Auschwitz")],
           routes=[([WADOWICE, AUSCHWITZ], "taken", 1.4)]),
         T(["16 APRIL 1947"], on="sixteenth", size=150),
         T(["AUSCHWITZ I", "BESIDE THE OLD CREMATORIUM"], on="hanged", size=104)],
    97: [T(["\"COMPLETELY CALM", "RIGHT UP TO THE END\""], on="completely", size=120),
         T(["\"NO FINAL WISHES\""], on="final", size=130)],
    98: [T(["NUREMBERG, 1946:", "\"ENTIRELY NORMAL\""], size=110),
         T(["POLAND, 1947:", "\"THE BIGGEST MISTAKE", "OF MY LIFE\""], on="Poland", size=104)],
    99: [T(["G. M. GILBERT", "THE PSYCHOLOGY OF", "DICTATORSHIP, 1950"], size=100),
         T(["A MAN WHO NEVER", "ASKED THE QUESTION"], on="never", marks=[("underline", "ASKED THE QUESTION", "question")], size=110),
         T(["\"THAT JUST DIDN'T", "ENTER INTO IT.\""], on="That", marks=[("circle", "ENTER INTO IT.\"", "frightening")], size=130)],
}

# ---------------- archive sound (native audio, no narration) ----------------
AUD = "/home/user/footage/hoess/aud/"
SYNC = {
    # Höss's own voice, 15 April 1946 (111-ADC-5875 sound): his wife learned of the killings at the end of 1942.
    # Picture: the judges listening on the same day (111-ADC-5874).
    58: [("u75", 138.0, 176.0, "Höss in court, 15 April 1946: 'At the end of 1942 my wife's curiosity was aroused... I admitted that it was. That was my only breach of the promise I had given to the Reichsführer.'",
          "/home/user/footage/hoess/raw/U5874c.mp4", 229.0, "the judges listening, 15 April 1946")],
    # Höss's own voice over his own close-up (111-ADC-5874), 15 April 1946: the camps before the war.
    62: [("u74", 186.0, 222.9, "Höss in court, 15 April 1946: 'Until the outbreak of war in 1939, the situation in the camps... was the same as in any other prison or penitentiary in the Reich. The internees were treated severely...'")],
}
SYNC_SRC = {"u75": "/home/user/footage/hoess/raw/U5875c.mp4", "u74": "/home/user/footage/hoess/raw/U5874c.mp4"}
SKIP = set()
# English subtitles for the German archive sound (times relative to the clip start), from the official IMT transcript
SUBS = {
    "u75": [(0.3, 9.3, "At the end of 1942 my wife's curiosity was aroused by remarks made by the then Gauleiter of Upper Silesia,"),
            (9.3, 18.3, "regarding happenings in my camp."),
            (19.3, 28.6, "She asked me whether this was the truth,"),
            (28.6, 30.6, "and I admitted that it was."),
            (30.6, 38.0, "That was my only breach of the promise I had given to the Reichsführer.")],
    "u74": [(0.0, 19.9, "Until the outbreak of war in 1939, the situation in the camps regarding feeding, accommodations, and treatment of internees"),
            (20.7, 29.7, "was the same as in any other prison or penitentiary in the Reich."),
            (29.7, 36.9, "The internees were treated severely...")],
}

# subscribe calls: (beat, word for the subscribe click, word for the bell click)
CTA = [(4, "subscribe", "bell"), (88, "subscribe", "bell")]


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
        tpl.update(lines=["ARCHIVE FILM:", "U.S. NATIONAL ARCHIVES", "U.S. ARMY SIGNAL CORPS", "COPIES: U.S. HOLOCAUST MEMORIAL MUSEUM"],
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
    open(EP + "/beat_table.md", "w").write("# Beat table: What Rudolf Höss Told the Nuremberg Psychologist\n\n" + "\n".join(rows) + "\n")


if __name__ == "__main__":
    main()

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

GAP = 1.1
LEAD = 0.5
SRC = ""
DOC = "/home/user/footage/hitler/docs/"
PH = "/home/user/footage/hitler/photos/"
HOOK = int(os.environ.get("HOOK", "999"))
cursor = {k: v[1] for k, v in SEG.items()}
PROBLEMS = []

# boxes set by hand on labelled check grids (OCR cannot read these lines)
MAN = {"imt26_630": {"ADOLF HITLER": [0.0921, 0.2977, 0.2957, 0.3092], "1. Sept.1939.": [0.7634, 0.2985, 0.9055, 0.3131],
                     "ADOLF HITLER BERLIN, DEN 1. Sept.1939.": [0.0921, 0.2977, 0.9055, 0.3131],
                     "Reichsleiter Bouhler": [0.2067, 0.3519, 0.4848, 0.3638], "Dr. med. Brandt": [0.2067, 0.3788, 0.4390, 0.3908]}}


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
from seg_catalog import R1, R8, FDR, C5693, DC, GGU, FP, EN, EI, V46  # noqa: E402
# ---------------- places ----------------
DE, PL, SK, RU, US, HU, AT, IL, AR = "276", "616", "703", "643", "840", "348", "040", "376", "032"
BERLIN, BRATISLAVA, AUSCHWITZ, MOSCOW, WASH = [13.40, 52.52], [17.11, 48.15], [19.20, 50.03], [37.62, 55.75], [-77.04, 38.90]
VIENNA, PRAGUE, FRANKFURT, COLOGNE, HAMBURG = [16.37, 48.21], [14.42, 50.08], [8.68, 50.11], [6.96, 50.94], [9.99, 53.55]
LODZ, MINSK, KAUNAS, RIGA, WARSAW, KRAKOW = [19.46, 51.76], [27.56, 53.90], [23.90, 54.90], [24.10, 56.95], [21.01, 52.23], [19.94, 50.06]
BELZEC, SOBIBOR, TREBLINKA, CHELMNO, SALZBURG, BUDAPEST = [23.46, 50.37], [23.65, 51.45], [22.05, 52.63], [18.73, 52.15], [13.04, 47.80], [19.04, 47.50]
WOLF, POSEN, MUENSTER, GENEVA, KIEV, NIKOLAEV = [21.49, 54.08], [16.93, 52.41], [7.63, 51.96], [6.14, 46.20], [30.52, 50.45], [32.0, 46.97]
BUENOS, JERUSALEM = [-58.38, -34.60], [35.21, 31.77]
T4C = [([9.43, 48.39], "Grafeneck"), ([12.56, 52.41], "Brandenburg"), ([14.11, 48.28], "Hartheim"), ([13.94, 50.96], "Pirna"),
       ([11.74, 51.79], "Bernburg"), ([8.04, 50.45], "Hadamar")]
EUR = [-11, 35, 42, 62]
CEU = [3, 45, 30, 58]


def cut(name, **kw):
    d = dict(type="cutout", src=PH + name + ".png", x=0.5, y=0.5, w=0.3, rot=-1.5, pin=True)
    d.update(kw)
    return d


def ST(text, x, y, w=0.3, on=None, rot=-5, mustard=False):
    return dict(type="stamp", text=text, x=x, y=y, w=w, rot=rot, on=on, mustard=mustard)


HIT = cut("hitler42", crop=[0, 0, 1, 0.8])

# ---------------- the plan: beat id -> shots ----------------
PLAN = {
    # ======== COLD OPEN (hook) ========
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
        Bd([cut("hitler_b", w=0.36, y=0.45), ST("NO SIGNED PAGE", 0.5, 0.86, w=0.5, rot=-6, on="signature")], on="no")],
    7: [T(["DID HITLER EVER SIGN", "AN ORDER FOR", "THE HOLOCAUST?"], marks=[("highlight", "SIGN", "sign")], size=96),
        F("ga_speech", on="What"),
        T(["NO SIGNED ORDER?", "THEN WHO GAVE IT?"], on="if", marks=[("underline", "WHO GAVE IT?", "who")], size=96)],
    8: [F("r1_palace"), F("r1_indict", on="open"), F("r1_jackson", on="read"), F("en_defend", on="front")],
    9: [Bd([dict(type="type", text="THE EVIDENCE TABLE", x=0.5, y=0.2, w=0.3, rot=-1, size=60),
            X(1, "EVIDENCE\nA LAW", 0.13, 0.15, on="law", rot=2), X(2, "EVIDENCE\nA SPEECH", 0.37, 0.12, on="speech", rot=-2),
            X(3, "EVIDENCE\nA LETTER", 0.63, 0.12, on="letter", rot=1.5), X(4, "EVIDENCE\nA DIARY", 0.87, 0.15, on="diary", rot=-1),
            X(5, "EVIDENCE\nMINUTES", 0.12, 0.5, on="minutes", rot=-2.5),
            X(6, "EVIDENCE\nA CONVERSATION\nIN A CASTLE", 0.88, 0.5, w=0.24, on="conversation", rot=2),
            X(7, "EVIDENCE\nA SECRET SPEECH", 0.15, 0.84, w=0.24, on="secret", rot=1.5), X(8, "EVIDENCE\nA WILL", 0.38, 0.88, on="will", rot=-1),
            X(9, "EVIDENCE\nTWO MEN IN\nA WITNESS BOX", 0.85, 0.84, w=0.24, on="men", rot=-2),
            dict(HIT, on="Hitler's"),
            ST("CLOSEST TO A SIGNED ORDER?", 0.61, 0.93, w=0.24, mustard=True, on="closest")],
           strings=[(10, j, "Hitler's") for j in range(1, 10)])],
    10: [T(["WHAT THE FILES PROVE", "WHAT THEY DO NOT PROVE", "WHY THE PAGE IS MISSING"],
           marks=[("underline", "FILES PROVE", "prove"), ("circle", "NOT", "not"), ("highlight", "MISSING", "missing")], size=80)],

    # ======== PART 1: THE MAN WHO SIGNED ========
    11: [T(["THE THING HE DID SIGN", "openly. again and again."], marks=[("underline", "openly.", "openly")], size=84)],
    12: [T(["30 JANUARY 1933", "HITLER: CHANCELLOR"], size=96), F("p33_title", on="Within"), F("p33_gate", on="marching")],
    13: [F("r2_sa"), T(["OUT OF THE CIVIL SERVICE", "OUT OF THE UNIVERSITIES", "OUT OF THE COURTS"],
           on="civil", marks=[("underline", "CIVIL SERVICE", "civil"), ("underline", "UNIVERSITIES", "universities"), ("underline", "COURTS", "courts")], size=74),
         T(["EVERY STEP:", "A LAW OR A DECREE", "printed in the official gazette"], on="law", marks=[("highlight", "official gazette", "gazette")], size=76)],
    14: [F("r2_nbg"), Dc("1416ps", on="Only", views=((None, None), ([0.05, 0.6, 0.95, 0.98], "bottom")),
                          marks=[("highlight", "Adolf Hitler", "Adolf"), ("circle", "Frick", "Frick")])],
    15: [F("ga_march"), T(["HE SIGNED IT.", "HE PUBLISHED IT.", "HE WANTED GERMANS TO SEE IT."], on="signed",
                          marks=[("underline", "SIGNED", "signed"), ("underline", "PUBLISHED", "published"), ("circle", "SEE", "see")], size=78)],
    16: [T(["THE PEN", "STOPS MOVING."], marks=[("circle", "STOPS", "stops")], size=120)],
    17: [T(["9-10 NOVEMBER 1938"], size=110),
         T(["SYNAGOGUES BURNED", "THOUSANDS OF JEWISH MEN", "SENT TO CAMPS"], on="Synagogues", size=78),
         F("fdr_desk", on="Roosevelt")],
    18: [F("r2_goering"), T(["12 NOVEMBER 1938", "AIR MINISTRY, BERLIN"], on="meeting", size=90),
         Dc("1816ps_a", on="stenographer", marks=[("underline", "1816-PS", "eighteen")])],
    19: [Dc("1816ps_a", cont=True, marks=[("highlight", "I would not like to be a Jew in Germany", "like")])],
    20: [Dc("1816ps_b", marks=[("highlight", "showdown with the Jews", "showdown")])],
    21: [Dc("1816ps_b", cont=True, marks=[("underline", "Madagascar", "Madagascar"), ("highlight", "He has explained it all to me", "explained")])],
    22: [Bd([X(1, "GÖRING\nruns the meeting", 0.2, 0.25, on="runs", rot=-2), X(2, "HEYDRICH\ntakes the tasks", 0.5, 0.18, on="Heydrich", rot=1.5),
             X(3, "THE STENOGRAPHER\nwrites it down", 0.8, 0.25, w=0.24, on="stenographer", rot=-1),
             dict(type="type", text="A CONVERSATION WITH HITLER\nTHAT NOBODY ELSE HEARD", x=0.5, y=0.62, w=0.42, rot=-1, on="authority", pin=True),
             ST("REPEATS UNTIL 1945", 0.5, 0.88, w=0.36, on="repeat")],
            strings=[(3, 0, "conversation"), (3, 1, "conversation"), (3, 2, "conversation")])],
    23: [T(["EVIDENCE NO. 1", "A SPEECH"], marks=[("circle", "A SPEECH", "speech")], size=110), F("r2_rally2", on="Hitler")],
    24: [T(["30 JANUARY 1939", "six years in power"], size=96), F("r2_reich2", on="Hitler")],
    25: [Dc("3418ps", views=((None, None), ("destruction of the Jewish race in Europe", "prophecy")),
            marks=[("highlight", "destruction of the Jewish race in Europe", "destruction")])],
    26: [T(["NOT AN ORDER.", "A THREAT", "WITH A CONDITION."], marks=[("circle", "NOT", "not"), ("underline", "CONDITION.", "condition")], size=96),
         T(["IF: WORLD WAR", "THEN: DESTRUCTION"], on="If", marks=[("highlight", "WORLD WAR", "world")], size=100)],
    27: [F("ggu_rally"), T(["REPEATED IN PUBLIC", "AT LEAST 6 TIMES"], on="came", size=96),
         T(["\"WORLD WAR\"", "= THE TRIGGER"], on="Keep", marks=[("circle", "TRIGGER", "trigger")], size=110)],
    28: [T(["A PLAN?", "OR A THREAT THAT", "BECAME A PLAN?"], marks=[("underline", "BECAME", "later")], size=96),
         T(["ONE PAPER, ONE DAY?", "OR SOMETHING ELSE?"], on="single", marks=[("circle", "ELSE?", "else")], size=96)],
    29: [T(["1 SEPTEMBER 1939", "WAR"], marks=[("underline", "WAR", "war")], size=120)],

    # ======== PART 2: THE ORDER HE DID SIGN ========
    30: [T(["EVIDENCE NO. 2", "THE ORDER HE DID SIGN"], size=96),
         Dc("imt26_630", on="single", views=((None, None), ("ADOLF HITLER BERLIN, DEN 1. Sept.1939.", "dated")),
            marks=[("circle", "ADOLF HITLER", "letterhead"), ("underline", "1. Sept.1939.", "first")])],
    31: [Dc("imt26_630", cont=True, views=(("Gnadentod", None),),
            marks=[("underline", "Reichsleiter Bouhler", "Bouhler"), ("underline", "Dr. med. Brandt", "Brandt"), ("highlight", "Gnadentod", "mercy")]),
         T(["\"GNADENTOD\"", "= \"MERCY DEATH\""], on="patients", size=110)],
    32: [T(["IN PLAIN WORDS:", "THE KILLING OF", "DISABLED PEOPLE"], marks=[("underline", "DISABLED PEOPLE", "disabled")], size=96),
         T(["hospitals. asylums.", "adults. children."], on="Patients", size=96)],
    33: [T(["\"T4\"", "TIERGARTENSTRASSE 4", "BERLIN"], marks=[("circle", "4", "four")], size=96),
         M([5, 46, 17, 55], on="buses", spots=[(DE, "", None)], pins=[(ll, n, "six") for ll, n in T4C]),
         N("70,000+", "MURDERED BY AUGUST 1941", on="seventy")],
    34: [T(["CLUE 1: THE DATE"], size=110),
         T(["WRITTEN: OCTOBER 1939", "DATED: 1 SEPTEMBER 1939"], on="written",
           marks=[("circle", "OCTOBER", "October"), ("underline", "1 SEPTEMBER 1939", "dated")], size=90)],
    35: [T(["A NOTE BY HAND:", "\"Given to me by Bouhler", "on 27 August 1940\"", "- Dr. Gürtner"], marks=[("underline", "27 August 1940\"", "twenty")], size=80),
         T(["FRANZ GÜRTNER", "MINISTER OF JUSTICE"], on="Franz", size=96),
         T(["SHOWN THE ORDER:", "ALMOST A YEAR LATER"], on="almost", marks=[("circle", "A YEAR", "year")], size=90)],
    36: [T(["NEVER PUBLISHED.", "NOT A LAW.", "NOT IN THE GAZETTE."], marks=[("underline", "NEVER PUBLISHED.", "published")], size=96),
         T(["ON PAPER:", "TO PROTECT THE DOCTORS"], on="paper", marks=[("circle", "PROTECT", "protect")], size=96)],
    37: [Dc("615ps", marks=[("highlight", "Limburg", "Limburg")]),
         T(["\"...to prevent further", "transgressions of the", "Fifth Commandment of God\""], on="begs", size=84),
         T(["THOU SHALT NOT KILL"], on="Thou", size=110)],
    38: [T(["SUDDEN DEATHS.", "STRANGE CAUSES."], size=100),
         M([3, 47, 16, 55], on="Münster", spots=[(DE, "", None)], pins=[(MUENSTER, "Münster", "Münster")]),
         T(["AUGUST 1941", "BISHOP VON GALEN", "DENOUNCES THE KILLINGS"], on="denounced", size=86)],
    39: [T(["AUGUST 1941", "THE GASSING STOPS", "IN THE SIX CENTRES"], size=86),
         T(["THE KILLING", "DID NOT END"], on="did", marks=[("underline", "DID NOT END", "end")], size=110)],
    40: [Bd([dict(type="type", text="A SIGNED ORDER", x=0.5, y=0.42, w=0.34, rot=-1, pin=True),
             X(1, "COPIED", 0.15, 0.18, w=0.16, on="copied", rot=-3), X(2, "SHOWN TO\nA JUDGE", 0.5, 0.12, w=0.18, on="judge", rot=2),
             X(3, "READ BY\nA BISHOP", 0.85, 0.18, w=0.18, on="bishop", rot=-2),
             ST("A SIGNATURE IS A RISK", 0.5, 0.68, w=0.44, on="risk"),
             X(5, "T4 STAFF:\nA NEW JOB", 0.2, 0.86, w=0.2, on="job", rot=2),
             ST("THE GAS CHAMBERS", 0.72, 0.88, w=0.34, mustard=True, on="gas")],
            strings=[(0, 1, "copied"), (0, 2, "judge"), (0, 3, "bishop")])],

    # ======== PART 3: EAST ========
    41: [M(EUR, spots=[(RU, "SOVIET UNION", "Soviet")]),
         T(["NOT A GAS CHAMBER.", "RIFLES.", "SUMMER 1941."], on="rifles", marks=[("circle", "RIFLES.", "rifles")], size=96)],
    42: [M([12, 48, 26, 56], spots=[(PL, "POLAND", None)], pins=[(WARSAW, "Warsaw", "Poland")]),
         N("3,000,000+", "JEWS IN POLAND", on="three"),
         T(["BEHIND THE ARMY:", "SECURITY POLICE", "TASK FORCES"], on="Behind", size=86)],
    43: [Dc("3363ps", marks=[("underline", "Jewish problem in the occupied zone", "Subject"), ("highlight", "strictly secret", "secret")])],
    44: [Dc("3363ps", cont=True, marks=[("underline", "ultimate goal", "ultimate"), ("circle", "railroad", "railway")])],
    45: [T(["THE ULTIMATE GOAL:", "?"], marks=[("circle", "?", "say")], size=120),
         T(["NO NAME.", "EVEN IN A SECRET LETTER."], on="secret", marks=[("underline", "NO NAME.", "name")], size=96)],
    46: [M([14, 48, 26, 55.5], spots=[(PL, "", None)], pins=[(WARSAW, "Warsaw", "Warsaw"), (LODZ, "Lodz", "Lodz", -1)]),
         T(["WALLED IN.", "STARVED.", "FORCED TO WORK."], on="walled", size=100),
         T(["HUNDREDS OF THOUSANDS DEAD", "BEFORE ANY DEATH CAMP"], on="Hundreds", size=84)],
    47: [F("ru_ranks"), N("3,000,000+", "SOLDIERS", on="three"),
         M([14, 43, 40, 61], on="Behind", spots=[(RU, "", None)], pins=[(RIGA, "A", "four"), (MINSK, "B", "four"), (KIEV, "C", "four"), (NIKOLAEV, "D", "four")]),
         T(["EINSATZGRUPPEN", "\"TASK FORCES\""], on="Einsatzgruppen", marks=[("underline", "EINSATZGRUPPEN", "Task")], size=100)],
    48: [T(["OTTO OHLENDORF", "EINSATZGRUPPE D"], marks=[("underline", "EINSATZGRUPPE D", "south")], size=96),
         F("c_ohl", on="took"),
         T(["COL. JOHN AMEN", "U.S. PROSECUTOR"], on="American", size=96)],
    49: [Dc("imt4_316", marks=[("highlight", "orally instructed", "orally")])],
    50: [Dc("imt4_316", cont=True, marks=[("highlight", "were to be liquidated", "liquidated"), ("underline", "do you mean killed", "killed")])],
    51: [F("r8_court2"), T(["\"ORALLY INSTRUCTED\""], on="Remember", marks=[("underline", "INSTRUCTED\"", "Remember")], size=110),
         T(["THEY LIED ABOUT", "ALMOST EVERYTHING.", "THEY AGREED ON THIS."], on="lie", marks=[("circle", "AGREED", "agreed")], size=90)],
    52: [T(["MAY 1941", "SOVIET COMMISSARS:", "SHOOT THEM"], size=96),
         Dc("884ps", on="draft", marks=[("highlight", "a decision of the Fuehrer is required", "decision")])],
    53: [Bd([X(1, "1. HITLER DECIDES", 0.3, 0.3, w=0.3, on="decisions", rot=-2), X(2, "2. OTHERS SIGN", 0.7, 0.3, w=0.28, on="signed", rot=2),
             ST("SKIPPED", 0.7, 0.33, w=0.24, on="skipped", rot=-12),
             dict(type="type", text="THE WORDS STAYED SPOKEN", x=0.5, y=0.75, w=0.5, rot=-1, on="spoken", pin=True)],
            strings=[(0, 1, "normal")])],
    54: [F("r6_court2"), T(["OHLENDORF:", "THE ORDERS CAME", "FROM HIMMLER"], on="instructions", size=96),
         T(["HIMMLER:", "HITLER TOLD", "THE GENERALS"], on="Hitler", size=96)],
    55: [N("90,000", "KILLED BY HIS UNIT IN ONE YEAR"), T(["OHLENDORF", "HANGED 1951"], on="hanged", size=110),
         T(["1,000,000+", "JEWS SHOT IN THE EAST"], on="million", size=110)],
    56: [Dc("twc4", marks=[("highlight", "about which so much has been said here", "about"), ("circle", "No", "No")])],
    57: [T(["THEY DID NOT DENY", "THE ORDER."], marks=[("underline", "DID NOT DENY", "deny")], size=100),
         T(["THEY BUILT THEIR", "DEFENCE ON IT."], on="built", size=100),
         T(["COPIES ON THE TABLE: 0"], on="copy", marks=[("circle", "0", "none")], size=96)],
    58: [F("r6_files"), T(["THE KILLING: SECRET", "THE COUNTING: NOT"], on="killing", marks=[("underline", "NOT", "not")], size=100)],
    59: [T(["WALTER STAHLECKER", "EINSATZGRUPPE A, BALTIC"], size=90),
         Dc("2273ps", on="stamped", marks=[("highlight", "in accordance with the basic orders", "accordance")])],
    60: [Dc("2273ps", cont=True, marks=[("circle", "229,052", "two"), ("underline", "Estonia", "Estonia")])],
    61: [T(["\"IN ACCORDANCE WITH", "THE BASIC ORDERS\""], size=96),
         T(["WHAT ORDERS?", "BERLIN ALREADY KNEW."], on="explain", marks=[("underline", "ALREADY KNEW.", "knew")], size=96)],
    62: [T(["EVIDENCE NO. 3"], size=130),
         T(["THE CLOSEST THING", "TO A SIGNED ORDER"], on="closest", marks=[("highlight", "SIGNED ORDER", "signed")], size=100)],
    63: [Dc("710ps_a", marks=[("circle", "Heydrich", "Heydrich")])],
    64: [Dc("710ps_b", marks=[("highlight", "complete solution of the Jewish question", "complete")])],
    65: [Dc("710ps_b", cont=True, marks=[("underline", "overall plan", "overall"), ("circle", "GOERING", "bottom")])],
    66: [T(["\"KILL\": 0", "\"HITLER\": 0"], marks=[("circle", "0", "kill")], size=120),
         T(["preparations.", "organisational matters.", "a solution."], on="Preparations", size=96),
         M(EUR, on="covers", spots=[(DE, "", "Europe"), (PL, "", "Europe"), ("250", "", "Europe"), ("528", "", "Europe"), ("056", "", "Europe"), ("203", "", "Europe")])],
    67: [F("r8_court"), T(["JACKSON: \"That document is signed", "by you, is it not?\"", "GÖRING: \"That is correct.\""], on="Jackson",
           marks=[("underline", "correct.\"", "correct")], size=80)],
    68: [Dc("imt9_519", marks=[("highlight", "a total solution", "total")])],
    69: [F("r8_court2"), T(["TOTAL.", "NOT FINAL."], on="Total", marks=[("circle", "FINAL.", "final")], size=130)],
    70: [F("r6_court"), T(["\"OVERALL PLAN\"", "GÖRING: A FAIR TRANSLATION"], on="overall", marks=[("underline", "FAIR", "fair")], size=86)],
    71: [T(["SIGNED: GÖRING", "NOT HITLER"], marks=[("circle", "NOT", "not")], size=110),
         T(["THE TRAIL", "GOES COLD?"], on="trail", size=120)],
    72: [T(["GÖRING ALONE?", "NO."], size=120), 
         T(["AUTUMN 1941:", "THEY START", "WRITING THINGS DOWN"], on="autumn", marks=[("underline", "WRITING", "writing")], size=90)],
    73: [Bd([X(1, "1933-35\nA LAW, SIGNED BY HITLER", 0.17, 0.15, w=0.24, on="law", rot=-2),
             X(2, "1938\nGÖRING SPEAKS FOR HITLER", 0.5, 0.11, w=0.26, on="meeting", rot=1),
             X(3, "1939\nA PROPHECY", 0.83, 0.15, w=0.2, on="prophecy", rot=2),
             X(4, "1939\nKILLING ORDER, SIGNED", 0.17, 0.85, w=0.24, on="killing", rot=1.5),
             X(5, "1941\nORAL INSTRUCTIONS", 0.5, 0.89, w=0.22, on="Oral", rot=-1.5),
             X(6, "1941\nGÖRING'S LETTER", 0.83, 0.85, w=0.22, on="letter", rot=-2),
             cut("hitler_c", w=0.24, y=0.5, on="direction"),
             ST("SIGNATURE AT THE TOP: NONE", 0.74, 0.5, w=0.3, on="signature", rot=-8)],
            strings=[(6, j, "direction") for j in range(6)])],

    # ======== PART 4: AUTUMN 1941 ========
    74: [M([4, 45, 30, 59], pins=[(BERLIN, "Berlin", "Berlin"), (VIENNA, "Vienna", "Vienna"), (PRAGUE, "Prague", "Prague"),
                                  (FRANKFURT, "Frankfurt", "Frankfurt"), (COLOGNE, "Cologne", "Cologne"), (HAMBURG, "Hamburg", "Hamburg"),
                                  (LODZ, "Lodz", "Lodz"), (MINSK, "Minsk", "Minsk"), (KAUNAS, "Kaunas", "Kaunas"), (RIGA, "Riga", "Riga")],
           routes=[([BERLIN, RIGA], "went", 1.3), ([PRAGUE, LODZ], "went", 1.3), ([VIENNA, MINSK], "went", 1.3), ([HAMBURG, KAUNAS], "went", 1.3)])],
    75: [T(["SOME TRAINS: THE GHETTO", "OTHERS: SHOT"], marks=[("underline", "SHOT", "shot")], size=90),
         T(["WHAT DID", "BERLIN WANT?"], on="Local", size=120)],
    76: [M([12, 51, 26, 57.5], pins=[(WOLF, "Hitler's HQ, East Prussia", "East"), (BERLIN, "Berlin", "Heydrich")]),
         T(["HIMMLER'S PHONE LOG", "30 NOV 1941, 13:30"], on="log", size=90),
         T(["\"Jewish transport from Berlin.", "No liquidation.\""], on="note", marks=[("underline", "No liquidation.\"", "No")], size=84)],
    77: [T(["FOUND IN HIMMLER'S PAPERS"], size=96),
         T(["DAVID IRVING'S CLAIM:", "HITLER PROTECTED THE JEWS"], on="Irving", size=86)],
    78: [M([20, 54.5, 27, 58.5], pins=[(RIGA, "Riga", "Riga")]),
         N("~1,000", "BERLIN JEWS SHOT AT DAWN", on="thousand"),
         T(["THE CALL CAME FROM", "HITLER'S HEADQUARTERS"], on="historians", marks=[("underline", "HITLER'S HEADQUARTERS", "headquarters")], size=86)],
    79: [T(["DECEMBER 1941"], size=120), F("bn_pearl", on="Japan"), F("bn_head", on="eleventh"),
         T(["NOW:", "A WORLD WAR"], on="truly", marks=[("underline", "A WORLD WAR", "world")], size=120)],
    80: [F("ga_parade"), F("ga_title", on="newsreels")],
    81: [T(["THE PROPHECY:", "IF WORLD WAR..."], size=110),
         T(["12 DECEMBER 1941", "HITLER'S PRIVATE ROOMS", "REICH CHANCELLERY"], on="twelfth", size=86), F("r2_chanc", on="private"),
         T(["MINUTES: NONE", "A DIARY: YES"], on="minutes", marks=[("circle", "DIARY", "diary")], size=100)],
    82: [T(["GOEBBELS' DIARY, 13 DEC 1941", "\"...the Führer is determined", "to make a clean sweep of it.\"", "(as translated by historians)"],
           marks=[("underline", "clean sweep", "sweep")], size=72),
         T(["\"The world war is here.", "The annihilation of the Jews", "must be the necessary consequence.\""], on="world",
           marks=[("highlight", "annihilation of the Jews", "annihilation")], size=72)],
    83: [T(["1998: CHRISTIAN GERLACH", "THE MOMENT OF DECISION?"], on="Gerlach", size=86),
         T(["PETER LONGERICH:", "ONE STEP IN A PROCESS"], on="Longerich", size=86),
         T(["WHAT THE WORDS MEANT:", "NOT IN DOUBT"], on="almost", marks=[("underline", "NOT IN DOUBT", "doubts")], size=90)],
    84: [M([12, 47, 26, 55], spots=[(PL, "", None)], pins=[(KRAKOW, "Kraków", "Kraków"), (BERLIN, "Berlin", "Berlin")]),
         T(["HANS FRANK", "GOVERNOR GENERAL", "16 DECEMBER 1941"], on="Frank", size=86)],
    85: [Dc("2233ps_a", marks=[("highlight", "what we were told in Berlin", "told"), ("underline", "liquidate them yourself", "liquidate")])],
    86: [Dc("2233ps_a", cont=True, marks=[("highlight", "We must annihilate the Jews", "annihilate")])],
    87: [T(["NOT ORDERED.", "NOT SIGNED.", "TOLD."], marks=[("circle", "TOLD.", "Told")], size=110),
         T(["FRANK HAD JUST BEEN", "IN BERLIN"], on="Frank", size=100)],
    88: [T(["18 DECEMBER 1941", "HIMMLER'S APPOINTMENT BOOK", "(published 1999)"], size=86),
         T(["\"Judenfrage |", "als Partisanen auszurotten\""], on="handwriting", size=96),
         T(["\"Jewish question |", "to be exterminated as partisans\""], on="Jewish", marks=[("underline", "exterminated", "exterminated")], size=86)],
    89: [T(["30 JAN 1939: THE PROPHECY", "12 DEC 1941: TO PARTY LEADERS", "16 DEC 1941: FRANK, KRAKÓW", "18 DEC 1941: HIMMLER'S NOTE"],
           marks=[("underline", "PARTY LEADERS", "party"), ("underline", "FRANK,", "Frank"), ("underline", "HIMMLER'S NOTE", "eighteenth")], size=70),
         T(["NONE OF THEM IS AN ORDER.", "TOGETHER: ONE ROOM."], on="None", marks=[("circle", "ONE ROOM.", "room")], size=86)],
    90: [Bd([X(1, "12 DEC 1941\nHITLER TO THE\nPARTY LEADERS", 0.18, 0.22, w=0.24, rot=-2),
             X(2, "16 DEC 1941\nFRANK:\n\"TOLD IN BERLIN\"", 0.5, 0.18, w=0.24, rot=1.5),
             X(3, "18 DEC 1941\nHIMMLER:\n\"TO BE EXTERMINATED\"", 0.82, 0.22, w=0.26, rot=-1),
             ST("NEXT: THE MOST FAMOUS DOCUMENT", 0.5, 0.62, w=0.56, on="famous", rot=-4),
             ST("IT DOES NOT SAY WHAT YOU THINK", 0.5, 0.84, w=0.5, mustard=True, on="think", rot=3)],
            strings=[(0, 1, "slow"), (1, 2, "slow")])],

    # ======== PART 5: WANNSEE ========
    91: [T(["20 JANUARY 1942", "AM GROSSEN WANNSEE 56-58", "BERLIN"], size=86),
         T(["15 MEN", "HEYDRICH IN THE CHAIR", "EICHMANN TAKES THE NOTES"], on="Fifteen", marks=[("underline", "EICHMANN", "Eichmann")], size=86)],
    92: [Dc("wannsee_a", marks=[("highlight", "30 copies", "thirty"), ("circle", "16th copy", "sixteen")])],
    93: [N("11,000,000", "JEWS, COUNTED COUNTRY BY COUNTRY", on="eleven")],
    94: [Dc("wannsee_c", marks=[("highlight", "natural diminution", "natural"), ("underline", "treated accordingly", "treated"), ("circle", "germ cell", "germ")])],
    95: [T(["\"TREATED ACCORDINGLY\""], marks=[("underline", "ACCORDINGLY\"", "accordingly")], size=110),
         T(["MURDER,", "AS AN OFFICE WRITES IT"], on="murder", size=100)],
    96: [M([14, 48.5, 26, 55], spots=[(PL, "", None)], pins=[(BELZEC, "Belzec", "Belzec"), (SOBIBOR, "Sobibor", "Sobibor"), (TREBLINKA, "Treblinka", "Treblinka")]),
         T(["NO FACTORIES.", "ALMOST NO BARRACKS."], on="factories", size=100),
         T(["MURDERED", "WITHIN HOURS"], on="hours", size=120)],
    97: [T(["EVIDENCE NO. 2", "COMES BACK"], size=110),
         T(["T4 STAFF", "→ BELZEC, SOBIBOR, TREBLINKA"], on="men", size=84),
         T(["SAME STAFF.", "SAME METHOD: GAS."], on="same", marks=[("underline", "GAS.", "gas")], size=100)],
    98: [T(["GOEBBELS' DIARY", "27 MARCH 1942", "(English edition, 1948)"], size=86),
         T(["\"The procedure is a pretty", "barbaric one and not to be", "described here more definitely.\""], on="procedure", size=78),
         T(["\"Not much will remain", "of the Jews.\""], on="Not", marks=[("underline", "Not much will remain", "remain")], size=96)],
    99: [T(["\"...the prophecy which the Führer", "made about them... is beginning", "to come true in a most", "terrible manner.\""], size=74),
         T(["\"...the Führer is the undismayed", "champion and spokesman", "of a radical solution.\""], on="champion", marks=[("highlight", "radical solution.\"", "radical")], size=74)],
    100: [T(["\"NOT TO BE DESCRIBED", "HERE MORE DEFINITELY\""], size=100),
          T(["BUT HE WROTE DOWN", "WHO STOOD BEHIND IT"], on="wrote", marks=[("circle", "WHO", "who")], size=96)],
    101: [M([-5, 40, 25, 56], pins=[(GENEVA, "Switzerland", "Switzerland")], spots=[("756", "", "Switzerland")]),
          T(["AUGUST 1942:", "A WARNING:", "A PLAN TO MURDER ALL THE JEWS"], on="August", size=80),
          T(["DECEMBER 1942:", "11 ALLIED GOVERNMENTS"], on="December", size=96)],
    102: [T(["\"...Hitler's oft repeated", "intention to exterminate", "the Jewish people in Europe\"", "- Allied declaration, Dec 1942"],
            marks=[("underline", "\"...Hitler's", "Hitler's")], size=78),
          T(["CAPTURED DOCUMENTS: NONE", "THE NAME: HITLER"], on="without", marks=[("circle", "HITLER", "named")], size=86)],
    103: [T(["WHAT PEOPLE GET WRONG", "ABOUT WANNSEE"], size=96),
          T(["THE DECISION WAS NOT", "TAKEN IN THE VILLA"], on="decision", marks=[("circle", "NOT", "not")], size=96),
          M([14, 49, 24, 54.5], on="Chelmno", spots=[(PL, "", None)], pins=[(CHELMNO, "Chelmno", "Chelmno")]),
          T(["TO ORGANISE.", "TO SHARE THE RESPONSIBILITY."], on="organise", size=86)],
    104: [Dc("wannsee_b", views=(("authorization by the Fuehrer", None),),
             marks=[("underline", "evacuation of the Jews to the East", "evacuation"), ("highlight", "authorization by the Fuehrer", "authorization")])],
    105: [dict(kind="match", on=None, word_h=120, hold=0.55,
               frames=[dict(src=DOC + p + ".png", box=B(p, w)) for p, w in [("m1", "Fuehrer"), ("m2", "Fuehrer"), ("m3", "Fuehrer"), ("m4", "Fuehrer")]])],
    106: [T(["THE MAN WHO SIGNS NOTHING", "IS EVERYWHERE", "IN THE PAPERWORK"], marks=[("underline", "EVERYWHERE", "everywhere")], size=90),
          F("r6_files2", on="name")],
    107: [F("c_court16"), T(["HANS LAMMERS", "HEAD OF THE REICH CHANCELLERY"], on="Lammers", size=86),
          T(["\"No comments.\""], on="comments", size=120)],
    108: [T(["EVEN HITLER'S OWN CHANCELLERY:", "A MATTER FOR HITLER"], marks=[("underline", "A MATTER FOR HITLER", "belonged")], size=80)],
    109: [T(["RUDOLF HÖSS", "COMMANDANT OF AUSCHWITZ"], size=96), F("r6_court", on="fifteenth"),
          T(["15 APRIL 1946", "A DEFENCE WITNESS"], on="defence", size=96)],
    110: [Dc("imt11_hoess", marks=[("highlight", "the order for a final solution", "Führer")])],
    111: [Dc("imt11_secret", marks=[("underline", "secret Reich matter", "secret"), ("highlight", "upon his life", "upon")])],
    112: [T(["HÖSS'S DATES:", "SOMETIMES WRONG"], marks=[("circle", "WRONG", "wrong")], size=100),
          T(["THE SOURCE:", "HIMMLER, FROM HITLER"], on="source", marks=[("underline", "FROM HITLER", "Hitler")], size=100)],
    113: [T(["BACK TO", "THE SAFE"], marks=[("circle", "SAFE", "safe")], size=140)],
    114: [F("r6_court2"), T(["WISLICENY AT NUREMBERG:", "\"The Führer had ordered", "the final solution of", "the Jewish question\""],
            on="gist", marks=[("highlight", "Führer had ordered", "Führer")], size=80),
          T(["JEWS ABLE TO WORK:", "SPARED FOR THE TIME BEING"], on="able", size=86)],
    115: [Dc("imt4_359", marks=[("underline", "April 1942", "April"), ("circle", "By Himmler personally", "Himmler"),
                                ("highlight", "biological annihilation", "biological")])],
    116: [T(["A WITNESS WHO HELD", "THE DOCUMENT"], size=100), T(["WISLICENY", "HANGED 1948"], on="hanged", size=110),
          T(["DESTROYED?", "OR NEVER WRITTEN?"], on="Either", size=110)],
    117: [Bd([X(1, "DEC 1941\nTHE PROPHECY\n\"FULFILLED\"", 0.17, 0.17, w=0.22, on="party", rot=-2),
              X(2, "FRANK\n\"TOLD IN BERLIN\"", 0.5, 0.12, w=0.22, on="Frank", rot=1),
              X(3, "HIMMLER\n\"TO BE\nEXTERMINATED\"", 0.83, 0.17, w=0.2, on="writes", rot=2),
              X(4, "WANNSEE\n\"AUTHORIZATION\nBY THE FÜHRER\"", 0.2, 0.82, w=0.24, on="Wannsee", rot=1.5),
              X(5, "HÖSS + WISLICENY\n\"THE FÜHRER'S\nORDER\"", 0.8, 0.82, w=0.26, on="Höss", rot=-1.5),
              dict(type="type", text="?", x=0.5, y=0.5, w=0.1, rot=0, on="same", pin=True, size=120),
              ST("VANISHED", 0.5, 0.75, w=0.26, on="vanished", rot=-7)],
             strings=[(5, j, "same") for j in range(5)])],
    118: [T(["ONE MORE WITNESS"], size=120), F("ei_calm", on="man")],
    119: [T(["FROM HITLER'S", "OWN MOUTH"], marks=[("underline", "OWN MOUTH", "mouth")], size=120),
          T(["A PRIVATE CONVERSATION", "WRITTEN DOWN BY", "HIS INTERPRETER"], on="private", size=90)],

    # ======== PART 6: KLESSHEIM, POSEN ========
    120: [M([8, 44, 24, 52], spots=[(HU, "HUNGARY", "Hungary")], pins=[(SALZBURG, "Klessheim", "Klessheim"), (BUDAPEST, "Budapest", "Horthy")]),
          N("700,000+", "JEWS IN HUNGARY", on="hundred")],
    121: [T(["INTERPRETER: PAUL SCHMIDT", "17 APRIL 1943"], size=86), Dc("d736_a", on="secret", marks=[("underline", "D-736", "seven")])],
    122: [Dc("d736_a", cont=True, marks=[("highlight", "exterminated or taken to concentration camps", "exterminated")])],
    123: [Dc("d736_a", cont=True, marks=[("highlight", "they were shot", "shot")])],
    124: [Dc("d736_a", cont=True, marks=[("highlight", "tuberculosis bacillae", "tuberculosis")])],
    125: [T(["A GOVERNMENT RECORD", "MADE AT THE TIME"], size=100),
          T(["NOT AN ORDER.", "A BOAST."], on="order", marks=[("circle", "BOAST.", "boast")], size=120)],
    126: [M([14, 45.5, 24, 52], spots=[(HU, "", None)], pins=[(BUDAPEST, "Budapest", "occupied"), (AUSCHWITZ, "Auschwitz", "Auschwitz")],
            routes=[([BUDAPEST, [19.0, 48.8], AUSCHWITZ], "deported", 1.5)]),
          N("430,000", "HUNGARIAN JEWS DEPORTED", on="thirty")],
    127: [M([12, 49, 22, 55], pins=[(POSEN, "Posen", "Posen")]),
          T(["4 OCTOBER 1943", "POSEN", "SS GENERALS"], on="fourth", size=96),
          T(["RECORDED.", "FOUND AFTER THE WAR."], on="recorded", size=100)],
    128: [Dc("1919ps_a", marks=[("highlight", "we will never speak of it publicly", "never")])],
    129: [Dc("1919ps_a", cont=True, marks=[("highlight", "the extermination of the Jewish race", "extermination")])],
    130: [Dc("1919ps_a", cont=True, marks=[("highlight", "which has never been written", "never")])],
    131: [T(["\"NEVER TO BE WRITTEN\""], marks=[("underline", "WRITTEN\"", "written")], size=110),
          T(["TYPED UP.", "SURVIVED.", "READ OUT AT NUREMBERG."], on="typed", size=96), F("r8_court2", on="Nuremberg")],
    132: [T(["WHERE IS THE", "SIGNED ORDER?"], size=110),
          T(["THE CODE:", "final solution. evacuation.", "special treatment. treated accordingly."], on="coded", size=74),
          T(["BY MOUTH."], on="mouth", size=140)],
    133: [Bd([X(1, "HITLER", 0.5, 0.1, w=0.16, rot=-1), X(2, "HIMMLER", 0.5, 0.33, w=0.18, on="chain", rot=1),
              X(3, "HEYDRICH", 0.5, 0.56, w=0.18, on="board", rot=-1.5), X(4, "EICHMANN", 0.5, 0.79, w=0.18, on="notice", rot=1),
              X(5, "OHLENDORF", 0.16, 0.3, w=0.18, on="Ohlendorf", rot=-2), X(6, "HÖSS", 0.84, 0.3, w=0.14, on="Höss", rot=2),
              X(7, "FRANK\n\"BERLIN\"", 0.16, 0.7, w=0.16, on="Frank", rot=1.5), X(8, "WANNSEE\nMINUTES", 0.84, 0.7, w=0.18, on="minutes", rot=-2),
              ST("NOBODY POINTS ANYWHERE ELSE", 0.5, 0.94, w=0.5, on="Nobody", rot=-3)],
             strings=[(1, 0, "Himmler"), (2, 1, "letter"), (3, 2, "letter"), (4, 1, "Ohlendorf"), (5, 1, "Höss"), (6, 0, "Frank"), (7, 0, "minutes")])],

    # ======== PART 7: THE LAST SIGNATURE ========
    134: [T(["ONE MORE SIGNATURE:", "THE LAST ONE"], marks=[("underline", "THE LAST ONE", "last")], size=110)],
    135: [F("ggu_ruins"), T(["29 APRIL 1945", "THE BUNKER", "4 A.M."], on="bunker", size=110)],
    136: [Dc("3569ps_a", marks=[("highlight", "International Jewry and its helpers", "International")])],
    137: [Dc("3569ps_a", cont=True, marks=[("highlight", "even if by more humane means", "humane")])],
    138: [T(["\"EVEN IF BY", "MORE HUMANE MEANS\""], size=110),
          T(["HIS SIGNATURE.", "THE DAY BEFORE HIS DEATH."], on="signature", marks=[("underline", "HIS SIGNATURE.", "credit")], size=90)],
    139: [T(["30 APRIL 1945"], size=130), F("ggu_title", on="week")],
    140: [F("en_gate"), T(["NOVEMBER 1945", "NUREMBERG"], on="trial", size=110), F("en_jackson", on="Jackson")],
    141: [F("fp_ruins"), F("en_court", on="Twenty"), F("v_dock", on="military"), F("dc_press", on="first")],
    142: [F("r6_reader"), T(["A SIGNED ORDER: NO", "THE PAPERWORK: YES"], on="did", marks=[("circle", "NO", "need")], size=100),
          F("dc_dock", on="paperwork")],
    143: [T(["18 APRIL 1946", "HANS FRANK TAKES THE STAND"], size=90), F("r8_court", on="same"),
          T(["\"Did you ever participate", "in the annihilation of Jews?\""], on="lawyer", size=86)],
    144: [Dc("imt12_frank", marks=[("highlight", "I say yes", "say")])],
    145: [Dc("imt12_frank", cont=True, marks=[("highlight", "if Adolf Hitler personally has laid that dreadful responsibility on his people", "Adolf"),
                                           ("underline", "A thousand years will pass", "thousand")])],
    146: [T(["FRANK", "HANGED OCTOBER 1946"], on="hanged", size=110),
          T(["NOT HIMMLER.", "NOT HEYDRICH.", "ADOLF HITLER, PERSONALLY."], on="Not", marks=[("underline", "ADOLF HITLER, PERSONALLY.", "personally")], size=90)],
    147: [Dc("judgment", marks=[("highlight", "put in charge of this program by Hitler", "put")])],
    148: [T(["NO SIGNED ORDER.", "THEY WROTE IT ANYWAY."], marks=[("underline", "ANYWAY.", "anyway")], size=100),
          F("v_def2", on="Twelve")],
    149: [T(["NOT IN THE DOCK:", "ADOLF EICHMANN"], size=110),
          M([-80, -42, 50, 45], on="Argentina", pins=[(BUENOS, "Buenos Aires", "Argentina"), (JERUSALEM, "Jerusalem", "Jerusalem")],
            routes=[([BUENOS, [-20, 0], JERUSALEM], "flew", 1.6)])],
    150: [T(["APRIL 1961", "JERUSALEM"], size=120), F("ei_judges", on="world")],
    151: [T(["CAPT. AVNER LESS", "ISRAELI POLICE"], on="Less", size=96),
          T(["A WRITTEN ORDER FROM HITLER:", "NEVER SEEN"], on="never", marks=[("underline", "NEVER SEEN", "written")], size=86)],
    152: [T(["HEYDRICH TO EICHMANN, 1941", "(as Eichmann told it to Less)"], size=86),
          T(["\"The Führer has ordered", "the physical extermination", "of the Jews.\""], on="told", marks=[("highlight", "physical extermination", "physical")], size=90)],
    153: [T(["BY WORD OF MOUTH:", "HITLER → HIMMLER", "→ HEYDRICH"], size=96), T(["EICHMANN", "HANGED 1962"], on="hanged", size=110)],

    # ======== PART 8: THE WEAPON ========
    154: [F("v_def3"), T(["1977:", "THE QUESTION AS A WEAPON"], on="1977", size=96)],
    155: [T(["DAVID IRVING", "\"HITLER'S WAR\", 1977"], size=96),
          T(["HIS CLAIM: HITLER DID NOT", "ORDER IT, MAYBE DID NOT KNOW"], on="claimed", size=80),
          N("$1,000", "FOR ONE DOCUMENT", on="thousand")],
    156: [T(["HISTORIANS ANSWER"], size=120),
          T(["1982: GERALD FLEMING", "\"HITLER AND", "THE FINAL SOLUTION\""], on="Fleming", size=90),
          T(["NO SIGNATURE:", "NOT INNOCENCE.", "THE METHOD."], on="absence", marks=[("circle", "THE METHOD.", "method")], size=96)],
    157: [T(["1977: MARTIN BROSZAT"], on="Broszat", size=100), T(["STEP BY STEP?"], on="step", size=130)],
    158: [T(["INTENTIONALISTS", "vs", "FUNCTIONALISTS"], on="intentionalists", size=100),
          T(["AFTER 1990:", "THE ARCHIVES OPEN"], on="Soviet", size=100)],
    159: [T(["THE DRIVING FORCE:", "HITLER'S HATRED"], marks=[("underline", "HITLER'S HATRED", "hatred")], size=100),
          T(["METHOD. TIMING. SCALE.", "THOUSANDS OF OFFICIALS"], on="method", size=90)],
    160: [T(["1996: IRVING SUES", "DEBORAH LIPSTADT"], on="sued", size=96), N("30+", "DAYS IN COURT", on="thirty"),
          T(["HIS FOOTNOTES,", "ONE BY ONE"], on="footnotes", size=110)],
    161: [T(["APRIL 2000", "MR JUSTICE GRAY"], size=110),
          T(["\"persistently and deliberately", "misrepresented and manipulated", "historical evidence\""], on="persistently", size=78),
          T(["\"an active", "Holocaust denier\""], on="active", marks=[("underline", "Holocaust denier\"", "denier")], size=110)],
    162: [T(["2006: AUSTRIA", "3 YEARS FOR HOLOCAUST DENIAL"], on="2006", size=86),
          T(["THE DOCUMENTS", "POINT THE OTHER WAY"], on="documents", marks=[("underline", "OTHER WAY", "way")], size=100)],
    163: [T(["THE QUESTION", "WE STARTED WITH"], size=110), T(["A TEST", "OF HOW WE READ EVIDENCE"], on="test", size=96)],
    164: [Bd([dict(type="type", text="WHAT THE FILES PROVE", x=0.5, y=0.1, w=0.4, rot=-1, size=60),
              X(1, "HE SIGNED\nTHE LAWS", 0.15, 0.32, w=0.2, on="laws", rot=-2),
              X(2, "HE SIGNED\nA KILLING ORDER", 0.38, 0.3, w=0.22, on="disabled", rot=1.5),
              X(3, "HE PROMISED\nDESTRUCTION", 0.62, 0.3, w=0.22, on="promised", rot=-1),
              X(4, "\"THE PROPHECY\nWILL BE FULFILLED\"", 0.85, 0.32, w=0.22, on="fulfilled", rot=2),
              X(5, "HIS MEN\nNAMED HIM", 0.22, 0.7, w=0.2, on="named", rot=1),
              X(6, "HE BOASTED\nIN PRIVATE", 0.5, 0.72, w=0.22, on="boasted", rot=-1.5),
              X(7, "HIS LAST\nSIGNATURE", 0.78, 0.7, w=0.2, on="last", rot=2),
              ST("PROVEN", 0.5, 0.92, w=0.3, on="credit", rot=-4)],
             strings=[(j, j + 1, "credit") for j in range(1, 7)])],
    165: [T(["WHAT THE FILES", "DO NOT PROVE"], marks=[("circle", "NOT", "not")], size=110),
          T(["A WRITTEN ORDER", "FROM HITLER: NOT FOUND"], on="single", size=96),
          T(["SUMMER → WINTER 1941:", "SIGNALS. CONVERSATIONS. APPROVALS."], on="signals", size=80)],
    166: [T(["IAN KERSHAW:", "\"WORKING TOWARDS", "THE FÜHRER\""], on="Kershaw", size=96),
          T(["PETER LONGERICH:", "\"THE UNWRITTEN ORDER\""], on="Longerich", marks=[("underline", "UNWRITTEN", "Unwritten")], size=90)],
    167: [T(["THE ORDER WAS GIVEN.", "IT WAS NOT WRITTEN."], marks=[("underline", "NOT WRITTEN.", "written")], size=100),
          T(["IT WAS", "THE PLAN."], on="plan", marks=[("circle", "PLAN.", "plan")], size=140)],
    168: [F("r2_docs"), T(["HE WAS RIGHT", "TO DOUBT IT"], on="right", size=110)],
    169: [T(["WRITTEN EVERYWHERE:", "minutes. diaries. reports.", "testimony. a last will."], on="written", size=86),
          T(["NEVER IN ONE PLACE."], on="never", marks=[("underline", "ONE PLACE.", "place")], size=110)],
    170: [T(["THE FILES ARE PUBLIC"], size=120),
          T(["NAZI CONSPIRACY AND AGGRESSION (1946)", "TRIAL OF THE MAJOR WAR CRIMINALS", "TRIALS OF WAR CRIMINALS"], on="books", size=70),
          T(["NO SIGNATURE?", "YOU KNOW WHERE TO LOOK."], on="next", marks=[("underline", "WHERE TO LOOK.", "exactly")], size=90)],
}

# ---------------- archive sound (native audio, no narration) ----------------
AUD = "/home/user/footage/hitler/aud/"
SYNC = {
    8: [("r1", 216.9, 231.5, "Robert H. Jackson, opening statement, Nuremberg, 21 Nov 1945: 'The wrongs which we seek to condemn and punish...'")],
    17: [("fdr", 128.6, 136.6, "Universal Newsreel, Nov 1938: 'A plea for the Jew is now a moral plea for ourselves, that humanity cannot afford to be silent.'"),
         ("fdr", 16.2, 46.0, "Universal Newsreel, Nov 1938: Herbert Hoover: 'Americans are and should be indignant at the terrible outbreak of Jewish persecution in Germany...'")],
    48: [("c5693", 9.6, 19.6, "Nuremberg, 3 Jan 1946: Col. John Amen: 'I wish to call as a witness for the prosecution Mr. Otto Ohlendorf'"),
         ("c5693", 544.0, 571.8, "Amen to Ohlendorf: 'please explain to the tribunal the significance of the terms Einsatz Group and Einsatz Commandos'")],
    133: [("dc", 49.6, 61.0, "Universal Newsreel, Dec 1945: 'The entire Hitler dynasty is charted so that the blame can be squarely placed on the guilty men...'")],
    139: [("ggu", 6.0, 43.7, "President Truman, 8 May 1945: 'This is a solemn but glorious hour... the forces of Germany have surrendered'"),
          ("fp", 62.0, 92.0, "Universal Newsreel, May 1945: US troops at the Nuremberg rally grounds; the swastika is blown up")],
    140: [("r1", 232.6, 248.6, "Jackson: 'That four great nations, flushed with victory and stung with injury, stay the hand of vengeance...'")],
    141: [("en", 103.8, 128.6, "Universal Newsreel, Nov 1945: the defendants are called to plead; Hermann Göring answers")],
    142: [("r1", 382.1, 390.6, "Jackson: 'We will give you undeniable proof of incredible events. The catalog of crimes will omit nothing.'"),
          ("r1", 413.2, 424.4, "Jackson: 'There is no count of the indictment that cannot be proved by books and records.'")],
    147: [("v46", 4.6, 27.6, "Universal Newsreel, Oct 1946: 'At the Hall of Justice in Nuremberg, history's greatest trial nears its fateful close...'")],
    148: [("r8", 351.5, 366.0, "Nuremberg (1948): the sentences: 'Hermann Göring, guilty... Death by hanging'", V46, 92.5, "the defendants' dock, Nuremberg, Oct 1946"),
          ("r8", 426.7, 434.8, "'Hans Frank, guilty of war crimes and crimes against humanity. Death by hanging.'", V46, 108.6, "the defendants' dock, Nuremberg, Oct 1946")],
    150: [("ei", 4.6, 31.3, "Universal Newsreel, April 1961: 'In Jerusalem, the trial of Adolf Eichmann begins...'"),
          ("ei", 53.3, 69.0, "'...responsible for the execution of the Nazi plan for the physical extermination of the Jews, known as the final solution'"),
          ("ei", 87.6, 100.3, "Israeli Attorney General Gideon Hausner replies, and cites the Nuremberg trials as precedent")],
}
SYNC_SRC = {"r1": R1, "fdr": FDR, "c5693": C5693, "dc": DC, "ggu": GGU, "fp": FP, "en": EN, "r8": R8, "ei": EI, "v46": V46}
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
    open(EP + "/beat_table.md", "w").write("# Beat table: Did Hitler Ever Sign an Order for the Holocaust?\n\n" + "\n".join(rows) + "\n")


if __name__ == "__main__":
    main()

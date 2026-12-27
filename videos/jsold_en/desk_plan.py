"""Shot plan for 'Why Did 150,000 Men of Jewish Descent Fight for Hitler?' (desk engine, Stalin/Doctors' Plot style:
archive film first, photographs, typed cards with pencil marks, map animations).

Rules enforced here (the build stops if one breaks):
- no stretch of film is used twice (each catalogue segment is consumed, never rewound)
- no photo or document page is used twice, except the Goldberg portrait (his only photograph: cold open,
  the beat about the photo itself, and the closing callback, each with a different framing)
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

GAP = 1.4
LEAD = 0.5
DOC = "/home/user/footage/jsold/photos/"
PH = "/home/user/footage/jsold/photos/"
HOOK = int(os.environ.get("HOOK", "999"))
cursor = {k: v[1] for k, v in SEG.items()}
PROBLEMS = []
PHOTO_OK = {"goldberg39": 3}
MAN = {"racial_chart": {}, "rgbl1935": {}}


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
DE, PL, NO, DK, FR, RU, AT, NL, BE = "276", "616", "578", "208", "250", "643", "040", "528", "056"
BERLIN, NBG, WARSAW, OSLO, CPH = [13.40, 52.52], [11.08, 49.45], [21.01, 52.23], [10.75, 59.91], [12.57, 55.68]
LENIN, TOBOLSK, FREIBURG, HAMBURG = [30.31, 59.94], [68.25, 58.20], [7.85, 47.99], [9.99, 53.55]
LANDSBERG, MUNICH, WHV, AUSCH = [10.87, 48.05], [11.58, 48.14], [8.12, 53.53], [19.20, 50.03]
EUR = [-10, 36, 40, 62]
CEU = [2, 45, 26, 57]
GER = [5, 46.5, 17, 55.5]

# racial chart boxes (fractions of the poster): headings and the columns of circles
CH_ALL = [0.0, 0.0, 1.0, 1.0]
CH_TITLE = [0.25, 0.0, 0.75, 0.13]
CH_COLS = [0.0, 0.1, 1.0, 0.68]
CH_DEUT = [0.0, 0.1, 0.24, 0.68]
CH_M2 = [0.2, 0.1, 0.44, 0.68]
CH_M1 = [0.39, 0.1, 0.63, 0.68]
CH_JUDE = [0.6, 0.1, 1.0, 0.68]
CH_KEY = [0.0, 0.66, 0.52, 1.0]


# ---------------- the plan: beat id -> shots ----------------
PLAN = {
    # ======== COLD OPEN ========
    0: [P("goldberg39", focus=[0.1, 0.05, 0.95, 0.75], focus_on="Calm"),
        T(["\"THE IDEAL", "GERMAN SOLDIER\""], on="caption", marks=[("underline", "GERMAN SOLDIER", "soldier")], size=120),
        T(["WERNER GOLDBERG"], on="name", marks=[("underline", "GOLDBERG", "Goldberg")], size=130),
        T(["HIS FATHER:", "BORN A JEW"], on="father", marks=[("circle", "BORN A JEW", "Jew")], size=120)],
    1: [F("ns_march"),
        N("150,000", "MEN OF JEWISH DESCENT?", on="150"),
        F("r3_column", on="privates"),
        T(["ONE BECAME A", "FIELD MARSHAL"], on="One", marks=[("underline", "FIELD MARSHAL", "field")], size=110)],
    2: [T(["WHY DID 150,000 MEN", "OF JEWISH DESCENT", "FIGHT FOR HITLER?"], marks=[("circle", "FIGHT FOR HITLER?", "fight")], size=96),
        T(["IS THAT NUMBER", "EVEN REAL?"], on="number", marks=[("underline", "EVEN REAL?", "real")], size=110),
        F("r2_nbg", on="regime"),
        F("ns_soldiers", on="uniform")],
    3: [F("r2_docs"),
        T(["THE STATE", "DECIDED."], on="state", marks=[("underline", "DECIDED.", "decided")], size=140),
        F("r6_files", on="understand")],
    4: [F("pw_vets"),
        T(["DID NOT THINK OF THEMSELVES", "AS JEWISH AT ALL"], on="think", marks=[("underline", "AS JEWISH AT ALL", "Jewish")], size=92),
        T(["PARENTS CONVERTED,", "OR MARRIED CHRISTIANS"], on="converted", marks=[("underline", "MARRIED CHRISTIANS", "married")], size=96),
        T(["BAPTISED.", "CHRISTIAN.", "GERMAN."], on="baptised", marks=[("underline", "GERMAN.", "church")], size=110),
        F("pw_ww1", on="fought")],
    5: [F("pw_crowd"),
         T(["11 APRIL 1933"], on="eleventh", marks=[("underline", "11 APRIL 1933", "eleventh")], size=140),
        T(["ONE JEWISH GRANDPARENT", "= \"NON-ARYAN\""], on="Anyone", marks=[("circle", "\"NON-ARYAN\"", "non")], size=100)],
    6: [M(GER, spots=[(DE, "GERMANY", "Two")], pins=[(NBG, "Nuremberg", "Nuremberg")]),
        F("r2_reich2", on="Reichstag"),
        T(["15 SEPTEMBER 1935", "THE NUREMBERG LAWS"], on="passed", marks=[("underline", "THE NUREMBERG LAWS", "Nuremberg")], size=100)],
    7: [T(["CITIZENS ONLY OF", "\"GERMAN OR RELATED BLOOD\""], marks=[("highlight", "\"GERMAN OR RELATED BLOOD\"", "German")], size=90),
        T(["MARRIAGE BETWEEN JEWS", "AND GERMANS: BANNED"], on="second", marks=[("circle", "BANNED", "banned")], size=96),
        P("rgbl1935", on="next", focus=[0.0, 0.0, 1.0, 0.3], focus_on="gazette"),
        F("p33_gate", on="Overnight")],
    8: [F("r2_docs"),
         T(["BUT WHO", "WAS A JEW?"], on="exactly", marks=[("circle", "WAS A JEW?", "who")], size=140),
        T(["14 NOVEMBER 1935"], on="decree", marks=[("underline", "14 NOVEMBER 1935", "fourteenth")], size=130),
        Dc("racial_chart", on="three", views=((CH_ALL, None), (CH_TITLE, "German"), (CH_COLS, "Mischlinge")),
           marks=[("circle", [0.02, 0.1, 0.2, 0.16], "German"), ("circle", [0.24, 0.1, 0.6, 0.16], "Mischlinge")])],
    9: [Dc("racial_chart", cont=True, views=((CH_JUDE, None), (CH_M2, "One"), (CH_M1, "Two")),
           marks=[("underline", [0.64, 0.1, 0.98, 0.16], "Three"), ("circle", [0.22, 0.1, 0.42, 0.16], "second"),
                  ("circle", [0.41, 0.1, 0.61, 0.16], "first")]),
        T(["2 JEWISH GRANDPARENTS", "+ NO SYNAGOGUE", "= \"HALF-JEW\""], on="If", marks=[("circle", "= \"HALF-JEW\"", "half")], size=90)],
    10: [T(["JUDGED BY RELIGION,", "NOT BIOLOGY"], marks=[("underline", "RELIGION,", "religion")], size=110),
         T(["GRANDFATHER IN A SYNAGOGUE", "= \"JEWISH BLOOD\""], on="grandfather", marks=[("highlight", "= \"JEWISH BLOOD\"", "blood")], size=90),
         T(["A STATE CHART", "OF BLACK AND WHITE CIRCLES"], on="chart", marks=[("underline", "BLACK AND WHITE CIRCLES", "circles")], size=90)],
    11: [T(["CENSUS, MAY 1939"], marks=[("underline", "CENSUS, MAY 1939", "census")], size=120),
         N("~64,000", "\"HALF-JEWS\"", on="64"),
         N("~42,000", "\"QUARTER-JEWS\"", on="42"),
         F("ggu_crowd", on="men")],
    12: [F("r3_town"),
         F("ns_soldiers", on="spoke"),
         F("ns_army", on="young")],
    13: [F("r3_march"),
         F("ns_call", on="called"),
         M(CEU, on="Germany", spots=[(DE, "GERMANY", "Germany"), (PL, "POLAND", "Poland")],
           routes=[([BERLIN, [17.5, 52.4], WARSAW], "marched", 1.1)]),
         F("r3_poland", on="marching")],
    14: [F("ns_salute"),
         T(["EARLY 1939:", "SOLDIERS WITH JEWISH WIVES", "DISMISSED"], on="early", marks=[("circle", "DISMISSED", "dismissed")], size=90),
         T(["A FAMILY TREE =", "A MILITARY MATTER"], on="message", marks=[("underline", "A MILITARY MATTER", "military")], size=100)],
    15: [F("r3_tanks"),
         F("r3_fields", on="Most"),
         F("ns_moto", on="closer")],
    # ======== WERNER GOLDBERG ========
    16: [M(GER, spots=[(DE, "GERMANY", None)], pins=[(BERLIN, "Berlin, 3 Oct 1919", "born")]),
         T(["FATHER: BORN JEWISH,", "BAPTISED LUTHERAN"], on="father", marks=[("underline", "BAPTISED LUTHERAN", "baptised")], size=92),
         F("ns_town", on="Werner"),
         T(["WERNER AND HIS BROTHER:", "RAISED CHRISTIAN"], on="Christians", size=96)],
    17: [T(["FIRST-DEGREE", "MISCHLING"], marks=[("underline", "MISCHLING", "Mischling")], size=130),
         F("pw_hjflags", on="left")],
    18: [T(["1 DECEMBER 1938:", "JOINS THE ARMY"], marks=[("underline", "JOINS THE ARMY", "army")], size=100),
         F("ns_poland1", on="Nine"),
         T(["RANK: SCHÜTZE", "(PRIVATE)"], on="private", size=110)],
    19: [P("goldberg39", focus=[0.0, 0.0, 1.0, 1.0]),
         T(["BERLINER TAGEBLATT, 1939", "\"DER IDEALE", "DEUTSCHE SOLDAT\""], on="Berliner", marks=[("underline", "DEUTSCHE SOLDAT\"", "Soldat")], size=90)],
    20: [F("pw_rally"),
         T(["ITS MODEL SOLDIER:", "SON OF A JEWISH-BORN FATHER"], on="chose", marks=[("underline", "JEWISH-BORN FATHER", "father")], size=88),
         T(["NOBODY CHECKED."], on="Nobody", marks=[("underline", "CHECKED.", "checked")], size=140)],
    21: [F("ns_sept"),
         F("ns_inf", on="marched"),
         T(["AT HOME:", "A FATHER THE STATE", "CALLS A JEW"], on="home", marks=[("circle", "CALLS A JEW", "Jew")], size=96)],
    22: [F("r6_court", on=None) if False else F("ns_staff"),
         T(["JANUARY 1940:", "LISTS OF EVERY MISCHLING", "IN THE RANKS"], on="January", marks=[("underline", "LISTS", "lists")], size=88),
         F("r3_poland", on="every")],
    23: [T(["8 APRIL 1940"], marks=[("underline", "8 APRIL 1940", "eighth")], size=140),
         F("r4_april", on="eve"),
         T(["HALF-JEWS: OUT", "QUARTER-JEWS: STAY"], on="dismissal", marks=[("circle", "OUT", "dismissal"), ("underline", "STAY", "stay")], size=110),
         T(["EXCEPTIONS:", "POSSIBLE"], on="Individual", marks=[("underline", "POSSIBLE", "exceptions")], size=110)],
    24: [F("r4_may"),
         T(["DISCHARGED"], on="thrown", marks=[("circle", "DISCHARGED", "thrown")], size=150),
         T(["HIS ONLY CRIME:", "HIS FATHER'S BIRTH"], on="only", marks=[("underline", "HIS FATHER'S BIRTH", "father")], size=100)],
    25: [F("pw_ss"),
         T(["DECEMBER 1942:", "GESTAPO TAKES HIS FATHER", "FROM HOSPITAL"], on="December", marks=[("underline", "GESTAPO", "Gestapo")], size=88),
         T(["APRIL 1943:", "SUMMONED FOR DEPORTATION"], on="April", marks=[("circle", "SUMMONED FOR DEPORTATION", "summoned")], size=92),
         T(["HE AVOIDED IT."], on="Somehow", size=130)],
    26: [T(["FATHER AND SON:", "THE ONLY SURVIVORS"], marks=[("underline", "THE ONLY SURVIVORS", "only")], size=104),
         F("ggu_ruins", on="Werner"),
         T(["BERLIN PARLIAMENT", "1959-1979"], on="1959", marks=[("underline", "1959-1979", "1959")], size=110),
         T(["DIED 2004"], on="died", size=140)],
    27: [T(["\"SOLDIERS WITH", "HALF A STAR\" (2004)"], marks=[("underline", "HALF A STAR\"", "Half")], size=100),
         T(["\"HITLER'S JEWISH", "SOLDIERS\" (2006)"], on="Hitler", marks=[("underline", "SOLDIERS\" (2006)", "Soldiers")], size=100)],
    28: [M([20, 45, 80, 65], spots=[(RU, "RUSSIA", "Russian")], pins=[(TOBOLSK, "Tobolsk", "Tobolsk")]),
         T(["2015: HIS FACE ON A", "WAR MEMORIAL"], on="appeared", marks=[("underline", "WAR MEMORIAL", "memorial")], size=96),
         T(["AS A SOLDIER OF", "THE RED ARMY"], on="soldier", marks=[("circle", "THE RED ARMY", "Red")], size=110)],
    29: [F("ns_staff2"),
         T(["150,000?"], on="claim", marks=[("circle", "150,000?", "150")], size=170),
         T(["THE ORDER HAD HOLES"], on="answer", marks=[("underline", "HOLES", "holes")], size=110),
         F("ns_luft", on="biggest")],
    # ======== ERHARD MILCH ========
    30: [P("milch42", focus=[0.15, 0.05, 0.85, 0.55], focus_on="Milch"),
         T(["GENERALFELDMARSCHALL", "1940"], on="1940", marks=[("underline", "GENERALFELDMARSCHALL", "Generalfeldmarschall")], size=96),
         F("ns_bombers", on="Luftwaffe"),
         T(["FATHER: ANTON MILCH", "CONVERTED FROM JUDAISM"], on="father", marks=[("circle", "CONVERTED FROM JUDAISM", "converted")], size=88)],
    31: [T(["BY THE REGIME'S RULES:", "A MISCHLING"], marks=[("underline", "A MISCHLING", "Mischling")], size=110),
         T(["NAZI PARTY: 1929"], on="joined", marks=[("underline", "1929", "1929")], size=120),
         T(["STATE SECRETARY,", "AIR MINISTRY:", "SECOND ONLY TO GÖRING"], on="State", marks=[("underline", "SECOND ONLY TO GÖRING", "second")], size=90)],
    32: [M(GER, spots=[(DE, "GERMANY", None)], pins=[(WHV, "Wilhelmshaven, born 1892", "Milch")]),
         T(["PARTY NUMBER", "123,885"], on="membership", marks=[("circle", "123,885", "123")], size=120),
         T(["LUFTWAFFE INSPECTOR GENERAL", "FEB 1939 - JAN 1945"], on="February", marks=[("underline", "INSPECTOR GENERAL", "Inspector")], size=90),
         F("ns_planes", on="Almost")],
    33: [T(["1935: THE GESTAPO", "INVESTIGATES"], marks=[("underline", "INVESTIGATES", "investigation")], size=110),
         T(["GÖRING", "SHUTS IT DOWN"], on="Göring", marks=[("circle", "SHUTS IT DOWN", "shut")], size=120)],
    34: [T(["HIS MOTHER'S", "STATEMENT"], marks=[("underline", "STATEMENT", "statement")], size=130),
         T(["\"HIS REAL FATHER:", "MY UNCLE, KARL BRAUER\""], on="real", marks=[("circle", "KARL BRAUER\"", "Brauer")], size=96),
         T(["ON PAPER:", "NO JEWISH BLOOD"], on="free", marks=[("underline", "NO JEWISH BLOOD", "Jewish")], size=110)],
    35: [Bd([X(1, "GERMAN BLOOD\nCERTIFICATE", 0.32, 0.4, w=0.36, on=None, rot=-2),
             X(2, "LEGAL FATHER:\nNEVER CHANGED", 0.7, 0.42, w=0.32, rot=2, on="legal"),
             ST("ACCOUNTS STILL DIFFER", 0.5, 0.8, w=0.42, on="differ")], on="German"),
         ],
    36: [T(["\"I DECIDE", "WHO IS A JEW\""], marks=[("circle", "WHO IS A JEW\"", "Jew")], size=130),
         T(["NO RELIABLE SOURCE:", "WHEN, OR IN WHAT WORDS"], on="reliable", marks=[("underline", "NO RELIABLE SOURCE:", "reliable")], size=92),
         T(["A LEGEND THAT", "TELLS THE TRUTH"], on="legend", size=110)],
    37: [P("milch_richt40", focus=[0.0, 0.05, 0.5, 0.75], focus_on="Knight"),
         F("r4_april", on="Norway"),
         T(["KNIGHT'S CROSS", "OF THE IRON CROSS, 1940"], on="awarded", marks=[("underline", "KNIGHT'S CROSS", "Knight")], size=96),
         F("ns_luft2", on="stood")],
    # ======== RIGG / THE EXCEPTIONS ========
    38: [Bd([X(1, "A PRIVATE:\nA POSTER,\nTHEN THROWN OUT", 0.3, 0.42, w=0.34, rot=-2, on="private"),
             X(2, "A FIELD MARSHAL:\nA FAMILY TREE\nREWRITTEN", 0.7, 0.42, w=0.34, rot=2, on="field"),
             ST("SAME LAW", 0.5, 0.82, w=0.3, on="same")], on="step")],
    39: [T(["WHAT DECIDED IT?"], marks=[("circle", "DECIDED", "decided")], size=130),
         T(["NOT COURAGE.", "NOT LOYALTY.", "NOT EVEN ANCESTRY."], on="courage", marks=[("underline", "NOT EVEN ANCESTRY.", "ancestry")], size=96),
         F("pw_army3", on="answer")],
    40: [T(["BRYAN MARK RIGG"], on="Rigg", marks=[("underline", "RIGG", "Rigg")], size=130),
         M(CEU, on="travelled", spots=[(DE, "GERMANY", "Germany"), (AT, "AUSTRIA", "Austria")])],
    41: [N("400+", "INTERVIEWS", on="interviewed"),
         M(GER, on="collection", spots=[(DE, "GERMANY", None)], pins=[(FREIBURG, "Freiburg: military archive", "Freiburg")])],
    42: [T(["A PRIZE IN 2003"], marks=[("underline", "PRIZE", "prize")], size=120),
         T(["\"NOT REALLY AN INTELLECTUAL", "OR A HISTORIAN\"", "— Henry Turner, Yale"], on="Turner", marks=[("underline", "OR A HISTORIAN\"", "historian")], size=84),
         T(["...AND THE \"BASIC BOOK", "ON THE SUBJECT\""], on="yet", marks=[("circle", "\"BASIC BOOK", "basic")], size=96)],
    43: [T(["\"HITLER'S JEWISH SOLDIERS\"", "2002"], marks=[("underline", "2002", "2002")], size=100),
         N("~150,000", "OF GERMAN-JEWISH DESCENT", on="approximately"),
         T(["THE NUMBER", "IN OUR TITLE"], on="title", size=120)],
    44: [F("pw_sa2"),
         F("ns_parade", on="baptised")],
    45: [F("ns_carts"),
         F("ns_parade", on="Saying")],
    46: [F("ns_assault"),
         T(["A UNIFORM", "AS PROTECTION?"], on="uniform", marks=[("circle", "PROTECTION?", "protection")], size=120),
         F("r3_ships", on="medal")],
    47: [Bd([X(1, "DEUTSCHBLÜTIGKEITS-\nERKLÄRUNG", 0.5, 0.3, w=0.5, rot=-1.5),
             X(2, "300 x 210 mm\nSIGNATURE + RED SEAL", 0.3, 0.62, w=0.34, rot=2, on="signature"),
             ST("EXEMPT FROM MOST RACIAL LAWS", 0.66, 0.82, w=0.5, on="exempted")], on="German")],
    48: [T(["DECIDED BY", "ONE MAN"], marks=[("underline", "ONE MAN", "one")], size=140),
         F("pw_balcony", on="Each"),
         T(["REVIEWED AND APPROVED", "BY HITLER HIMSELF"], on="approved", marks=[("underline", "BY HITLER HIMSELF", "Hitler")], size=96),
         T(["\"HOW THEY LOOKED", "AND HOW THEY ACTED\""], on="looked", marks=[("circle", "AND HOW THEY ACTED\"", "acted")], size=96)],
    49: [P("landsberg24", focus=[0.15, 0.1, 0.6, 0.95], focus_on="Maurice"),
         M(GER, on="chauffeur", spots=[(DE, "GERMANY", None)], pins=[(LANDSBERG, "Landsberg prison, 1924", "chauffeur")])],
    50: [T(["HITLER'S DRIVER", "FROM JULY 1921"], marks=[("underline", "HITLER'S DRIVER", "driver")], size=110),
         F("r2_sa", on="putsch"),
         T(["NAMED IN", "\"MEIN KAMPF\""], on="Mein", marks=[("circle", "\"MEIN KAMPF\"", "Kampf")], size=120)],
    51: [T(["1928: DISMISSED", "AS CHAUFFEUR"], marks=[("underline", "DISMISSED", "dismissed")], size=110),
         T(["THE AFFAIR WITH", "GELI RAUBAL"], on="affair", marks=[("circle", "GELI RAUBAL", "Geli")], size=110),
         T(["BUT HE STAYS", "IN THE SS"], on="kept", size=120)],
    52: [P("stabswache25", focus=[0.0, 0.05, 1.0, 0.95], focus_on="founding"),
         T(["SS MEMBER", "No. 2"], on="membership", marks=[("circle", "No. 2", "two")], size=140),
         T(["GREAT-GRANDFATHER:", "CHÉRI MAURICE, 1805-1896", "THALIA THEATRE, HAMBURG"], on="great", marks=[("underline", "CHÉRI MAURICE, 1805-1896", "Chéri")], size=84)],
    53: [T(["\"WITHOUT QUESTION...", "NOT OF ARYAN DESCENT\"", "— Heinrich Himmler"], marks=[("underline", "NOT OF ARYAN DESCENT\"", "Aryan")], size=88),
         T(["NUREMBERG RULES:", "NOT EVEN A MISCHLING"], on="Nuremberg", marks=[("circle", "NOT EVEN A MISCHLING", "even")], size=96)],
    54: [T(["SECRET LETTER", "31 AUGUST 1935"], marks=[("underline", "31 AUGUST 1935", "thirty")], size=110),
         F("r2_docs", on="ordered"),
         T(["\"HONORARY ARYANS\""], on="honorary", marks=[("circle", "\"HONORARY ARYANS\"", "honorary")], size=130),
         F("pw_sa3", on="Old")],
    55: [F("r3_reich"),
         M(GER, on="Munich", spots=[(DE, "GERMANY", None)], pins=[(MUNICH, "Munich", "Munich")]),
         T(["1948: FOUR YEARS", "LABOUR CAMP"], on="sentenced", marks=[("underline", "FOUR YEARS", "four")], size=104),
         T(["1951: A WATCH SHOP"], on="1951", size=120)],
    56: [F("pw_parade"),
         T(["NOT A SYSTEM.", "A FAVOUR."], on="favour", marks=[("circle", "A FAVOUR.", "favour")], size=140)],
    57: [F("r4_snow"),
         F("r4_advance", on="war")],
    58: [F("ns_tanks"),
         T(["1 JULY 1942"], on="first", marks=[("underline", "1 JULY 1942", "first")], size=140),
         T(["\"OUR PEOPLE DOES ITSELF DAMAGE", "WHEN IT ALLOWS MISCHLINGE", "TO SERVE IN THE MILITARY\""], on="our", marks=[("underline", "TO SERVE IN THE MILITARY\"", "serve")], size=78)],
    59: [F("ns_smoke"),
         F("ns_tankcity", on="Germany"),
         T(["THE EXCEPTIONS:", "\"A MISTAKE\"?"], on="exceptions", marks=[("circle", "\"A MISTAKE\"?", "mistake")], size=120)],
    60: [F("r6_files"),
         T(["AUTUMN 1942:", "PETITIONS REJECTED"], on="personnel", marks=[("underline", "PETITIONS REJECTED", "rejecting")], size=104),
         T(["12 OCTOBER 1942:", "NO MORE APPLICATIONS"], on="twelfth", marks=[("circle", "NO MORE APPLICATIONS", "banned")], size=96)],
    61: [N("30 / 1,427", "PETITIONS APPROVED, JUNE 1942 - SEPT 1943", on="only"),
         T(["THIRTY."], on="Thirty", marks=[("underline", "THIRTY.", "Thirty")], size=170)],
    62: [N("8,330", "DISCHARGED BY EARLY 1943", on="8"),
         F("r4_snow", on="Thousands"),
         F("ru_ranks", on="sent")],
    63: [T(["LUDWIG BECKER"], marks=[("underline", "BECKER", "Becker")], size=130),
         T(["DISCHARGED:", "8 JANUARY 1943"], on="discharged", marks=[("underline", "8 JANUARY 1943", "eighth")], size=110),
         M(CEU, on="deported", spots=[(DE, "GERMANY", None)], pins=[(AUSCH, "Auschwitz, 8 March 1943", "Auschwitz")])],
    64: [Bd([X(1, "OUT OF\nTHE ARMY", 0.22, 0.4, w=0.26, rot=-2, on="pushed"),
             X(2, "PETITIONS\nREFUSED", 0.5, 0.36, w=0.26, rot=1.5, on="petitions"),
             X(3, "DISCHARGE →\nDEPORTATION", 0.78, 0.4, w=0.28, rot=-1.5, on="deportation"),
             ST("NOT FINISHED YET", 0.5, 0.8, w=0.4, on="finished")],
            strings=[(1, 2, "petitions"), (2, 3, "deportation")], on="here")],
    # ======== LABOUR, 1943-45 ========
    65: [F("fp_ruins"),
         T(["AUTUMN 1943:", "GÖRING ORDERS", "COMPULSORY LABOUR"], on="autumn", marks=[("underline", "COMPULSORY LABOUR", "labour")], size=92)],
    66: [T(["MARCH 1944:", "FRITZ SAUCKEL"], marks=[("underline", "FRITZ SAUCKEL", "Sauckel")], size=110),
         N("10-20,000", "HALF-JEWS IN ORGANISATION TODT UNITS", on="ten"),
         T(["ORGANISATION TODT"], on="Organisation", marks=[("underline", "ORGANISATION TODT", "construction")], size=120)],
    67: [F("ns_work2")],
    68: [T(["28 NOVEMBER 1944"], marks=[("underline", "28 NOVEMBER 1944", "twenty")], size=140),
         T(["ALL REMAINING HALF-JEWS:", "DISCHARGED"], on="discharge", marks=[("circle", "DISCHARGED", "discharge")], size=104),
         T(["\"TO BE PICKED UP", "WITHOUT DELAY\""], on="picked", marks=[("underline", "WITHOUT DELAY\"", "delay")], size=110)],
    69: [T(["LATE 1944:", "EVERY HALF-JEWISH OFFICER", "DISCHARGED"], marks=[("underline", "EVERY HALF-JEWISH OFFICER", "officer")], size=92),
         F("ns_parade", on="directed"),
         F("ns_halftrack", on="Whatever")],
    70: [F("fp_ruins"),
         F("ggu_crowd", on="Germany"),
         F("v_street", on="scattered")],
    71: [P("milch_nur", focus=[0.0, 0.0, 0.65, 0.9], focus_on="Nuremberg"),
         T(["CAPTURED", "4 MAY 1945"], on="captured", marks=[("underline", "4 MAY 1945", "fourth")], size=120),
         F("en_court", on="Jackson")],
    72: [F("r8_court"),
         T(["1947: LIFE SENTENCE", "(FORCED LABOUR)"], on="sentenced", marks=[("underline", "LIFE SENTENCE", "life")], size=104),
         T(["CUT TO 15 YEARS", "PAROLED 1954", "DIED 1972"], on="cut", marks=[("underline", "PAROLED 1954", "paroled")], size=104)],
    # ======== HELMUT SCHMIDT ========
    73: [F("ns_stuka"),
         T(["CHANCELLOR OF", "WEST GERMANY, 1974-1982"], on="Chancellor", marks=[("underline", "1974-1982", "1974")], size=100),
         T(["HELMUT SCHMIDT"], on="Helmut", marks=[("circle", "SCHMIDT", "Schmidt")], size=140)],
    74: [Bd([X(1, "LUDWIG GUMPEL\nJewish banker", 0.25, 0.3, w=0.3, rot=-2),
             X(2, "FRIEDERIKE WENZEL\nChristian waitress", 0.75, 0.3, w=0.3, rot=2),
             X(3, "SCHMIDT'S FATHER\nquietly adopted", 0.5, 0.72, w=0.32, rot=-1, on="adopted")],
            strings=[(1, 3, "adopted"), (2, 3, "adopted")], on="Schmidt"),
         M([10, 47, 35, 62], on="Eastern", spots=[(DE, "GERMANY", None)], pins=[(LENIN, "Leningrad, 1941", "Leningrad")]),
         F("r4_snow", on="Oberleutnant")],
    75: [F("pw_hjflags"),
         T(["1936: DEMOTED", "FOR ANTI-NAZI VIEWS"], on="demoted", marks=[("underline", "FOR ANTI-NAZI VIEWS", "anti")], size=96),
         T(["1942 REPORT:", "\"IMPECCABLE NATIONAL", "SOCIALIST BEHAVIOUR\""], on="Yet", marks=[("underline", "\"IMPECCABLE NATIONAL", "impeccable")], size=88),
         T(["IRON CROSS,", "SECOND CLASS"], on="Iron", marks=[("underline", "IRON CROSS,", "Iron")], size=120)],
    76: [T(["JUNE 1942: MARRIES LOKI"], marks=[("underline", "LOKI", "Loki")], size=110),
         T(["SON: JUNE 1944 -", "FEBRUARY 1945"], on="first", size=110),
         F("ggu_ruins", on="Schmidt")],
    77: [T(["CAPTURED", "APRIL 1945"], marks=[("underline", "APRIL 1945", "April")], size=130),
         T(["1984: THE SECRET", "CONFIRMED"], on="1984", marks=[("circle", "CONFIRMED", "confirmed")], size=120),
         T(["AFTER GISCARD D'ESTAING", "TOLD JOURNALISTS"], on="Giscard", size=100)],
    # ======== THE NUMBER ========
    78: [T(["IS THE NUMBER REAL?"], marks=[("circle", "REAL?", "real")], size=130),
         F("ns_hall", on="historians"),
         N("~150,000", "RIGG'S ESTIMATE", on="estimate"),
         T(["\"FAR TOO HIGH\""], on="specialists", marks=[("underline", "TOO HIGH", "high")], size=130)],
    79: [T(["\"UNREALISTIC\"", "— Beate Meyer"], marks=[("underline", "\"UNREALISTIC\"", "unrealistic")], size=120),
         T(["MORE THAN 100,000:", "\"PREPOSTEROUS\"", "— Raul Hilberg"], on="Hilberg", marks=[("circle", "\"PREPOSTEROUS\"", "preposterous")], size=100)],
    80: [T(["\"JEWISH\" SOLDIERS?"], marks=[("circle", "\"JEWISH\"", "Jewish")], size=130),
         T(["Omer Bartov", "Richard Evans:", "\"MISLEADING\""], on="Bartov", marks=[("underline", "\"MISLEADING\"", "misleading")], size=100),
         T(["ONLY THE NAZIS", "CALLED THEM THAT"], on="Only", marks=[("underline", "ONLY THE NAZIS", "Only")], size=110)],
    81: [F("r3_town"),
         Bd([X(1, "DECORATED\nOFFICERS", 0.22, 0.4, w=0.26, rot=-2, on="decorated"),
             X(2, "PRIVATES\nTHROWN OUT, 1940", 0.5, 0.36, w=0.28, rot=1.5, on="privates"),
             X(3, "LABOUR GANGS\n1944", 0.78, 0.4, w=0.26, rot=-1.5, on="labour"),
             ST("ONE NUMBER?", 0.5, 0.8, w=0.3, on="single")], on="decorated")],
    82: [F("pw_army2"),
         T(["THEY DID SERVE,", "IN THEIR THOUSANDS"], on="serve", marks=[("circle", "THOUSANDS", "thousands")], size=110),
         T(["SOME DECORATED.", "A HANDFUL AT THE TOP."], on="decorated", marks=[("underline", "A HANDFUL AT THE TOP.", "handful")], size=100),
         T(["HOW MANY?", "WHAT TO CALL THEM?"], on="argument", marks=[("underline", "WHAT TO CALL THEM?", "call")], size=110)],
    83: [F("ns_river"),
         F("pw_army3", on="Because"),
         F("pw_ww1", on="hoped")],
    84: [F("ns_charge"),
         F("ns_cavalry", on="threw"),
         F("ns_officers", on="sent")],
    85: [P("goldberg39", focus=[0.2, 0.15, 0.8, 0.6], focus_on="young"),
         Dc("racial_chart", on="chart", views=((CH_KEY, None),)) if False else T(["A CHART OF CIRCLES.", "ONE MAN'S SIGNATURE."], on="chart", marks=[("underline", "ONE MAN'S SIGNATURE.", "signature")], size=100)],
    86: [T(["\"BLOOD DECIDES", "EVERYTHING\""], marks=[("circle", "EVERYTHING\"", "everything")], size=120),
         F("pw_army3", on="soldiers"),
         T(["A JEW WAS WHOEVER", "SOMEONE IN POWER", "SAID HE WAS."], on="end", marks=[("underline", "SAID HE WAS.", "said")], size=100)],
}

# ---------------- archive sound (native audio, no narration) ----------------
AUD = "/home/user/footage/jsold/aud/"
SYNC = {
    5: [("r2", 96.3, 105.8, "'Nuremberg: Its Lesson for Today' (US Army, 1948): 'They said that persons of a so-called German blood were a master race, entitled to subjugate or even exterminate other races.'")],
    12: [("pw", 1178.5, 1191.0, "'Prelude to War' (US Army, 1942): a Hitler Youth drum and fanfare corps, with the film's own sound")],
    13: [("pw", 1286.0, 1304.0, "'Prelude to War' (US Army, 1942): German troops on parade, 1930s, with the film's own sound")],
    18: [("ns", 1771.0, 1789.0, "'The Nazis Strike' (US Army, 1943): the German air attack on Poland, September 1939, with the film's own sound")],
    66: [("ns", 857.0, 875.0, "'The Nazis Strike' (US Army, 1943): an Organisation Todt construction site in Germany, late 1930s, with the film's own sound")],
    70: [("ggu", 6.0, 43.6, "Universal Newsreel, May 1945: President Truman: 'This is a solemn but glorious hour... the forces of Germany have surrendered to the United Nations. The flags of freedom fly all over Europe.'")],
    71: [("en", 61.8, 100.8, "Universal Newsreel, November 1945: Robert Jackson opens the Nuremberg trial: 'The wrongs which we seek to condemn and punish have been so calculated, so malignant and so devastating...'")],
}
SYNC_SRC = {"pw": "/home/user/footage/jsold/raw/36067.mp4", "r2": "/home/user/footage/hitler/raw/gov.archives.arc.35957.r2.usa.mpeg", "ns": "/home/user/footage/jsold/raw/36068.mp4", "ggu": "/home/user/footage/hitler/raw/1945-05-08_Germany_Gives_Up.mpeg", "en": "/home/user/footage/hitler/raw/1945-11-29_Nuremberg_War_Crimes_Trials_Open.mpeg"}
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
    if HOOK >= 86:                                  # closing card: where the archive film comes from
        import copy
        tpl = copy.deepcopy(next(x for x in shots if x["kind"] == "type"))
        tpl.update(lines=["ARCHIVE FILM:", "U.S. NATIONAL ARCHIVES", "U.S. ARMY SIGNAL CORPS", "UNIVERSAL NEWSREEL"],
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
    open(EP + "/beat_table.md", "w").write("# Beat table: Why Did 150,000 Men of Jewish Descent Fight for Hitler?\n\n" + "\n".join(rows) + "\n")


if __name__ == "__main__":
    main()

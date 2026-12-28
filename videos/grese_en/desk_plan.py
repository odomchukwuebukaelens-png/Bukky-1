"""Shot plan for 'Why Was Irma Grese Hanged at Just 22?' (desk engine, Stalin/Höss style:
archive film first, photographs, the trial record itself (UNWCC Law Reports Vol. II), typed cards, maps).

Rules enforced here (the build stops if one breaks):
- no stretch of film is used twice (each catalogue segment is consumed, never rewound)
- no photo is used twice, except the Celle portrait (cold open: face only; beat 32: the whole print)
- a law-report page is used once, or across adjacent beats only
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

GAP = 1.5
LEAD = 0.5
DOC = "/home/user/footage/grese/docs/"
PH = "/home/user/footage/grese/photos/"
HOOK = int(os.environ.get("HOOK", "999"))
cursor = {k: v[1] for k, v in SEG.items()}
PROBLEMS = []
PHOTO_OK = {"grese_mug": 2}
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
DE, PL = "276", "616"
BERLIN, WRECHEN, LYCHEN, FBG = [13.40, 52.52], [13.40, 53.38], [13.31, 53.21], [13.14, 53.18]
RAVENS = [13.17, 53.19]
AUSCHWITZ = [19.18, 50.03]
BELSEN, LUENEBURG, CELLE, HAMELIN = [9.91, 52.76], [10.41, 53.25], [10.08, 52.62], [9.36, 52.10]
HAMBURG, HANOVER = [10.00, 53.55], [9.73, 52.37]


# ---------------- the plan: beat id -> shots ----------------
NE = [11.6, 52.2, 14.8, 54.0]          # Mecklenburg / Brandenburg
CEU = [5.0, 46.5, 24.5, 56.0]           # Germany and Poland
NW = [8.0, 51.6, 11.8, 54.0]            # Lower Saxony
MUG_FACE = [0.28, 0.1, 0.72, 0.6]

PLAN = {
    # ---- cold open ----
    0: [T(["HAMELIN PRISON", "13 DECEMBER 1945"], size=120),
        N("10:03", "A.M.", on="three"),
        P("grese_mug", on="young", focus=MUG_FACE, focus_on="birthday"),
        N("22", "YEARS OLD", on="twenty")],
    1: [F("u_grese"),
        T(["A BRITISH", "MILITARY COURT"], on="British", size=130),
        T(["\"THE WORST OF", "THE WOMEN GUARDS\"?"], on="worst", size=110),
        T(["ONE NAME", "STRUCK OUT"], on="struck", marks=[("circle", "STRUCK OUT", "dog")], size=120),
        T(["STILL GUILTY", "ON BOTH CHARGES"], on="still", size=120)],
    2: [T(["WHY WAS IRMA GRESE", "HANGED AT JUST 22?"], marks=[("circle", "22?", "twenty")], size=110),
        T(["WHAT DID", "SHE ADMIT?"], on="admit", size=130),
        T(["HOW YOUNG", "SHE HAD BEEN"], on="young", marks=[("underline", "SHE HAD BEEN", "began")], size=120)],
    3: [Dc("lr003", views=(([0.12, 0.1, 0.88, 0.66], None),), marks=[("underline", "Volume II THE BELSEN TRIAL", "published")]),
        F("b_ssman", on="film"),
        M(CEU, on="Tonight", spots=[(DE, "GERMANY", None), (PL, "POLAND", None)],
          pins=[(WRECHEN, "Wrechen", "farm"), (AUSCHWITZ, "Auschwitz", "Auschwitz"), (BELSEN, "Belsen", "Belsen", -1),
                (HAMELIN, "Hamelin", "Hamelin", -1)])],
    4: [T(["THE DEBT OF WAR"], size=130),
        T(["WHAT THEY SAID AND DID", "ONCE THE WAR WAS LOST"], on="said", size=100)],
    # ---- the girl from Wrechen ----
    5: [M(NE, spots=[(DE, "GERMANY", None)], pins=[(WRECHEN, "Wrechen", "Wrechen"), (BERLIN, "Berlin", "Berlin")]),
        T(["BORN", "7 OCTOBER 1923"], on="seventh", size=120),
        T(["THIRD OF", "FIVE CHILDREN"], on="third", size=120),
        T(["HER FATHER, ALFRED:", "A MILKER"], on="father", size=110)],
    6: [T(["HER MOTHER, BERTA"], size=120),
        T(["BROWN:", "JANUARY 1936, AGE 12"], on="biographer", size=110),
        T(["AT THE TRIAL:", "AGE 14"], on="trial", marks=[("circle", "AGE 14", "fourteen")], size=120)],
    7: [T(["HER SISTER,", "HELENE"], size=120),
        T(["\"SHE NEVER HAD", "THE COURAGE", "TO FIGHT\""], on="courage", size=110),
        T(["HOLD ON TO", "THAT SENTENCE"], on="Hold", marks=[("underline", "THAT SENTENCE", "opposite")], size=120)],
    8: [T(["1937-38:", "LEAGUE OF GERMAN GIRLS"], size=104),
        T(["HER FATHER", "DID NOT WANT IT"], on="rift", size=120),
        T(["LEFT SCHOOL", "AT 14"], on="fourteen", size=130)],
    9: [Bd([X(1, "6 MONTHS\nA DAIRY\nFÜRSTENBERG", 0.24, 0.42, w=0.26, rot=-2),
            X(2, "6 MONTHS\nA SHOP\nLYCHEN", 0.52, 0.36, w=0.24, rot=1.5, on="shop"),
            X(3, "1939\nHOHENLYCHEN\nSANATORIUM", 0.8, 0.48, w=0.26, rot=-1, on="1939")],
           strings=[(0, 1, "shop"), (1, 2, "assistant")]),
        T(["A CLINIC FOR", "MEMBERS OF THE SS"], on="clinic", size=110)],
    10: [T(["DR KARL GEBHARDT", "SS DOCTOR"], size=120),
         T(["A CONTACT AT", "A CAMP FOR WOMEN"], on="contact", size=110),
         M(NE, on="Ravensbrück", spots=[(DE, "", None)], pins=[(LYCHEN, "Hohenlychen", None), (RAVENS, "Ravensbrück", "Ravensbrück")])],
    11: [T(["THE RECORD", "SPLITS IN TWO"], size=130),
         T(["HER LAWYER:", "CONSCRIPTED AT 18"], on="lawyer", size=110),
         T(["BROWN:", "SHE APPLIED HERSELF"], on="Brown", size=110),
         T(["SENT?", "OR DID SHE ASK?"], on="sent", marks=[("circle", "OR DID SHE ASK?", "ask")], size=120)],
    12: [T(["JULY 1942", "RAVENSBRÜCK"], size=130),
         T(["AUFSEHERIN", "= OVERSEER"], on="overseer", size=120),
         T(["PRISONERS FROM ALL", "OVER OCCUPIED EUROPE"], on="prisoners", size=100),
         T(["TRAINED IN", "A FEW WEEKS"], on="learned", size=120)],
    13: [T(["1943: HOME ON LEAVE,", "IN UNIFORM"], size=104),
         T(["BROWN: HER FATHER", "STRUCK HER"], on="striking", size=110),
         T(["HELENE: NEVER SAW IT,", "HEARD THEM ARGUE"], on="Helene", size=100),
         T(["THE MOMENT SHE", "CRIED IN COURT"], on="quarrel", marks=[("underline", "CRIED IN COURT", "cried")], size=110)],
    14: [T(["BACK TO", "RAVENSBRÜCK"], size=130),
         T(["THE LAST TIME", "SHE WENT HOME"], on="last", size=120),
         M(CEU, on="March", spots=[(DE, "GERMANY", None), (PL, "POLAND", "Poland")],
           pins=[(RAVENS, "Ravensbrück", None), (AUSCHWITZ, "Auschwitz", "largest")], routes=[([RAVENS, AUSCHWITZ], "east", 1.6)])],
    15: [T(["AUSCHWITZ-BIRKENAU", "MARCH 1943"], size=120),
         N("19", "YEARS OLD", on="nineteen"),
         T(["UNTIL", "18 JANUARY 1945"], on="stayed", size=130)],
    16: [T(["HER OWN ACCOUNT"], size=130),
         Bd([X(1, "TELEPHONE\nDUTY", 0.16, 0.36, w=0.2, rot=-2),
             X(2, "PUNISHMENT\nPARTY\n(2 DAYS)", 0.36, 0.55, w=0.2, rot=1.5, on="punishment"),
             X(3, "WORK\nDETAIL", 0.54, 0.34, w=0.18, rot=-1, on="another"),
             X(4, "CENSORING\nMAIL", 0.7, 0.56, w=0.2, rot=2, on="censored"),
             X(5, "OVERSEER\nLAGER C", 0.86, 0.36, w=0.2, rot=-1.5, on="overseer")],
            strings=[(0, 1, "punishment"), (1, 2, "another"), (2, 3, "censored"), (3, 4, "overseer")], on="telephone")],
    17: [P("aer_305906", focus=[0.24, 0.24, 0.72, 0.72], focus_on="Jewish"),
         N("30,000", "WOMEN, ACCORDING TO BROWN", on="thirty"),
         T(["SUMMER 1944:", "SHE WAS 20"], on="summer", size=120)],
    18: [T(["ILONA STEIN", "DEPORTED FROM HUNGARY"], size=110),
         P("aer_305900", on="selections", focus=[0.3, 0.55, 0.98, 0.98], focus_on="gas"),
         T(["A RIDING WHIP"], on="whip", size=130)],
    19: [T(["A MOTHER AND", "HER DAUGHTER"], size=120),
         T(["TWO COMPOUNDS"], on="two", size=130),
         T(["ON A BICYCLE"], on="bicycle", marks=[("underline", "ON A BICYCLE", "beat")], size=130)],
    20: [T(["ABRAHAM", "GLINOWIESKI"], size=130),
         P("aer_305905", on="transport", focus=[0.0, 0.2, 0.45, 0.85], focus_on="hundreds"),
         T(["A STICK", "AND A PISTOL"], on="stick", size=130)],
    21: [T(["ACCUSATIONS"], size=140),
         T(["TO BE TESTED"], on="tested", marks=[("underline", "TO BE TESTED", "tested")], size=130),
         T(["SEPTEMBER 1945"], on="September", size=140),
         F("u_door", on="British"),
         T(["HOW DID SHE", "GET THERE?"], on="understand", size=130),
         T(["WHERE THE BRITISH", "FOUND HER"], on="found", size=120)],
    # ---- Belsen ----
    22: [P("aer_305911", focus=[0.15, 0.2, 0.85, 0.85], focus_on="emptied"),
         M(CEU, on="west", spots=[(DE, "GERMANY", None), (PL, "POLAND", None)],
           pins=[(AUSCHWITZ, "Auschwitz", None), (RAVENS, "Ravensbrück", "Ravensbrück"), (BELSEN, "Bergen-Belsen", "Bergen", -1)],
           routes=[([AUSCHWITZ, RAVENS], "first", 1.6), ([RAVENS, BELSEN], "March", 1.6)]),
         T(["NOW 21"], on="twenty", size=150)],
    23: [T(["BELSEN", "WAS COLLAPSING"], size=130),
         F("b_kramer", on="Kramer"),
         N("28,000", "ARRIVED, 4-13 APRIL", on="twenty"),
         T(["NOT ENOUGH FOOD.", "TYPHUS."], on="food", size=120)],
    24: [P("bel_womenhut", focus=[0.2, 0.0, 0.95, 0.9], focus_on="overcrowded"),
         T(["ARBEITSDIENSTFÜHRERIN", "IN CHARGE OF LABOUR"], on="became", size=96),
         T(["WORK PARTIES", "IN THE WOODS"], on="woods", size=120)],
    25: [T(["LIDIA SUNSCHEIN"], size=130),
         T(["A LOST RAG"], on="rag", size=140),
         T(["RUN. KNEEL. RISE.", "HALF AN HOUR."], on="run", size=110),
         T(["\"MAKING SPORT\""], on="name", marks=[("circle", "\"MAKING SPORT\"", "sport")], size=140)],
    26: [T(["SHE DID NOT", "DENY IT"], size=130),
         T(["TWO PARCELS", "OF MEAT"], on="parcels", size=130),
         T(["SPORT, UNTIL", "SOMEONE OWNED UP"], on="sport", size=110),
         T(["NOT REPORTED:", "\"PUNISHED ENOUGH\""], on="report", size=110)],
    27: [T(["REMEMBER", "THIS ADMISSION"], size=120),
         T(["HER DEFENCE:", "ONLY HER HAND"], on="hand", size=120),
         T(["A HAND,", "OR A STICK?"], on="line", marks=[("circle", "OR A STICK?", "carefully")], size=130)],
    28: [T(["15 APRIL 1945"], size=150),
         F("b_road", on="troops"),
         P("bel_shoes", on="found", focus=[0.1, 0.05, 0.95, 0.9], focus_on="familiar"),
         T(["SOME SS FLED.", "SOME STAYED."], on="Some", size=120),
         F("b_kramer2", on="Kramer"),
         T(["AND SO DID", "IRMA GRESE"], on="Irma", size=130)],
    29: [T(["BRITISH ARMY", "CAMERAMEN"], size=130),
         T(["LATER SHOWN", "AT NUREMBERG"], on="Nuremberg", size=120),
         T(["THE COMMANDER", "OF THE GUARD REGIMENT"], on="officer", size=104)],
    30: [F("b_sswomen"),
         P("bel_washing", on="Nine", focus=[0.1, 0.25, 0.95, 0.95], focus_on="doctor")],
    31: [F("b_ss"),
         T(["RUN BY THOSE", "WHO STAYED BEHIND"], on="stayed", size=110),
         T(["NOW PRISONERS", "THEMSELVES"], on="men", size=120),
         T(["WHO WAS", "RESPONSIBLE?"], on="responsible", size=130),
         T(["UNDER", "WHAT LAW?"], on="law", size=130)],
    # ---- Celle and Lüneburg ----
    32: [T(["FIVE MONTHS IN", "BRITISH CUSTODY"], size=110),
         T(["8 AUGUST 1945", "CELLE"], on="eighth", size=130),
         P("grese_mug", on="Sergeant", focus=[0.12, 0.05, 0.88, 0.92], focus_on="collar")],
    33: [P("grese_kramer", focus=[0.33, 0.2, 0.8, 0.88], focus_on="Kramer"),
         T(["SIX WEEKS LATER:", "THE DOCK"], on="Six", size=120)],
    34: [T(["MONDAY", "17 SEPTEMBER 1945"], size=120),
         F("u_truck", on="Lüneburg"),
         F("u_dock", on="gymnasium"),
         N("100+", "JOURNALISTS", on="hundred"),
         T(["\"THE FIRST CASE", "OF ITS KIND\""], on="first", size=120)],
    35: [T(["A BRITISH", "MILITARY COURT"], size=130),
         F("u_bench", on="president"),
         Bd([X(1, "PRESIDENT\nMAJ-GEN\nBERNEY-FICKLIN", 0.2, 0.4, w=0.24, rot=-2),
             X(2, "+ 4 OFFICERS", 0.42, 0.62, w=0.2, rot=1.5, on="four"),
             X(3, "JUDGE ADVOCATE\nC. L. STIRLING", 0.6, 0.36, w=0.24, rot=-1, on="Judge"),
             X(4, "PROSECUTOR\nCOL. T. M.\nBACKHOUSE", 0.82, 0.56, w=0.22, rot=1, on="prosecutor"),
             X(5, "DEFENCE:\nBRITISH OFFICERS\n+ A POLISH OFFICER", 0.36, 0.84, w=0.3, rot=-1, on="defended")],
            on="Beside")],
    36: [T(["DEFENDING GRESE:", "MAJOR L. S. W. CRANFIELD"], size=96),
         F("u_dock3", on="forty"),
         F("u_kramer", on="Josef"),
         T(["DR FRITZ KLEIN"], on="camp", size=130),
         F("u_unload", on="Male"),
         F("u_women", on="Sixteen"),
         T(["12 PRISONER", "FUNCTIONARIES"], on="twelve", size=120)],
    37: [T(["CHARGE 1: BELSEN", "CHARGE 2: AUSCHWITZ"], size=110),
         T(["GRESE:", "BOTH CHARGES"], on="Grese", size=130),
         Dc("lr018", on="words", views=(([0.15, 0.4, 0.85, 0.6], None),),
            marks=[("highlight", "responsible for the well-being", "responsible"),
                   ("highlight", "were together concerned as parties to the ill-treatment", "together")])],
    38: [Dc("lr018", cont=True, views=((V("lr018", "were together concerned as parties to the ill-treatment", 0.04, 0.06), None),)),
         T(["NOT ONE PERSON,", "NOT ONE DAY"], on="did", size=120),
         T(["\"TOGETHER\""], on="group", size=150),
         T(["+ \"ALLIED NATIONALS", "WHOSE NAMES", "ARE UNKNOWN\""], on="Allied", size=100)],
    39: [T(["WHY \"ALLIED", "NATIONALS\"?"], size=130),
         Dc("lr022", on="prosecutor", views=((V("lr022", "atrocities by Germans against Germans", 0.22, 0.08), None),),
            marks=[("highlight", "atrocities by Germans against Germans", "atrocities")]),
         T(["VICTIMS FROM", "COUNTRIES AT WAR", "WITH GERMANY"], on="citizens", size=110),
         T(["REMEMBER", "THAT DETAIL"], on="Remember", size=130)],
    40: [T(["THE PROSECUTION'S", "CASE"], size=130),
         T(["\"THOUSANDS,", "PROBABLY MILLIONS\""], on="deliberate", size=120),
         T(["\"A SHARE IN THAT", "JOINT ENDEAVOUR\""], on="share", size=110),
         Dc("lr023", on="criminal", views=((V("lr023", "criminal gang", 0.3, 0.08), None),),
            marks=[("underline", "criminal gang", "gang")])],
    41: [T(["\"THE SLIGHTEST", "SHADOW OF DOUBT\""], size=120),
         T(["\"PERSONAL ACTS OF", "DELIBERATE CRUELTY\""], on="personal", marks=[("underline", "DELIBERATE CRUELTY\"", "cruelty")], size=104),
         T(["A PROMISE,", "FOR ALL 45"], on="promise", size=120),
         F("u_women2", on="every"),
         T(["INCLUDING A GIRL", "FROM WRECHEN"], on="Including", size=110)],
    42: [F("u_dock2"),
         T(["THE DEFENCE:", "TWO TRIALS?"], on="lawyer", size=130),
         T(["REFUSED"], on="refused", size=170),
         T(["TWO CAMPS.", "TWO YEARS.", "ONE COURT."], on="two", size=110)],
    # ---- the evidence ----
    43: [T(["FIRST WITNESS:", "BRIG. HUGH GLYN HUGHES"], size=100),
         P("bel_bunks", on="huts", focus=[0.05, 0.05, 0.95, 0.95], focus_on="six"),
         T(["600 TO 1,000", "IN HUTS BUILT FOR 100"], on="thousand", size=104),
         T(["\"CALLOUS AND", "INDIFFERENT\""], on="callous", size=130)],
    44: [T(["THE SURVIVORS"], size=140),
         T(["SWORN STATEMENTS:", "AFFIDAVITS"], on="sworn", size=110),
         N("11", "PICKED HER OUT", on="eleven")],
    45: [T(["DORA SZAFRAN", "POLAND"], size=130),
         T(["ONE OF THE FEW", "ALLOWED A GUN"], on="allowed", size=110),
         T(["TWO GIRLS.", "A WINDOW."], on="window", size=130)],
    46: [T(["HANKA ROZENWAYG", "POLAND"], size=120),
         T(["KAPO:", "ILSE LOTHE"], on="kapo", size=130),
         T(["THE CLAIM:", "A DOG"], on="dog", marks=[("circle", "A DOG", "tore")], size=140),
         T(["MARKS STILL", "VISIBLE IN 1945"], on="marks", size=110)],
    47: [T(["SWORN", "STATEMENTS"], size=140),
         Bd([X(1, "EDITH TRIEGER\nAUGUST 1944:\nA SHOOTING", 0.22, 0.42, w=0.28, rot=-2),
             X(2, "KLARA LOBOWITZ\nSTONES HELD\nOVERHEAD", 0.52, 0.56, w=0.28, rot=1.5, on="Klara"),
             X(3, "KATHERINE NEIGER\nGLOVES ON\nBEFORE BEATINGS", 0.8, 0.4, w=0.28, rot=-1, on="Katherine")],
            on="Edith")],
    48: [T(["HELENA KOPPER", "PRISONER FUNCTIONARY"], size=110),
         T(["SENT ACROSS", "THE WIRE"], on="fetch", size=130),
         N("30", "A DAY, KOPPER CLAIMED", on="thirty")],
    49: [T(["IF ALL OF THIS", "WAS TRUE..."], size=120),
         T(["MAJOR", "CRANFIELD"], on="Cranfield", size=140),
         T(["ONE STORY", "AT A TIME"], on="one", size=130)],
    50: [T(["KOPPER'S STATEMENT:", "1942 TO 1944"], size=110),
         T(["IN THE WITNESS BOX:", "SEVEN MONTHS"], on="seven", size=110),
         T(["GRESE ARRIVED:", "MARCH 1943"], on="March", size=120),
         T(["30 A DAY, AND", "NO ONE ELSE SAW?"], on="thirty", size=110)],
    51: [T(["THE WINDOW", "STORY"], size=140),
         T(["NOT IN HER", "WRITTEN STATEMENT"], on="neither", size=110),
         T(["FRANZ HÖSSLER:", "THE WINDOWS", "COULD NOT OPEN"], on="Franz", size=110)],
    52: [T(["THE DOG"], size=150),
         T(["\"NEVER SEEN", "WITH A DOG\"?"], on="Several", size=120),
         T(["ELISABETH", "VOLKENRATH: NO DOG"], on="Volkenrath", size=110),
         Dc("lr055", on="Kramer", views=((V("lr055", "very seriously and very well", 0.3, 0.08), None),),
            marks=[("highlight", "very seriously and very well", "seriously")])],
    53: [Dc("lr055", cont=True, views=((V("lr055", "very seriously and very well", 0.12, 0.04), None),)),
         T(["MEANT AS", "A DEFENCE"], on="defence", size=130),
         T(["DID IT", "HELP HER?"], on="Whether", size=140)],
    54: [T(["THE MOST", "SURPRISING ARGUMENT"], size=110),
         T(["THE VICTIM:", "A HUNGARIAN"], on="victim", size=120),
         T(["HUNGARY FOUGHT", "ON GERMANY'S SIDE"], on="Hungary", size=110),
         T(["NOT AN", "ALLIED NATIONAL"], on="Allied", marks=[("underline", "ALLIED NATIONAL", "war")], size=120)],
    55: [T(["IT SOUNDS", "COLD"], size=150),
         T(["THE CHARGE,", "AS WRITTEN"], on="testing", size=120),
         T(["7 OCTOBER 1945:", "SHE TURNS 22, IN A CELL"], on="seventh", size=100),
         T(["8 OCTOBER:", "THE DEFENCE OPENS"], on="next", size=110)],
    # ---- her own words ----
    56: [T(["THE ACCUSED", "TAKES THE OATH"], size=120),
         T(["IRMA GRESE,", "IN HER OWN DEFENCE"], on="gave", size=110),
         T(["MORE THAN", "A DENIAL"], on="interesting", size=140)],
    57: [T(["SHE DENIED"], size=150),
         Bd([X(1, "NEVER MADE\nANYONE BLEED", 0.18, 0.4, w=0.22, rot=-2),
             X(2, "NEVER KICKED", 0.4, 0.6, w=0.2, rot=1.5, on="kicked"),
             X(3, "NEVER SHOT", 0.58, 0.36, w=0.18, rot=-1, on="shot"),
             X(4, "NO\nSELECTIONS", 0.74, 0.6, w=0.18, rot=2, on="selections"),
             X(5, "NO DOG", 0.88, 0.38, w=0.16, rot=-1.5, on="dog"),
             ST("\"ALL UNTRUE\"", 0.5, 0.84, w=0.3, on="untrue")],
            on="bleed")],
    58: [T(["THEN SHE", "ADMITTED THINGS"], size=130),
         T(["SELECTIONS", "WERE MADE"], on="selections", size=130),
         T(["HER DUTY:", "KEEPING ORDER"], on="order", size=130),
         T(["SHE BEAT THOSE", "WHO RAN AWAY"], on="beat", marks=[("underline", "WHO RAN AWAY", "parades")], size=120)],
    59: [T(["\"DID NOT KNOW\"", "WHAT THEY WERE FOR"], size=110),
         T(["A CELLOPHANE WHIP.", "A STICK."], on="whip", size=110),
         T(["AGAINST", "KRAMER'S ORDERS"], on="against", size=120),
         T(["SHE ORDERED", "OTHERS TO BEAT"], on="ordered", marks=[("underline", "OTHERS TO BEAT", "authority")], size=120)],
    60: [T(["WHAT THAT MEANS", "IN THIS COURTROOM"], size=110),
         T(["REASONABLE FORCE:", "NOT A WAR CRIME"], on="reasonable", size=110),
         T(["\"A SYSTEM", "OF CRUELTY\""], on="system", marks=[("underline", "OF CRUELTY\"", "cruelty")], size=140),
         T(["THE ACCUSED HERSELF:", "THE STICK. THE WHIP."], on="accused", size=100)],
    61: [T(["WHY SAY IT?"], size=150),
         T(["TRUE, AND", "NOT A CRIME?"], on="true", size=130),
         T(["SMALL ADMISSIONS,", "BIGGER DENIALS?"], on="small", size=110),
         T(["THE RECORD:", "ONLY WHAT SHE SAID"], on="only", size=110)],
    # ---- the law ----
    62: [T(["MID-NOVEMBER 1945"], size=130),
         T(["THE JUDGE ADVOCATE", "SUMS UP"], on="Judge", size=110),
         N("3", "THINGS THAT DECIDED IT", on="three")],
    63: [T(["1. THE", "AFFIDAVITS"], size=140),
         Dc("lr133", on="dangerous", views=((V("lr133", "dangerous material", 0.3, 0.08), None),),
            marks=[("highlight", "dangerous material", "material")]),
         T(["NEVER", "CROSS-EXAMINED"], on="Nobody", size=130),
         T(["ONE OR TWO", "WITNESSES ALONE?"], on="one", size=120)],
    64: [T(["2. ORDERS"], size=150),
         T(["\"WE DID WHAT", "WE WERE TOLD\"?"], on="Many", size=120),
         T(["A TEXTBOOK OF", "INTERNATIONAL LAW"], on="textbook", size=110),
         T(["LAWFUL", "ORDERS ONLY"], on="lawful", marks=[("underline", "LAWFUL", "only")], size=140)],
    65: [T(["3. THE MOST", "IMPORTANT"], size=140),
         Dc("lr134", on="mere", views=((V("lr134", "was not of itself enough", 0.04, 0.1), None),),
            marks=[("underline", "mere presence", "presence"), ("highlight", "was not of itself enough", "itself")]),
         T(["\"IDENTIFYING THEMSELVES", "WITH THE SYSTEM\""], on="identifying", size=100)],
    66: [T(["THE QUESTION"], size=150),
         T(["NOT:", "WAS SHE THERE?"], on="Not", size=130),
         T(["BUT: WAS SHE PART", "OF THE SYSTEM?"], on="question", marks=[("circle", "OF THE SYSTEM?", "system")], size=110),
         T(["THE STICK. THE WHIP.", "THE PARADES."], on="stick", size=110)],
    # ---- verdict and sentence ----
    67: [T(["SATURDAY", "17 NOVEMBER 1945"], size=120),
         N("30", "GUILTY", on="Thirty"),
         N("14", "ACQUITTED", on="Fourteen"),
         Dc("lr135", on="One", views=(([0.16, 0.585, 0.84, 0.775], None),))],
    68: [Dc("lr135", cont=True, views=((V("lr135", "guilty on both charges", 0.26, 0.035), None),),
            marks=[("highlight", "guilty on both charges", "both"), ("underline", "Volkenrath, Grese and Lobauer", "Grese")])],
    69: [T(["\"VERY PRECISELY\""], size=140),
         Dc("lr136", on="struck", views=((V("lr136", "Ewa Gryka and Hanka Rosenwayg", 0.26, 0.06), None),),
            marks=[("highlight", "Ewa Gryka and Hanka Rosenwayg", "Gryka")]),
         T(["HANKA ROZENWAYG:", "THE DOG"], on="woman", size=120),
         T(["ILSE LOTHE:", "ACQUITTED"], on="acquitted", size=130)],
    70: [T(["THE BELSEN CHARGE:", "MORE NAMES STRUCK OUT"], size=104),
         T(["ANNA KIS, SARA KOHN", "HUNGARIANS"], on="Anna", size=110),
         T(["CRANFIELD'S", "ARGUMENT"], on="Cranfield", size=130),
         T(["REASONS?", "NOT RECORDED"], on="why", size=130)],
    71: [T(["NOT FOR", "THE DOG"], size=150),
         T(["NOT FOR ONE", "NAMED KILLING"], on="named", size=120),
         T(["\"TOGETHER CONCERNED", "AS PARTIES\""], on="together", marks=[("underline", "AS PARTIES\"", "parties")], size=110)],
    72: [T(["MITIGATION"], size=150),
         T(["MAJOR CRANFIELD,", "ONE LAST TIME"], on="Cranfield", size=110),
         Dc("lr137", on="reminded", views=((V("lr137", "conscripted into the concentration camp service", 0.3, 0.06), None),),
            marks=[("underline", "conscripted into the concentration camp service", "conscripted")])],
    73: [Dc("lr137", cont=True, views=((V("lr137", "appalling atmosphere of Auschwitz", 0.06, 0.04), None),
                                     (V("lr137", "Nazi propaganda machine", 0.3, 0.05), "educated")),
            marks=[("highlight", "a girl of only nineteen", "nineteen"), ("highlight", "appalling atmosphere of Auschwitz", "appalling"),
                   ("underline", "Nazi propaganda machine", "propaganda")])],
    74: [T(["MAJOR WINWOOD,", "FOR KRAMER"], size=120),
         T(["THE SMALL", "FIGURES?"], on="small", size=140),
         F("e_bench", on="Nuremberg"),
         T(["\"...NOT BE EXCEEDED", "AT NUREMBERG?\""], on="exceed", size=110)],
    75: [Dc("lr139", views=((V("lr139", "sentenced to death by hanging", 0.32, 0.07), None),),
            marks=[("underline", "sentenced to death by hanging", "hanging"), ("highlight", "Volkenrath and Grese", "Grese")])],
    76: [Dc("lr139", cont=True, views=((V("lr139", "Ehlert and Kopper", 0.3, 0.05), None),),
            marks=[("circle", "Auerdzieg, Lobauer", "Lobauer"), ("underline", "Ehlert and Kopper", "Ehlert")]),
         T(["EVERY SS WOMAN", "GUILTY AT AUSCHWITZ:", "SENTENCED TO HANG"], on="Every", size=100)],
    77: [T(["IF YOU HAVE", "WATCHED THIS FAR"], size=120),
         T(["NEXT IN", "THIS SERIES"], on="next", size=130),
         T(["ISRAEL, 1960:", "ADOLF EICHMANN"], on="Israel", size=120)],
    78: [T(["THREE DAYS LATER:", "20 NOVEMBER 1945"], size=110),
         F("e_mp", on="opened"),
         F("e_dockw", on="Twenty"),
         T(["IRMA GRESE:", "ALREADY SENTENCED"], on="Irma", size=120)],
    79: [T(["NO REACTION.", "THEN TEARS."], size=130),
         T(["SENT UP FOR", "CONFIRMATION"], on="confirmation", size=120),
         T(["\"CONFIRMED BY SUPERIOR", "MILITARY AUTHORITY\""], on="confirmed", size=100)],
    # ---- Hamelin ----
    80: [T(["8 DECEMBER 1945"], size=140),
         M(NW, on="moved", spots=[(DE, "", None)], pins=[(LUENEBURG, "Lüneburg", "Lüneburg"), (HAMELIN, "Hamelin", "Hamelin")],
           routes=[([LUENEBURG, HAMELIN], "Hamelin", 1.5)]),
         F("h_road", on="Weser"),
         T(["THE HANGMAN:", "ALBERT PIERREPOINT"], on="hangman", size=110)],
    81: [T(["THURSDAY", "13 DECEMBER 1945"], size=120),
         T(["THE SIGNED", "DEATH WARRANTS"], on="signed", size=120),
         Bd([X(1, "09:34\nVOLKENRATH", 0.22, 0.44, w=0.24, rot=-2),
             X(2, "10:03\nGRESE", 0.5, 0.52, w=0.22, rot=1.5, on="Grese"),
             X(3, "10:38\nBORMANN", 0.78, 0.42, w=0.24, rot=-1, on="Bormann")],
            strings=[(0, 1, "Grese"), (1, 2, "Bormann")], on="Volkenrath"),
         T(["EIGHT MEN,", "THE SAME DAY"], on="Eight", size=120)],
    82: [T(["THE LAST", "MOMENTS"], size=150),
         T(["NO RELIABLE", "SOURCE"], on="reliable", size=140),
         T(["A TIME.", "A NAME."], on="time", size=150),
         T(["22 YEARS,", "2 MONTHS"], on="twenty", size=150)],
    83: [T(["NOT RETURNED", "TO THEIR FAMILIES"], size=110),
         T(["BURIED INSIDE", "THE PRISON WALLS"], on="buried", size=120),
         T(["1954:", "AM WEHL CEMETERY"], on="1954", size=120),
         T(["1986:", "THE GRAVE LEVELLED"], on="1986", size=120)],
    # ---- the answer ----
    84: [T(["WHY WAS SHE HANGED", "AT JUST 22?"], size=110),
         T(["NOT HER AGE.", "NOT ONE CRIME."], on="Not", size=120),
         T(["PART OF", "THE SYSTEM?"], on="part", size=140),
         T(["WITNESS AFTER", "WITNESS"], on="Witness", size=130),
         T(["DENIED: THE SHOOTINGS, THE DOG", "ADMITTED: THE STICK, THE WHIP"], on="deny", size=84)],
    85: [T(["CONSCRIPTED?", "OR DID SHE ASK?"], size=120),
         T(["THE COURT DID NOT", "NEED TO DECIDE"], on="decide", size=110),
         Bd([X(1, "18\nRAVENSBRÜCK", 0.22, 0.44, w=0.24, rot=-2),
             X(2, "19-20\nAUSCHWITZ", 0.5, 0.56, w=0.24, rot=1.5, on="Auschwitz"),
             X(3, "21\nBELSEN", 0.78, 0.42, w=0.22, rot=-1, on="Belsen")],
            strings=[(0, 1, "Auschwitz"), (1, 2, "Belsen")], on="Ravensbrück")],
    86: [T(["HER SISTER'S WORDS"], size=130),
         T(["HER COMMANDANT'S", "WORDS"], on="commandant", size=130),
         T(["BOTH TRYING", "TO SAVE HER"], on="Both", size=130),
         T(["THE SECOND", "SENTENCE"], on="second", marks=[("underline", "SENTENCE", "meant")], size=150)],
}

# ---------------- archive sound (native audio, no narration) ----------------
AUD = "/home/user/footage/grese/aud/"
B10 = "/home/user/footage/grese/raw/B10263.mp4"
SYNC = {
    # NARA 111-ADC-10263 (British army footage, US Nuremberg film): the Royal Artillery commander at Belsen.
    29: [("b10a", 14.0, 82.6, "the officer commanding the Royal Artillery regiment guarding Belsen, April 1945: 'Our most unpleasant task has been making the SS... bury the dead...'")],
    # The doctor in charge of the women's section, 24 April 1945, through an interpreter (cannibalism passage 144-174 left out).
    30: [("b10b", 99.0, 143.6, "the prisoner doctor of the women's section, Belsen, 24 April 1945 (interpreter): no beds, one-twelfth of a loaf, typhus"),
         ("b10c", 174.3, 205.4, "the prisoner doctor (interpreter): no medicines; the Red Cross chocolate kept by the commandant")],
}
SYNC_SRC = {"b10a": B10, "b10b": B10, "b10c": B10}
SKIP = set()
# English subtitles (the sound is English), machine-transcribed and checked against the picture; times relative to clip start
SUBS = {
    "b10a": [(0.0, 6.9, "I am the officer commanding the regiment of Royal Artillery guarding this camp."),
             (7.5, 15.8, "Our most unpleasant task has been making the SS, of which there are about 50, bury the dead."),
             (17.3, 27.0, "Up to press, we have buried about 17,000 people, and we expect to bury about half as much again."),
             (28.6, 32.6, "When we came here, conditions were indescribable."),
             (33.9, 39.3, "The people had had no food for six days, and were eating turnips."),
             (41.9, 48.3, "The cookhouses have now been organised, and although they have to be guarded"),
             (48.3, 55.0, "so that everybody gets a fair share of the food, things are now going fairly well."),
             (56.6, 63.1, "The officers and men regard this job as a duty that has to be performed,"),
             (63.1, 68.4, "and none of us are likely to forget what the German people have done here.")],
    "b10b": [(0.2, 5.0, "This is the doctor in charge of the female section of the concentration camp, Bergen-Belsen."),
             (5.6, 7.3, "She was a prisoner at this camp."),
             (11.7, 13.0, "She says..."),
             (19.6, 23.8, "...there were no covers, straw sacks or beds of any kind."),
             (24.5, 26.6, "Persons had to lie directly on the ground."),
             (27.4, 31.2, "They were given one twelfth of a loaf of bread and some watery soup daily."),
             (33.0, 36.1, "Almost 75 percent of the people were bloated from hunger."),
             (37.2, 39.4, "An epidemic of typhus broke out."),
             (40.0, 44.5, "250 women and thousands of men died daily.")],
    "b10c": [(0.4, 7.6, "No medicines were available, because the SS men had collected everything."),
             (9.8, 14.6, "Two days before the British Army came, the first Red Cross food was distributed."),
             (16.1, 22.0, "Two months before, 150 kilograms of chocolate had been sent to the children of the camp."),
             (23.2, 25.0, "Ten kilograms were distributed."),
             (25.0, 31.0, "The rest the commandant kept for himself, and used as barter to his personal advantage.")],
}

# subscribe calls: (beat, word for the subscribe click, word for the bell click)
CTA = [(4, "subscribe", "bell"), (77, "subscribe", "bell")]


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

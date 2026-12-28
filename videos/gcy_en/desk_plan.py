"""Shot plan for 'Who Gave Hermann Göring the Cyanide Before His Hanging?' (desk engine, Stalin/Doctors' Plot style:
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
DOC = "/home/user/footage/gcy/photos/"
PH = "/home/user/footage/gcy/photos/"
HOOK = int(os.environ.get("HOOK", "999"))
cursor = {k: v[1] for k, v in SEG.items()}
PROBLEMS = []
PHOTO_OK = {"cells": 2}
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
AT, DE, LU = "040", "276", "442"
BERLIN, NBG, MUNICH = [13.40, 52.52], [11.08, 49.45], [11.58, 48.14]
RADSTADT, KITZ, MONDORF = [13.46, 47.38], [12.39, 47.45], [6.28, 49.50]
GER = [5, 46.5, 17, 55.5]
AUS = [8.5, 45.8, 17.5, 49.6]
LUXV = [3.5, 48.6, 9.0, 51.0]
CEU = [4, 45, 24, 56]
CAP = "/home/user/footage/gcy/raw/A4420.mp4"
D21 = "/home/user/footage/gcy/raw/A10021.mp4"
D14 = "/home/user/footage/gcy/raw/A10014.mp4"


# ---------------- the plan: beat id -> shots ----------------
PLAN = {
    0: [F("r8_wall"), P("cells", on="guard", focus=[0.55, 0.15, 1.0, 0.9], focus_on="door"),
        T(["15 OCTOBER 1946", "HOURS BEFORE THE GALLOWS"], on="hours", size=96)],
    1: [F("p_sentry2"), F("d21_g1", on="Göring"),
        T(["CYANIDE."], on="cyanide", marks=[("circle", "CYANIDE.", "possibly")], size=150)],
    2: [T(["WHO GAVE", "HERMANN GÖRING", "THE CYANIDE?"], marks=[("underline", "THE CYANIDE?", "cyanide")], size=120),
        F("d16_dock", on="hide"),
        Bd([X(1, "AN AMERICAN\nOFFICER?", 0.25, 0.42, w=0.3, rot=-2),
            X(2, "A 19-YEAR-OLD\nGUARD?", 0.55, 0.36, w=0.3, rot=1.5, on="nineteen"),
            X(3, "A WOMAN\nNOBODY\nHAS FOUND?", 0.78, 0.5, w=0.28, rot=-1, on="woman")], on="officer")],
    3: [F("s_mps"), T(["60 YEARS LATER:", "A CONFESSION"], on="Sixty", marks=[("underline", "A CONFESSION", "did")], size=110),
        F("g_balc1", on="Tonight")],
    4: [F("p_sentry"), P("andrus", on="Andrus"), F("en_dock", on="leaders")],
    5: [T(["NOT ESCAPE.", "SUICIDE."], marks=[("circle", "SUICIDE.", "Suicide")], size=140),
        F("d14_bench", on="world"), F("p_sentry2", on="remembered")],
    6: [P("cells", focus=[0.6, 0.2, 1.0, 0.85], focus_on="window"),
        T(["ONE GUARD.", "ONE MAN.", "AROUND THE CLOCK."], on="guard", marks=[("underline", "ONE MAN.", "one")], size=110)],
    7: [P("hessdoor", focus=[0.2, 0.1, 0.8, 0.95], focus_on="Hess"),
        T(["\"IS GUARDED CONSTANTLY,", "PRIMARILY TO THWART", "ANY ATTEMPT AT SUICIDE.\""], on="guarded",
          marks=[("underline", "ANY ATTEMPT AT SUICIDE.\"", "suicide")], size=86)],
    8: [Bd([X(1, "HANDS OUTSIDE\nTHE BLANKET", 0.26, 0.38, w=0.32, rot=-2),
            X(2, "TABLES BUILT\nTO COLLAPSE", 0.68, 0.34, w=0.3, rot=2, on="tables"),
            X(3, "BELTS, TIES,\nRAZOR BLADES", 0.42, 0.66, w=0.32, rot=1, on="Belts"),
            ST("TAKEN AWAY", 0.74, 0.76, w=0.3, on="taken")])],
    9: [F("p_sentry3"), T(["ROBERT LEY", "SUICIDE IN HIS CELL, OCTOBER 1945"], on="Robert", size=92),
        F("p_mp", on="tighter")],
    10: [T(["THE PRISONER ANDRUS", "MOST WANTED TO HANG"], size=100), F("d17_dock", on="Hitler's"),
         F("g_close", on="Reichsmarschall")],
    11: [T(["17 MONTHS EARLIER"], marks=[("underline", "17 MONTHS EARLIER", "seventeen")], size=130),
         F("g_walk2", on="walked"), F("g_car", on="carrying")],
    12: [T(["MAY 1945"], size=150),
         M(CEU, on="Berlin", spots=[(DE, "GERMANY", None), (AT, "AUSTRIA", "west")], pins=[(BERLIN, "Berlin", "Berlin")])],
    13: [M(AUS, spots=[(AT, "AUSTRIA", None)], pins=[(RADSTADT, "Radstadt, 9 May 1945", "Radstadt")]),
         F("g_balc1", on="cameramen")],
    14: [F("g_close"), F("g_balc2", on="balcony"), F("g_point", on="reception")],
    15: [F("g_luft"), T(["THE GREATEST THIEF", "OF THE NAZI REGIME"], on="thief", marks=[("underline", "THE GREATEST THIEF", "thief")], size=100),
         F("loot", on="loot")],
    16: [F("g_hq"), F("g_car3", on="Soldiers"), F("g_walk", on="led"), F("g_guard", on="guard")],
    18: [F("e_table"), F("e_emmy", on="Emmy"), F("e_stairs", on="arrested"),
         T(["DOUGLAS KELLEY", "ARMY PSYCHIATRIST"], on="Kelley", size=100), F("e_edda", on="girl"), F("e_garden", on="believing")],
    19: [M(LUXV, spots=[(LU, "LUXEMBOURG", None)], pins=[(MONDORF, "Mondorf-les-Bains: 'Ashcan'", "Ashcan")]),
         T(["PALACE HOTEL", "ELECTRIFIED FENCE", "GUARD TOWERS"], on="Palace", marks=[("underline", "ELECTRIFIED FENCE", "electrified")], size=100),
         T(["COMMANDANT:", "COL. BURTON ANDRUS"], on="commandant", size=100)],
    20: [N("86", "NAZI LEADERS"),
         Bd([X(1, "RAZOR BLADES", 0.25, 0.35, w=0.28, rot=-2), X(2, "NECKTIES", 0.6, 0.3, w=0.24, rot=2, on="neckties"),
             X(3, "SUSPENDERS", 0.4, 0.6, w=0.26, rot=1, on="suspenders"), ST("CONFISCATED", 0.72, 0.72, w=0.32, on="confiscated")], on="razor"),
         N("270 LB", "ON ARRIVAL", on="270"), N("-60 LB", "ON THE CAMP DIET", on="sixty")],
    21: [T(["ADDICTED TO", "PAINKILLERS"], marks=[("underline", "PAINKILLERS", "painkillers")], size=130),
         F("g_car2", on="searching")],
    22: [F("g_room"), T(["A \"THIRD CAPSULE\""], on="third", marks=[("circle", "\"THIRD CAPSULE\"", "capsule")], size=130),
         N("3", "CAPSULES", on="Remember")],
    23: [M(GER, spots=[(DE, "GERMANY", None)], pins=[(NBG, "Nuremberg, August 1945", "Nuremberg")]),
         F("en_ext", on="Palace"), F("p_gate", on="Andrus"),
         T(["AND HIS POISON?"], on="poison", size=130)],
    24: [F("s_tank"), F("p_sentry2", on="white"), F("p_cp", on="Army"), F("p_bn", on="Battalion"), F("p_mp", on="privates")],
    25: [F("en_court"), F("r3_court", on="ran"), F("en_dock", on="star"), F("d09_dock", on="whispered"),
         T(["PUT IN SOLITARY"], on="solitary", marks=[("underline", "SOLITARY", "influence")], size=130)],
    26: [F("r3_docs"), T(["ROBERT JACKSON", "U.S. CHIEF PROSECUTOR"], on="Jackson", size=100),
         F("fdr_shop", on="Kristallnacht"),
         T(["SEIZING THE PROPERTY", "OF GERMANY'S JEWS"], on="seizing", size=100), F("r3_court", on="British"), N("50", "ESCAPED AIRMEN MURDERED", on="fifty"),
         T(["THE JEWS OF HUNGARY"], on="Hungary", size=110)],
    27: [F("d19_bench"),
         Bd([X(1, "THE GESTAPO", 0.27, 0.32, w=0.28, rot=-2),
             X(2, "THE FIRST\nCONCENTRATION\nCAMPS", 0.66, 0.36, w=0.3, rot=2, on="concentration"),
             X(3, "THE WAR", 0.3, 0.68, w=0.24, rot=1, on="war"),
             X(4, "THE PLUNDER\nOF EUROPE", 0.68, 0.7, w=0.3, rot=-1.5, on="plundered")], on="Gestapo")],
    28: [T(["THE VICTIMS", "WERE MADE TO PAY"], size=110),
         T(["1 BILLION", "REICHSMARKS"], on="billion", marks=[("circle", "1 BILLION", "billion")], size=140),
         T(["THE INSURANCE MONEY", "WENT TO THE STATE"], on="insurance", size=100)],
    29: [T(["31 JULY 1941"], size=150),
         T(["\"NECESSARY PREPARATIONS\"", "FOR A \"TOTAL SOLUTION", "OF THE JEWISH QUESTION\""], on="necessary",
           marks=[("underline", "FOR A \"TOTAL SOLUTION", "total")], size=88),
         F("d17_dock", on="documents")],
    30: [F("p_sentry3"), F("d17_dock2", on="joking"),
         T(["SIX MILLION", "MURDERED"], on="six", size=130)],
    31: [Bd([X(1, "GUSTAVE GILBERT\nPRISON PSYCHOLOGIST", 0.3, 0.38, w=0.36, rot=-2),
             X(2, "DOUGLAS KELLEY\nARMY PSYCHIATRIST", 0.7, 0.4, w=0.36, rot=2, on="Douglas")], on="Gustave"),
         N("138", "IQ SCORE", on="138")],
    32: [T(["\"AMIABLE", "PSYCHOPATH\""], marks=[("circle", "PSYCHOPATH\"", "psychopath")], size=140),
         F("d21_g1", on="Kelley"), T(["NO SIGN", "OF POISON"], on="nothing", size=130)],
    33: [F("d14_read"), F("d11_bench", on="thirtieth"), F("d16_dock", on="guilty")],
    36: [F("s_rifles"), F("s_check", on="cameras"), F("d09_dock", on="microphones")],
    37: [T(["THE PAUSE IS IN", "THE ORIGINAL RECORDING"], size=100),
         T(["LORD JUSTICE LAWRENCE", "PRESIDENT OF THE TRIBUNAL"], on="Lawrence", size=96),
         T(["MORE THAN", "A MINUTE"], on="minute", marks=[("underline", "A MINUTE", "passes")], size=130),
         F("d09_dock", on="again")],
    38: [T(["\"...SENTENCES YOU TO", "DEATH BY HANGING.\""], marks=[("underline", "DEATH BY HANGING.\"", "hanging")], size=110),
         F("d07_rise", on="request"),
         T(["SHOT LIKE A SOLDIER?", "REFUSED."], on="Allied", marks=[("circle", "REFUSED.", "no")], size=110)],
    41: [F("r8_wall"), T(["TOLD IN HIS CELL", "BY GUSTAVE GILBERT"], on="Gilbert", size=100),
         T(["WHERE THE MYSTERY", "BEGINS"], on="letter", size=120)],
    42: [F("s_line"), T(["THE PRISON GYMNASIUM:", "THREE GALLOWS"], on="gymnasium", size=100),
         T(["THE HANGMAN:", "M/SGT. JOHN C. WOODS"], on="hangman", size=100)],
    43: [F("r8_corr"), F("r8_win", on="sentry"), T(["HANDS OUTSIDE", "THE BLANKET"], on="hands", size=120)],
    44: [Bd([X(0, "15 OCTOBER,\nLATE EVENING", 0.5, 0.14, w=0.3, rot=0),
             X(1, "HAND TO\nTHE MOUTH", 0.22, 0.4, w=0.26, rot=-2, on="hand"),
             X(2, "AN ODD\nNOISE", 0.46, 0.3, w=0.22, rot=1.5, on="noise"),
             X(3, "A TWITCH", 0.7, 0.36, w=0.22, rot=-1, on="twitch"),
             X(4, "THE SENTRY\nSHOUTS", 0.34, 0.66, w=0.26, rot=1, on="shouted"),
             ST("DOCTOR AND CHAPLAIN RUN IN", 0.66, 0.74, w=0.42, on="doctor")])],
    45: [T(["GLASS IN", "HIS MOUTH"], marks=[("circle", "GLASS", "glass")], size=130),
         T(["A SMELL", "OF CYANIDE"], on="smell", size=130),
         F("d21_g1", on="Hermann"),
         T(["A BRASS CASE", "FOR A GLASS CAPSULE"], on="brass", size=110)],
    46: [T(["ASKED FOR THE LAST RITES.", "REFUSED."], marks=[("underline", "REFUSED.", "refused")], size=100)],
    47: [F("s_guards"), T(["LT. JEAN WILLIS"], on="Jean", marks=[("underline", "JEAN WILLIS", "first")], size=120),
         T(["PARTICLES OF GLASS", "ON HIS LIPS"], on="particles", size=110)],
    48: [F("s_tank2"), F("p_sentry3", on="Andrus"), T(["A GUARD AT", "THE WINDOW"], on="guard", size=130)],
    49: [F("s_street"), T(["\"DISCOVERED AT ONCE", "BY THE SENTINEL", "WHO WATCHED.\""], on="discovered", size=100),
         T(["WHERE DID THE", "POISON COME FROM?"], on="nobody", marks=[("underline", "POISON", "poison")], size=110)],
    50: [F("d09_dock"), T(["JOACHIM VON RIBBENTROP"], on="Joachim", size=110), N("1:30", "IN THE MORNING", on="half")],
    51: [T(["ACCORDING TO", "ANDRUS"], size=110),
         T(["\"I'LL SEE", "YOU AGAIN.\""], on="whispered", size=140),
         T(["KINGSBURY SMITH", "INTERNATIONAL NEWS SERVICE"], on="Kingsbury", size=96)],
    52: [N("10", "MEN HANGED"), T(["SHOWN TO", "THE WITNESSES"], on="witnesses", size=120),
         F("s_jeep", on="secret")],
    53: [M(GER, spots=[(DE, "GERMANY", None)], pins=[(MUNICH, "Munich: cremated", "Munich")]),
         T(["NO ANSWER"], on="answer", size=150)],
    54: [T(["THE HANGMAN", "JOHN C. WOODS"], size=110),
         T(["\"I HANGED THOSE TEN NAZIS", "...AND I AM PROUD OF IT.\""], on="hanged", size=92),
         T(["NOT ELEVEN."], on="eleven", marks=[("circle", "ELEVEN.", "missing")], size=150)],
    55: [T(["HE HAD", "LEFT LETTERS"], size=130), F("d21_g1", on="confession")],
    56: [T(["\"I HAVE ALWAYS HELD", "THE CAPSULE OF POISON", "WITH ME...\""], marks=[("underline", "THE CAPSULE OF POISON", "poison")], size=96),
         T(["\"THE THIRD CAPSULE IS STILL", "IN MY SMALL SUITCASE", "IN THE ROUND BOX OF SKIN CREAM\""], on="third",
           marks=[("underline", "IN THE ROUND BOX OF SKIN CREAM\"", "cream")], size=84)],
    57: [F("g_close"),
         T(["\"I WILL NOT FACILITATE", "EXECUTION OF GERMANY'S", "REICHSMARSCHALL BY HANGING!\""], on="However", size=88),
         T(["\"LIKE THE", "GREAT HANNIBAL\""], on="Hannibal", size=130)],
    58: [F("d17_dock"), T(["NOBODY HELPED."], on="Nobody", size=140),
         T(["PERHAPS", "TOO NEAT."], on="Perhaps", size=140)],
    59: [F("s_facade"), T(["25 OCTOBER 1946"], on="twenty", marks=[("underline", "25 OCTOBER 1946", "ten")], size=130)],
    60: [T(["THE COMMISSION AGREED"], size=110), F("g_point", on="surrendered"),
         T(["\"...IN THE CAVITY", "OF HIS UMBILICUS\""], on="cavity", size=120)],
    61: [Bd([X(1, "HIS NAVEL", 0.25, 0.36, w=0.26, rot=-2),
             X(2, "HIS DIGESTIVE\nTRACT", 0.62, 0.34, w=0.3, rot=2, on="digestive"),
             X(3, "UNDER THE RIM\nOF THE TOILET", 0.42, 0.66, w=0.32, rot=1, on="toilet"),
             ST("THE COMMISSION'S THEORIES", 0.72, 0.8, w=0.42, on="extraordinary")])],
    62: [F("s_pass"), T(["\"SECURITY MEASURES", "TAKEN WERE PROPER\""], on="Security", size=110),
         T(["CASE CLOSED."], on="Case", marks=[("underline", "CASE CLOSED.", "closed")], size=150)],
    63: [T(["THE SECOND", "CAPSULE"], size=140), T(["IN HIS LUGGAGE?", "IN THE JAR OF CREAM?"], on="luggage", size=110)],
    64: [T(["THE OFFICIAL ANSWER:", "HE DID IT ALONE"], size=110), F("d16_dock", on="believe"),
         T(["WHY DID", "HE WAIT?"], on="wait", marks=[("circle", "WAIT?", "wait")], size=150)],
    65: [Bd([X(0, "IF HE HAD IT ALL ALONG...", 0.5, 0.14, w=0.44, rot=0),
             X(1, "MONDORF", 0.2, 0.4, w=0.22, rot=-2, on="Mondorf"),
             X(2, "THE TRIAL", 0.44, 0.3, w=0.22, rot=1.5, on="trial"),
             X(3, "THE SENTENCE", 0.68, 0.36, w=0.24, rot=-1, on="sentence"),
             X(4, "THE LAST\nNIGHT", 0.5, 0.64, w=0.24, rot=1, on="last"),
             ST("UNLESS HE ONLY GOT IT AT THE END", 0.5, 0.86, w=0.6, on="Unless")])],
    66: [T(["MICHAEL MARRUS", "HISTORIAN"], size=110),
         T(["\"IT WAS OBVIOUSLY", "A VERY LIGHT INQUIRY.\""], on="obviously", size=110),
         F("d11_bench", on="decades")],
    67: [F("g_car2"), T(["THE PRISON", "STOREROOM"], on="storeroom", size=130),
         T(["WHO HELD", "THE KEY?"], on="key", marks=[("circle", "THE KEY?", "key")], size=140)],
    68: [F("p_mp"), T(["LT. JACK WHEELIS"], on="Jack", size=120),
         T(["A KEY TO", "THE STOREROOM"], on="key", size=120)],
    69: [F("g_luft"),
         Bd([X(1, "A GOLD\nWRISTWATCH", 0.26, 0.38, w=0.3, rot=-2),
             X(2, "A PEN", 0.6, 0.32, w=0.2, rot=2, on="pen"),
             X(3, "A CIGARETTE\nCASE", 0.42, 0.66, w=0.3, rot=1, on="cigarette"),
             ST("FROM GÖRING", 0.74, 0.76, w=0.3, on="Gifts")], on="gold")],
    70: [T(["BEN SWEARINGEN, 1984"], size=110), F("g_car3", on="luggage"),
         T(["OR DID HE LET", "GÖRING REACH IT?"], on="let", size=110)],
    71: [T(["A HOLE IN", "THE STORY"], size=130), F("g_guard", on="prisoner"),
         T(["WHEELIS DIED", "BEFORE THE BOOK"], on="Wheelis", size=120)],
    72: [T(["FEBRUARY 2005"], size=140), T(["LOS ANGELES TIMES"], on="Los", size=120),
         N("78", "YEARS OLD", on="seventy"), T(["\"I GAVE IT", "TO HIM.\""], on="gave", size=150)],
    73: [T(["HERBERT LEE STIVERS"], on="Herbert", size=120), F("p_bn", on="Company"),
         F("d07_dock", on="honour"), F("d07_rise", on="escort")],
    75: [F("d21_g3"), T(["\"GOERING WAS A", "VERY PLEASANT GUY\""], on="pleasant", size=110), T(["\"MONA\""], on="Mona", size=150)],
    76: [Bd([X(1, "MONA", 0.5, 0.26, w=0.2, rot=-1),
             X(2, "ERICH", 0.28, 0.58, w=0.2, rot=-2, on="Erich"),
             X(3, "MATHIAS", 0.72, 0.58, w=0.22, rot=2, on="Mathias"),
             ST("\"A VERY SICK MAN\"", 0.5, 0.84, w=0.42, on="sick")], strings=[(1, 2, "Erich"), (1, 3, "Mathias")])],
    77: [F("d07_rise"), T(["TWICE: NOTES", "IN A FOUNTAIN PEN"], on="hidden", marks=[("underline", "IN A FOUNTAIN PEN", "pen")], size=110),
         T(["THE THIRD TIME:", "A CAPSULE"], on="third", marks=[("circle", "A CAPSULE", "capsule")], size=120),
         T(["ABOUT TWO WEEKS", "BEFORE THE EXECUTIONS"], on="roughly", size=100)],
    78: [T(["\"I NEVER SAW", "MONA AGAIN.\""], size=130), T(["\"I GUESS", "SHE USED ME.\""], on="guess", size=130),
         T(["\"I WOULD HAVE NEVER", "KNOWINGLY TAKEN SOMETHING IN...\""], on="knowingly", size=92)],
    79: [N("60", "YEARS OF SILENCE"), T(["\"WHY WOULD HE WAIT", "ALL THAT TIME?\""], on="why", size=110)],
    80: [T(["ONLY WHEN HE COULD", "NO LONGER BE PROSECUTED"], marks=[("underline", "NO LONGER BE PROSECUTED", "prosecuted")], size=96)],
    81: [Bd([X(0, "HOLES IN HIS STORY", 0.5, 0.13, w=0.36, rot=0),
             X(1, "MONA, ERICH, MATHIAS:\nNEVER IDENTIFIED", 0.3, 0.38, w=0.4, rot=-2, on="Mona"),
             X(2, "NOBODY ELSE\nSAW THE PEN", 0.72, 0.34, w=0.3, rot=2, on="Nobody"),
             X(3, "THE ARMY:\nNO COMMENT", 0.4, 0.66, w=0.3, rot=1, on="Army"),
             ST("THEN GÖRING'S LETTER LIED", 0.7, 0.8, w=0.42, on="lie")])],
    82: [T(["\"IT DOESN'T SOUND LIKE", "SOMETHING MADE UP.\""], size=100),
         T(["\"THERE'S NO WAY IN THE WORLD", "IT CAN BE PROVEN.\""], on="Another", size=92),
         T(["\"IS THIS STORY PLAUSIBLE?", "WELL, JUST BARELY IT IS.\""], on="plausible",
           marks=[("underline", "WELL, JUST BARELY IT IS.\"", "barely")], size=92)],
    83: [T(["WEAKER CLAIMS"], size=140), T(["NED PUTZELL", "OSS VETERAN, 2003"], on="Ned", size=110),
         T(["NOT A PILL:", "A GLASS CAPSULE"], on="bit", marks=[("underline", "A GLASS CAPSULE", "capsule")], size=110)],
    84: [T(["DOUGLAS KELLEY", "ARMY PSYCHIATRIST"], size=110), F("d16_dock", on="Göring's"),
         T(["\"AN ADMIRABLY DEFIANT ACT\""], on="admirably", size=110)],
    85: [T(["A SOUVENIR:", "GÖRING'S PAINKILLER CAPSULES"], marks=[("underline", "GÖRING'S PAINKILLER CAPSULES", "painkiller")], size=96)],
    86: [T(["1 JANUARY 1958"], size=140), T(["POTASSIUM CYANIDE"], on="potassium", size=130),
         T(["HIS FAMILY", "DISPUTES THE MATCH"], on="family", size=110)],
    87: [F("s_tank3"), T(["HE ALWAYS FELT", "GÖRING HAD CHEATED HIM"], on="cheated", size=100),
         T(["JOHN WOODS:", "DIED IN AN ACCIDENT, 1950"], on="hangman", size=100)],
    88: [T(["WHO GAVE", "HERMANN GÖRING", "THE CYANIDE?"], size=120),
         Bd([X(0, "THREE ANSWERS", 0.5, 0.13, w=0.32, rot=0),
             X(1, "1. GÖRING\nHIMSELF", 0.22, 0.42, w=0.26, rot=-2, on="himself"),
             X(2, "2. LT. JACK\nWHEELIS", 0.5, 0.32, w=0.26, rot=1.5, on="Jack"),
             X(3, "3. PVT. HERBERT\nSTIVERS", 0.78, 0.38, w=0.28, rot=-1, on="Herbert")], on="three")],
    89: [Bd([X(1, "A DEAD MAN'S\nCONFESSION", 0.22, 0.36, w=0.28, rot=-2),
             X(2, "A GOLD WATCH\nAND A KEY", 0.5, 0.32, w=0.26, rot=1.5, on="gold"),
             X(3, "A WORD, AND\nA WOMAN NOBODY\nCOULD FIND", 0.78, 0.38, w=0.3, rot=-1, on="word"),
             ST("NO PROOF", 0.5, 0.76, w=0.3, on="proof")])],
    90: [F("d16_dock"), F("d14_read", on="sentence"), F("g_luft", on="chose")],
    91: [F("s_box"),
         Bd([X(0, "A GAP", 0.5, 0.14, w=0.2, rot=0),
             X(1, "A SUITCASE", 0.25, 0.42, w=0.26, rot=-2, on="suitcase"),
             X(2, "A PEN", 0.5, 0.34, w=0.2, rot=1.5, on="pen"),
             X(3, "A FRIENDLY\nWORD", 0.75, 0.4, w=0.26, rot=-1, on="friendly")], on="Somewhere"),
         T(["ONE SMALL", "GLASS CAPSULE"], on="capsule", marks=[("underline", "GLASS CAPSULE", "capsule")], size=130)],
    17: [F("g_room"), F("g_door2", on="sentries"), T(["DECIDED BY", "HIS JAILERS"], on="jailers", size=130)],
    34: [F("s_jeep"), F("s_tank3", on="Armoured"), F("s_pass", on="Military"), F("s_halt", on="Traffic")],
    35: [F("d16_dock"), F("d21_g2", on="pale"), F("d19_bench", on="judges")],
    39: [F("d07_dock"), T(["RUDOLF HESS:", "LIFE IMPRISONMENT"], on="Hess", size=110),
         T(["JOACHIM VON RIBBENTROP", "FOREIGN MINISTER"], on="Joachim", size=100)],
    40: [N("12", "SENTENCED TO DEATH"), N("7", "SENT TO PRISON", on="Seven"), N("3", "ACQUITTED", on="Three"),
         F("d07_rise", on="condemned")],
    74: [F("p_mp"), F("d07_dock", on="courtroom")],
}

# ---------------- archive sound (native audio, no narration) ----------------
AUD = "/home/user/footage/gcy/aud/"
SYNC = {
    25: [("dc", 5.6, 14.8, "Universal Newsreel, December 1945: 'The greatest war crimes trial in modern history proceeds at Nuremberg, with Hermann Göring, Rudolf Hess and ex-foreign minister von Ribbentrop playing star roles.'")],
    33: [("r8", 574.8, 580.1, "'Nuremberg: Its Lesson for Today' (US Army, 1948), over the courtroom: '...guilty of war crimes and crimes against humanity. Death by hanging.'")],
    16: [("loot", 160.7, 174.6, "Universal Newsreel, June 1945: 'The number two Nazi has the blood of thousands on his hands, and for that he will have to answer. He wears few of his prized medals, as he's taken to headquarters for preliminary questioning by Seventh Army officers, and to surrender his arms.'",
          CAP, 146.0, "Göring beside his car at Seventh Army headquarters, May 1945 (US Army Signal Corps)")],
    30: [("dc", 64.8, 70.4, "Universal Newsreel, December 1945, over Göring in the dock: 'Could it be a slight case of rope burn, Mr. Göring?'")],
    36: [("a10024", 112.2, 122.6, "the original courtroom recording, 1 October 1946 (US Army Signal Corps, 111-ADC-10024): 'The International Military Tribunal will now pronounce the sentences on the defendants convicted on this indictment.'",
          D14, 109.0, "the judges of the tribunal on the judgment days (the sentencing itself was not filmed)"),
         ("a10024", 147.6, 163.0, "the original courtroom recording, 1 October 1946: 'Defendant Hermann Wilhelm Göring, on the counts of the indictment on which you have been convicted...' (the reading stops)",
          D21, 44.0, "Göring in the dock during the judgment, 1946 (the sentencing itself was not filmed)")],
    37: [("a10024", 236.6, 264.4, "the original courtroom recording, 1 October 1946: 'Defendant Hermann Wilhelm Göring, on the counts of the indictment on which you have been convicted, the International Military Tribunal sentences you to death by hanging.' ... 'Göring has left the dock.'",
          D21, 248.5, "Göring in the dock during the judgment, 1946 (the sentencing itself was not filmed)")],
    42: [("r8", 601.6, 614.3, "'Nuremberg: Its Lesson for Today' (US Army, 1948), over the prison at night: 'Seven begin their prison sentences. Göring chooses to die by his own hand. The other ten wait for the gallows.'")],
    39: [("a10024", 317.9, 331.1, "the original courtroom recording, 1 October 1946: 'Defendant Joachim von Ribbentrop, on the counts of the indictment on which you have been convicted, the Tribunal sentences you to death by hanging.'",
          "/home/user/footage/gcy/raw/A10019.mp4", 186.0, "the judges of the tribunal on the judgment days (the sentencing itself was not filmed)")],
}
SYNC_SRC = {"loot": "/home/user/footage/hitler/raw/1945-06-04_Allies_Sieze_German_Loot_and_Criminals.mpeg",
            "dc": "/home/user/footage/hitler/raw/1945-12-06_Nazis_Face_War_Crime_Evidence.mpeg",
            "a10024": None, "r8": "/home/user/footage/hitler/raw/gov.archives.arc.35957.r8.usa.mpeg"}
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
    open(EP + "/beat_table.md", "w").write("# Beat table: Who Gave Hermann Göring the Cyanide Before His Hanging?\n\n" + "\n".join(rows) + "\n")


if __name__ == "__main__":
    main()

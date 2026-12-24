"""Shot plan for 'What the Pope Really Knew About the Holocaust' (desk engine).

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
SRC = "/home/user/footage/pope/src/"
DOC = "/home/user/footage/pope/docs/"
PH = EP + "/media/photos/"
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
def F(seg, on=None, **kw):
    return dict(kind="film", seg=seg, on=on, **kw)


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


# ---------------- places ----------------
DE, IT, PL, SK, NL, UA, HU, BR, US, GB, RU, FR, BE, CZ = ("276", "380", "616", "703", "528", "804", "348", "076", "840",
                                                          "826", "643", "250", "056", "203")
ROME, MUNICH, BERLIN, BRATISLAVA, AMSTERDAM, LVIV = [12.48, 41.89], [11.58, 48.14], [13.40, 52.52], [17.11, 48.15], [4.90, 52.37], [24.03, 49.84]
BELZEC, WARSAW, AUSCHWITZ, BUDAPEST, GENEVA, WASH = [23.46, 50.37], [21.01, 52.23], [19.20, 50.03], [19.04, 47.50], [6.14, 46.20], [-77.04, 38.90]
LONDON, MOSCOW, RIO, BERN, CASTEL = [-0.13, 51.51], [37.62, 55.75], [-43.2, -22.9], [7.45, 46.95], [12.65, 41.75]
CEU = [1, 43, 27, 56]
EUR = [-11, 35, 42, 62]

# ---------------- the plan: beat id -> shots ----------------
PLAN = {
    # ---- cold open
    0: [T(["14 DECEMBER 1942", "a German priest > the Pope's secretary"], size=80),
        M([10, 40, 27, 54], on="Belzec", pins=[(BELZEC, "Belzec", "Belzec"), (ROME, "Rome", "Belzec", -1)]),
        N("6,000", "A DAY", on="six")],
    1: [F("u_pope_close"), F("u_throne2", on="talked"),
        T(["\"JEWS\": 0", "\"NAZIS\": 0"], on="never", marks=[("circle", "0", "never")], size=110)],
    2: [F("p_fountain"), T(["FOUND BY A VATICAN ARCHIVIST", "made public: 2023"], on="archivists", marks=[("underline", "made public: 2023", "public")], size=76)],
    3: [T(["WHAT DID THE POPE", "REALLY KNOW", "ABOUT THE HOLOCAUST?"], marks=[("highlight", "REALLY KNOW", "messages")], size=88),
        F("p_sq_side", on="Letters")],
    4: [T(["THE MESSAGES", "1 . 2 . 3 . 4 . 5 . 6 . 7 . 8 . 9"], size=84),
        T(["WHAT DID IT SAY?", "WHAT DID HE DO NEXT?"], on="What", marks=[("underline", "WHAT DID HE DO NEXT?", "Pope")], size=84)],
    # ---- the man
    5: [P("pacelli_nuncio", focus=[0.2, 0.05, 0.85, 0.45], focus_on="Pacelli"),
        F("r_pano", on="born"), T(["EUGENIO PACELLI", "priest, then diplomat"], on="priest", size=84)],
    6: [M(CEU, pins=[(MUNICH, "Munich 1917", "Munich"), (BERLIN, "Berlin", "Berlin")], spots=[(DE, "GERMANY", None)]),
        N("12", "YEARS IN GERMANY", on="twelve")],
    7: [T(["REMEMBER", "THOSE TWELVE YEARS"], marks=[("underline", "THOSE TWELVE YEARS", "twelve")], size=96)],
    8: [T(["1930", "SECRETARY OF STATE", "the Vatican's foreign minister"], size=80),
        T(["1933", "HITLER IN POWER"], on="Three", size=100)],
    9: [T(["JULY 1933", "THE REICH CONCORDAT"], marks=[("underline", "THE REICH CONCORDAT", "Concordat")], size=90),
        T(["Catholic schools: protected", "Church property: protected", "priests: out of politics"], on="protected",
          marks=[("highlight", "priests: out of politics", "priests")], size=74)],
    10: [T(["A PRIZE", "for a regime in its first months"], marks=[("circle", "A PRIZE", "prize")], size=88)],
    11: [T(["priests arrested", "newspapers closed", "youth groups shut"], size=80),
         P("pius11", on="1937", focus=[0.3, 0.25, 0.7, 0.65], focus_on="condemned"),
         T(["1937: \"WITH BURNING CONCERN\"", "drafted with Pacelli's help"], on="Pacelli", size=72)],
    12: [M([6, 36, 19, 47.5], spots=[(IT, "ITALY", None)], pins=[(ROME, "Rome", "Mussolini")]),
         T(["\"spiritually,", "we are all Semites\"", "- Pius XI, Sept 1938 (as reported)"], on="Belgian",
           marks=[("highlight", "we are all Semites\"", "Semites")], size=78)],
    13: [T(["AN ENCYCLICAL", "AGAINST RACISM", "never published"], marks=[("underline", "never published", "never")], size=84),
         P("resolution39", on="died", focus=[0.6, 0.05, 0.95, 0.5], focus_on="died")],
    14: [F("p_crowd_wide"), T(["2 MARCH 1939", "PIUS XII"], on="took", size=110),
         M(EUR, on="Six", spots=[(PL, "POLAND", "Poland")], pins=[(BERLIN, "Berlin", "Germany")])],
    15: [T(["\"neither Gentile nor Jew\"", "- first encyclical, Oct 1939"], marks=[("highlight", "\"neither Gentile nor Jew\"", "Gentile")], size=80),
         T(["UNIVERSAL.", "CAREFUL.", "WITHOUT NAMES."], on="Universal", marks=[("circle", "WITHOUT NAMES.", "names")], size=96)],
    16: [F("c_air_rome"), F("c_air_vat", on="smallest"), N("0.44", "SQUARE KILOMETRES", on="information"),
         M(EUR, on="Bishops", pins=[(ROME, "Rome", "Bishops"), (BERLIN, "Berlin", "priests"), (BERN, "Bern", "nuns", -1),
                                    (AMSTERDAM, "Amsterdam", "diplomats"), (BUDAPEST, "Budapest", "occupied")])],
    17: [F("p_colonnade"), T(["letter.", "courier.", "visitor."], on="courier", size=96),
         T(["NOT WHETHER IT REACHED HIM", "BUT WHAT, AND WHEN"], on="question", marks=[("underline", "BUT WHAT, AND WHEN", "when")], size=80)],
    # ---- message 1: Slovakia
    18: [N("1", "SLOVAKIA, SPRING 1942")],
    19: [M(CEU, spots=[(SK, "SLOVAKIA", None)], pins=[(BRATISLAVA, "Bratislava", "president")]),
         T(["PRESIDENT JOZEF TISO", "a Catholic priest"], on="Tiso", size=84)],
    20: [T(["GIUSEPPE BURZIO", "the Vatican's man in Bratislava"], size=80),
         T(["PROTEST NOTES", "in writing, more than once"], on="protested", marks=[("underline", "in writing, more than once", "more")], size=80)],
    21: [N("58,000", "DEPORTED BY OCTOBER 1942"),
         T(["THE PROTEST: real", "AND private"], on="protest", marks=[("circle", "private", "private")], size=96)],
    22: [T(["THE PATTERN:", "a quiet note to a government", "silence in public"], marks=[("highlight", "silence in public", "silence")], size=84)],
    # ---- message 2: Netherlands
    23: [N("2", "THE NETHERLANDS, JULY 1942")],
    24: [M([2, 50.5, 8, 54], spots=[(NL, "NETHERLANDS", None)], pins=[(AMSTERDAM, "Amsterdam", "Jews")]),
         T(["THE OFFER:", "stay quiet, and Christians", "of Jewish origin are spared"], on="offered", marks=[("underline", "stay quiet, and Christians", "quiet")], size=76)],
    25: [T(["26 JULY 1942", "read in every Catholic church"], marks=[("underline", "read in every Catholic church", "read")], size=84)],
    26: [T(["2 AUGUST 1942", "Catholics of Jewish origin arrested"], marks=[("highlight", "Catholics of Jewish origin arrested", "arrested")], size=78)],
    27: [T(["EDITH STEIN", "Carmelite nun, philosopher", "killed at Auschwitz, 9 August 1942"], size=78)],
    28: [T(["THE ARGUMENT FOR SILENCE:", "speak out, and they take revenge"], marks=[("underline", "speak out, and they take revenge", "Speak")], size=80)],
    29: [T(["THE ANSWER:", "deported anyway"], marks=[("circle", "deported anyway", "anyway")], size=96),
         T(["HOLD ON TO BOTH"], on="Hold", size=110)],
    # ---- message 3: Lviv
    30: [N("3", "LVIV, AUGUST 1942")],
    31: [M([14, 46, 32, 54.5], spots=[(UA, "UKRAINE", "Ukraine")], pins=[(LVIV, "Lviv", "Lviv")]),
         T(["ARCHBISHOP ANDREY SHEPTYTSKY", "Ukrainian Greek Catholic Church"], on="Sheptytsky", size=72)],
    32: [T(["\"more than two hundred thousand\"", "Jews killed - Sheptytsky to the Pope"], on="wrote",
           marks=[("highlight", "\"more than two hundred thousand\"", "two")], size=74)],
    33: [T(["NOT AN ENEMY GOVERNMENT.", "ONE OF HIS OWN ARCHBISHOPS."], marks=[("underline", "ONE OF HIS OWN ARCHBISHOPS.", "archbishops")], size=80)],
    34: [T(["AUGUST 1942:", "from inside the Church"], size=90),
         T(["NEXT: WASHINGTON"], on="Washington", size=110)],
    # ---- message 4: Washington
    35: [N("4", "WASHINGTON, SEPTEMBER 1942")],
    36: [P("taylor_fdr37", focus=[0.3, 0.1, 0.75, 0.5], focus_on="Taylor"),
         T(["HAROLD TITTMANN", "Taylor's deputy in the Vatican"], on="deputy", size=80)],
    37: [T(["FOREIGN RELATIONS", "OF THE UNITED STATES", "the published diplomatic papers"], marks=[("underline", "the published diplomatic papers", "published")], size=80)],
    38: [Dc("ad660", views=[(None, None), ("two reliable eye-witnesses", "Geneva")],
            marks=[("underline", "two reliable eye-witnesses", "eyewitnesses")])],
    39: [Dc("ad660", cont=True, views=[("two reliable eye-witnesses", None), ("Belzek", "named")],
            marks=[("circle", "Belzek", "Belzec")])],
    40: [Dc("ad660", cont=True, views=[("Belzek", None), ("practical manner", "questions")],
            marks=[("underline", "practical manner", "practical")])],
    41: [T(["TWO QUESTIONS.", "IN WRITING."], size=100),
         T(["BELZEC"], on="Belzec", marks=[("circle", "BELZEC", "Belzec")], size=150)],
    42: [T(["10 OCTOBER 1942", "the answer: informal, unsigned"], marks=[("underline", "informal, unsigned", "signature")], size=84)],
    43: [Dc("ad662", views=[(None, None), ("not been possible to verify", "verify")],
            marks=[("highlight", "not been possible to verify", "verify")])],
    44: [Dc("ad662", cont=True, views=[("not been possible to verify", None), ("no practical suggestions", "obvious")],
            marks=[("underline", "no practical suggestions", "practical")])],
    45: [T(["\"not possible to verify\""], size=110),
         T(["one month after Lviv"], on="month", marks=[("underline", "one month after Lviv", "Sheptytsky")], size=90)],
    46: [T(["SO WHY?"], size=150), F("u_close2", on="network"), T(["TITTMANN:", "wrote down the answers"], on="Americans", size=90)],
    # ---- message 5: the diplomats
    47: [N("5", "THE DIPLOMATS, AUTUMN 1942")],
    48: [Dc("ad655", views=[(None, None), ("moral prestige", "prestige")], marks=[("highlight", "moral prestige", "prestige")])],
    49: [Dc("ad655", cont=True, views=[("moral prestige", None), ("make matters worse", "always")],
            marks=[("underline", "make matters worse", "worse")])],
    50: [M([-60, -30, 25, 55], pins=[(RIO, "Brazil", "Brazil's"), (ROME, "Vatican", "Pope", -1), (LONDON, "Britain", "Britain"),
                                     (WASH, "United States", "United")]),
         T(["BRITAIN . USA . URUGUAY . PERU . CUBA", "+ POLAND & BELGIUM for 8 occupied countries"], on="Poland", size=66)],
    51: [Dc("ad658", views=[(None, None), ("some check", "check")], marks=[("underline", "cruel", "cruel"), ("circle", "some check", "check")])],
    52: [T(["SAME WEEK.", "SAME REQUEST."], size=110), F("p_loggia", on="What")],
    53: [Dc("ad661", views=[(None, None), ("violent deaths of many more people", "deaths")],
            marks=[("underline", "violent deaths", "deaths")])],
    54: [Dc("ad661", cont=True, views=[("violent deaths of many more people", None), ("reproach him", "blame")],
            marks=[("circle", "reproach him", "blame")])],
    55: [Dc("ad661", cont=True, views=[("reproach him", None), ("many years of conditioning in Germany", "line")],
            marks=[("highlight", "many years of conditioning in Germany", "conditioning")])],
    56: [T(["FEAR 1:", "reprisals against the victims"], size=84),
         T(["FEAR 2:", "how Germany would remember him"], on="fear", marks=[("underline", "how Germany would remember him", "remember")], size=84)],
    57: [F("u_gesture"), T(["SAVING LIVES", "vs", "THE CHURCH IN GERMANY"], on="Historians", marks=[("circle", "vs", "argued")], size=90)],
    58: [M([12, 49, 26, 54], pins=[(BELZEC, "Belzec", "Belzec"), (BERLIN, "Berlin", "train")]),
         T(["KURT GERSTEIN", "SS officer"], on="SS", size=90)],
    59: [T(["THE POPE'S AMBASSADOR, BERLIN:", "\"Are you a soldier?\"", "turned away"], on="ambassador",
           marks=[("circle", "turned away", "turned")], size=76)],
    60: [T(["ONLY GERSTEIN'S WORD"], size=96),
         T(["FROM INSIDE THE SS"], on="truth", marks=[("underline", "FROM INSIDE THE SS", "SS")], size=100)],
    # ---- message 6: the letter
    61: [N("6", "DECEMBER 1942. THE LETTER.")],
    62: [T(["LOTHAR KÖNIG, SJ", ">", "ROBERT LEIBER, SJ", "the Pope's private secretary"], marks=[("underline", "the Pope's private secretary", "secretary")], size=76)],
    63: [T(["14 DECEMBER 1942", "up to 6,000 a day", "Belzec: mostly Poles and Jews"], on="letter",
           marks=[("highlight", "up to 6,000 a day", "six")], size=82),
         T(["ALSO NAMED:", "AUSCHWITZ . DACHAU"], on="Auschwitz", size=86)],
    64: [T(["FOUND BY GIOVANNI COCO", "Vatican Apostolic Archive", "published September 2023"], size=74),
         T(["READ BY PIUS? UNPROVEN.", "SENT TO HIS SECRETARY: YES."], on="cannot",
           marks=[("underline", "READ BY PIUS? UNPROVEN.", "prove"), ("highlight", "SENT TO HIS SECRETARY: YES.", "handled")], size=76)],
    65: [T(["THE SAME WEEK"], size=120)],
    66: [M([-80, 30, 45, 62], pins=[(LONDON, "London", "London"), (WASH, "Washington", "Washington"), (MOSCOW, "Moscow", "Moscow")]),
         T(["17 DECEMBER 1942", "the extermination of the Jews of Europe"], on="first",
           marks=[("highlight", "the extermination of the Jews of Europe", "extermination")], size=74)],
    67: [Dc("bd69", views=[(None, None), ("unable to denounce publicly", "denounce")],
            marks=[("underline", "unable to denounce publicly", "denounce")])],
    68: [Dc("bd69", cont=True, views=[("unable to denounce publicly", None), ("unable to verify", "verify")],
            marks=[("underline", "relieve the distress", "privately"), ("circle", "unable to verify", "verify")])],
    69: [T(["RUMOUR: \"a strong stand\"", "TITTMANN: \"generalities\""], marks=[("underline", "\"generalities\"", "generalities")], size=80)],
    70: [F("p_banner")],
    # ---- message 7: the Christmas message
    71: [N("7", "CHRISTMAS EVE, 1942")],
    72: [T(["24 DECEMBER 1942", "VATICAN RADIO"], size=100), F("c_pope_wave", on="long"),
         T(["the family . work", "the state . the law"], on="family", size=88)],
    73: [T(["the dead on the battlefields", "mothers, widows, orphans", "refugees"], size=80)],
    74: [T(["\"...hundreds of thousands of people who,", "through no fault of their own,", "sometimes only because of",
            "their nationality or descent,", "are destined for death or slow decline.\""], on="hundreds",
           marks=[("underline", "their nationality or descent,", "nationality"), ("highlight", "are destined for death or slow decline.\"", "destined")], size=62),
         T(["translation from the Italian: ours"], on="destined", size=60)],
    75: [T(["NO \"JEWS\"", "NO \"GERMANS\"", "NO \"NAZIS\"", "NO CAMPS"], on="Jews",
           marks=[("circle", "NO \"JEWS\"", "Jews"), ("circle", "NO CAMPS", "camps")], size=84),
         N("100,000s", "", on="hundreds")],
    76: [F("u_throne_long"), T(["A PROTEST?"], on="two", size=140)],
    77: [T(["DEFENDERS:", "a clear signal", "for those who listened"], marks=[("highlight", "a clear signal", "signal")], size=84)],
    78: [T(["CRITICS:", "a protest you must decode", "is not a protest"], marks=[("underline", "is not a protest", "protest")], size=84)],
    79: [Dc("cd799", views=[(None, None), ("40-minute conversation", "forty")], marks=[("underline", "40-minute conversation", "forty")])],
    80: [Dc("cd799", cont=True, views=[("40-minute conversation", None), ("spoken therein clearly", "clearly")],
            marks=[("highlight", "spoken therein clearly", "clearly")])],
    81: [Dc("cd799", cont=True, views=[("spoken therein clearly", None), ("Poles, Jews and hostages", "Poles")],
            marks=[("circle", "Poles, Jews and hostages", "Jews")])],
    82: [Dc("cd799", cont=True, views=[("Poles, Jews and hostages", None), ("Bolsheviks", "Bolsheviks")],
            marks=[("underline", "Bolsheviks", "Bolsheviks")])],
    83: [Dc("cd799", cont=True, views=[("Bolsheviks", None), ("exaggeration", "exaggeration")],
            marks=[("circle", "exaggeration", "exaggeration")])],
    84: [F("p_pope_balc1"), T(["\"FEARED\" IT WAS TRUE", "SUSPECTED EXAGGERATION"], on="privately", marks=[("underline", "\"FEARED\" IT WAS TRUE", "foundation"),
                                                                    ("underline", "SUSPECTED EXAGGERATION", "inflated")], size=88)],
    85: [T(["BY CHRISTMAS 1942:", "his archbishop . the Americans . the Allies", "AND HIS OWN WORDS"], on="Christmas",
           marks=[("highlight", "AND HIS OWN WORDS", "words")], size=74)],
    86: [T(["A SENTENCE", "WITHOUT NAMES"], size=110),
         T(["NEXT: HIS OWN CITY"], on="less", size=96)],
    # ---- message 8: Rome
    87: [N("8", "ROME, OCTOBER 1943")],
    88: [F("r_balcony"), F("u_column", on="German"),
         T(["THE VATICAN:", "an island in an SS-controlled city"], on="island", size=80)],
    89: [M([7, 37, 18, 46.5], spots=[(IT, "ITALY", None)], pins=[(ROME, "Rome", "Rome")]),
         T(["THE OLD GHETTO", "about 2 km from St Peter's"], on="ghetto", marks=[("underline", "about 2 km from St Peter's", "kilometres")], size=80)],
    90: [T(["16 OCTOBER 1943", "before dawn"], size=96),
         N("1,259", "SEIZED IN ONE DAY", on="seized")],
    91: [T(["HELD AT A MILITARY COLLEGE", "about 1 km from the Vatican"], marks=[("underline", "about 1 km from the Vatican", "kilometre")], size=80),
         N("1,000+", "PUT ON A TRAIN", on="rest")],
    92: [T(["18 OCTOBER 1943", "ROME > AUSCHWITZ"], size=96),
         N("16", "CAME HOME", on="sixteen")],
    93: [F("p_facade_low"), T(["THE BISHOP OF ROME"], on="Bishop", size=110)],
    94: [T(["CARDINAL MAGLIONE", "+ AMBASSADOR VON WEIZSÄCKER"], size=84),
         T(["\"for the sake of humanity\"", "- Maglione's note"], on="humanity", size=84)],
    95: [T(["Q: AND IF THE RAIDS GO ON?", "A: we do not want to be forced to protest"], marks=[("underline", "we do not want to be forced to protest", "forced")], size=72),
         T(["REPORT IT OR NOT:", "the ambassador's choice"], on="ambassador", size=84)],
    96: [T(["THE VATICAN'S FOCUS THAT DAY:", "the baptised", "mixed Catholic families"], on="Kertzer",
           marks=[("highlight", "the baptised", "baptised")], size=76)],
    97: [T(["28 OCTOBER 1943 > BERLIN", "no \"demonstrative statement\"", "from the Pope"], marks=[("circle", "no \"demonstrative statement\"", "demonstrative")], size=78)],
    98: [F("p_banner_low"), T(["NO PUBLIC PROTEST"], on="later", marks=[("underline", "NO PUBLIC PROTEST", "critics")], size=120)],
    99: [T(["BEHIND CHURCH WALLS"], size=110)],
    100: [F("a_square"), N("3,000+", "SHELTERED IN CATHOLIC BUILDINGS", on="list")],
    101: [M([10.5, 40.8, 15, 43.2], pins=[(ROME, "Rome", "buildings"), (CASTEL, "Castel Gandolfo", "Castel", -1)])],
    102: [T(["A WRITTEN ORDER?", "NONE FOUND"], marks=[("circle", "NONE FOUND", "found")], size=100),
          T(["HIS APPROVAL?", "OR NUNS AND PRIESTS ON THEIR OWN?"], on="historians", size=80)],
    103: [F("p_crowd_right"), T(["HID THOUSANDS.", "SAID NOTHING IN PUBLIC."], on="hid", marks=[("underline", "HID THOUSANDS.", "hid"), ("underline", "SAID NOTHING IN PUBLIC.", "nothing")], size=96)],
    # ---- liberation
    104: [F("r_popolo"), F("r_march", on="entered"), F("u_hall", on="Within"), F("u_enter", on="receiving"), F("u_hall_side", on="thousand"), F("u_bless", on="blessing")],
    105: [F("p_pope_balc3"), F("r_faces2", on="destroyed"), F("p_cheer", on="image")],
    106: [T(["THE KILLING", "WAS NOT OVER"], size=110)],
    # ---- message 9: Hungary
    107: [N("9", "HUNGARY, 1944")],
    108: [M(CEU, spots=[(HU, "HUNGARY", None)], pins=[(BUDAPEST, "Budapest", "largest"), (AUSCHWITZ, "Auschwitz", "Auschwitz", -1)])],
    109: [N("437,000", "DEPORTED, MAY - JULY 1944")],
    110: [Dc("ed624", views=[(None, None), ("merely because they are Jews", "merely")],
             marks=[("underline", "merely because they are Jews", "merely")])],
    111: [Dc("ed624", cont=True, views=[("merely because they are Jews", None), ("express himself", "speak")],
             marks=[("circle", "express himself", "speak")])],
    112: [T(["25 JUNE 1944", "AN OPEN TELEGRAM"], size=100), P("horthy", on="Horthy", focus=[0.15, 0.1, 0.85, 0.7], focus_on="Horthy")],
    113: [T(["\"...because of their", "nationality or race\""], marks=[("underline", "nationality or race\"", "nationality")], size=96),
          T(["THE WORD \"JEWS\": absent"], on="Once", marks=[("circle", "absent", "Jews")], size=84)],
    114: [T(["KING OF SWEDEN", "INTERNATIONAL RED CROSS", "US WARNINGS"], marks=[("underline", "US WARNINGS", "Americans")], size=84),
          T(["2 JULY 1944", "US bombers over Budapest"], on="second", size=84)],
    115: [T(["EARLY JULY", "DEPORTATIONS STOPPED"], marks=[("highlight", "DEPORTATIONS STOPPED", "stopped")], size=96),
          T(["THE POPE?", "OR FEAR OF THE ALLIES?"], on="How", size=90)],
    116: [T(["THE ONE OPEN APPEAL:", "1944"], marks=[("circle", "1944", "1944")], size=100)],
    # ---- the ledger
    117: [F("p_pope_balc2"), T(["WHAT DID HE KNOW?"], on="add", size=130)],
    118: [T(["SLOVAKIA . NETHERLANDS . FRANCE", "LVIV: 200,000+", "A US LETTER NAMING BELZEC"], marks=[("underline", "LVIV: 200,000+", "Lviv"),
                                                                                      ("underline", "A US LETTER NAMING BELZEC", "American")], size=78)],
    119: [T(["THE ALLIED DECLARATION", "+ 6,000 A DAY AT BELZEC"], marks=[("highlight", "+ 6,000 A DAY AT BELZEC", "six")], size=84)],
    120: [T(["HE KNEW ENOUGH"], marks=[("underline", "HE KNEW ENOUGH", "enough")], size=130)],
    121: [F("p_pope_balc4"), T(["IN PUBLIC:", "general words, one sentence"], on="public", size=84),
          T(["IN PRIVATE:", "notes . help . open doors"], on="private", size=84)],
    122: [T(["WHY:", "fear for the victims", "fear of Germany's memory"], marks=[("underline", "fear for the victims", "worse"), ("underline", "fear of Germany's memory", "Germany")], size=84)],
    # ---- the verdicts
    123: [F("p_sq_crowd"), T(["OCTOBER 1958", "GOLDA MEIR, ISRAEL'S FOREIGN MINISTER"], on="different", size=72)],
    124: [T(["\"the voice of the Pope", "was uplifted in condemnation", "of the persecutors\"", "- Golda Meir, 1958"], on="voice",
            marks=[("highlight", "was uplifted in condemnation", "uplifted")], size=78)],
    125: [T(["AMERICAN JEWISH ORGANISATIONS:", "thanks for the refugees he helped"], size=74),
          T(["FOR A FEW YEARS,", "THE VERDICT"], on="few", size=96)],
    126: [T(["FEBRUARY 1963, BERLIN", "\"THE DEPUTY\"", "Rolf Hochhuth"], marks=[("underline", "\"THE DEPUTY\"", "Deputy")], size=84)],
    127: [T(["GIOVANNI BATTISTA MONTINI", "in Tittmann's telegrams", "> POPE PAUL VI, JUNE 1963"], marks=[("highlight", "> POPE PAUL VI, JUNE 1963", "elected")], size=76)],
    128: [T(["1999: \"HITLER'S POPE\"", "John Cornwell"], size=88),
          T(["DECEMBER 2009:", "\"VENERABLE\""], on="December", marks=[("circle", "\"VENERABLE\"", "venerable")], size=96)],
    129: [F("p_facade1"), T(["2 MARCH 2020", "THE ARCHIVES OPEN"], on="March", marks=[("underline", "THE ARCHIVES OPEN", "opened")], size=100)],
    130: [T(["DAVID KERTZER:", "not \"Hitler's Pope\"", "not the champion of the Jews"], marks=[("underline", "not \"Hitler's Pope\"", "Hitler's"),
                                                                                  ("underline", "not the champion of the Jews", "champion")], size=80)],
    131: [T(["2023", "THE BELZEC LETTER"], size=110), T(["10 DAYS BEFORE CHRISTMAS EVE"], on="ten", size=88)],
    132: [T(["HE KNEW ENOUGH."], size=130)],
    133: [T(["WHAT IS A MORAL LEADER FOR,", "IF NOT TO SAY IT OUT LOUD?"], marks=[("highlight", "IF NOT TO SAY IT OUT LOUD?", "loud")], size=78)],
    134: [F("u_bless"), F("u_listen", on="good"), F("p_crowd_pan", on="Millions")],
    135: [F("p_via"), T(["THE PAPERS ARE OPEN"], on="Historians", size=110)],
}
# ---------------- archive sound (native audio, no narration) ----------------
# beat id -> clips played AFTER that beat with their own sound: (reel, in, out, what is heard)
AUD = "/home/user/footage/pope/aud/"
SYNC = {
    103: [("un39015", 320.9, 330.4, "United News, June 1944: 'Europe's first capital to fall to allied armies of liberation...'"),
          ("un39015", 489.7, 507.8, "United News: St Peter's bells; '250,000 fill the square'"),
          ("un39130", 313.3, 318.2, "United News: 'Pope Pius gives audience to allied soldiers...'"),
          ("un39130", 338.1, 353.4, "Pius XII in English: 'It is a real joy for us to welcome you all here.'")],
    105: [("un39130", 413.7, 426.2, "Pius XII: 'the dangers and uncertainties of life in the midst of a war'")],
}
SKIP = {104}   # narration replaced by the archive sound above

# ---------------- timing ----------------
def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def norm(w):
    return re.sub(r"[^\w]", "", w.lower().replace("’", "'"))


def main():
    beats = json.load(open(EP + "/beats.json"))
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
                          "src": SRC + reel + ".mp4", "ss": round(i0 - (bi["start"] - t0), 2), "desc": what, "sync": True,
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
            if s["kind"] == "film":
                reel, a, b, desc = SEG[s["seg"]]
                need = t1 - t0 + 0.3
                ss = cursor[s["seg"]]
                if ss + need > b + 0.6:
                    PROBLEMS.append(f"beat {bi['id']}: film {s['seg']} needs {need:.1f}s, has {b - ss:.1f}s")
                cursor[s["seg"]] = ss + need
                s["src"], s["ss"], s["desc"] = SRC + reel + ".mp4", round(ss, 2), desc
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
               "type": lambda: " / ".join(l for l in s["lines"] if l), "number": lambda: s["text"] + " " + s["kicker"]}[s["kind"]]()
        mm, ss = divmod(int(s["t0"]), 60)
        rows.append(f"| {n} | {mm}:{ss:02d} | {s['beat']} | {s['kind']} | {vis[:70]} | {bi['text'][:60]}... |")
    open(EP + "/beat_table.md", "w").write("# Beat table: What the Pope Really Knew About the Holocaust\n\n" + "\n".join(rows) + "\n")


if __name__ == "__main__":
    main()

"""Shot plan for 'What Roosevelt PRIVATELY Thought About the Jews' (desk engine).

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
SRC = "/dev/shm/fdr_src/"
DOC = "/dev/shm/fdr_docs/"
PH = EP + "/media/photos/"
cursor = {k: v[1] for k, v in SEG.items()}
PROBLEMS = []

# boxes set by hand on labelled check grids (OCR cannot read these lines)
MAN = {
    "kn_draft": {"hand": [0.08, 0.55, 0.9, 0.78], "typed": [0.12, 0.08, 0.9, 0.5]},
    "acq": {"title": [0.14, 0.175, 0.76, 0.21], "date": [0.6, 0.1, 0.92, 0.145], "mach": [0.08, 0.695, 0.95, 0.775]},
    "mar24": {"head": [0.1, 0.03, 0.85, 0.075]},
}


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
US, DE, AT, FR, CH, BE, NL, GB, CU, CA = "840", "276", "040", "250", "756", "056", "528", "826", "192", "124"
MA, DZ, PL, HU, CZ, RO, BG, SE, PT, TR, DO, EG, SA, IT = ("504", "012", "616", "348", "203", "642", "100", "752", "620",
                                                         "792", "214", "818", "682", "380")
CASA, ALGIERS, BERLIN, VIENNA, WASH = [-7.59, 33.57], [3.06, 36.75], [13.40, 52.52], [16.37, 48.21], [-77.04, 38.90]
EVIAN, GENEVA, HAMBURG, HAVANA, MIAMI, ANTWERP = [6.59, 46.40], [6.14, 46.20], [9.99, 53.55], [-82.37, 23.11], [-80.19, 25.76], [4.40, 51.22]
AMSTERDAM, ROTTERDAM, WARSAW, BERMUDA, BUDAPEST = [4.90, 52.37], [4.48, 51.92], [21.01, 52.23], [-64.75, 32.30], [19.04, 47.50]
AUSCHWITZ, IZBICA, CONSTANTA, ISTANBUL, NAPLES, NYC = [19.20, 50.03], [22.77, 50.89], [28.65, 44.17], [28.98, 41.01], [14.27, 40.85], [-74.0, 40.7]
OSWEGO, YALTA, BITTER, BIRO, OHRDRUF = [-76.51, 43.46], [34.16, 44.50], [32.40, 30.35], [132.93, 48.79], [10.73, 50.83]
HYDE, FISHKILL = [-73.93, 41.78], [-73.80, 41.56]

NAFR = [-14, 24, 14, 41]
CEU = [1, 43, 25, 56]
ATL = [-92, 12, 22, 62]
EUR = [-13, 33, 46, 63]

# ---------------- the plan: beat id -> shots ----------------
PLAN = {
    # ---- cold open
    0: [F("c_anfa_view"), F("c_anfa_villas", on="villa"),
        M(NAFR, on="subject", spots=[(MA, "MOROCCO", None), (DZ, "ALGERIA", "North")],
          pins=[(CASA, "Casablanca", "Jews"), (ALGIERS, "Algiers", "Africa")])],
    1: [Dc("frus606", views=[(None, None), ("Captain John L. McCrea", "navy")], marks=[("underline", "Captain John L. McCrea", "notes")]),
        T(["\"understandable\"", "- the president, on German", "complaints about Jews"], on="writes",
          marks=[("circle", "\"understandable\"", "understandable")], size=72)],
    2: [P("fdr_radio", focus=[0.2, 0.05, 0.75, 0.7], focus_on="nine"),
        T(["WHAT DID ROOSEVELT", "PRIVATELY THINK", "ABOUT THE JEWS?"], on="So", marks=[("highlight", "PRIVATELY THINK", "privately")], size=80)],
    3: [T(["\"THE JEW DEAL\"", "- what his enemies called it"], marks=[("highlight", "\"THE JEW DEAL\"", "Jew")], size=74),
        F("ch_crowd", on="supporters"),
        T(["FILE 1: IN PUBLIC", "FILE 2: IN PRIVATE"], on="Tonight",
          marks=[("underline", "IN PUBLIC", "public"), ("highlight", "IN PRIVATE", "written")], size=84)],
    # ---- file one
    4: [N("FILE 1", "THE PUBLIC MAN")],
    5: [F("i33_stand"), F("i33_speech", on="oath"), N("APRIL 1933", "GERMANY'S FIRST LAWS AGAINST JEWS", on="Within")],
    6: [F("so_capitol"), P("morgenthau", focus=[0.15, 0.05, 0.85, 0.6], focus_on="Treasury", on="Henry")],
    7: [F("mb_speak"), M([-74.6, 41.2, -73.2, 42.2], on="Hudson", pins=[(HYDE, "Hyde Park: Roosevelt", "Hudson", -1), (FISHKILL, "Fishkill: Morgenthau", "friend")]),
        T(["could walk into", "the president's office", "almost any day"], on="walk", marks=[("underline", "almost any day", "almost")])],
    8: [P("frankfurter", focus=[0.2, 0.05, 0.8, 0.55], focus_on="Vienna"),
        T(["1939", "THE SUPREME COURT"], on="1939", marks=[("underline", "THE SUPREME COURT", "Supreme")], size=84)],
    9: [P("rosenman", focus=[0.2, 0.05, 0.8, 0.6], focus_on="speeches"),
        T(["BENJAMIN COHEN", "lawyer", "drafted New Deal laws"], on="Benjamin", marks=[("underline", "drafted New Deal laws", "draft")])],
    10: [T(["WHAT HIS ENEMIES", "SEIZED ON"], size=84), P("coughlin", on="radio", focus=[0.2, 0.0, 0.8, 0.55], focus_on="millions"),
         T(["PAMPHLETS CLAIMED:", "Roosevelt was secretly Jewish"], on="Pamphlets", marks=[("highlight", "secretly Jewish", "secretly")])],
    11: [F("so_house"), M([4, 42, 32, 56], on="especially", spots=[(PL, "POLAND", "Eastern"), (HU, "HUNGARY", "Central")])],
    12: [F("hp_car"), N("~90%", "OF AMERICAN JEWS, HIS LATER ELECTIONS (HISTORIANS' ESTIMATE)", on="estimate"),
         F("i45_crowd", on="No")],
    13: [P("fdr_desk", focus=[0.3, 0.2, 0.85, 0.75], focus_on="sympathetic"), P("lehman", on="Governor", focus=[0.4, 0.05, 0.95, 0.6], focus_on="Jewish")],
    14: [Dc("lehman1", views=[(None, None), ("25,957", "quota")], marks=[("circle", "Governor Lehman", "law"), ("circle", "25,957", "twenty")]),
         Dc("lehman3", on="instructed", views=[("generous and favorable", None)],
            marks=[("underline", "generous and favorable", "generous"), ("highlight", "under the laws", "laws")])],
    15: [T(["\"UNDER THE LAWS", "OF THIS COUNTRY\""], marks=[("highlight", "OF THIS COUNTRY\"", "Remember")], size=88),
         T(["THE KEY", "TO ALMOST EVERYTHING", "THAT FOLLOWS"], on="key", size=80)],
    16: [M(CEU, spots=[(DE, "GERMANY", None), (AT, "AUSTRIA", "annexes")], pins=[(VIENNA, "Vienna", "hundred")]),
         T(["ROOSEVELT CALLS", "AN INTERNATIONAL CONFERENCE", "ON REFUGEES"], on="calls", marks=[("underline", "ON REFUGEES", "refugees")])],
    17: [M([3.5, 44.8, 9.5, 47.8], spots=[(FR, "FRANCE", None), (CH, "SWITZERLAND", "Geneva")], pins=[(EVIAN, "Evian", "Evian"), (GENEVA, "Geneva", "Geneva", -1)]),
         N("32", "COUNTRIES SEND DELEGATES", on="Thirty"), P("taylor", on="Myron", focus=[0.15, 0.05, 0.85, 0.6], focus_on="Steel"),
         T(["INTERGOVERNMENTAL COMMITTEE", "ON REFUGEES", "achieved very little"], on="Intergovernmental", marks=[("underline", "achieved very little", "little")])],
    18: [T(["THE INVITATION:", "no country expected to take more", "than its existing laws allowed"], marks=[("highlight", "than its existing laws allowed", "laws")]),
         N("9 DAYS", "DELEGATE AFTER DELEGATE SAYS NO", on="nine"),
         M([-80, 14, -64, 24], on="exception", spots=[(DO, "DOMINICAN REPUBLIC", "Dominican")])],
    19: [T(["THE AMERICAN OFFER:", "fill the German-Austrian quota", "in full"], marks=[("underline", "in full", "full")]),
         F("ch_speech", on="public"), T(["IN PRACTICE:", "THE SAME DOORS"], on="practice", marks=[("highlight", "THE SAME DOORS", "doors")], size=90)],
    20: [T(["THE FRIEND", "THE MAN THE ANTISEMITES HATED"], marks=[("underline", "THE FRIEND", "friend"), ("underline", "HATED", "hated")], size=74),
         F("c_fdr_close2", on="Because")],
    # ---- file two
    21: [N("FILE 2", "THE PRIVATE RECORD"), T(["ENTRY 1:", "THE NIGHT OF BROKEN GLASS"], on="Entry", size=84)],
    22: [Dc("cohen", views=[(None, None), ("November 10", "tenth")], marks=[("circle", "November 10", "tenth"), ("underline", "Wise", "Wise")]),
         P("lehand", on="Missy", focus=[0.3, 0.2, 0.8, 0.7], focus_on="urgent")],
    23: [M(CEU, spots=[(DE, "GERMANY", None)], pins=[(BERLIN, "Berlin", "pogrom")]),
         Dc("kn_draft", on="drafts", views=[("typed", None), ("hand", "handwriting")], marks=[("underline", "hand", "handwriting")])],
    24: [T(["\"I myself could scarcely believe", "that such things could occur", "in a twentieth century civilization.\""],
           marks=[("underline", "scarcely believe", "scarcely")], size=60),
         M([-82, 30, 22, 60], on="recalls", pins=[(BERLIN, "Berlin", "Berlin", -1), (WASH, "Washington", "recalls")],
           routes=[([BERLIN, [-10, 52], WASH], "ambassador", 1.4)]),
         N("NO OTHER", "MAJOR COUNTRY DID THAT", on="No")],
    25: [T(["PRESS CONFERENCE", "15 NOVEMBER 1938"], size=84),
         T(["Q: would he recommend relaxing", "the immigration rules", "for Jewish refugees?"], on="Would", marks=[("underline", "relaxing", "relaxing")])],
    26: [T(["\"That is not in contemplation;", "we have the quota system.\"", "- Roosevelt, 15 November 1938"],
           marks=[("highlight", "quota system.\"", "quota")], size=70)],
    27: [N("3 DAYS LATER", "SOMETHING QUIETER"), P("perkins", on="Pushed", focus=[0.25, 0.1, 0.75, 0.6], focus_on="Perkins"),
         N("12,000-15,000", "VISITOR VISAS EXTENDED", on="twelve")],
    28: [T(["THE PATTERN:", "a strong word in public", "a small, careful act in private", "a firm line: the quota"],
           marks=[("underline", "strong word", "strong"), ("underline", "small, careful act", "small"), ("highlight", "the quota", "quota")])],
    29: [M(CEU, spots=[(DE, "GERMANY", "Germany"), (AT, "AUSTRIA", "Austria")]),
         N("27,370", "A YEAR: GERMANY AND AUSTRIA COMBINED", on="twenty"), N("300,000+", "ON THE WAITING LIST, 1939", on="three")],
    30: [T(["300,000 waiting", "27,370 a year", "= MORE THAN 10 YEARS"], marks=[("highlight", "= MORE THAN 10 YEARS", "ten")], size=80),
         T(["MOST OF THEM", "DID NOT HAVE", "TEN YEARS"], on="Most", size=88)],
    31: [N("ENTRY 2", "THE CHILDREN")],
    32: [P("wagner", focus=[0.2, 0.05, 0.8, 0.6], focus_on="Wagner"), P("rogers", on="Congresswoman", focus=[0.55, 0.2, 0.95, 0.7], focus_on="Massachusetts"),
         N("20,000", "CHILDREN, OUTSIDE THE QUOTA, OVER TWO YEARS", on="twenty")],
    33: [P("children39", focus=[0.1, 0.2, 0.9, 0.95], focus_on="families")],
    34: [P("eleanor", focus=[0.5, 0.1, 0.9, 0.6], focus_on="humanitarian"),
         T(["\"twenty thousand charming children", "would all too soon grow into", "twenty thousand ugly adults\"",
            "- attributed to Laura Delano Houghteling (USHMM)"], on="According", marks=[("highlight", "ugly adults\"", "ugly")], size=54)],
    35: [T(["WHITE HOUSE MEMO", "2 JUNE 1939"], size=84),
         T(["Rep. Caroline O'Day asks", "the president's view", "on the bill for 20,000 refugee children"], on="Congresswoman",
           marks=[("underline", "20,000 refugee children", "children")])],
    36: [T(["\"File.", "No action.", "F.D.R.\""], marks=[("circle", "No action.", "No")], size=110)],
    37: [T(["THE BILL", "DIED IN COMMITTEE"], marks=[("underline", "DIED", "died")], size=88),
         T(["HIS PUBLIC POSITION:", "NONE"], on="never", size=88)],
    38: [N("ENTRY 3", "A SHIP")],
    39: [M(ATL, pins=[(HAMBURG, "Hamburg", "Hamburg"), (HAVANA, "Havana", "Havana", -1)], routes=[([HAMBURG, [-5, 47], [-40, 32], HAVANA], "Havana", 1.8)]),
         N("937", "PASSENGERS", on="nine"), P("stlouis_girls", on="Almost", focus=[0.15, 0.1, 0.85, 0.9], focus_on="Cuba")],
    40: [M([-90, 18, -72, 30], spots=[(CU, "CUBA", "Cuba"), (US, "", None)], pins=[(HAVANA, "Havana", "Havana"), (MIAMI, "Miami", "Miami")],
           routes=[([HAVANA, [-81.0, 24.4], [-79.6, 25.6]], "north", 1.4)])],
    41: [T(["CAPTAIN GUSTAV SCHRÖDER", "not a Nazi"], marks=[("underline", "not a Nazi", "Nazi")], size=72),
         M([-12, 48, 12, 60], on="aground", spots=[(GB, "BRITAIN", None)]),
         T(["RIGHTEOUS AMONG", "THE NATIONS", "- Yad Vashem"], on="Righteous", marks=[("highlight", "RIGHTEOUS AMONG", "Righteous")], size=80)],
    42: [Dc("wright1", views=[(None, None), ("June 8", "eighth")], marks=[("circle", "June 8", "eighth"), ("underline", "Refugees", "library")]),
         Dc("wright2", on="talks", views=[("Chase Bank", None)], marks=[("underline", "Chase Bank", "money")])],
    43: [T(["WASHINGTON'S OFFER", "TO TAKE THE PASSENGERS:", "NONE"], marks=[("highlight", "NONE", "Washington")], size=80),
         M([-110, 22, -55, 60], on="United", spots=[(US, "UNITED STATES", "United"), (CA, "CANADA", "Canada")])],
    44: [M([-12, 42, 16, 59], pins=[(ANTWERP, "Antwerp", "Antwerp")], routes=[([[-12, 47], [-4, 49.5], ANTWERP], "docks", 1.2)],
           spots=[(GB, "BRITAIN", "Britain"), (FR, "FRANCE", "France"), (BE, "BELGIUM", "Belgium"), (NL, "NETHERLANDS", "Netherlands")]),
         F("ww_france", on="invades")],
    45: [T(["TRACED BY THE", "US HOLOCAUST MEMORIAL MUSEUM"], size=72),
         N("254", "ST. LOUIS PASSENGERS LATER MURDERED IN THE HOLOCAUST", on="Two")],
    46: [T(["THE DEFENCE:", "the law was the law", "the quota was full", "Congress would not change it"],
           marks=[("underline", "the law was the law", "law"), ("underline", "the quota was full", "full"), ("underline", "Congress would not change it", "never")]),
         T(["BUT:", "no political capital spent"], on="But", marks=[("highlight", "no political capital spent", "capital")], size=80),
         F("so_house", on="Congress")],
    47: [N("ENTRY 4", "THE MAN IN CHARGE OF THE VISAS")],
    48: [P("long", focus=[0.2, 0.05, 0.8, 0.6], focus_on="Breckinridge"),
         T(["BRECKINRIDGE LONG", "Democratic donor", "ambassador to Italy, 1933-36", "visa division, 1940"], on="wealthy",
           marks=[("underline", "ambassador to Italy, 1933-36", "ambassador")])],
    49: [F("ww_paris"), F("ww_compiegne", on="six"), T(["\"FIFTH COLUMN\""], on="fifth", size=100),
         T(["ROOSEVELT TO REPORTERS, 1940:", "some refugees forced to spy", "a very small percentage"], on="himself",
           marks=[("underline", "forced to spy", "spy"), ("underline", "very small percentage", "small")])],
    50: [T(["MEMORANDUM, 26 JUNE 1940", "Breckinridge Long", "to two State Department officials", "National Archives, RG 59"],
           marks=[("underline", "Breckinridge Long", "Long")]),
         T(["\"We can delay and effectively stop", "for a temporary period of indefinite length", "the number of immigrants", "into the United States.\""],
           on="delay", marks=[("highlight", "\"We can delay and effectively stop", "stop")], size=54)],
    51: [T(["\"...postpone", "and postpone", "and postpone", "the granting of the visas.\""], marks=[("circle", "and postpone", "postpone")], size=90)],
    52: [T(["NOT FOR THE PUBLIC", "an internal memo"], marks=[("underline", "an internal memo", "internal")], size=84),
         T(["TODAY:", "NATIONAL ARCHIVES", "anyone can read it"], on="Today", marks=[("highlight", "anyone can read it", "anyone")], size=80)],
    53: [T(["THE QUOTAS", "WENT LARGELY UNUSED"], marks=[("underline", "UNUSED", "unused")], size=88),
         N("TENS OF THOUSANDS", "LEGAL PLACES LEFT EMPTY", on="Tens")],
    54: [T(["SUMMER 1941: NEW RULE", "close relatives in Nazi territory?", "the visa can be refused"],
           marks=[("underline", "close relatives", "relatives"), ("highlight", "the visa can be refused", "refused")]),
         T(["THE FEAR:", "relatives held hostage", "to make spies"], on="case", marks=[("underline", "hostage", "hostages")])],
    55: [M([2.8, 50.6, 7.3, 53.6], spots=[(NL, "NETHERLANDS", None)], pins=[(AMSTERDAM, "Amsterdam", "Amsterdam"), (ROTTERDAM, "Rotterdam", "Rotterdam", -1)]),
         N("14 MAY 1940", "ROTTERDAM BOMBED: THE CONSULATE AND ITS FILES DESTROYED", on="bombing")],
    56: [T(["APRIL 1941", "a letter to", "Nathan Straus Jr."], marks=[("underline", "Nathan Straus Jr.", "Straus")], size=80),
         P("straus", on="running", focus=[0.3, 0.1, 0.8, 0.6], focus_on="federal"),
         T(["the paperwork", "kept multiplying"], on="paperwork", size=84),
         N("DEC 1941", "GERMANY AND THE UNITED STATES AT WAR", on="December")],
    57: [T(["OTTO FRANK"], size=120), T(["HIS YOUNGER DAUGHTER:", "ANNE"], on="younger", marks=[("underline", "ANNE", "Anne")], size=100)],
    58: [T(["NO DOCUMENT", "in which Roosevelt orders this"], marks=[("underline", "NO DOCUMENT", "document")], size=80),
         T(["LONG'S DIARY:", "the president agreed", "with his approach"], on="diary", marks=[("highlight", "the president agreed", "agreed")]),
         T(["HOW MUCH", "DID ROOSEVELT KNOW?"], on="how", size=96)],
    # ---- file three
    59: [N("FILE 3", "WHAT HE KNEW")],
    60: [M([-82, 28, 22, 60], pins=[(WASH, "Washington", "reaches"), (GENEVA, "Geneva", "Geneva", -1)], routes=[([GENEVA, [-20, 50], WASH], "Geneva", 1.6)]),
         T(["REPORTED:", "a plan to murder", "all the Jews of Europe"], on="reports", marks=[("highlight", "all the Jews of Europe", "murder")]),
         T(["RIEGNER'S SOURCE:", "a German industrialist"], on="industrialist", size=80)],
    61: [P("wise", focus=[0.2, 0.05, 0.8, 0.6], focus_on="London"),
         N("2,000,000", "JEWS ALREADY KILLED: WISE TO THE PRESS, NOVEMBER 1942", on="two")],
    62: [T(["STEPHEN WISE", "the most powerful Jewish leader", "in America"], size=70),
         T(["\"CHIEF\""], on="Chief", size=130), T(["LOYALTY", "MADE HIM CAREFUL"], on="loyalty", size=90)],
    63: [N("29 MINUTES", "OVAL OFFICE, 8 DECEMBER 1942"),
         T(["THE ONLY MEETING", "with Jewish leaders", "about the killing"], on="only", marks=[("highlight", "THE ONLY MEETING", "only")], size=80)],
    64: [T(["NOTES OF ADOLPH HELD:", "the government already knew", "most of the facts"], marks=[("underline", "already knew", "knew")]),
         T(["A WARNING: YES", "A RESCUE PLAN: NO"], on="promised", marks=[("highlight", "A RESCUE PLAN: NO", "rescue")], size=90)],
    65: [T(["17 DECEMBER 1942", "ALLIED DECLARATION"], size=84),
         T(["\"bestial policy", "of cold-blooded extermination\""], on="bestial", marks=[("highlight", "cold-blooded extermination\"", "extermination")], size=84),
         T(["ONE MONTH LATER:", "MOROCCO"], on="background", marks=[("underline", "MOROCCO", "Morocco")], size=90)],
    66: [F("c_anfa_villas")],
    67: [F("c_anfa_hotel"), P("fdr_churchill_casa", on="Roosevelt", focus=[0.1, 0.0, 0.95, 0.7], focus_on="planning"), F("c_tanks", on="American")],
    68: [T(["MOROCCO AND ALGERIA:", "run by officials who served Vichy"], marks=[("underline", "served Vichy", "Vichy")]),
         T(["VICHY'S ANTI-JEWISH LAWS", "STILL IN FORCE"], on="laws", marks=[("highlight", "STILL IN FORCE", "force")], size=80)],
    69: [T(["1940: VICHY ABOLISHES", "THE CRÉMIEUX DECREE"], size=80),
         T(["SINCE 1870:", "the Jews of Algeria", "were French citizens"], on="since", marks=[("underline", "French citizens", "citizens")]),
         T(["OVERNIGHT, THEY LOST:", "citizenship", "the vote", "many of their jobs"], on="Overnight",
           marks=[("underline", "citizenship", "citizenship"), ("underline", "the vote", "votes"), ("underline", "many of their jobs", "jobs")])],
    70: [F("c_fdr_close"), P("patton", on="Patton", focus=[0.2, 0.0, 0.8, 0.5], focus_on="room"),
         T(["ROBERT MURPHY, diplomat", "CAPT. JOHN McCREA, naval aide:", "taking the notes"], on="Murphy",
           marks=[("highlight", "taking the notes", "notes")])],
    71: [F("c_tanks"),
         N("HUNDREDS", "DEAD ON BOTH SIDES", on="Hundreds"), T(["NOW:", "ROOSEVELT'S PARTNER"], on="partner", size=90)],
    72: [Dc("frus608", views=[(None, None), ("privilege of voting", "reply")], marks=[("underline", "privilege of voting", "privilege")])],
    73: [Dc("frus608", cont=True, views=[("privilege of voting", None), ("professions", "number")],
            marks=[("underline", "Jewish problem", "problem"), ("highlight", "definitely limited", "limited")])],
    74: [Dc("frus608", cont=True, views=[("professions", None), ("sad thing", "agrees")], marks=[("underline", "sad thing", "sad")])],
    75: [Dc("frus608", cont=True, views=[("sad thing", None), ("specific and understandable complaints", "line")],
            marks=[("circle", "specific and understandable complaints", "understandable"), ("highlight", "fifty percent", "fifty")])],
    76: [N("FALSE", "THE FIFTY PERCENT FIGURE"), N("UNDER 1%", "JEWS IN GERMANY'S POPULATION, 1933", on="less"),
         T(["DOCTORS: ABOUT 1 IN 9", "LAWYERS: ABOUT 1 IN 6", "NOWHERE NEAR HALF"], on="roughly", marks=[("highlight", "NOWHERE NEAR HALF", "nowhere")], size=74),
         T(["THE 50% CLAIM:", "a staple of antisemitic propaganda"], on="propaganda", size=70)],
    77: [T(["NOT A RUMOUR", "NOT AN ENEMY'S CLAIM"], marks=[("underline", "RUMOUR", "rumor")], size=84),
         T(["THE OFFICIAL RECORD", "written the same day", "published by the US government, 1968", "Foreign Relations of the United States"],
           on="official", marks=[("underline", "written the same day", "same"), ("highlight", "1968", "1968")])],
    78: [F("so_chamber"), F("so_fdr", on="Roosevelt"),
         T(["\"particularly vigilant", "against racial discrimination", "in any of its ugly forms\"", "- to Congress, 6 January 1942"],
           on="particularly", marks=[("underline", "racial discrimination", "racial")], size=62)],
    79: [T(["MORGENTHAU'S DIARY", "JANUARY 1942"], size=84), P("crowley", on="Crowley", focus=[0.25, 0.1, 0.75, 0.6], focus_on="remark"),
         T(["\"this is a Protestant country,", "and the Catholics and Jews", "are here under sufferance\"", "- remark reported by Leo Crowley"],
           on="Protestant", marks=[("highlight", "are here under sufferance\"", "sufferance")], size=58)],
    80: [T(["SECOND-HAND:", "Crowley > Morgenthau > diary"], marks=[("underline", "SECOND-HAND:", "second")], size=80),
         T(["WE COULD NOT FIND", "THE DIARY PAGE OURSELVES"], on="find", size=80),
         T(["CASABLANCA:", "THE PRESIDENT'S OWN WORDS"], on="different", marks=[("highlight", "OWN WORDS", "own")], size=84)],
    81: [F("c_fdr_car"), F("c_review", on="review"), F("c_troops", on="newsreels"), F("c_fdr_lunch", on="Nobody")],
    82: [T(["CRÉMIEUX DECREE", "RESTORED: OCTOBER 1943"], marks=[("underline", "OCTOBER 1943", "October")], size=84),
         N("9 MONTHS", "AFTER AMERICANS TOOK CONTROL OF ALGERIA", on="nine")],
    83: [T(["DEFENDERS:", "keep the French administrators on side", "avoid an Arab backlash", "win the war first"],
           on=None, marks=[("underline", "French administrators", "French"), ("underline", "Arab backlash", "Arab"), ("underline", "win the war first", "win")]),
         F("c_chiefs", on="win"), T(["CRITICS:", "the language", "speaks for itself"], on="criticize", marks=[("highlight", "speaks for itself", "speaks")], size=84)],
    84: [T(["1920s", "HARVARD: A LIMIT", "ON JEWISH STUDENTS"], on=None, marks=[("underline", "A LIMIT", "universities")], size=84),
         T(["ROOSEVELT:", "Harvard Board of Overseers"], on="overseers", size=80)],
    85: [T(["THE NEXT 12 MONTHS:", "the public file", "and the private file", "COLLIDE"], marks=[("highlight", "COLLIDE", "collide")], size=80)],
    86: [N("ENTRY 6", "THE YEAR OF SILENCE")],
    87: [Dc("oss2", views=[(None, None), ("Extermination of Jews", "extermination")], marks=[("underline", "Extermination of Jews", "extermination")]),
         Dc("oss", on="received", views=[(None, None)], marks=[("circle", "White House Map Room", "Map"), ("underline", "March 17, 1943", "March")])],
    88: [M([-82, 22, 30, 62], pins=[(BERMUDA, "Bermuda", "Bermuda"), (WARSAW, "Warsaw", "Warsaw", -1)]),
         T(["BERMUDA, APRIL 1943", "no rescue plan", "conclusions kept confidential"], on="produces",
           marks=[("underline", "no rescue plan", "rescue"), ("highlight", "kept confidential", "confidential")])],
    89: [T(["JAN KARSKI", "courier, Polish underground"], marks=[("underline", "JAN KARSKI", "Karski")], size=84),
         M([14, 48.5, 25, 55], on="smuggled", spots=[(PL, "", None)], pins=[(WARSAW, "Warsaw Ghetto", "Warsaw"), (IZBICA, "transit camp (Izbica)", "transit", -1)])],
    90: [N("1 HOUR+", "KARSKI WITH ROOSEVELT, 28 JULY 1943"),
         T(["AN EYEWITNESS:", "the systematic murder", "of the Jews"], on="systematic", marks=[("highlight", "the systematic murder", "systematic")], size=80)],
    91: [T(["ACCOUNTS", "VARY"], size=110), T(["NO CHANGE", "IN AMERICAN POLICY"], on="Whatever", marks=[("underline", "NO CHANGE", "change")], size=90)],
    92: [F("so_capitol"), N("400+", "ORTHODOX RABBIS MARCH ON WASHINGTON, 6 OCTOBER 1943", on="four"),
         T(["THEIR ASK:", "A RESCUE AGENCY"], on="rescue", marks=[("highlight", "A RESCUE AGENCY", "agency")], size=90)],
    93: [T(["THE PRESIDENT", "DOES NOT SEE THEM"], marks=[("underline", "DOES NOT SEE THEM", "see")], size=90),
         P("wallace", on="Wallace", focus=[0.2, 0.05, 0.85, 0.65], focus_on="instead"),
         T(["THAT AFTERNOON:", "a ceremony at an air field"], on="afternoon", size=80)],
    94: [T(["SOME ADVISERS:", "do not meet them"], marks=[("underline", "do not meet them", "meet")], size=84),
         T(["THE LAST ENTRY", "before someone inside", "his own government", "had had enough"], on="last", marks=[("highlight", "had had enough", "enough")], size=74)],
    # ---- file four
    95: [N("FILE 4", "THE TURN")],
    96: [F("mb_speak2"), T(["THE STATE DEPARTMENT", "not just slow:", "BLOCKING RESCUE", "and hiding the evidence"], on="blocking",
                           marks=[("highlight", "BLOCKING RESCUE", "blocking"), ("underline", "hiding the evidence", "hiding")], size=74)],
    97: [Dc("acq", views=[(None, None), ("title", "title")], marks=[("circle", "date", "wrote"), ("underline", "title", "Acquiescence")])],
    98: [P("morgenthau2", focus=[0.2, 0.05, 0.8, 0.6], focus_on="Morgenthau"),
         Dc("jan16", on="Treasury", views=[(None, None), ("January 16, 1944", "records")], marks=[("circle", "January 16, 1944", "day")])],
    99: [T(["\"PERSONAL REPORT", "TO THE PRESIDENT\"", "signed: Henry Morgenthau Jr."], marks=[("underline", "PERSONAL REPORT", "Personal")], size=74),
         T(["THE CHARGE:", "State Department officials used", "government machinery", "to PREVENT the rescue of Jews"], on="accused",
           marks=[("highlight", "to PREVENT the rescue of Jews", "prevent")], size=66),
         T(["CONGRESS:", "a rescue resolution", "already moving"], on="resolution", size=80)],
    100: [Dc("fr_eo", views=[(None, None), ("Executive Order", "Executive")],
             marks=[("underline", "War Refugee Board", "War"), ("highlight", "imminent danger of death", "imminent")]),
          P("pehle", on="Pehle", focus=[0.2, 0.05, 0.85, 0.65], focus_on="lawyer")],
    101: [T(["1944:", "AN ELECTION YEAR"], marks=[("underline", "ELECTION YEAR", "election")], size=90),
          T(["CRITICS:", "he acted only when inaction", "became more dangerous than action"], on="Critics",
            marks=[("highlight", "more dangerous than action", "dangerous")], size=70)],
    102: [F("i45_portico")],
    103: [T(["BUT HE", "DID ACT"], marks=[("underline", "DID ACT", "act")], size=120)],
    104: [M(EUR, spots=[(CH, "SWITZERLAND", "Switzerland"), (SE, "SWEDEN", "Sweden"), (PT, "PORTUGAL", "Portugal"), (TR, "TURKEY", "Turkey"),
                        (RO, "ROMANIA", "Romania"), (BG, "BULGARIA", "Bulgaria")],
            routes=[([CONSTANTA, [29.6, 42.6], ISTANBUL], "Black", 1.2)])],
    105: [M([12, 43.5, 28, 51.5], spots=[(HU, "HUNGARY", None)], pins=[(BUDAPEST, "Budapest", "Budapest")]),
          T(["RAOUL WALLENBERG", "Swedish diplomat", "backed by the War Refugee Board"], on="Wallenberg", marks=[("underline", "RAOUL WALLENBERG", "Wallenberg")]),
          T(["JUNE 1944:", "ROOSEVELT WARNS HUNGARY"], on="warning", size=84),
          N("JULY 1944", "HORTHY HALTS THE DEPORTATIONS", on="Horthy")],
    106: [Dc("mar24", views=[(None, None), ("head", "statement")], marks=[("underline", "head", "statement")]),
          Dc("mar24b", on="named", views=[(None, None), ("systematic murder", "murder")], marks=[("highlight", "systematic murder", "murder")]),
          T(["DROPPED AS LEAFLETS", "over occupied territory"], on="leaflets", size=80)],
    107: [M([13, 45, 25, 52.5], spots=[(HU, "HUNGARY", None)], pins=[(BUDAPEST, "Budapest", "Hungary"), (AUSCHWITZ, "Auschwitz", "Auschwitz", -1)],
            routes=[([BUDAPEST, [20.5, 48.6], [20.0, 49.4], AUSCHWITZ], "railway", 1.4)]),
          Dc("mccloy", on="fourth", views=[(None, None), ("impracticable", "impracticable")],
             marks=[("circle", "4 July 1944", "July"), ("underline", "impracticable", "impracticable"), ("highlight", "essential to the success", "essential")])],
    108: [P("mccloy", focus=[0.15, 0.05, 0.85, 0.6], focus_on="Roosevelt"),
          T(["NO DOCUMENT FROM THE TIME", "confirms it"], on="document", marks=[("underline", "confirms it", "confirm")], size=74),
          T(["THE RAILWAYS", "WERE NEVER BOMBED"], on="certain", marks=[("highlight", "NEVER BOMBED", "never")], size=90)],
    109: [T(["HOW MANY", "DID THE BOARD SAVE?"], size=90),
          N("TENS OF THOUSANDS", "SAVED, HUNDREDS OF THOUSANDS AIDED (BOARD STAFF ESTIMATE)", on="estimated"),
          N("200,000+", "THE FDR LIBRARY'S FIGURE", on="library"),
          T(["REAL.", "AND LATE."], on="Either", size=110)],
    110: [M([-82, 30, 22, 50], pins=[(NAPLES, "Italy", "Italy"), (OSWEGO, "Oswego, NY", "Oswego", -1)],
            routes=[([NAPLES, [0, 37], [-30, 38], NYC, OSWEGO], "refugees", 1.8)]),
          N("982", "REFUGEES TO FORT ONTARIO, OSWEGO", on="nine")],
    111: [T(["AN ARMY TRANSPORT", "across the Atlantic", "escort: Ruth Gruber, Interior Dept."],
            marks=[("underline", "Ruth Gruber", "Gruber")]),
          T(["YEARS OF FLIGHT", "through occupied Europe"], on="Many", size=84)],
    112: [T(["NOT IMMIGRANTS:", "\"GUESTS\""], marks=[("highlight", "\"GUESTS\"", "guests")], size=100),
          T(["BEHIND A FENCE", "to go home after the war"], on="fence", size=80),
          T(["AFTER ROOSEVELT'S DEATH:", "TRUMAN LETS THEM STAY"], on="Truman", marks=[("underline", "LETS THEM STAY", "stay")], size=74),
          N("1", "FREE PORT EVER OPENED", on="only")],
    # ---- file five
    113: [N("FILE 5", "WHAT HE BELIEVED")],
    114: [F("c_coast"), F("c_livadia", on="war"), F("y_bigthree", on="dinner")],
    115: [F("y_table"), T(["MINUTES: CHARLES BOHLEN", "American interpreter", "published by the State Department, 1955"], on="kept",
                          marks=[("underline", "Charles Bohlen", "Bohlen"), ("highlight", "1955", "1955")], size=66)],
    116: [Dc("yalta922", views=[(None, None), ("Italian", "Italian"), ("Ku Klux Klan", "Klan")],
             marks=[("underline", "Italian", "Italian"), ("circle", "Ku Klux Klan", "Klux")])],
    117: [Dc("yalta922", cont=True, views=[("Ku Klux Klan", None), ("good illustration", "illustration")], marks=[("highlight", "good illustration", "illustration")])],
    118: [F("y_group"), T(["THREE KINGS", "waiting in the Near East", "including IBN SAUD"], on="three", marks=[("underline", "IBN SAUD", "Ibn")], size=74),
          F("y_stalin", on="Stalin")],
    119: [M([118, 38, 146, 56], on="Birobidzhan", pins=[(BIRO, "Birobidzhan", "Far")]),
          T(["\"natural traders\"", "- Stalin, in the American minutes"], on="natural", size=80)],
    120: [Dc("yalta924", views=[(None, None), ("Zionist", "Zionist")], marks=[("highlight", "Zionist", "Zionist"), ("underline", "one in principle", "principle")])],
    121: [T(["A ZIONIST."], size=130),
          M([20, 26, 46, 48], on="Four", pins=[(YALTA, "Yalta", "Four"), (BITTER, "Great Bitter Lake", "kings", -1)],
            routes=[([YALTA, [33.5, 38], BITTER], "meet", 1.4)])],
    122: [F("c_bitterlake"), F("c_quincy", on="Quincy"), F("c_fdr_saud", on="meets")],
    123: [Dc("quincy2", views=[(None, None), ("living space", "living")],
                          marks=[("underline", "living space", "living"), ("underline", "Axis", "Axis"), ("circle", "die rather", "die")])],
    124: [Dc("quincy2", cont=True, views=[("living space", None), ("do nothing to assist", "nothing")],
             marks=[("highlight", "do nothing to assist", "nothing"), ("underline", "hostile to the Arab", "hostile")]),
          F("c_alex", on="Alexandria")],
    125: [T(["1 MARCH 1945", "REPORT TO CONGRESS"], size=84),
          T(["SPEAKING SITTING DOWN", "for the first time"], on="sitting", size=80),
          T(["\"about ten pounds of steel\"", "on his legs"], on="ten", size=80),
          F("m_fdr_saud", on="departing"),
          T(["IBN SAUD: FIVE MINUTES", "> two or three dozen letters"], on="five", size=74)],
    126: [F("c_bigthree"), F("c_saud_deck", on="promise"),
          T(["SAME WEEK.", "SAME MAN."], on="Same", size=110)],
    127: [T(["THE HABIT:", "tell each visitor", "what he hopes to hear"], marks=[("highlight", "what he hopes to hear", "hear")], size=80),
          F("c_fdr_church2", on="kept")],
    # ---- verdict
    128: [N("THE VERDICT", "")],
    129: [F("ch_speech"),
          T(["A PATTERN"], on="pattern", size=120)],
    130: [T(["NOT A", "RACIAL ANTISEMITE"], marks=[("underline", "RACIAL ANTISEMITE", "racial")], size=96),
          F("mb_speak", on="appointed"),
          T(["THE WAR REFUGEE BOARD:", "the only American agency", "created to rescue Jews"], on="created", marks=[("highlight", "created to rescue Jews", "rescue")], size=70)],
    131: [F("c_fdr_church"),
          T(["too many Jews", "in a profession", "in a country"], on="accepted", marks=[("highlight", "too many Jews", "many")], size=84),
          T(["POLITICAL CAPITAL:", "spent only when", "doing nothing cost more"], on="refugees", marks=[("underline", "doing nothing cost more", "nothing")], size=74)],
    132: [T(["GROTON", "HARVARD", "THE HUDSON VALLEY"], marks=[("underline", "GROTON", "Groton"), ("underline", "HARVARD", "Harvard"),
                                                         ("underline", "THE HUDSON VALLEY", "Hudson")], size=90),
          T(["welcome -", "but only in limited numbers"], on="welcome", marks=[("highlight", "only in limited numbers", "limited")], size=80), F("hp_car", on="Most")],
    133: [T(["NOT IN THE RECORD:", "wishing Jews harm", "celebrating their persecution", "approving of Nazi crimes"],
            marks=[("underline", "wishing Jews harm", "harm"), ("underline", "celebrating their persecution", "celebrates"), ("underline", "approving of Nazi crimes", "approves")]),
          T(["\"understandable\"", "AND", "\"scarcely believe\""], on="man", marks=[("circle", "\"understandable\"", "understandable"), ("circle", "\"scarcely believe\"", "scarcely")], size=84)],
    134: [T(["HISTORIANS ARE STILL", "ARGUING"], marks=[("underline", "ARGUING", "argued")], size=96)],
    135: [T(["DAVID WYMAN", "The Abandonment of the Jews (1984)"], marks=[("underline", "The Abandonment of the Jews (1984)", "Abandonment")], size=74),
          T(["BREITMAN & LICHTMAN", "FDR and the Jews (2013)", "neither villain nor hero"], on="Richard",
            marks=[("highlight", "neither villain nor hero", "villain")], size=74)],
    136: [T(["ONE LAST ENTRY"], size=110)],
    137: [F("f_train"), F("f_caisson", on="never"), N("12 YEARS", "LONGER THAN ANY OTHER PRESIDENT", on="twelve")],
    138: [T(["12 APRIL 1945"], size=110), M([5, 47, 16, 55], on="Ohrdruf", spots=[(DE, "GERMANY", None)], pins=[(OHRDRUF, "Ohrdruf", "Ohrdruf")]),
          T(["WHAT EISENHOWER", "PRIVATELY WROTE", "ABOUT THE JEWS"], on="privately", marks=[("highlight", "PRIVATELY WROTE", "wrote")], size=84)],
}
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
        a = f"{EP}/audio/beats/beat_{b['id']:03d}.mp3"
        d = dur(a)
        ws = json.load(open(a[:-4] + ".json"))[0]["words"]
        words = [(norm(w["text"]), t + w["start"]) for w in ws if w.get("type", "word") == "word" and norm(w["text"])]
        info.append(dict(id=b["id"], text=b["text"], start=t, dur=d, audio=a, words=words))
        t += d + GAP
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
    # VO track
    lst = EP + "/audio/desk_vo_list.txt"
    with open(lst, "w") as f:
        for bi in info:
            f.write(f"file '{bi['audio']}'\ninpoint 0\n")
    filt = []
    inputs = []
    for n, bi in enumerate(info):
        inputs += ["-i", bi["audio"]]
        filt.append(f"[{n}:a]aresample=48000,adelay={int(bi['start'] * 1000)}|{int(bi['start'] * 1000)}[a{n}]")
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
    open(EP + "/beat_table.md", "w").write("# Beat table: What Roosevelt PRIVATELY Thought About the Jews\n\n" + "\n".join(rows) + "\n")


if __name__ == "__main__":
    main()

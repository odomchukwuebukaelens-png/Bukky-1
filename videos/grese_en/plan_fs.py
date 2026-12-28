# Grese REDO: full-screen footage timeline (old Remotion style), on the SAME narration/audio as the desk cut.
# Every film piece is public domain (US Government / CC0). Generic period film always carries an honest tag:
# a place/date that says what the film really shows, never her name.
import json, os, subprocess, re, sys, collections
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
ENG = "/home/user/Bukky-1/engine/public"
G, R, PH, DOC = "/home/user/footage/grese/gen/", "/home/user/footage/grese/raw/", "/home/user/footage/grese/photos/", "/home/user/footage/grese/docs/"
SRC = dict(HIG1=G + "111-of-11-r1.mp4", HIG3=G + "111-of-11-r3.mp4", YJ=G + "111-OF-8.mp4", DM=G + "111-of-19.mp4",
           NS1=G + "111-of-2-r1_5Mbps.mp4", NS2=G + "111-of-2-r2_5Mbps.mp4", PR2=G + "111-of-1-r2_5Mbps.mp4",
           PR3=G + "111-of-1-r3_5Mbps.mp4", A=G + "111-adc-8556.mp4", RV=G + "111-adc-1758.mp4", B10=R + "B10263.mp4",
           UN=R + "UN176.mpeg", EN=R + "1945-11-29_Nuremberg_War_Crimes_Trials_Open.mpeg", HAM=R + "H18228.mp4",
           CRT=R + "1945-10-22_Nazi_War_Criminal_Sentenced.mpeg")

# ---------------- pools: name -> [(src, a, b, tag[, cropb])]; consumed in order, never reused ----------------
AUSCH = "AUSCHWITZ-BIRKENAU · JANUARY 1945 (SOVIET FILM)"
P = {
 "village":  [("HIG3", 32, 47, "A FARM VILLAGE IN GERMANY · 1930s"), ("YJ", 136, 143.5, "A VILLAGE IN GERMANY · 1930s"),
              ("HIG1", 70, 86, "A GERMAN COUNTRY TOWN · 1930s")],
 "farm":     [("YJ", 206, 223.5, "FARM WORK IN GERMANY · 1930s"), 
              ("YJ", 659.2, 662, "GERMANY · 1930s")],
 "peasants": [("HIG3", 56, 79, "GERMAN COUNTRY PEOPLE · 1930s")],
 "family":   [("YJ", 645.6, 648, "A GERMAN FAMILY · 1930s"), ("YJ", 642, 645.4, "GERMANY · 1930s")],
 "potato":   [("HIG1", 100, 108, "FARM WORK IN GERMANY · 1930s")],
 "market":   [("YJ", 648.2, 656, "A GERMAN MARKET TOWN · 1930s"), ("YJ", 528, 543, "A GERMAN TOWN · 1930s")],
 "oldtown":  [("YJ", 144, 151.5, "AN OLD GERMAN TOWN · 1930s"), ("YJ", 285, 295.5, "AN OLD GERMAN TOWN · 1930s"),
              ("YJ", 472, 487.5, "A GERMAN TOWN · 1945")],
 "girl":     [("HIG1", 152, 160, "GERMANY · 1930s")],
 "school":   [("PR3", 10, 16, "A GERMAN SCHOOL CLASS · 1930s", 0.3), ("NS1", 296, 302, "A GERMAN CLASSROOM · 1930s"),
              ("YJ", 639.6, 641.8, "GERMAN SCHOOLGIRLS · 1930s")],
 "bdm":      [("PR3", 28, 35, "GIRLS IN A NAZI SCHOOL · 1930s", 0.3), ("PR3", 61, 66.5, "HITLER YOUTH · 1930s"),
              ("PR3", 128, 140, "HITLER YOUTH · 1930s"), ("PR3", 152, 175, "HITLER YOUTH · 1930s"),
              ("YJ", 552, 559.5, "HITLER YOUTH · 1930s")],
 "ss":       [("YJ", 488, 503, "THE SS · 1930s"), ("YJ", 576, 599.5, "NAZI PARTY RALLY · 1930s"),
              ("NS1", 128, 140, "NAZI PARTY RALLY · 1930s"), ("YJ", 604, 615, "THE SS · 1930s")],
 "himmler":  [("NS2", 94, 97.6, "HEINRICH HIMMLER, HEAD OF THE SS")],
 "camp30":   [("NS2", 86, 93, "A NAZI CONCENTRATION CAMP · 1930s")],
 "train":    [("HIG1", 112, 119.5, "GERMAN RAILWAYS · 1930s"), ("NS2", 232, 235.6, "A GERMAN FREIGHT TRAIN · 1940")],
 "gateA":    [("A", 192, 198.5, "AUSCHWITZ · JANUARY 1945 (SOVIET FILM)")],
 "aerialA":  [("A", 112, 130, AUSCH)],
 "buna":     [("A", 95, 111.5, "AUSCHWITZ III (BUNA-MONOWITZ) · JANUARY 1945")],
 "fenceA":   [("A", 44, 62, AUSCH), ("A", 80, 90, AUSCH), ("A", 156, 175, AUSCH), ("A", 200, 215, AUSCH),
              ("A", 223, 231, AUSCH), ("A", 448, 455, AUSCH), ("A", 500, 510, AUSCH), ("A", 90.2, 95, AUSCH), ("A", 320, 327, AUSCH), ("A", 464, 477, AUSCH)],
 "womenA":   [("A", 232, 260, "WOMEN PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 376, 408, "WOMEN PRISONERS · AUSCHWITZ, JANUARY 1945"),
              ("A", 184, 187.5, "WOMEN PRISONERS · AUSCHWITZ, JANUARY 1945"), ("DM", 152, 160, "WOMEN PRISONERS AT LIBERATION · 1945")],
 "crowdA":   [("A", 288, 315, "PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 63, 79, "PRISONERS · AUSCHWITZ, JANUARY 1945"),
              ("A", 420, 445, "PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 512, 545, "CHILDREN · AUSCHWITZ, JANUARY 1945"), ("A", 346, 354.5, "PRISONERS · AUSCHWITZ, JANUARY 1945"),
              ("A", 356, 363, "PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 366, 375.5, "PRISONERS · AUSCHWITZ, JANUARY 1945")],
 "dmcamp":   [("DM", 88, 96, "A CONCENTRATION CAMP AT LIBERATION · 1945"), ("DM", 104, 119.5, "A CONCENTRATION CAMP AT LIBERATION · 1945"),
              ("DM", 120, 127.5, "LIBERATION · 1945"), ("DM", 612, 616, "A CONCENTRATION CAMP AT LIBERATION · 1945")],
 "belroad":  [("B10", 266.2, 271.6, "BERGEN-BELSEN · APRIL 1945"), ("DM", 619.5, 623, "BERGEN-BELSEN · APRIL 1945")],
 "belsenW":  [("B10", 84.6, 98.5, "WOMEN PRISONERS · BERGEN-BELSEN, APRIL 1945"), ("B10", 145.6, 173.6, "WOMEN PRISONERS · BERGEN-BELSEN, APRIL 1945")],
 "kramer":   [("B10", 272.2, 291.6, "JOSEF KRAMER UNDER BRITISH GUARD · BELSEN, APRIL 1945"), ("DM", 624, 627.6, "JOSEF KRAMER · BELSEN, APRIL 1945")],
 "ssbel":    [("B10", 292.3, 304.8, "SS MEN OF THE BELSEN STAFF · APRIL 1945"), ("DM", 628, 639.5, "SS WOMEN OF THE BELSEN STAFF · APRIL 1945"),
              ("B10", 494.2, 508.6, "SS WOMEN OF THE BELSEN STAFF · APRIL 1945"), ("DM", 640, 646.5, "THE BELSEN STAFF UNDER BRITISH GUARD · 1945")],
 "interrog": [("DM", 648, 666, "ALLIED INTERROGATIONS · 1945"), ("DM", 668, 686.5, "ALLIED INTERROGATIONS · 1945")],
 "rv":       [("RV", 348, 360, "A BRITISH MILITARY COURT · HAMBURG, 1947"), ("RV", 332, 340, "A BRITISH MILITARY COURT · HAMBURG, 1947"),
              ("RV", 360, 372, "A BRITISH MILITARY COURT · HAMBURG, 1947"), ("RV", 376, 380, "A BRITISH MILITARY COURT · HAMBURG, 1947"),
              ("RV", 396, 408, "A BRITISH MILITARY COURT · HAMBURG, 1947"), ("RV", 340, 347.5, "A BRITISH MILITARY COURT · HAMBURG, 1947"),
              ("RV", 384, 396, "A BRITISH MILITARY COURT · HAMBURG, 1947")],
 "crt":      [("CRT", 30, 39, "A US MILITARY COURT · DACHAU, 1945"), ("CRT", 51, 57, "A US MILITARY COURT · DACHAU, 1945"),
              ("CRT", 3, 11.5, "A US MILITARY COURT · DACHAU, 1945"),
              ("CRT", 12, 30, "A US MILITARY COURT · DACHAU, 1945"), ("CRT", 39, 51, "A US MILITARY COURT · DACHAU, 1945"), ("CRT", 57, 80, "A US MILITARY COURT · DACHAU, 1945")],
 "nur":      [("EN", 100.2, 111, "NUREMBERG · NOVEMBER 1945"), ("EN", 117.5, 128.5, "NUREMBERG · 20 NOVEMBER 1945"),
              ("EN", 22.3, 27.7, "NUREMBERG · NOVEMBER 1945"), ("EN", 32, 38.6, "NUREMBERG · NOVEMBER 1945")],
 "hamelin":  [("HAM", 10.4, 17.2, "HAMELIN · 1945")],
 "town":     [("HIG1", 128, 135.5, "GERMANY · 1930s"), ("HIG1", 224, 238, "GERMANY · 1930s"), 
              ("HIG1", 432, 455, "A GERMAN CITY · 1930s"), ("YJ", 176, 183.5, "A GERMAN TOWN · 1930s"), ("YJ", 432, 447, "GERMANY · 1930s"),
              ("YJ", 504, 527, "A GERMAN TOWN · 1930s"), ("YJ", 656, 680, "GERMANY · 1930s"), ("HIG1", 144, 151.5, "GERMANY · 1930s")],
 "nazi":     [("NS1", 144, 170, "NAZI PARTY RALLY · 1930s"), ("PR2", 104, 118, "NAZI PARTY RALLY · 1930s"), ("YJ", 544, 551, "NAZI PARTY RALLY · 1930s"),
              ("YJ", 568, 575, "NAZI PARTY RALLY · 1930s")],
 "liber":    [("DM", 136, 142.8, "LIBERATED PRISONERS · 1945"), ("DM", 160, 176, "LIBERATED PRISONERS · 1945"), ("DM", 240, 252, "LIBERATED PRISONERS RECEIVE MEDICAL CARE · 1945")],
 "visit":    [("DM", 272, 283, "ALLIED OFFICERS IN A LIBERATED CAMP · 1945"), ("DM", 304, 320, "GERMAN CIVILIANS ARE MADE TO SEE A CAMP · 1945")],
 "court2":   [("RV", 72, 84, "A GERMAN COURT · 1947 (HADAMAR TRIAL)"), ("RV", 176, 200, "A DENAZIFICATION TRIBUNAL · NUREMBERG, 1947"),
              ("RV", 100, 112, "A GERMAN COURT · 1947 (HADAMAR TRIAL)"), ("RV", 216, 230, "A DENAZIFICATION TRIBUNAL · NUREMBERG, 1947"),
              ("RV", 140, 156, "A GERMAN COURT · 1947 (HADAMAR TRIAL)"), ("RV", 236, 248, "A DENAZIFICATION TRIBUNAL · NUREMBERG, 1947"), ("RV", 164, 176, "A DENAZIFICATION TRIBUNAL · NUREMBERG, 1947"),
              ("RV", 230, 236, "A DENAZIFICATION TRIBUNAL · NUREMBERG, 1947")],
 "ger40":    [("NS2", 120, 143.5, "GERMANY · 1940")],
}
# single United News 176 shots (Belsen trial, Lüneburg, autumn 1945): each usable once
for k, a, b, tag in [("u_door", 371.2, 373.8, "THE BELSEN TRIAL · LÜNEBURG, 1945"), ("u_truck", 374.2, 378.6, "THE ACCUSED ARRIVE · LÜNEBURG, 1945"),
                     ("u_unload", 383.2, 386.8, "THE ACCUSED · LÜNEBURG, 1945"), ("u_women", 389.2, 396.8, "THE WOMEN ACCUSED · LÜNEBURG, 1945"),
                     ("u_women2", 397.2, 402.6, "THE WOMEN ACCUSED · LÜNEBURG, 1945"), ("u_dock", 403.2, 408.8, "THE COURTROOM · LÜNEBURG, 1945"),
                     ("u_dock2", 409.2, 411.8, "THE DOCK · LÜNEBURG, 1945"), ("u_dock3", 412.2, 417.8, "THE 45 ACCUSED · LÜNEBURG, 1945"),
                     ("u_bench", 418.2, 420.8, "THE BRITISH MILITARY COURT · LÜNEBURG, 1945"), ("u_kramer", 421.2, 425.6, "JOSEF KRAMER (No. 1) · LÜNEBURG, 1945"),
                     ("u_grese", 426.0, 429.4, "IRMA GRESE (No. 9) · LÜNEBURG, 1945")]:
    P[k] = [("UN", a, b, tag)]

PHOTO = {  # key -> (file, cap, orig, sub)
 "mug": (PH + "grese_mug.jpg", "IRMA GRESE", "Celle, 8 August 1945", "Sgt J. Silverside, No 5 AFPU · IWM BU 9700 (PD-UKGov)"),
 "gk": (PH + "grese_kramer.jpg", "IRMA GRESE AND JOSEF KRAMER", "Celle, 8 August 1945", "Sgt J. Silverside, No 5 AFPU · IWM BU 9745 (PD-UKGov)"),
 "aer906": (PH + "aer_305906.jpg", "AUSCHWITZ-BIRKENAU FROM THE AIR", "Allied reconnaissance photograph, 1944", "US National Archives"),
 "aer900": (PH + "aer_305900.jpg", "BIRKENAU FROM THE AIR", "Allied reconnaissance photograph, 1944", "US National Archives"),
 "aer905": (PH + "aer_305905.jpg", "BIRKENAU: THE RAILWAY RAMP", "Allied reconnaissance photograph, 1944", "US National Archives"),
 "aer911": (PH + "aer_305911.jpg", "AUSCHWITZ FROM THE AIR", "Allied reconnaissance photograph, 1944", "US National Archives"),
 "bunks": (PH + "bel_bunks.jpg", "BERGEN-BELSEN", "April 1945", "Harry S. Truman Library"),
 "whut": (PH + "bel_womenhut.jpg", "BERGEN-BELSEN", "April 1945", "Harry S. Truman Library"),
 "wash": (PH + "bel_washing.jpg", "BERGEN-BELSEN", "April 1945", "Harry S. Truman Library"),
 "shoes": (PH + "bel_shoes.jpg", "BERGEN-BELSEN", "April 1945", "Harry S. Truman Library"),
}
LR = "LAW REPORTS OF TRIALS OF WAR CRIMINALS · VOL. II · UNWCC, 1947"

def F(pool, tag=None, w=1.0): return {"f": pool, "tag": tag, "w": w}
def Ph(k, closeup=False, cap=True): return {"p": k, "closeup": closeup, "cap": cap}
def D(k, tag=LR): return {"d": k, "tag": tag}
def S(t): return {"type": "say", "params": {"t": t}}
def T(a, b): return {"type": "title", "params": {"a": a, "b": b}}
def N(n, s): return {"type": "num", "params": {"n": n, "s": s}}
def Q(text, who): return {"type": "quote", "params": {"text": text, "who": who}}

PLAN = {
 0: [F("hamelin"), Ph("mug", closeup=True, cap=False), F("u_dock3", "LÜNEBURG · AUTUMN 1945"), N("22", "YEARS OLD")],
 1: [F("u_grese", w=0.7), F("u_women2"), D("lr136"), F("u_bench", w=0.6), F("buna")],
 2: [T("WHY WAS IRMA GRESE", "HANGED AT JUST 22?"), F("u_dock2", w=0.6), F("village")],
 3: [D("lr003"), F("belroad"), F("ssbel"), F("village")],
 4: [F("farm"), F("peasants")],
 5: [F("village"), F("peasants"), F("farm")],
 6: [F("village"), F("family"), F("town")],
 7: [F("school"), Q("She never had the courage to fight.", "Helene Grese, her sister, as the court record gives her evidence")],
 8: [F("bdm"), F("bdm")],
 9: [F("potato"), F("market"), F("oldtown")],
 10: [F("ss"), F("nazi"), F("camp30")],
 11: [S("HER LAWYER: CONSCRIPTED"), F("girl"), S("HER BIOGRAPHER: SHE WENT HERSELF"), F("oldtown")],
 12: [F("himmler"), F("ssbel"), F("dmcamp")],
 13: [F("village"), F("town"), F("peasants")],
 14: [F("train"), F("train"), F("fenceA")],
 15: [F("gateA"), Ph("aer906"), F("aerialA")],
 16: [F("fenceA"), F("buna"), F("fenceA"), F("womenA")],
 17: [Ph("aer900"), F("womenA"), F("crowdA"), F("womenA")],
 18: [F("womenA"), F("crowdA"), F("womenA")],
 19: [F("fenceA"), F("fenceA"), F("womenA")],
 20: [Ph("aer905"), F("crowdA"), F("aerialA")],
 21: [F("oldtown"), F("court2"), F("u_door", w=0.55), F("rv")],
 22: [Ph("aer911"), F("fenceA"), F("dmcamp")],
 23: [F("kramer"), N("28,000", "MORE PRISONERS, KRAMER SAID"), F("belroad")],
 24: [Ph("whut"), F("belsenW"), F("ssbel")],
 25: [F("belsenW"), Ph("wash"), F("liber")],
 26: [S("IN HER OWN WORDS"), F("belsenW"), F("ssbel"), F("ssbel")],
 27: [F("ssbel"), F("belsenW"), F("dmcamp")],
 28: [F("dmcamp"), F("kramer"), F("visit"), F("liber")],
 29: [F("ssbel"), Ph("bunks"), F("belsenW")],
 30: [F("ssbel"), F("belsenW")],
 31: [F("interrog"), F("visit"), F("interrog")],
 32: [Ph("mug"), F("ssbel")],
 33: [Ph("gk"), Ph("gk", closeup=True, cap=False)],
 34: [F("oldtown"), F("u_truck", w=0.8), F("u_dock")],
 35: [F("rv"), F("rv"), F("court2"), F("crt")],
 36: [N("45", "ACCUSED IN THE DOCK"), F("u_kramer", w=0.8), F("u_unload", w=0.8), F("u_women"), F("rv")],
 37: [D("lr018"), F("rv"), F("court2")],
 38: [Q("...were together concerned as parties to the ill-treatment...", "The charge, Belsen trial, 1945"), F("rv"), F("belsenW")],
 39: [Q("We are not, of course, concerned in this trial with atrocities by Germans against Germans.", "The prosecutor, Col. T. M. Backhouse"), F("court2"), D("lr022")],
 40: [F("crowdA"), F("fenceA"), D("lr023"), F("crowdA")],
 41: [F("rv"), F("crt"), F("court2"), F("rv")],
 42: [F("crt"), F("court2"), F("rv")],
 43: [Ph("bunks", closeup=True, cap=False), F("belsenW"), F("liber")],
 44: [F("belsenW"), Ph("shoes")],
 45: [F("womenA"), S("DORA SZAFRAN · WITNESS"), F("crowdA")],
 46: [F("fenceA"), S("HANKA ROZENWAYG · WITNESS"), F("womenA")],
 47: [F("fenceA"), S("EDITH TRIEGER · SWORN STATEMENT"), F("crowdA"), F("womenA")],
 48: [F("fenceA"), S("HELENA KOPPER · HERSELF IN THE DOCK"), F("crowdA"), F("womenA")],
 49: [F("court2"), F("crt")],
 50: [S("WRITTEN STATEMENT: 1942 TO 1944"), F("crt"), S("IN THE WITNESS BOX: SEVEN MONTHS"), F("crowdA")],
 51: [F("fenceA"), F("court2"), F("womenA")],
 52: [F("ssbel"), S("VOLKENRATH: SHE NEVER SAW HER WITH A DOG"), D("lr055")],
 53: [Q("She discharged her duties very seriously and very well.", "Josef Kramer, in evidence, as the court record gives it"), F("u_women", "THE WOMEN ACCUSED · LÜNEBURG, 1945")],
 54: [F("crowdA"), F("aerialA"), F("womenA"), F("fenceA")],
 55: [F("rv"), S("7 OCTOBER 1945: SHE TURNS 22"), F("court2")],
 56: [Ph("gk", closeup=True, cap=False), F("crt")],
 57: [S("SHE DENIED ALMOST EVERY STORY"), F("womenA"), F("fenceA"), F("crowdA")],
 58: [S("BUT SHE ADMITTED THINGS"), F("womenA"), F("fenceA")],
 59: [F("fenceA"), S("A WHIP. A STICK."), F("womenA"), F("crowdA")],
 60: [F("crt"), S("REASONABLE FORCE, OR PART OF A SYSTEM?"), F("court2"), F("ss")],
 61: [Ph("mug", closeup=True, cap=False), S("THE RECORD DOES NOT SAY")],
 62: [F("rv"), F("crt")],
 63: [D("lr133"), Q("dangerous material", "The Judge Advocate, on the sworn statements")],
 64: [F("ss"), F("nazi"), F("ss")],
 65: [D("lr134"), Q("...mere presence on the staff... was not of itself enough.", "The Judge Advocate, summing up"), F("nazi")],
 66: [F("rv"), F("womenA"), F("court2"), F("crowdA")],
 67: [N("30", "GUILTY"), N("14", "ACQUITTED"), F("crt")],
 68: [D("lr135"), F("court2"), F("rv")],
 69: [D("lr136", "THE FINDINGS · " + LR), S("STRUCK OUT: HANKA ROZENWAYG"), F("fenceA")],
 70: [S("STRUCK OUT: ANNA KIS, SARA KOHN"), F("fenceA"), F("buna")],
 71: [S("NOT THE DOG. NOT ONE NAMED KILLING."), F("fenceA")],
 72: [D("lr137"), F("court2"), F("village")],
 73: [Q("Grese was a girl of only nineteen when she came to the appalling atmosphere of Auschwitz.", "Major L. S. W. Cranfield, her defence officer"), Ph("gk", closeup=True, cap=False)],
 74: [F("nur"), F("nazi")],
 75: [N("11", "SENTENCED TO DEATH"), F("rv"), S("THREE WOMEN AMONG THEM")],
 76: [S("HILDE LOBAUER: 10 YEARS"), D("lr139"), S("HERTA EHLERT: 15 YEARS")],
 77: [F("nur"), F("town")],
 78: [F("nur"), F("nur"), F("nazi")],
 79: [F("ger40"), S("SENTENCES CONFIRMED")],
 80: [F("hamelin"), F("town"), S("THE HANGMAN: ALBERT PIERREPOINT")],
 81: [S("THURSDAY, 13 DECEMBER 1945"), S("09:34 · ELISABETH VOLKENRATH"), S("10:03 · IRMA GRESE"), S("10:38 · JUANA BORMANN")],
 82: [F("town"), S("A TIME. A NAME.")],
 83: [F("town"), S("1954: AM WEHL CEMETERY, HAMELIN"), F("village")],
 84: [F("town"), F("bdm"), F("ger40"), F("ss")],
 85: [F("bdm"), F("school"), F("nazi")],
 86: [S("\"NEVER HAD THE COURAGE TO FIGHT\""), S("\"VERY SERIOUSLY AND VERY WELL\""), Ph("mug", cap=False)],
}
FALLBACK = {"village": ["farm", "town"], "oldtown": ["town"], "girl": ["town", "school"], "camp30": ["dmcamp"], "family": ["town"],
            "womenA": ["crowdA", "liber", "dmcamp"], "crowdA": ["womenA", "liber"], "fenceA": ["aerialA", "buna", "dmcamp", "crowdA"],
            "rv": ["court2", "crt"], "court2": ["crt", "rv"], "crt": ["court2", "rv"], "ssbel": ["kramer", "interrog"],
            "kramer": ["ssbel"], "belsenW": ["liber", "visit"], "belroad": ["dmcamp"], "dmcamp": ["liber", "visit"],
            "nur": ["court2"], "hamelin": ["town"], "nazi": ["ss"], "ss": ["nazi"], "liber": ["visit", "dmcamp"], "town": ["ger40", "market"],
            "farm": ["village", "town"], "u_women": ["rv"]}
SYNC = {"29s0": (14.0, "THE OFFICER COMMANDING THE BRITISH GUARD · BELSEN, APRIL 1945"),
        "30s0": (99.0, "THE PRISONER DOCTOR OF THE WOMEN'S SECTION · BELSEN, 24 APRIL 1945"),
        "30s1": (174.3, "THE PRISONER DOCTOR OF THE WOMEN'S SECTION · BELSEN, 24 APRIL 1945")}

# ---------------- timing ----------------
bt = json.load(open("audio/beat_times.json"))
TOTAL = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "/home/user/gr_render/mix.wav"]))
keys = sorted(bt, key=lambda k: bt[k]["start"])
spans = []
for n, k in enumerate(keys):
    a = 0.0 if n == 0 else bt[k]["start"]
    b = bt[keys[n + 1]]["start"] if n + 1 < len(keys) else TOTAL
    spans.append((k, a, b))
# sync clips are exact; the gap after b10b (699.146 -> 700.646) is filled by extending b10b
DRY = "--dry" in sys.argv
cur = {k: [0, None] for k in P}   # pool -> [range index, position]
problems, scenes, stat = [], [], collections.Counter()

def take(pool, seg):
    st = cur[pool]
    while st[0] < len(P[pool]):
        r = P[pool][st[0]]; pos = r[1] if st[1] is None else st[1]
        avail = r[2] - pos
        if avail >= seg or (avail >= seg / 1.6 and avail >= 2.0):
            use = min(avail, seg); st[1] = pos + use + 0.15
            return r, pos, use
        st[0] += 1; st[1] = None
    return None

def cropbox(src, t, d):
    o = subprocess.run(["ffmpeg", "-nostdin", "-ss", str(t), "-i", src, "-t", str(min(d, 3)), "-vf", "cropdetect=24:2:0", "-f", "null", "-"], capture_output=True, text=True).stderr
    c = collections.Counter(re.findall(r"crop=(\d+:\d+:\d+:\d+)", o)).most_common(1)
    return c[0][0] if c else None

def cut(name, src, t, use, seg, cropb=0.0):
    out = f"media/clips/gr_{name}.mp4"; p = f"{ENG}/{out}"
    if not os.path.exists(p) or os.path.getsize(p) < 1000:
        cb = cropbox(src, t, use); vf = []
        if cb:
            w, h, x, y = map(int, cb.split(":"))
            if w < 200 or h < 150: cb = None
            else:
                if w / h > 1.45:   # 4:3 picture inside a 16:9 file with grey (not black) side bars
                    nw = int(h * 4 / 3) // 2 * 2; x += (w - nw) // 2; w = nw
                if cropb: h = int(h * (1 - cropb)) // 2 * 2
                vf.append(f"crop={w}:{h}:{x}:{y}")
        elif cropb: vf.append(f"crop=iw:ih*{1 - cropb}:0:0")
        vf += ["scale=1280:-2", "format=gray", "format=yuv420p"]
        if seg > use + 0.05: vf.append(f"setpts={seg / use:.4f}*PTS")
        vf.append("fps=30")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", src, "-t", f"{use:.3f}", "-an", "-vf", ",".join(vf),
                        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", p], check=True)
    w, h = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", p]).decode().strip().split(","))
    return out, round(w / h, 3)

def photo(name, path):
    ext = os.path.splitext(path)[1]; out = f"media/photos/gr_{name}{ext}"
    if not os.path.exists(f"{ENG}/{out}"): subprocess.run(["cp", path, f"{ENG}/{out}"], check=True)
    im = Image.open(path); return out, round(im.width / im.height, 3)

os.makedirs(f"{ENG}/media/clips", exist_ok=True); os.makedirs(f"{ENG}/media/photos", exist_ok=True)
used_ranges = []
for k, a, b in spans:
    if k in SYNC:
        st0, tag = SYNC[k]; d = b - a
        if k == "30s0": d = 700.646 - a
        if k == "30s1": a = 700.646
        sc = {"id": k, "type": "foot", "params": {"tag": tag}, "start": round(a, 3), "dur": round(b - a if k != "30s0" else d, 3)}
        if not DRY: sc["media"], sc["aspect"] = cut(k, SRC["B10"], st0, sc["dur"], sc["dur"])
        used_ranges.append(("B10", st0, st0 + sc["dur"])); scenes.append(sc); stat["film"] += sc["dur"]; continue
    if k == "30" or k.endswith("s"): pass
    i = int(k); items = PLAN.get(i)
    if not items: problems.append(("NO PLAN", i)); continue
    if k == "30": b = 654.546
    D_ = b - a; W = sum(x.get("w", 1.0) for x in items)
    if D_ / len(items) < 2.8 or D_ / len(items) > 9.5: problems.append(("seg", i, round(D_ / len(items), 1), len(items)))
    t = a; first_tag_pools = set()
    for n, it in enumerate(items):
        seg = D_ * it.get("w", 1.0) / W
        sid = f"{i}{'abcdefgh'[n]}"; sc = {"id": sid, "start": round(t, 3), "dur": round(seg, 3)}
        if "f" in it:
            pool = it["f"]; r = take(pool, seg)
            for fb in FALLBACK.get(it["f"], []):
                if r: break
                r = take(fb, seg); pool = fb
            if r and pool != it["f"]: problems.append(("fallback", i, it["f"], "->", pool))
            if not r: problems.append(("POOL EMPTY", i, it["f"])); sc.update(S("[MISSING " + it["f"] + "]")); stat["card"] += seg
            else:
                (src, ra, rb, tag, *cb), pos, use = r
                tg = (it["tag"] if pool == it["f"] else None) or tag
                first_tag_pools.add(tag)
                sc.update({"type": "foot", "params": {"tag": tg} if tg else {}})
                if not DRY: sc["media"], sc["aspect"] = cut(f"{i:03d}{'abcdefgh'[n]}_{src}_{int(pos*10)}", SRC[src], pos, use, seg, cb[0] if cb else 0)
                used_ranges.append((src, pos, pos + use)); stat["film"] += seg
                if use < seg - 0.05: stat["slow"] += 1
        elif "p" in it:
            f, cap, orig, sub = PHOTO[it["p"]]
            prm = {"cap": cap, "orig": orig, "sub": sub} if it["cap"] else {}
            if it["closeup"]: prm["closeup"] = "1"
            sc.update({"type": "photo", "params": prm})
            if not DRY: sc["media"], sc["aspect"] = photo(it["p"], f)
            stat["photo"] += seg
        elif "d" in it:
            sc.update({"type": "photo", "params": {"tag": it["tag"]}})
            if not DRY: sc["media"], sc["aspect"] = photo(it["d"], DOC + it["d"] + ".png")
            stat["doc"] += seg
        else:
            sc.update(json.loads(json.dumps(it))); stat["card"] += seg
        scenes.append(sc); t += seg

# overlap check (no film frame twice)
used_ranges.sort()
for x, y in zip(used_ranges, used_ranges[1:]):
    if x[0] == y[0] and y[1] < x[2] - 0.05: problems.append(("OVERLAP", x, y))
tot = sum(stat[k] for k in ("film", "photo", "doc", "card"))
print("problems:", *problems, sep="\n  ")
print({k: f"{v / tot:.0%}" for k, v in stat.items() if k != "slow"}, "slowed clips:", stat["slow"], "total", round(tot, 1), "audio", round(TOTAL, 1))
for p in P:
    st = cur[p]; left = sum(r[2] - r[1] for r in P[p][st[0] + 1:]) + ((P[p][st[0]][2] - (st[1] or P[p][st[0]][1])) if st[0] < len(P[p]) else 0)
    print(f"  {p:9s} left {left:5.1f}s")
if not DRY:
    scenes.sort(key=lambda s: s["start"])
    tl = {"total": round(TOTAL, 3), "vo": "audio/vo.mp3", "scenes": scenes, "fullscreen": True, "lang": "en", "world": False}
    json.dump(tl, open(f"{ENG}/data/timeline.json", "w"), ensure_ascii=False, indent=1)
    json.dump(tl, open("timeline_fs.json", "w"), ensure_ascii=False, indent=1)
    print("timeline written:", len(scenes), "scenes")

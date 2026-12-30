# Why Was Irma Grese Hanged at Just 22? (redo): full-screen footage timeline (Remotion "Main", fullscreen style).
# Film: US Government works / NARA CC0 / public-domain newsreels only. Photos: IWM BU 9700/9745 (PD-UKGov, approved),
# NARA aerials, Truman Library Signal Corps prints. Documents: UNWCC Law Reports Vol. II (HMSO 1947, Crown copyright expired).
# Generic period film always carries an honest tag (what it really shows, where and when); her name is only put on
# film or photos that really show her. Nothing graphic: no bodies.
# usage: python3 videos/grese_en/plan_fs.py [--dry]
import json, os, subprocess, re, sys, collections
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
ENG = "/home/user/Bukky-1/engine/public"
G, R, PH, DOC = "/home/user/footage/grese/gen/", "/home/user/footage/grese/raw/", "/home/user/footage/grese/photos/", "/home/user/footage/grese/docs/"
SRC = dict(YJ=G + "111-OF-8.mp4", DM=G + "111-of-19.mp4", A=G + "111-adc-8556.mp4", RV=G + "111-adc-1758.mp4",
           HIG=G + "HERE_IS_GERMANY.mp4", NS=G + "gov.archives.arc.36068.mpeg", PR=G + "gov.fdr.44.mpeg",
           B10=R + "B10263.mp4", UN=R + "UN176.mpeg", EN=R + "1945-11-29_Nuremberg_War_Crimes_Trials_Open.mp4",
           HAM=R + "H18228.mp4", CRT=R + "1945-10-22_Nazi_War_Criminal_Sentenced.mpeg")

AUSCH = "AUSCHWITZ-BIRKENAU · JANUARY 1945 (SOVIET FILM)"
PRC = 0.3   # Prelude to War: crop the English subtitles the US film burned into the German school scenes
P = {
 "village":  [("YJ", 136, 142, "A VILLAGE IN GERMANY · 1930s"), ("HIG", 20, 30, "THE GERMAN COUNTRYSIDE · 1930s")],
 "farm":     [("YJ", 206, 223.5, "FARM WORK IN GERMANY · 1930s"), ("YJ", 659.2, 662, "GERMANY · 1930s")],
 "family":   [("YJ", 645.6, 648, "A GERMAN FAMILY · 1930s"), ("YJ", 642, 645.4, "GERMANY · 1930s")],
 "market":   [("YJ", 648.2, 656, "A GERMAN MARKET TOWN · 1930s")],
 "oldtown":  [("YJ", 144, 151.5, "AN OLD GERMAN TOWN · 1930s"), ("YJ", 285.5, 289.5, "AN OLD GERMAN TOWN · 1930s"),
              ("YJ", 470, 481, "A GERMAN TOWN · 1945")],
 "school":   [("PR", 1065, 1071, "A GERMAN SCHOOL CLASS · 1930s", PRC), ("YJ", 639.6, 641.8, "GERMAN SCHOOLGIRLS · 1930s")],
 "bdm":      [("PR", 1083, 1090, "GIRLS IN A NAZI SCHOOL · 1930s", PRC), ("PR", 1161, 1166.5, "THE LEAGUE OF GERMAN GIRLS · 1930s"),
              ("PR", 1113, 1124, "HITLER YOUTH · 1930s"), ("PR", 1180, 1191, "HITLER YOUTH · 1930s"),
              ("YJ", 552, 559.5, "HITLER YOUTH · 1930s")],
 "ss":       [("YJ", 488, 503, "THE SS · 1930s"), ("YJ", 576, 599.5, "NAZI PARTY RALLY · 1930s"),
              ("NS", 128, 138, "SA MEN AT A NAZI RALLY · 1930s"), ("YJ", 604, 615, "THE SS · 1930s")],
 "himmler":  [("NS", 690.2, 695.6, "HEINRICH HIMMLER, HEAD OF THE SS")],
 "camp30":   [("NS", 682.2, 689.2, "A NAZI CONCENTRATION CAMP · 1930s")],
 "train":    [("NS", 828.3, 831.9, "A GERMAN FREIGHT TRAIN · 1930s")],
 "gateA":    [("A", 192, 198.5, "AUSCHWITZ · JANUARY 1945 (SOVIET FILM)")],
 "aerialA":  [("A", 112, 130, AUSCH)],
 "buna":     [("A", 95, 111.5, "AUSCHWITZ III (BUNA-MONOWITZ) · JANUARY 1945")],
 "fenceA":   [("A", 44, 62, AUSCH), ("A", 80, 90, AUSCH), ("A", 156, 175, AUSCH), ("A", 200, 215, AUSCH),
              ("A", 223, 231, AUSCH), ("A", 448, 455, AUSCH), ("A", 500, 510, AUSCH), ("A", 464, 477, AUSCH)],
 "womenA":   [("A", 232, 260, "WOMEN PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 376, 408, "WOMEN PRISONERS · AUSCHWITZ, JANUARY 1945"),
              ("A", 184, 187.5, "WOMEN PRISONERS · AUSCHWITZ, JANUARY 1945")],
 "crowdA":   [("A", 288, 315, "PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 63, 79, "PRISONERS · AUSCHWITZ, JANUARY 1945"),
              ("A", 347.5, 354.5, "PRISONERS · AUSCHWITZ, JANUARY 1945"),
              ("A", 356, 363, "PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 366, 375.5, "PRISONERS · AUSCHWITZ, JANUARY 1945")],
 "dmcamp":   [("DM", 88, 96, "A CONCENTRATION CAMP AT LIBERATION · 1945"), ("DM", 104, 119.5, "A CONCENTRATION CAMP AT LIBERATION · 1945"),
              ("DM", 120, 127.5, "LIBERATION · 1945"), ("DM", 612, 616, "A CONCENTRATION CAMP AT LIBERATION · 1945")],
 "belroad":  [("B10", 266.2, 271.6, "BERGEN-BELSEN · APRIL 1945"), ("DM", 619.5, 623, "BERGEN-BELSEN · APRIL 1945")],
 "belsenW":  [("B10", 84.6, 98.5, "WOMEN PRISONERS · BERGEN-BELSEN, APRIL 1945"), ("B10", 145.6, 173.6, "WOMEN PRISONERS · BERGEN-BELSEN, APRIL 1945"),
              ("B10", 230, 262, "WOMEN PRISONERS · BERGEN-BELSEN, APRIL 1945"), ("B10", 174, 200, "WOMEN PRISONERS · BERGEN-BELSEN, APRIL 1945")],
 "kramer":   [("B10", 272.2, 291.6, "JOSEF KRAMER UNDER BRITISH GUARD · BELSEN, APRIL 1945"), ("DM", 624, 627.6, "JOSEF KRAMER · BELSEN, APRIL 1945")],
 "ssbel":    [("B10", 292.3, 304.8, "SS MEN OF THE BELSEN STAFF · APRIL 1945"), ("DM", 628, 639.5, "SS WOMEN OF THE BELSEN STAFF · APRIL 1945"),
              ("B10", 494.6, 508.0, "SS WOMEN OF THE BELSEN STAFF · APRIL 1945"), ("DM", 640, 646.5, "THE BELSEN STAFF UNDER BRITISH GUARD · 1945")],
 "interrog": [("DM", 648, 666, "ALLIED INTERROGATIONS · 1945"), ("DM", 668, 686.5, "ALLIED INTERROGATIONS · 1945")],
 "rv":       [("RV", 348, 360, "A BRITISH MILITARY COURT · HAMBURG, 1947"), ("RV", 332, 340, "A BRITISH MILITARY COURT · HAMBURG, 1947"),
              ("RV", 360, 372, "A BRITISH MILITARY COURT · HAMBURG, 1947"), ("RV", 376, 380, "A BRITISH MILITARY COURT · HAMBURG, 1947"),
              ("RV", 396, 408, "A BRITISH MILITARY COURT · HAMBURG, 1947"), ("RV", 340, 347.5, "A BRITISH MILITARY COURT · HAMBURG, 1947"),
              ("RV", 384, 396, "A BRITISH MILITARY COURT · HAMBURG, 1947")],
 "crt":      [("CRT", 30, 39, "A US MILITARY COURT · DACHAU, 1945"), ("CRT", 51, 57, "A US MILITARY COURT · DACHAU, 1945"),
              ("CRT", 5, 11.5, "A US MILITARY COURT · DACHAU, 1945"),
              ("CRT", 12, 30, "A US MILITARY COURT · DACHAU, 1945"), ("CRT", 39, 51, "A US MILITARY COURT · DACHAU, 1945"), ("CRT", 57, 80, "A US MILITARY COURT · DACHAU, 1945")],
 "nur":      [("EN", 100.2, 111, "NUREMBERG · NOVEMBER 1945"), ("EN", 117.5, 128.5, "NUREMBERG · 20 NOVEMBER 1945"),
              ("EN", 22.3, 27.7, "NUREMBERG · NOVEMBER 1945"), ("EN", 32, 38.6, "NUREMBERG · NOVEMBER 1945")],
 "hamelin":  [("HAM", 10.4, 13.6, "HAMELIN · 1945"), ("HAM", 13.8, 17.2, "HAMELIN · 1945"),
              ("HAM", 70, 84, "US TROOPS IN HAMELIN · MAY 1945"), ("HAM", 86, 100, "HAMELIN · MAY 1945"), ("HAM", 106, 120, "HAMELIN · MAY 1945"), ("HAM", 130, 145, "HAMELIN · MAY 1945")],
 "town":     [("YJ", 176, 183.5, "A GERMAN TOWN · 1930s"), ("HIG", 56, 67, "A GERMAN CITY · 1930s"), ("YJ", 662.2, 680, "GERMANY · 1930s"),
              ("HIG", 380, 394, "GERMAN CIVILIANS · 1945")],
 "nazi":     [("NS", 96, 114, "NAZI PARTY RALLY, NUREMBERG · 1930s"), ("YJ", 544, 551, "NAZI PARTY RALLY · 1930s"),
              ("YJ", 568, 575, "NAZI PARTY RALLY · 1930s"), ("PR", 1204, 1214, "A NAZI PARADE · 1930s")],
 "liber":    [("DM", 136, 142.8, "LIBERATED PRISONERS · 1945"), ("DM", 160, 176, "LIBERATED PRISONERS · 1945"),
              ("DM", 177, 183.5, "LIBERATED PRISONERS · 1945"), ("DM", 146, 151.5, "LIBERATED PRISONERS · 1945")],
 "visit":    [("DM", 272, 283, "ALLIED OFFICERS IN A LIBERATED CAMP · 1945"), ("DM", 304, 320, "GERMAN CIVILIANS ARE MADE TO SEE A CAMP · 1945"),
              ("DM", 1083, 1100, "GERMAN CIVILIANS ARE MADE TO SEE A CAMP · 1945"), ("DM", 1113, 1131, "GERMAN CIVILIANS ON THEIR WAY TO A CAMP · 1945"),
              ("DM", 1065, 1082, "US SOLDIERS IN A LIBERATED CAMP · 1945")],
 "court2":   [("RV", 74, 84, "A GERMAN COURT · 1947 (HADAMAR TRIAL)"), ("RV", 176, 200, "A DENAZIFICATION TRIBUNAL · NUREMBERG, 1947"),
              ("RV", 100, 112, "A GERMAN COURT · 1947 (HADAMAR TRIAL)"), ("RV", 216, 230, "A DENAZIFICATION TRIBUNAL · NUREMBERG, 1947"),
              ("RV", 140, 156, "A GERMAN COURT · 1947 (HADAMAR TRIAL)"), ("RV", 236, 248, "A DENAZIFICATION TRIBUNAL · NUREMBERG, 1947"), ("RV", 164, 176, "A DENAZIFICATION TRIBUNAL · NUREMBERG, 1947"),
              ("RV", 230, 236, "A DENAZIFICATION TRIBUNAL · NUREMBERG, 1947"),
              ("RV", 86, 99, "THE ACCUSED · HADAMAR TRIAL, 1947"), ("RV", 113, 124, "A GERMAN COURT · 1947 (HADAMAR TRIAL)"),
              ("RV", 124, 137, "A GERMAN COURT · 1947 (HADAMAR TRIAL)"), ("RV", 248.2, 252.5, "A DENAZIFICATION TRIBUNAL · NUREMBERG, 1947")],
 "mg":       [("RV", 18, 40, "A CONFERENCE IN OCCUPIED GERMANY · 1947"), ("RV", 54, 62, "A CONFERENCE IN OCCUPIED GERMANY · 1947")],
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
LIMIT = {"mug": 3, "gk": 3}   # the Celle portrait: the cold open, the Celle section and the last image
LR = "LAW REPORTS OF TRIALS OF WAR CRIMINALS · VOL. II · UNWCC, 1947"
FIND = "THE FINDINGS · " + LR

def F(pool, tag=None, w=1.0): return {"f": pool, "tag": tag, "w": w}
def Ph(k, closeup=False, cap=True, w=1.0): return {"p": k, "closeup": closeup, "cap": cap, "w": w}
def D(k, tag=LR, w=1.0): return {"d": k, "tag": tag, "w": w}
def S(t, w=1.0): return {"type": "say", "params": {"t": t}, "w": w}
def T(a, b, w=1.0): return {"type": "title", "params": {"a": a, "b": b}, "w": w}
def N(n, s, w=1.0): return {"type": "num", "params": {"n": n, "s": s}, "w": w}
def Q(text, who, w=1.0): return {"type": "quote", "params": {"text": text, "who": who}, "w": w}
KR = "Josef Kramer, in evidence, as the court record gives it"

PLAN = {
 # cold open: the hanging, the paradox (findings page), the title question, her admissions
 0: [F("hamelin", w=0.6), Ph("mug", closeup=True, cap=False), D("lr136", FIND), F("u_grese", w=0.5)],
 1: [T("WHY WAS IRMA GRESE", "HANGED AT JUST 22?")],
 2: [F("u_women2"), S("SHE DENIED ALMOST EVERYTHING"), F("crowdA"), Q("...very seriously and very well.", KR)],
 3: [F("u_dock"), F("liber")],
 # Auschwitz first: Camp C and the survivors
 4: [F("gateA"), Ph("aer906"), F("aerialA")],
 5: [F("fenceA"), F("buna"), F("fenceA"), F("womenA")],
 6: [Ph("aer900"), F("womenA"), F("crowdA"), F("womenA")],
 7: [F("womenA"), S("ILONA STEIN · WITNESS"), F("crowdA")],
 8: [F("fenceA"), F("fenceA"), F("womenA")],
 9: [Ph("aer905"), S("ABRAHAM GLINOWIESKI · WITNESS"), F("crowdA")],
 # then: who was she?
 10: [F("crowdA"), S("A MILKER'S DAUGHTER FROM A FARM VILLAGE"), F("village")],
 11: [F("village"), F("farm"), F("village")],
 12: [F("family"), S("HER BIOGRAPHER: 12 · HER LAWYER: 14"), F("farm")],
 13: [F("school"), Q("She never had the courage to fight.", "Helene Grese, her sister")],
 14: [F("bdm"), F("bdm"), F("market"), F("oldtown")],
 15: [F("ss"), F("camp30")],
 16: [S("HER LAWYER: CONSCRIPTED"), F("oldtown"), S("HER BIOGRAPHER: SHE WENT HERSELF"), F("town")],
 17: [F("himmler"), F("dmcamp")],
 18: [F("village"), F("town"), F("farm")],
 19: [F("train", w=0.6), F("fenceA"), S("ACCUSATIONS HAVE TO BE TESTED")],
 20: [F("court2"), F("u_door", w=0.6), F("belroad")],
 # Belsen
 21: [Ph("aer911"), F("fenceA"), F("dmcamp")],
 22: [F("kramer"), N("28,000", "MORE PRISONERS, KRAMER SAID"), F("belroad")],
 23: [Ph("whut"), F("dmcamp"), F("ssbel")],
 24: [F("liber"), Ph("wash"), F("dmcamp")],
 25: [S("IN HER OWN WORDS"), F("ssbel"), F("ssbel")],
 26: [F("ssbel"), F("visit"), F("dmcamp")],
 27: [F("dmcamp"), F("kramer"), F("visit"), F("liber")],
 28: [F("ssbel"), Ph("bunks")],
 29: [F("ssbel"), F("liber")],
 30: [F("interrog"), F("visit"), F("interrog")],
 31: [Ph("mug"), F("interrog")],
 32: [Ph("gk"), Ph("gk", closeup=True, cap=False)],
 # the trial
 33: [F("oldtown"), F("u_truck", w=0.8), F("u_bench", w=0.5)],
 34: [F("rv"), F("rv"), F("court2"), F("crt")],
 35: [N("45", "ACCUSED IN THE DOCK"), F("u_kramer", w=0.8), F("u_unload", w=0.8), F("u_women"), F("rv")],
 36: [D("lr018"), F("rv"), F("court2")],
 37: [Q("...were together concerned as parties to the ill-treatment...", "The charge, Belsen trial, 1945"), F("rv"), Ph("whut", closeup=True, cap=False)],
 38: [Q("We are not, of course, concerned in this trial with atrocities by Germans against Germans.", "The prosecutor, Col. T. M. Backhouse"), F("court2"), D("lr022")],
 39: [F("crowdA"), F("fenceA"), D("lr023"), F("crowdA")],
 40: [F("rv"), F("crt"), F("court2"), F("rv")],
 41: [F("crt"), F("court2"), F("rv")],
 42: [Ph("bunks", closeup=True, cap=False), F("liber"), F("liber")],
 43: [F("visit"), Ph("shoes")],
 44: [F("womenA"), S("DORA SZAFRAN · WITNESS"), F("crowdA")],
 45: [F("fenceA"), S("HANKA ROZENWAYG · WITNESS"), F("womenA")],
 46: [F("fenceA"), S("EDITH TRIEGER · SWORN STATEMENT"), F("crowdA"), F("womenA")],
 47: [F("fenceA"), S("HELENA KOPPER · HERSELF IN THE DOCK"), F("crowdA"), F("buna", w=0.8)],
 48: [F("court2"), F("crt")],
 49: [S("WRITTEN STATEMENT: 1942 TO 1944"), F("crt"), S("IN THE WITNESS BOX: SEVEN MONTHS"), F("liber")],
 50: [F("fenceA"), F("court2")],
 51: [F("interrog"), S("VOLKENRATH: SHE NEVER SAW HER WITH A DOG"), D("lr055")],
 52: [F("kramer"), S("\"VERY SERIOUSLY AND VERY WELL\"")],
 53: [F("aerialA"), Ph("aer900", closeup=True, cap=False), F("fenceA")],
 54: [F("rv"), S("7 OCTOBER 1945: SHE TURNS 22"), F("court2")],
 55: [F("crt"), F("rv")],
 56: [S("SHE DENIED ALMOST EVERY STORY", w=0.6), Ph("gk", closeup=True, cap=False)],
 57: [S("BUT SHE ADMITTED THINGS"), Ph("aer905", closeup=True, cap=False), F("fenceA")],
 58: [F("fenceA"), S("A WHIP. A STICK."), F("ss")],
 59: [F("crt"), S("REASONABLE FORCE, OR PART OF A SYSTEM?"), F("court2"), F("ss")],
 60: [F("u_dock2", w=0.4), F("court2", w=0.8), S("THE RECORD DOES NOT SAY")],
 # summing up, verdict, sentence
 61: [F("rv"), F("crt")],
 62: [D("lr133"), Q("dangerous material", "The Judge Advocate, on the sworn statements")],
 63: [F("ss"), F("nazi"), F("ss")],
 64: [D("lr134"), Q("...mere presence on the staff... was not of itself enough.", "The Judge Advocate, summing up"), F("nazi")],
 65: [F("rv"), Ph("wash", closeup=True, cap=False), F("court2")],
 66: [N("30", "GUILTY"), N("14", "ACQUITTED"), F("crt")],
 67: [D("lr135"), F("court2"), F("rv")],
 68: [D("lr136", FIND), S("STRUCK OUT: HANKA ROZENWAYG"), F("fenceA")],
 69: [S("STRUCK OUT: ANNA KIS, SARA KOHN"), F("fenceA"), Ph("aer906", closeup=True, cap=False)],
 70: [S("NOT THE DOG. NOT ONE NAMED KILLING."), F("liber"), Ph("aer911", closeup=True, cap=False)],
 71: [D("lr137"), F("court2"), F("rv")],
 72: [Q("Grese was a girl of only nineteen when she came to the appalling atmosphere of Auschwitz.", "Major L. S. W. Cranfield, her defence officer"), F("school")],
 73: [F("court2"), F("nazi")],
 74: [N("11", "SENTENCED TO DEATH"), F("rv"), S("THREE WOMEN AMONG THEM")],
 75: [S("HILDE LOBAUER: 10 YEARS"), D("lr139"), S("HERTA EHLERT: 15 YEARS")],
 76: [F("nur"), F("crt")],
 77: [F("nur"), F("nur"), F("nazi")],
 78: [F("mg"), S("SENTENCES CONFIRMED")],
 79: [F("hamelin"), F("hamelin"), S("THE HANGMAN: ALBERT PIERREPOINT")],
 80: [S("THURSDAY, 13 DECEMBER 1945"), S("09:34 · ELISABETH VOLKENRATH"), S("10:03 · IRMA GRESE"), S("10:38 · JUANA BORMANN")],
 81: [F("hamelin"), S("A TIME. A NAME.")],
 82: [F("hamelin"), S("1954: AM WEHL CEMETERY, HAMELIN"), F("hamelin")],
 83: [F("u_dock3"), S("NOT FOR HER AGE. NOT FOR THE DOG."), D("lr018")],
 84: [F("bdm"), F("ss"), F("nazi")],
 85: [S("\"NEVER HAD THE COURAGE TO FIGHT\""), S("\"VERY SERIOUSLY AND VERY WELL\""), Ph("mug", cap=False)],
}
FALLBACK = {"village": ["farm", "town"], "oldtown": ["town"], "camp30": ["dmcamp"], "family": ["farm", "town"],
            "womenA": ["crowdA", "liber", "dmcamp"], "crowdA": ["womenA", "liber"], "fenceA": ["aerialA", "buna", "dmcamp", "crowdA"],
            "rv": ["court2", "crt"], "court2": ["crt", "rv"], "crt": ["court2", "rv"], "ssbel": ["kramer", "interrog"],
            "kramer": ["ssbel"], "belsenW": ["liber", "visit"], "belroad": ["dmcamp"], "dmcamp": ["liber", "visit"],
            "nur": ["court2"], "hamelin": ["town"], "nazi": ["ss"], "ss": ["nazi"], "liber": ["visit", "dmcamp"], "town": ["oldtown", "market"],
            "farm": ["village", "town"], "market": ["oldtown", "town"], "school": ["bdm"], "bdm": ["school", "nazi"], "train": ["fenceA"],
            "u_women": ["rv"]}
SYNC = {"28s0": ("B10", 14.0, "THE OFFICER COMMANDING THE BRITISH GUARD · BELSEN, APRIL 1945"),
        "29s0": ("B10", 99.0, "THE PRISONER DOCTOR OF THE WOMEN'S SECTION · BELSEN, 24 APRIL 1945")}

# ---------------- timing ----------------
bt = json.load(open("audio/beat_times.json"))
TOTAL = bt.pop("total")
keys = sorted(bt, key=lambda k: bt[k]["start"])
spans = []
for n, k in enumerate(keys):
    a = 0.0 if n == 0 else bt[k]["start"]
    b = bt[keys[n + 1]]["start"] if n + 1 < len(keys) else TOTAL
    spans.append((k, a, b))
DRY = "--dry" in sys.argv
cur = {k: [0, None] for k in P}
problems, scenes, stat = [], [], collections.Counter()
photo_uses = collections.Counter()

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
    import hashlib
    hk = hashlib.md5(f"{src}|{t:.3f}|{use:.3f}|{seg:.3f}|{cropb}".encode()).hexdigest()[:8]
    out = f"media/clips/gr_{name}_{hk}.mp4"; p = f"{ENG}/{out}"
    if not os.path.exists(p) or os.path.getsize(p) < 1000:
        cb = cropbox(src, t, use); vf = []
        if cb:
            w, h, x, y = map(int, cb.split(":"))
            if w < 200 or h < 150: cb = None
            else:
                if w / h > 1.45:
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
    out = f"media/photos/gr_{name}.jpg"
    if not os.path.exists(f"{ENG}/{out}"):
        im = Image.open(path).convert("L")
        if im.width > 2400 or im.height > 2400: im.thumbnail((2400, 2400))
        im.save(f"{ENG}/{out}", quality=92)
    im = Image.open(f"{ENG}/{out}"); return out, round(im.width / im.height, 3)

os.makedirs(f"{ENG}/media/clips", exist_ok=True); os.makedirs(f"{ENG}/media/photos", exist_ok=True)
used_ranges = []
for k, a, b in spans:
    if k in SYNC:
        src, st0, tag = SYNC[k]; d = b - a
        sc = {"id": k, "type": "foot", "params": {"tag": tag}, "start": round(a, 3), "dur": round(d, 3)}
        if not DRY: sc["media"], sc["aspect"] = cut(k, SRC[src], st0, d, d)
        used_ranges.append((src, st0, st0 + d)); scenes.append(sc); stat["film"] += d; continue
    i = int(k); items = PLAN.get(i)
    if not items: problems.append(("NO PLAN", i)); continue
    D_ = b - a; W = sum(x.get("w", 1.0) for x in items)
    t = a
    for n, it in enumerate(items):
        seg = D_ * it.get("w", 1.0) / W
        if seg < 2.6 or (seg > 9.8 and it.get("type") != "quote"): problems.append(("seg", i, n, round(seg, 1)))
        sid = f"{i}{'abcdefgh'[n]}"; sc = {"id": sid, "start": round(t, 3), "dur": round(seg, 3)}
        if "f" in it:
            pool = it["f"]; r = take(pool, seg)
            for fb in FALLBACK.get(it["f"], []):
                if r: break
                r = take(fb, seg); pool = fb
            if r and pool != it["f"]: problems.append(("fallback", i, it["f"], "->", pool))
            if not r: problems.append(("POOL EMPTY", i, it["f"])); sc.update({"type": "say", "params": {"t": "[MISSING " + it["f"] + "]"}}); stat["card"] += seg
            else:
                (src, ra, rb, tag, *cb), pos, use = r
                tg = (it["tag"] if pool == it["f"] else None) or tag
                sc.update({"type": "foot", "params": {"tag": tg} if tg else {}})
                if not DRY: sc["media"], sc["aspect"] = cut(f"{i:03d}{'abcdefgh'[n]}_{src}_{int(pos*10)}", SRC[src], pos, use, seg, cb[0] if cb else 0)
                used_ranges.append((src, pos, pos + use)); stat["film"] += seg
                if use < seg - 0.05: stat["slow"] += 1
        elif "p" in it:
            f, cap, orig, sub = PHOTO[it["p"]]; photo_uses[it["p"]] += 1
            prm = {"cap": cap, "orig": orig, "sub": sub} if it["cap"] else {}
            if it["closeup"]: prm["closeup"] = "1"
            sc.update({"type": "photo", "params": prm})
            if not DRY: sc["media"], sc["aspect"] = photo(it["p"], f)
            stat["photo"] += seg
        elif "d" in it:
            sc.update({"type": "photo", "params": {"tag": it["tag"]}})
            if not DRY: sc["media"], sc["aspect"] = photo(it["d"], DOC + it["d"] + ".png")
            stat["photo"] += seg
        else:
            sc.update({k2: v for k2, v in json.loads(json.dumps(it)).items() if k2 != "w"}); stat["card"] += seg
        scenes.append(sc); t += seg

used_ranges.sort()
for x, y in zip(used_ranges, used_ranges[1:]):
    if x[0] == y[0] and y[1] < x[2] - 0.05: problems.append(("OVERLAP", x, y))
for p_, c in photo_uses.items():
    if c > LIMIT.get(p_, 2): problems.append(("PHOTO USED", p_, c))
tot = sum(stat[k] for k in ("film", "photo", "card"))
print("problems:", *problems, sep="\n  ")
print({k: f"{v / tot:.0%}" for k, v in stat.items() if k != "slow"}, "slowed clips:", stat["slow"], "total", round(tot, 1), "audio", round(TOTAL, 1))
for p in P:
    st = cur[p]; left = sum(r[2] - r[1] for r in P[p][st[0] + 1:]) + ((P[p][st[0]][2] - (st[1] or P[p][st[0]][1])) if st[0] < len(P[p]) else 0)
    if left > 3: print(f"  {p:9s} left {left:5.1f}s")
if not DRY:
    scenes.sort(key=lambda s: s["start"])
    tl = {"total": round(TOTAL, 3), "vo": "audio/vo.mp3", "scenes": scenes, "fullscreen": True, "lang": "en", "world": False}
    json.dump(tl, open(f"{ENG}/data/timeline.json", "w"), ensure_ascii=False, indent=1)
    json.dump(tl, open("timeline_fs.json", "w"), ensure_ascii=False, indent=1)
    print("timeline written:", len(scenes), "scenes")

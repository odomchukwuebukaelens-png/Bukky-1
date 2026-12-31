# The Day Rudolf Hess Told Nuremberg He Was Faking: full-screen footage timeline (Remotion "Main", fullscreen style).
# Film: US Army Signal Corps films of the Nuremberg trial (USHMM copies of NARA films RG-60.2786, 60.2951, 60.3324,
# 60.0006; NARA 111-ADC-5844b; burned-in timecode cropped), Universal Newsreel 8 Oct 1946 (public domain), the US War
# Department film "The Battle of Britain" (1943) and other US Government films, all public domain.
# Photos: US National Archives / Truman Library (Nuremberg 1945-46); US Army photographs of Spandau 1983-87
# (AlliiertenMuseum Berlin, Public Domain Mark). Generic film always carries an honest tag; Hess's name only goes on
# film that shows him. Nothing graphic: the newsreel's camp footage (2:12-2:33) and gallows (4:30+) are never used.
# usage: python3 videos/hess_en/plan_fs.py [--dry]
import json, os, subprocess, re, sys, collections
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
ENG = "/home/user/Bukky-1/engine/public"
G, H, R, PH, HP = ("/home/user/footage/grese/gen/", "/home/user/footage/hoess/raw/", "/home/user/footage/hess/raw/",
                   "/home/user/footage/hoess/photos/", "/home/user/footage/hess/photos/")
SRC = dict(YJ=G + "111-OF-8.mp4", NS=G + "gov.archives.arc.36068.mpeg", PR=G + "gov.fdr.44.mpeg",
           EN="/home/user/footage/eich/raw/1945-11-29_Nuremberg_War_Crimes_Trials_Open.mp4",
           C70=H + "C5870.mp4", C50=H + "C5850.mp4", U75=H + "U5875c.mp4", C71=H + "C5871.mp4", PJ=H + "C5913.mp4",
           H27=R + "H2786.mp4", F76=R + "FV2376_RG602951.mp4", F09=R + "FV2509_RG603324.mp4", CU=R + "FV0002.mp4",
           A58=R + "A5844b.mp4", UN=R + "UN461008.mpeg", BOB="/home/user/footage/hess/gen/BOB.mp4")
CROPB = {"H27": 0.1, "F76": 0.1, "CU": 0.1}   # burned-in timecode at the bottom of the USHMM copies
N30 = "30 NOVEMBER 1945"
F7 = "7 FEBRUARY 1946"
BOBT = "(US ARMY FILM 'THE BATTLE OF BRITAIN', 1943)"
P = {
 # --- Hess himself
 "hcu":      [("CU", 193.0, 226.0, "RUDOLF HESS IN THE DOCK · NUREMBERG, 1946"), ("CU", 113.0, 135.0, "RUDOLF HESS IN THE DOCK · NUREMBERG, 1946"),
              ("CU", 244.0, 266.0, "RUDOLF HESS IN THE DOCK · NUREMBERG, 1946"), ("CU", 70.5, 79.5, "RUDOLF HESS IN THE DOCK · NUREMBERG, 1946"),
              ("CU", 158.5, 165.0, "RUDOLF HESS IN THE DOCK · NUREMBERG, 1946"), ("CU", 20.2, 23.8, "RUDOLF HESS IN THE DOCK · NUREMBERG, 1946")],
 "dock27":   [("H27", 84.0, 100.0, "RUDOLF HESS IN THE DOCK · " + N30), ("H27", 124.5, 140.0, "RUDOLF HESS IN THE DOCK · " + N30)],
 "gh":       [("A58", 56.0, 90.0, "HERMANN GÖRING AND RUDOLF HESS IN THE DOCK · APRIL 1946")],
 "dockF":    [("F76", 76.0, 106.0, "THE DOCK · " + F7), ("F09", 371.0, 385.0, "THE DOCK · " + F7)],
 "gcu":      [("CU", 29.0, 65.0, "HERMANN GÖRING · NUREMBERG, 1946"), ("CU", 84.0, 111.0, "HERMANN GÖRING · NUREMBERG, 1946"),
              ("CU", 0.5, 16.0, "HERMANN GÖRING · NUREMBERG, 1946"), ("CU", 140.0, 156.0, "HERMANN GÖRING · NUREMBERG, 1946")],
 "defcu":    [("CU", 272.0, 300.0, "THE DEFENDANTS · NUREMBERG, 1946"), ("CU", 330.0, 372.0, "THE DEFENDANTS · NUREMBERG, 1946"),
              ("CU", 376.0, 420.0, "THE DEFENDANTS · NUREMBERG, 1946"), ("CU", 440.0, 520.0, "THE DEFENDANTS · NUREMBERG, 1946")],
 # --- the hearing of 30 November 1945
 "judges27": [("H27", 104.0, 123.0, "THE JUDGES · " + N30), ("H27", 192.5, 235.0, "THE JUDGES · " + N30)],
 "lect27":   [("H27", 44.5, 83.0, "DR. GÜNTHER VON ROHRSCHEIDT, HESS'S COUNSEL · " + N30), ("H27", 237.0, 268.0, "AT THE LECTERN · " + N30)],
 "wide27":   [("H27", 4.5, 40.0, "THE COURTROOM · NUREMBERG, " + N30), ("H27", 505.6, 511.5, "THE COURTROOM · " + N30)],
 # --- the case against Hess, 7 February 1946
 "pros":     [("F76", 44.0, 68.0, "THE CASE AGAINST HESS IS PRESENTED · " + F7), ("F76", 132.0, 200.0, "THE PROSECUTION AT THE LECTERN · " + F7),
              ("F09", 48.0, 80.0, "THE PROSECUTION AT THE LECTERN · " + F7), ("F09", 248.0, 264.0, "THE PROSECUTION AT THE LECTERN · " + F7),
              ("F09", 328.0, 368.0, "THE PROSECUTION AT THE LECTERN · " + F7), ("F09", 432.0, 460.0, "THE PROSECUTION AT THE LECTERN · " + F7)],
 "wideF":    [("F76", 4.0, 40.0, "THE COURTROOM · " + F7), ("F76", 108.0, 130.0, "THE COURTROOM · " + F7), ("F76", 204.0, 290.0, "THE COURTROOM · " + F7),
              ("F76", 336.0, 394.0, "THE COURTROOM · " + F7), ("F09", 8.0, 44.0, "THE COURTROOM · " + F7), ("F09", 88.0, 130.0, "THE COURTROOM · " + F7),
              ("F09", 268.0, 324.0, "THE COURTROOM · " + F7), ("F09", 392.0, 428.0, "THE COURTROOM · " + F7), ("F09", 464.0, 526.0, "THE COURTROOM · " + F7)],
 "benchF":   [("F09", 180.5, 194.0, "THE BENCH · " + F7), ("A58", 120.0, 186.0, "THE TRIBUNAL · APRIL 1946")],
 "lectA":    [("A58", 24.0, 46.0, "AT THE LECTERN · APRIL 1946"), ("A58", 4.0, 19.0, "THE COURTROOM · APRIL 1946"), ("A58", 222.0, 246.0, "THE COURTROOM · APRIL 1946")],
 # --- autumn 1946 (Universal Newsreel)
 "street":   [("UN", 4.5, 15.5, "NUREMBERG · AUTUMN 1946"), ("UN", 20.0, 31.0, "US GUARDS AT THE PALACE OF JUSTICE · AUTUMN 1946"),
              ("UN", 32.0, 46.0, "ARRIVING AT THE PALACE OF JUSTICE · AUTUMN 1946")],
 "enter":    [("UN", 54.0, 66.0, "THE DEFENDANTS ARE BROUGHT IN · AUTUMN 1946")],
 "dockUN":   [("UN", 66.5, 80.0, "THE DOCK · NUREMBERG, AUTUMN 1946"), ("UN", 96.0, 110.0, "THE DOCK · NUREMBERG, AUTUMN 1946"),
              ("UN", 200.0, 212.0, "THE DOCK · NUREMBERG, AUTUMN 1946"), ("UN", 156.0, 163.0, "THE DOCK · NUREMBERG, AUTUMN 1946")],
 "lawUN":    [("UN", 82.0, 95.0, "THE COURTROOM · AUTUMN 1946"), ("UN", 176.0, 187.0, "DEFENCE COUNSEL · AUTUMN 1946"), ("UN", 164.0, 175.0, "THE COURTROOM · AUTUMN 1946"),
              ("UN", 112.0, 130.0, "THE COURTROOM · AUTUMN 1946")],
 # --- Nuremberg 1945-46 (US Army films used before)
 "palace":   [("PJ", 300, 316, "US GUARDS AT THE PALACE OF JUSTICE · 1946"), ("PJ", 420, 470, "US GUARDS AT THE PALACE OF JUSTICE · 1946"),
              ("PJ", 150, 190, "US GUARDS AT THE PALACE OF JUSTICE · 1946"), ("PJ", 200, 250, "US GUARDS AT THE PALACE OF JUSTICE · 1946")],
 "nur":      [("EN", 100.2, 111, "NUREMBERG · NOVEMBER 1945"), ("EN", 117.5, 128.5, "NUREMBERG · 20 NOVEMBER 1945"),
              ("EN", 22.3, 27.7, "NUREMBERG · NOVEMBER 1945"), ("EN", 32, 38.6, "NUREMBERG · NOVEMBER 1945")],
 "press":    [("C70", 170, 198, "THE PRESS AND PUBLIC GALLERY · NUREMBERG, 1946"), ("C70", 235, 265, "THE GALLERY · NUREMBERG, 1946")],
 "staff":    [("C70", 430, 455, "AT WORK IN THE COURTROOM · NUREMBERG, 1946"), ("C70", 470, 500, "AT WORK IN THE COURTROOM · NUREMBERG, 1946"),
              ("C70", 530, 542, "A COURT STENOGRAPHER · NUREMBERG, 1946")],
 "dock":     [("U75", 448, 468, "THE DOCK · NUREMBERG, 1946"), ("C71", 420, 445, "THE DOCK, A US GUARD BESIDE IT · 1946"),
              ("U75", 470, 490, "THE DOCK · NUREMBERG, 1946"), ("C71", 450, 474, "THE DOCK · NUREMBERG, 1946"), ("C70", 200, 225, "THE DOCK · NUREMBERG, 1946"),
              ("C71", 110, 130, "THE DOCK · NUREMBERG, 1946"), ("C71", 400, 418, "THE DOCK · NUREMBERG, 1946")],
 "nurwide":  [("C50", 20, 38, "THE COURTROOM · NUREMBERG, 1946"), ("C71", 20, 58, "THE COURTROOM FROM THE GALLERY · NUREMBERG, 1946"),
              ("C70", 80, 100, "THE COURTROOM · NUREMBERG, 1946"), ("C71", 170, 200, "THE COURTROOM · NUREMBERG, 1946"), ("C71", 270, 300, "THE COURTROOM · NUREMBERG, 1946"),
              ("C50", 560, 598, "THE COURTROOM · NUREMBERG, 1946"), ("C70", 570, 600, "THE COURTROOM · NUREMBERG, 1946"), ("C50", 150, 176, "THE COURTROOM · NUREMBERG, 1946")],
 "counsel":  [("C71", 60, 100, "LAWYERS' TABLES · NUREMBERG, 1946"), ("C71", 200, 230, "LAWYERS' TABLES · NUREMBERG, 1946"), ("C70", 380, 405, "COUNSEL · NUREMBERG, 1946"),
              ("C50", 470, 495, "LAWYERS' TABLES · NUREMBERG, 1946"), ("C71", 140, 168, "AT THE LAWYERS' TABLES · NUREMBERG, 1946")],
 # --- Britain 1940-41 (generic, US War Department film)
 "plane":    [("BOB", 876.0, 886.0, "GERMAN AIRCRAFT IN FLIGHT · 1940 " + BOBT), ("BOB", 726.0, 737.0, "GERMAN AIRCRAFT · 1940 " + BOBT),
              ("BOB", 900.0, 911.0, "IN FLIGHT · 1940 " + BOBT), ("BOB", 816.0, 827.0, "GERMAN AIRCRAFT · 1940 " + BOBT)],
 "raf":      [("BOB", 792.0, 805.0, "RAF FIGHTER PILOTS SCRAMBLE · 1940 " + BOBT)],
 "sea":      [("BOB", 1080.0, 1090.0, "THE BRITISH COAST · 1940 " + BOBT), ("BOB", 678.0, 688.0, "THE BRITISH COAST · 1940 " + BOBT), ("BOB", 110.0, 118.0, "THE SEA · 1940 " + BOBT)],
 "britain":  [("BOB", 1022.0, 1037.0, "THE BRITISH COUNTRYSIDE · 1940 " + BOBT), ("BOB", 606.0, 617.0, "THE BRITISH COUNTRYSIDE · 1940 " + BOBT),
              ("BOB", 618.0, 628.0, "BRITAIN · 1940 " + BOBT), ("BOB", 404.0, 412.0, "BRITAIN · 1940 " + BOBT)],
 # --- Germany, 1930s (generic)
 "nazi":     [("NS", 96, 114, "NAZI PARTY RALLY, NUREMBERG · 1930s"), ("YJ", 544, 551, "NAZI PARTY RALLY · 1930s"),
              ("YJ", 568, 575, "NAZI PARTY RALLY · 1930s"), ("PR", 1204, 1214, "A NAZI PARADE · 1930s")],
 "ss":       [("NS", 700, 705.8, "SS AND ARMY UNITS · 1930s"), ("YJ", 488, 503, "THE SS · 1930s"), ("YJ", 576, 599.5, "NAZI PARTY RALLY · 1930s"),
              ("NS", 128, 138, "SA MEN AT A NAZI RALLY · 1930s"), ("YJ", 604, 615, "THE SS · 1930s")],
 "officers": [("NS", 738, 750, "GERMAN OFFICERS · 1930s"), ("PR", 720, 728, "THE REICHSTAG, BERLIN · 1930s")],
 "sa":       [("PR", 480, 487, "NAZI SUPPORTERS · GERMANY, EARLY 1930s"), ("PR", 500, 516, "AN SA PARADE · 1930s"), ("PR", 516, 526, "SA LEADERS · 1930s")],
}
NA = "US National Archives"
SPA = "US Army photograph, AlliiertenMuseum Berlin (public domain)"
SPT = "ALLIED WAR CRIMES PRISON, SPANDAU"
PHOTO = {  # key -> (file, cap, orig, sub)
 "h205": ("/home/user/footage/hess/stills/hcu_205.png", "RUDOLF HESS", "Nuremberg, 1946", "US Army Signal Corps film (frame), USHMM RG-60.0006"),
 "h125": ("/home/user/footage/hess/stills/hcu_125.png", "RUDOLF HESS", "Nuremberg, 1946", "US Army Signal Corps film (frame), USHMM RG-60.0006"),
 "h255": ("/home/user/footage/hess/stills/hcu_255.png", "RUDOLF HESS", "Nuremberg, 1946", "US Army Signal Corps film (frame), USHMM RG-60.0006"),
 "h74":  ("/home/user/footage/hess/stills/hcu_74.png", "RUDOLF HESS", "Nuremberg, 1946", "US Army Signal Corps film (frame), USHMM RG-60.0006"),
 "hessdoor": (HP + "hessdoor.jpg", "A GUARD AT RUDOLF HESS'S CELL DOOR", "Nuremberg prison, November 1945", NA + " 292606"),
 "gil1": (PH + "gil1.jpg", "DR. GUSTAVE GILBERT (RIGHT) AT THE DOCK", "Nuremberg, 1946", NA),
 "gil2": (PH + "gil2.jpg", "GILBERT TALKS WITH THE DEFENDANTS", "Nuremberg, 1946", NA),
 "gil3": (PH + "gil3.jpg", "RUDOLF HESS AND, AT RIGHT, DR. GUSTAVE GILBERT", "Nuremberg, 1946", NA),
 "gil4": (PH + "gil4.jpg", "THE NUREMBERG COURTROOM DURING A RECESS", "1946", NA),
 "cell1": (PH + "cell1.jpg", "A CELL IN THE NUREMBERG PRISON", "1945-46", NA),
 "cell2": (PH + "cell2.jpg", "A CELL IN THE NUREMBERG PRISON", "1945-46", NA),
 "cell3": (PH + "cell3.jpg", "THE CELL BLOCK, NUREMBERG PRISON", "1945-46", NA),
 "cell4": (PH + "cell4.jpg", "THE CELL BLOCK, NUREMBERG PRISON", "1945-46", NA),
 "cell5": (PH + "cell5.jpg", "A CELL AT NUREMBERG", "1945-46", NA),
 "celldoor": (PH + "celldoor.jpg", "A GUARD AT A CELL DOOR", "Nuremberg prison, 1945-46", NA),
 "guard": (PH + "guard.jpg", "A GUARD AT EVERY CELL", "Nuremberg prison, 1946", "Harry S. Truman Library"),
 "guard2": (PH + "guard2.jpg", "A GUARD CHECKS A CELL", "Nuremberg prison, 1946", NA),
 "jail": (PH + "jail.jpg", "THE PRISON BEHIND THE PALACE OF JUSTICE", "Nuremberg, 1946", "Harry S. Truman Library"),
 "yard": (PH + "yard.jpg", "THE EXERCISE YARD", "Nuremberg prison, 1946", NA),
 "sp242": (HP + "sp_259242.jpg", "A WATCHTOWER AT SPANDAU PRISON", "Berlin, September 1983", SPA),
 "sp244": (HP + "sp_259244.jpg", "THE PERIMETER, SPANDAU PRISON", "Berlin, September 1983", SPA),
 "sp227": (HP + "sp_259227.jpg", "THROUGH THE GATE, SPANDAU PRISON", "Berlin, 1980s", SPA),
 "sp205": (HP + "sp_259205.jpg", "CHANGE OF GUARD, " + SPT, "Berlin, May 1986", SPA),
 "sp216": (HP + "sp_259216.jpg", "CHANGE OF GUARD IN THE SNOW, SPANDAU", "Berlin, December 1985", SPA),
 "sp160": (HP + "sp_259160.jpg", "CHANGE OF GUARD, " + SPT, "Berlin, August 1987", SPA),
 "sp168": (HP + "sp_259168.jpg", "CHANGE OF GUARD, " + SPT, "Berlin, August 1987", SPA),
 "sp172": (HP + "sp_259172.jpg", "SOVIET GUARDS MARCH IN, SPANDAU", "Berlin, August 1987", SPA),
 "sp173": (HP + "sp_259173.jpg", "SOVIET GUARDS, SPANDAU PRISON", "Berlin, 1987", SPA),
 "sp175": (HP + "sp_259175.jpg", "THE SOVIET GUARD, SPANDAU PRISON", "Berlin, August 1987", SPA),
 "sp171": (HP + "sp_259171.jpg", "HANDOVER INSIDE SPANDAU PRISON", "Berlin, August 1987", SPA),
 "sp189": (HP + "sp_259189.jpg", "BRITISH AND AMERICAN SOLDIERS AT SPANDAU", "Berlin, May 1987", SPA),
 "sp193": (HP + "sp_259193.jpg", "BRITISH SOLDIERS ON GUARD DUTY, SPANDAU", "Berlin, May 1987", SPA),
 "sp202": (HP + "sp_259202.jpg", "CHANGE OF GUARD, " + SPT, "Berlin, April 1987", SPA),
 "sp222": (HP + "sp_259222.jpg", "ALLIED OFFICERS AT SPANDAU PRISON", "Berlin, August 1985", SPA),
 "sp226": (HP + "sp_259226.jpg", "A SOVIET PHOTOGRAPHER AT SPANDAU", "Berlin, August 1985", SPA),
 "sp234": (HP + "sp_259234.jpg", "AMERICAN GUARDS, SPANDAU PRISON", "Berlin, 1980s", SPA),
 "sp235": (HP + "sp_259235.jpg", "THE SOVIET GUARD MARCHES OUT, SPANDAU", "Berlin, December 1984", SPA),
}
LIMIT = {}

def F(pool, tag=None, w=1.0): return {"f": pool, "tag": tag, "w": w}
def Ph(k, closeup=False, cap=True, w=1.0): return {"p": k, "closeup": closeup, "cap": cap, "w": w}
def S(t, w=0.55): return {"type": "say", "params": {"t": t}, "w": w}
def T(a, b, w=1.0): return {"type": "title", "params": {"a": a, "b": b}, "w": w}
def N(n, s, w=1.0): return {"type": "num", "params": {"n": n, "s": s}, "w": w}
def Q(text, who, w=1.0): return {"type": "quote", "params": {"text": text, "who": who}, "w": w}
def M(v, w=1.0): return {"type": "map", "params": {"v": v}, "w": w}
GIL = "G. M. Gilbert, report to the Tribunal, August 1946"
MED = "Soviet and French medical report, November 1945"
JK = "Robert H. Jackson, in court, 30 November 1945"
HS = "Rudolf Hess, in court, 30 November 1945"
FIN = "Rudolf Hess, final statement, 31 August 1946"
JUD = "Judgment of the Tribunal, 1 October 1946"

PLAN = {
 0: [F("hcu", w=0.8), F("dock27", w=0.8), T("THE DAY RUDOLF HESS TOLD", "NUREMBERG HE WAS FAKING", w=1.1), F("hcu"), F("judges27")],
 1: [F("wide27"), Ph("gil1"), F("defcu")],
 2: [F("judges27"), S("YOU ARE THE JUDGE", w=0.8), F("press"), F("gh")],
 3: [F("palace"), F("nur")],
 4: [Q("The Defendant Hess is capable of standing his trial at the present time.", "The Tribunal's ruling, 1 December 1945"), F("benchF"), F("plane")],
 5: [M("hess_flight", w=1.4), F("plane"), F("plane")],
 6: [F("sea"), F("raf"), M("hess_scotland", w=1.2), F("britain")],
 7: [F("britain"), S("\"HAUPTMANN ALFRED HORN\""), F("britain")],
 8: [Ph("h125", closeup=True), S("\"A MISSION OF HUMANITY\""), F("sea")],
 9: [F("britain"), S("A PLOT TO POISON HIM"), F("defcu")],
 10: [F("nazi"), F("officers"), S("\"DELUDED\" · \"DERANGED\"")],
 11: [F("sa"), Q("such a fool", "Goebbels's diary, May 1941, on public opinion"), F("nazi")],
 12: [F("ss"), S("10 MAY 1941 · 10 DAYS AFTER THE DATE WAS SET FOR 22 JUNE"), F("officers"), F("nazi")],
 13: [F("britain"), S("CAMP Z · MYTCHETT PLACE, SURREY"), N("150", "SOLDIERS, ONE PRISONER")],
 14: [F("defcu"), S("NO NEWSPAPERS · NO RADIO"), F("britain")],
 15: [F("defcu"), S("MAJOR FRANK FOLEY, MI6", w=0.8), F("britain")],
 16: [Ph("cell1"), S("\"A SECRET FORCE\""), F("hcu")],
 17: [F("defcu"), Ph("h255", closeup=True), F("gcu")],
 18: [S("16 JUNE 1942"), Ph("cell3"), F("defcu")],
 19: [F("sea"), S("MAINDIFF COURT, WALES · 1942–1945"), F("defcu")],
 20: [S("THE CASE FOR MADNESS"), F("hcu"), F("dockF")],
 21: [S("THE CASE FOR FAKING"), Q("...he wrote that he was simulating his amnesia.", MED + " (on his time in England)"), F("dock")],
 22: [F("defcu"), S("THE GENEVA CONVENTIONS"), F("gcu")],
 23: [S("4 FEBRUARY 1945"), Ph("cell2"), F("defcu")],
 24: [F("nur"), F("palace"), Ph("h74", closeup=True)],
 25: [Ph("jail"), F("palace"), Ph("cell4")],
 26: [Ph("hessdoor"), Ph("guard"), F("staff")],
 27: [F("hcu"), S("NO RESPONSE")],
 28: [Ph("gil2"), Q("...normal and in some instances above the average.", "Medical report on Gilbert's tests, November 1945"), F("defcu")],
 29: [F("gcu"), Q("...amnesia, partly genuine and partly feigned.", "Major Douglas Kelley, chief psychiatrist")],
 30: [S("PARTLY GENUINE · PARTLY FEIGNED"), F("hcu")],
 31: [F("defcu"), S("\"INTENTIONAL AMNESIA\"")],
 32: [F("nur"), Ph("yard"), F("staff"), F("palace")],
 33: [Ph("cell5"), Q("His speech is coherent, his thoughts formed with precision and correctness...", MED), F("nurwide")],
 34: [F("defcu"), S("NUREMBERG · CHARGED AS A WAR CRIMINAL"), F("dock")],
 35: [F("gcu"), Q("...what he allegedly learned only recently from the information of those around him and the films which have been shown him.", MED)],
 36: [F("defcu"), S("IT CHANGED FROM ONE OCCASION TO THE NEXT"), F("press")],
 37: [Q("...not insane in the strict sense of the word.", MED), F("defcu"), S("\"MAY DISAPPEAR WITH CHANGING CIRCUMSTANCES\"")],
 38: [Ph("guard2"), S("14 NOVEMBER: REFUSED · 15 NOVEMBER: REFUSED"), F("defcu")],
 39: [F("enter"), S("\"NEIN.\""), F("gh")],
 40: [F("hcu"), F("wide27")],
 41: [F("wide27"), F("judges27"), F("lect27")],
 42: [F("lect27"), F("judges27")],
 43: [F("lect27"), F("dock27")],
 44: [F("lect27"), Q("A man cannot stand at the bar of the Court and assert that his amnesia is a defense to his being tried...", JK), F("judges27")],
 45: [Q("He is in the volunteer class with his amnesia.", JK), F("dock27"), F("press")],
 46: [F("judges27"), Q("Isn't Hess asserting that he wants to be tried?", "Judge Francis Biddle, 30 November 1945")],
 47: [F("lect27"), S("\"AN ABHORRENCE\" OF INJECTIONS"), F("wide27")],
 48: [F("lectA"), Q("...when we ask him about anything in which he participated that might have a criminal aspect, the memory becomes bad.", JK)],
 49: [F("lect27"), F("dock27"), F("hcu")],
 50: [F("judges27"), F("wide27"), F("dock27")],
 51: [F("wide27"), Ph("h205", closeup=True)],
 52: [Q("The reasons for simulating loss of memory were of a tactical nature.", HS), F("judges27")],
 53: [Q("The trial is adjourned.", "The President, 30 November 1945"), F("lect27"), F("wide27")],
 54: [F("benchF"), Q("...the Defendant Hess is capable of standing his trial at the present time...", "The Tribunal's ruling, 1 December 1945")],
 55: [S("CASE CLOSED?"), F("hcu"), Ph("gil3")],
 56: [Ph("gil1", closeup=True), F("press"), Ph("cell3")],
 57: [Q("On the day of the special hearing in his case, 30 November 1945, Rudolf Hess did, in fact, recover his memory.", GIL), F("hcu")],
 58: [Ph("cell4"), F("gcu"), F("defcu")],
 59: [F("gcu"), Q("...he gave his declaration of malingering in court, apparently as a face-saving device.", GIL)],
 60: [Q("In later conversations he admitted to me that he had not been malingering...", GIL), F("dockF")],
 61: [S("WHICH WAS THE LIE?"), F("hcu"), Ph("gil4"), F("dockF")],
 62: [Q("During the months of December 1945, and January 1946, his memory was quite in order.", GIL), F("wideF")],
 63: [F("dockF"), Q("...no one would believe him this time after he had said he had faked his amnesia the first time.", GIL)],
 64: [F("defcu"), N("7 → 4", "DIGITS HE COULD REPEAT"), F("dockF")],
 65: [Q("Hess is not insane but suffering from hysterical amnesia.", GIL), F("gh")],
 66: [F("wideF"), F("pros")],
 67: [F("ss"), S("CONSCRIPTION LAW, 16 MARCH 1935", w=0.7), F("nazi"), F("pros")],
 68: [F("sa"), S("\"GUNS INSTEAD OF BUTTER\""), F("pros")],
 69: [F("dockF"), F("wideF"), F("dock")],
 70: [F("pros"), S("DR. ALFRED SEIDL · 22–26 MARCH 1946"), F("wideF")],
 71: [F("gh"), F("defcu"), F("lectA")],
 72: [Ph("gil2", closeup=True), F("benchF"), S("NO NEW EXAMINATION")],
 73: [F("street"), F("lawUN")],
 74: [F("dockUN"), Q("...an abnormal state of mind...", FIN), F("lawUN")],
 75: [Q("They were glassy and like eyes in a dream.", FIN), F("hcu")],
 76: [F("dockUN"), F("lawUN"), F("defcu")],
 77: [F("benchF"), F("dockUN")],
 78: [F("hcu"), F("lawUN")],
 79: [F("dockUN"), Q("I do not regret anything. If I were to begin all over again, I would act just as I have acted...", FIN)],
 80: [F("hcu"), S("WHICH PART DO YOU BELIEVE?")],
 81: [F("street"), S("GUILTY: COUNTS ONE AND TWO"), F("lawUN"), S("NOT GUILTY: COUNTS THREE AND FOUR")],
 82: [Q("That Hess acts in an abnormal manner, suffers from loss of memory, and has mentally deteriorated during this trial, may be true.", JUD), F("dockUN")],
 83: [Q("There is no suggestion that Hess was not completely sane when the acts charged against him were committed.", JUD), F("lawUN")],
 84: [F("enter"), F("dockUN")],
 85: [F("lawUN"), S("THE SOVIET JUDGE DISSENTS"), N("41", "YEARS")],
 86: [Ph("sp242"), S("NUMBER SEVEN"), F("dockUN")],
 87: [Ph("sp227"), F("dockF")],
 88: [Ph("sp172"), Ph("sp205"), S("4 SHEETS OF PAPER A MONTH")],
 89: [Ph("sp222"), S("28 YEARS WITHOUT A VISIT"), F("hcu")],
 90: [Ph("sp193"), S("DECEMBER 1969")],
 91: [Ph("sp216"), F("dock27")],
 92: [Ph("sp171"), S("1977"), F("defcu")],
 93: [Ph("sp202"), N("1", "PRISONER · 600 CELLS")],
 94: [Ph("sp189"), S("TELEVISION · FILMS · THE GARDEN"), F("defcu")],
 95: [Ph("sp234"), N("DM 800,000", "A YEAR")],
 96: [Ph("sp226"), N("350,000", "SIGNATURES BY 1974"), F("dock")],
 97: [Ph("sp173"), Ph("sp160")],
 98: [Ph("sp235"), S("\"AN UNJUSTLY CONVICTED MAN\""), F("hcu")],
 99: [Q("Far from representing the beginning of irrationality, Hess's well considered attempt is to use his medical condition to 'force' his release.", "US Secretary of State Cyrus Vance, 1979"), Ph("sp244")],
 100: [Ph("sp175"), Q("...never shown even a shadow of repentance.", "Andrei Gromyko, Soviet foreign minister, 1979")],
 101: [Ph("sp168"), S("17 AUGUST 1987")],
 102: [S("1989: NO EVIDENCE OF MURDER"), F("palace")],
 103: [S("WUNSIEDEL · 1988–2011"), Ph("h74", closeup=True), F("street")],
 104: [S("SANE ENOUGH TO BE TRIED"), Q("...partly genuine and partly feigned.", "Major Douglas Kelley"), S("REAL · THE CONFESSION WAS THE MASK")],
 105: [Q("The reasons for simulating loss of memory were of a tactical nature.", HS), F("hcu")],
 106: [S("MAD · FAKING · OR BOTH?"), Ph("h125", closeup=True)],
 107: [Ph("h205", closeup=True), F("dockUN"), Q("Henceforth my memory will again respond to the outside world.", HS)],
}
FALLBACK = {"hcu": ["defcu", "dock"], "dock27": ["dockF", "gh"], "gh": ["dockF"], "dockF": ["dockUN", "gh"], "gcu": ["defcu", "dock"], "defcu": ["dock", "dockF"],
            "judges27": ["benchF", "nurwide"], "lect27": ["lectA", "pros"], "wide27": ["wideF"], "pros": ["lectA", "wideF"], "wideF": ["lectA"],
            "benchF": ["nurwide", "wideF"], "lectA": ["wideF"], "street": ["palace"], "enter": ["dockUN"], "dockUN": ["dock", "dockF"],
            "lawUN": ["counsel", "wideF"], "palace": ["nur", "street"], "dock": ["nurwide"], "nurwide": ["counsel", "wideF"], "counsel": ["nurwide"], "nur": ["palace"], "press": ["staff", "wideF"], "staff": ["press"],
            "plane": ["sea"], "raf": ["plane"], "sea": ["britain"], "britain": ["sea"],
            "nazi": ["sa", "ss", "officers"], "ss": ["nazi", "sa"], "officers": ["sa"], "sa": ["nazi", "officers"]}
SYNC = {"42s0": ("H27", 149.0, "THE PRESIDENT, LORD JUSTICE LAWRENCE · " + N30 + " (ORIGINAL SOUND)"),
        "45s0": ("H27", 270.8, "ROBERT H. JACKSON AT THE LECTERN · " + N30 + " (ORIGINAL SOUND)"),
        "51s0": ("H27", 321.8, "RUDOLF HESS ADDRESSES THE TRIBUNAL · " + N30 + " (ORIGINAL SOUND)"),
        "52s0": ("H27", 442.8, "RUDOLF HESS · " + N30 + " (ORIGINAL SOUND)"),
        "84s0": ("UN", 230.2, "THE DOCK · SOUND: THE SENTENCE, 1 OCTOBER 1946")}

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

ONE = set(P)
MAXU = {"wide27": 6, "judges27": 6, "lect27": 6, "dock27": 5, "gh": 5, "benchF": 5, "hcu": 9, "gcu": 9, "defcu": 9, "wideF": 6, "pros": 6, "palace": 5, "dockF": 4}
MAXUSE = 3          # a static courtroom shot may come back once, never in the next shot
rot = {k: {"i": 0, "pos": {}, "n": collections.Counter()} for k in P}
def take(pool, seg):
    if pool in ONE:
        R = rot[pool]; L = len(P[pool])
        for j in range(L):
            idx = (R["i"] + j) % L; r = P[pool][idx]
            if R["n"][idx] >= MAXU.get(pool, MAXUSE): continue
            pos = R["pos"].get(idx, r[1]); avail = r[2] - pos
            if avail >= seg or (avail >= seg / 1.6 and avail >= 2.0):
                use = min(avail, seg); R["pos"][idx] = pos + use + 0.15; R["n"][idx] += 1; R["i"] = (idx + 1) % L
                return r, pos, use
        return None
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
    out = f"media/clips/he_{name}_{hk}.mp4"; p = f"{ENG}/{out}"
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
    out = f"media/photos/he_{name}.jpg"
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
        if not DRY: sc["media"], sc["aspect"] = cut(k, SRC[src], st0, d, d, CROPB.get(src, 0.0))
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
                if not DRY: sc["media"], sc["aspect"] = cut(f"{i:03d}{'abcdefgh'[n]}_{src}_{int(pos*10)}", SRC[src], pos, use, seg, cb[0] if cb else CROPB.get(src, 0.0))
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
            if not DRY: sc["media"], sc["aspect"] = photo(it["d"], it["d"])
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

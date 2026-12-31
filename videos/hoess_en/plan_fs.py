# What Rudolf Höss Told the Nuremberg Psychologist (redo): full-screen footage timeline (Remotion "Main", fullscreen style).
# Film: US Army Signal Corps films of the Nuremberg trial (NARA RG 111-ADC; USHMM copies of 111-ADC-5874/5875, timecode
# cropped), the Soviet film of Auschwitz (NARA 111-ADC-8556 copy) and other US Government films, all public domain.
# Photos: US National Archives (238-NT Nuremberg prints, Truman Library, RG 373 aerials). Generic film always carries an
# honest tag; Höss's name only goes on film that shows him. Nothing graphic: no bodies.
# usage: python3 videos/hoess_en/plan_fs.py [--dry]
import json, os, subprocess, re, sys, collections
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
ENG = "/home/user/Bukky-1/engine/public"
G, H, PH = "/home/user/footage/grese/gen/", "/home/user/footage/hoess/raw/", "/home/user/footage/hoess/photos/"
SRC = dict(YJ=G + "111-OF-8.mp4", DM=G + "111-of-19.mp4", A=G + "111-adc-8556.mp4", RV=G + "111-adc-1758.mp4",
           HIG=G + "HERE_IS_GERMANY.mp4", NS=G + "gov.archives.arc.36068.mpeg", PR=G + "gov.fdr.44.mpeg",
           EN="/home/user/footage/eich/raw/1945-11-29_Nuremberg_War_Crimes_Trials_Open.mp4",
           U74=H + "U5874c.mp4", U75=H + "U5875c.mp4", C50=H + "C5850.mp4", C70=H + "C5870.mp4", C71=H + "C5871.mp4", PJ=H + "C5913.mp4", POW=G + "111-adc-4604.mp4")
AUSCH = "AUSCHWITZ-BIRKENAU · JANUARY 1945 (SOVIET FILM)"
CRT = "THE COURTROOM · NUREMBERG, APRIL 1946"
PRC = 0.3
P = {
 # --- Höss himself (111-ADC-5874, 15 April 1946)
 "hoss":     [("U74", 56.8, 68.4, "RUDOLF HÖSS IN THE WITNESS BOX · NUREMBERG, 15 APRIL 1946"),
              ("U74", 72.2, 86.4, "RUDOLF HÖSS IN THE WITNESS BOX · NUREMBERG, 15 APRIL 1946")],
 "kauff":    [("U74", 0.5, 19.6, "DR. KURT KAUFFMANN, KALTENBRUNNER'S COUNSEL · 15 APRIL 1946")],
 "judges":   [("U74", 245.5, 270.0, "THE JUDGES · NUREMBERG, 15 APRIL 1946"), ("U75", 0.5, 14.5, "THE TRIBUNAL · NUREMBERG, APRIL 1946"),
              ("C71", 230, 262, "THE TRIBUNAL AND THE FOUR FLAGS · APRIL 1946"), ("C71", 300, 320, "THE TRIBUNAL · NUREMBERG, APRIL 1946"),
              ("C71", 325, 345, "THE TRIBUNAL · NUREMBERG, APRIL 1946"),
              ("C70", 410, 425, "THE BENCH · NUREMBERG, APRIL 1946")],
 "counsel":  [("U74", 90, 108, "DEFENCE COUNSEL · NUREMBERG, 15 APRIL 1946"), ("U74", 109, 128, "DEFENCE COUNSEL · NUREMBERG, 15 APRIL 1946"),
              ("U74", 164, 183.5, "DEFENCE COUNSEL · NUREMBERG, 15 APRIL 1946"), ("C50", 420, 470, "COUNSEL AT THE LECTERN · NUREMBERG, APRIL 1946"),
              ("C71", 60, 100, "LAWYERS' TABLES · NUREMBERG, APRIL 1946"), ("C71", 200, 230, "LAWYERS' TABLES · NUREMBERG, APRIL 1946"),
              ("C71", 360, 380, "COUNSEL · NUREMBERG, APRIL 1946"), ("C70", 380, 405, "COUNSEL · NUREMBERG, APRIL 1946"),
              ("C50", 470, 495, "LAWYERS' TABLES · NUREMBERG, APRIL 1946"), ("C50", 80, 110, "COUNSEL · NUREMBERG, 12 APRIL 1946"),
              ("C70", 270, 295, "COUNSEL AT THE LECTERN · NUREMBERG, APRIL 1946"), ("C71", 346, 358, "COUNSEL · NUREMBERG, APRIL 1946"),
              ("C71", 140, 168, "AT THE LAWYERS' TABLES · NUREMBERG, APRIL 1946"), ("U74", 270.5, 281.5, "COUNSEL · NUREMBERG, APRIL 1946")],
 "pros":     [("U75", 47, 66, "THE AMERICAN PROSECUTION · NUREMBERG, APRIL 1946"), ("U74", 282, 330, "THE PROSECUTION AT THE LECTERN · NUREMBERG, APRIL 1946")],
 "nurwide":  [("C50", 20, 38, CRT), ("C71", 20, 58, "THE COURTROOM FROM THE GALLERY · NUREMBERG, APRIL 1946"), ("C70", 80, 100, CRT),
              ("U75", 16, 40, CRT), ("C71", 170, 200, CRT), ("C71", 270, 300, CRT), ("U74", 334, 398, CRT),
              ("C50", 560, 598, CRT), ("C70", 570, 600, CRT), ("C70", 300, 335, CRT), ("U74", 129, 162, CRT),
              ("C50", 150, 176, CRT), ("U75", 100, 137, "THE COURTROOM FROM ABOVE · NUREMBERG, APRIL 1946"), ("U75", 72, 99, CRT)],
 "dock":     [("U75", 448, 468, "THE DOCK · NUREMBERG, APRIL 1946"), ("C71", 420, 445, "THE DOCK, A US GUARD BESIDE IT · APRIL 1946"),
              ("U75", 470, 490, "THE DOCK · NUREMBERG, APRIL 1946"), ("U75", 410, 446, "THE DOCK · NUREMBERG, APRIL 1946"), ("C71", 450, 474, "THE DOCK · NUREMBERG, APRIL 1946"),
              ("C70", 200, 225, "THE DOCK · NUREMBERG, APRIL 1946"), ("C71", 110, 130, "THE DOCK · NUREMBERG, APRIL 1946"),
              ("U75", 176.5, 184.5, "THE DOCK · NUREMBERG, APRIL 1946"), ("C71", 400, 418, "THE DOCK · NUREMBERG, APRIL 1946")],
 "goering":  [("U75", 368, 400, "HERMANN GÖRING AND RUDOLF HESS IN THE DOCK · APRIL 1946")],
 "press":    [("C70", 170, 198, "THE PRESS AND PUBLIC GALLERY · NUREMBERG, APRIL 1946"), ("C70", 235, 265, "THE GALLERY · NUREMBERG, APRIL 1946"),
              ("U75", 186, 206, "THE GALLERY · NUREMBERG, APRIL 1946"), ("U75", 200.5, 234, "THE PUBLIC GALLERY · NUREMBERG, APRIL 1946")],
 "staff":    [("C70", 430, 455, "AT WORK IN THE COURTROOM · NUREMBERG, APRIL 1946"), ("C70", 470, 500, "AT WORK IN THE COURTROOM · NUREMBERG, APRIL 1946"),
              ("C70", 530, 542, "A COURT STENOGRAPHER · NUREMBERG, APRIL 1946")],
 "palace":   [("PJ", 300, 316, "US GUARDS AT THE PALACE OF JUSTICE · 15 APRIL 1946"), ("PJ", 420, 470, "US GUARDS AT THE PALACE OF JUSTICE · 15 APRIL 1946"),
              ("PJ", 540, 580, "SOLDIERS ON PARADE AT THE PALACE OF JUSTICE · 15 APRIL 1946"), ("PJ", 292, 302, "THE PALACE OF JUSTICE · NUREMBERG, 15 APRIL 1946"), ("PJ", 150, 190, "US GUARDS AT THE PALACE OF JUSTICE · 15 APRIL 1946"),
              ("PJ", 200, 250, "US GUARDS AT THE PALACE OF JUSTICE · 15 APRIL 1946"), ("PJ", 378, 418, "US GUARDS AT THE PALACE OF JUSTICE · 15 APRIL 1946"),
              ("PJ", 362, 376, "US GUARDS AT THE PALACE OF JUSTICE · 15 APRIL 1946")],
 "nur":      [("EN", 100.2, 111, "NUREMBERG · NOVEMBER 1945"), ("EN", 117.5, 128.5, "NUREMBERG · 20 NOVEMBER 1945"),
              ("EN", 22.3, 27.7, "NUREMBERG · NOVEMBER 1945"), ("EN", 32, 38.6, "NUREMBERG · NOVEMBER 1945")],
 # --- Auschwitz, January 1945 (Soviet film, NARA copy); ranges vetted for the Grese video, nothing graphic
 "gateA":    [("A", 192, 198.5, "THE MAIN CAMP GATE · AUSCHWITZ, JANUARY 1945 (SOVIET FILM)")],
 "aerialA":  [("A", 112, 130, AUSCH)],
 "buna":     [("A", 95, 111.5, "AUSCHWITZ III (BUNA-MONOWITZ) · JANUARY 1945")],
 "fenceA":   [("A", 44, 62, AUSCH), ("A", 80, 90, AUSCH), ("A", 156, 175, AUSCH), ("A", 200, 215, AUSCH),
              ("A", 223, 231, AUSCH), ("A", 448, 455, AUSCH), ("A", 500, 510, AUSCH), ("A", 464, 477, AUSCH)],
 "womenA":   [("A", 232, 260, "WOMEN PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 376, 408, "WOMEN PRISONERS · AUSCHWITZ, JANUARY 1945")],
 "crowdA":   [("A", 288, 315, "PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 63, 79, "PRISONERS · AUSCHWITZ, JANUARY 1945"),
              ("A", 347.5, 354.5, "PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 356, 363, "PRISONERS · AUSCHWITZ, JANUARY 1945"),
              ("A", 366, 375.5, "PRISONERS · AUSCHWITZ, JANUARY 1945")],
 "train":    [("NS", 828.3, 831.9, "A GERMAN FREIGHT TRAIN · 1930s")],
 # --- Germany
 "himmler":  [("NS", 690.2, 695.6, "HEINRICH HIMMLER, HEAD OF THE SS")],
 "camp30":   [("NS", 682.2, 689.2, "A NAZI CONCENTRATION CAMP · 1930s")],
 "ss":       [("NS", 700, 705.8, "SS AND ARMY UNITS · 1930s"), ("YJ", 488, 503, "THE SS · 1930s"), ("YJ", 576, 599.5, "NAZI PARTY RALLY · 1930s"),
              ("NS", 128, 138, "SA MEN AT A NAZI RALLY · 1930s"), ("YJ", 604, 615, "THE SS · 1930s")],
 "sa":       [("PR", 480, 487, "NAZI SUPPORTERS · GERMANY, EARLY 1930s"), ("PR", 500, 516, "AN SA PARADE · 1930s"), ("PR", 516, 526, "SA LEADERS · 1930s")],
 "officers": [("NS", 738, 750, "GERMAN OFFICERS · 1930s"), ("PR", 720, 728, "THE REICHSTAG, BERLIN · 1930s")],
 "nazi":     [("NS", 96, 114, "NAZI PARTY RALLY, NUREMBERG · 1930s"), ("YJ", 544, 551, "NAZI PARTY RALLY · 1930s"),
              ("YJ", 568, 575, "NAZI PARTY RALLY · 1930s"), ("PR", 1204, 1214, "A NAZI PARADE · 1930s")],
 "bdm":      [("PR", 1161, 1166.5, "THE LEAGUE OF GERMAN GIRLS · 1930s"), ("PR", 1083, 1090, "GIRLS IN A NAZI SCHOOL · 1930s", PRC), ("PR", 1113, 1124, "HITLER YOUTH · 1930s"), ("PR", 1180, 1191, "HITLER YOUTH · 1930s"), ("YJ", 552, 559.5, "HITLER YOUTH · 1930s")],
 "school":   [("PR", 1065, 1071, "A GERMAN SCHOOL CLASS · 1930s", PRC)],
 "village":  [("YJ", 136, 142, "A VILLAGE IN GERMANY · 1930s"), ("HIG", 20, 30, "THE GERMAN COUNTRYSIDE · 1930s")],
 "farm":     [("YJ", 206, 223.5, "FARM WORK IN GERMANY · 1930s"), ("YJ", 659.2, 662, "GERMANY · 1930s")],
 "oldtown":  [("YJ", 144, 151.5, "AN OLD GERMAN TOWN · 1930s"), ("YJ", 285.5, 289.5, "AN OLD GERMAN TOWN · 1930s"), ("HIG", 56, 67, "A GERMAN CITY · 1930s")],
 "family":   [("YJ", 645.6, 648, "A GERMAN FAMILY · 1930s"), ("YJ", 642, 645.4, "GERMANY · 1930s")],
 "market":   [("YJ", 648.2, 656, "A GERMAN MARKET TOWN · 1930s"), ("YJ", 662.2, 680, "GERMANY · 1930s")],
 "town":     [("HIG", 160, 170, "A GERMAN CITY · 1940s"), ("HIG", 394.2, 402, "A GERMAN CITY · 1940s"), ("HIG", 380, 394, "GERMAN CIVILIANS · 1945"), ("YJ", 470, 481, "A GERMAN TOWN · 1945"), ("YJ", 176, 183.5, "A GERMAN TOWN · 1930s")],
 # --- 1945-47
 "ustroops": [("POW", 27.6, 48, "US TROOPS IN GERMANY · 1945")],
 "pow":      [("POW", 335, 356, "GERMAN PRISONERS IN A US ARMY CAMP · 1945"), ("POW", 180, 200, "GERMAN PRISONERS IN A US ARMY CAMP · 1945"),
              ("POW", 360, 378, "THE US ARMY REGISTERS GERMAN PRISONERS · 1945"), ("POW", 378.2, 398, "THE US ARMY REGISTERS GERMAN PRISONERS · 1945")],
 "interrog": [("DM", 648, 666, "ALLIED INTERROGATIONS · 1945"), ("DM", 668, 686.5, "ALLIED INTERROGATIONS · 1945")],
 "visit":    [("DM", 272, 283, "ALLIED OFFICERS IN A LIBERATED CAMP · 1945"), ("DM", 1065, 1082, "US SOLDIERS IN A LIBERATED CAMP · 1945")],
 "liber":    [("DM", 136, 142.8, "LIBERATED PRISONERS · 1945"), ("DM", 160, 176, "LIBERATED PRISONERS · 1945")],
 "court2":   [("RV", 74, 84, "A GERMAN COURT · 1947 (HADAMAR TRIAL)"), ("RV", 100, 112, "A GERMAN COURT · 1947 (HADAMAR TRIAL)"),
              ("RV", 140, 156, "A GERMAN COURT · 1947 (HADAMAR TRIAL)"), ("RV", 113, 124, "A GERMAN COURT · 1947 (HADAMAR TRIAL)")],
}
NA = "US National Archives"
AER = "Allied reconnaissance photograph, 1944"
PHOTO = {  # key -> (file, cap, orig, sub)
 "hs_cu": (PH + "hs_cu.png", "RUDOLF HÖSS", "Nuremberg, 15 April 1946", "US Army Signal Corps film 111-ADC-5874 (frame)"),
 "hs_cu2": (PH + "hs_cu2.png", "RUDOLF HÖSS", "Nuremberg, 15 April 1946", "US Army Signal Corps film 111-ADC-5874 (frame)"),
 "gil1": (PH + "gil1.jpg", "DR. GUSTAVE GILBERT (RIGHT) AT THE DOCK", "Nuremberg, 1946", NA),
 "gil2": (PH + "gil2.jpg", "GILBERT TALKS WITH THE DEFENDANTS", "Nuremberg, 1946", NA),
 "gil3": (PH + "gil3.jpg", "GILBERT (RIGHT) AT THE DOCK", "Nuremberg, 1946", NA),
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
 "yard": (PH + "yard.jpg", "WITNESSES AT EXERCISE", "Nuremberg prison, 1946", NA),
 "amen": (PH + "amen.jpg", "COL. JOHN AMEN, US PROSECUTION, AT A PRESS CONFERENCE", "Nuremberg, 1945-46", NA),
 "aer895": (PH + "aer895.jpg", "AUSCHWITZ FROM THE AIR", AER, NA), "aer896": (PH + "aer896.jpg", "AUSCHWITZ I, THE MAIN CAMP", AER, NA),
 "aer897": (PH + "aer897.jpg", "AUSCHWITZ AND BIRKENAU FROM THE AIR", AER, NA), "aer903": (PH + "aer903.jpg", "AUSCHWITZ I, THE MAIN CAMP", AER, NA),
 "aer904": (PH + "aer904.jpg", "BIRKENAU FROM THE AIR", AER, NA), "aer908": (PH + "aer908.jpg", "BIRKENAU FROM THE AIR", AER, NA),
 "aer909": (PH + "aer909.jpg", "AUSCHWITZ I FROM THE AIR", AER, NA), "aer910": (PH + "aer910.jpg", "AUSCHWITZ I, THE MAIN CAMP", "Allied reconnaissance photograph, 1945", NA),
}
LIMIT = {}

def F(pool, tag=None, w=1.0): return {"f": pool, "tag": tag, "w": w}
def Ph(k, closeup=False, cap=True, w=1.0): return {"p": k, "closeup": closeup, "cap": cap, "w": w}
def S(t, w=1.0): return {"type": "say", "params": {"t": t}, "w": w}
def T(a, b, w=1.0): return {"type": "title", "params": {"a": a, "b": b}, "w": w}
def N(n, s, w=1.0): return {"type": "num", "params": {"n": n, "s": s}, "w": w}
def Q(text, who, w=1.0): return {"type": "quote", "params": {"text": text, "who": who}, "w": w}
HG = "Rudolf Höss to G. M. Gilbert · Nuremberg Diary"
GIL = "G. M. Gilbert, Nuremberg Diary"
CRTQ = "Rudolf Höss, in court, 15 April 1946"
AFF = "Höss affidavit, 5 April 1946 (Nuremberg document 3868-PS)"
BAT = "Professor Batawia, prison psychiatrist, Poland"
STMT = "Höss to the Polish state prosecutor, 12 April 1947"

PLAN = {
 0: [F("aerialA", w=0.8), F("hoss"), Ph("cell1", cap=False), S("\"I AM ENTIRELY NORMAL.\""), Ph("gil2", w=0.9)],
 1: [T("WHAT RUDOLF HÖSS TOLD", "THE NUREMBERG PSYCHOLOGIST"), F("nurwide", w=0.6)],
 2: [F("fenceA"), F("crowdA"), Q("...in a quiet, apathetic, matter-of-fact tone of voice.", GIL)],
 3: [F("palace"), F("nurwide")],
 4: [Ph("gil1"), F("press"), Ph("gil3"), F("staff"), F("counsel")],
 5: [Ph("cell4", cap=True), Ph("celldoor")],
 6: [F("goering"), F("dock"), F("nurwide")],
 7: [Q("Technically? That wasn't so hard.", HG)],
 8: [Ph("aer904"), F("fenceA"), F("crowdA")],
 9: [Q("The killing itself took the least time.", HG), F("fenceA"), F("crowdA")],
 10: [F("buna"), N("2,500,000", "THE NUMBER HE GAVE GILBERT"), F("aerialA")],
 11: [F("womenA"), F("ss"), F("nazi")],
 12: [F("himmler", w=0.7), F("nazi"), Q("You now have the hard job of carrying this out.", "Himmler, as Höss recalled it to Gilbert"), F("ss")],
 13: [Q("I could only say Jawohl!", HG), F("ss"), F("officers")],
 14: [Ph("cell2"), Q("Guess you cannot understand our world.", HG), F("camp30")],
 15: [Ph("cell3"), F("palace"), Ph("guard2")],
 16: [F("nurwide"), Q("That just didn't enter into it.", HG)],
 17: [F("goering"), F("dock"), F("press")],
 18: [F("dock"), Q("Of course, somebody else would have done it anyway.", "Hermann Göring, to Gilbert"), F("counsel")],
 19: [F("town"), F("farm"), F("village")],
 20: [F("village"), F("farm"), F("family")],
 21: [F("interrog"), F("ustroops"), S("HANNS ALEXANDER · BRITISH ARMY", w=0.7)],
 22: [F("town"), F("pow")],
 23: [F("market"), S("GOTTRUPEL · 11 MARCH 1946"), F("farm")],
 24: [F("pow"), F("interrog"), F("pow")],
 25: [F("visit"), F("palace"), F("nurwide")],
 26: [F("nur"), F("dock"), F("nur")],
 27: [F("kauff"), F("counsel"), F("counsel")],
 28: [F("counsel"), F("nurwide")],
 29: [F("judges"), F("press"), F("staff")],
 30: [Ph("aer895"), Ph("aer903", closeup=True)],
 31: [Ph("aer908"), Ph("aer909", closeup=True)],
 32: [F("fenceA"), F("buna"), F("crowdA")],
 33: [F("train", w=0.6), Ph("aer897", closeup=True), F("crowdA")],
 34: [Ph("aer910"), F("fenceA"), Ph("cell5")],
 35: [Ph("jail"), Q("I suppose you want to know in this way if my thoughts and habits are normal.", HG)],
 36: [Ph("cell5"), Q("I am entirely normal.", HG)],
 37: [Ph("yard"), Q("I was sometimes present, but not spiritually.", HG), F("farm")],
 38: [F("farm"), Q("...I felt best when I was alone with the horses in the field.", HG)],
 39: [F("counsel"), F("kauff"), F("nurwide")],
 40: [Ph("aer896"), F("womenA"), F("crowdA")],
 41: [Ph("guard"), F("palace")],
 42: [Q("Don't you see, we SS men were not supposed to think about these things...", HG), F("ss")],
 43: [F("nazi"), F("school"), F("bdm")],
 44: [Q("It only started to occur to me after the collapse that maybe it was not quite right.", HG), F("ss")],
 45: [Q("...somebody else would have done just as well if I hadn't.", HG), F("nazi")],
 46: [F("fenceA"), Q("...I really never gave much thought to whether it was wrong.", HG), F("crowdA")],
 47: [Ph("gil3"), Q("...too much apathy to leave any suggestion of remorse...", GIL)],
 48: [Q("...a man who is intellectually normal but with the schizoid apathy, insensitivity and lack of empathy that could hardly be more extreme in a frank psychotic.", GIL)],
 49: [F("nurwide"), F("palace"), F("palace")],
 50: [F("palace"), F("hoss"), F("dock")],
 51: [F("kauff"), Q("You are perhaps the only one who can throw some light upon certain hidden aspects.", "Dr. Kurt Kauffmann, 15 April 1946"), F("counsel")],
 52: [F("judges"), F("press"), F("counsel")],
 53: [F("counsel"), Q("The only one and decisive argument was the strict order and the reason given for it by the Reichsführer Himmler.", CRTQ), F("dock")],
 54: [F("nurwide"), F("counsel")],
 55: [F("judges"), F("dock"), F("nurwide")],
 56: [Ph("amen"), F("pros"), F("pros")],
 57: [F("pros"), F("dock"), S("\"IS THAT ALL TRUE AND CORRECT, WITNESS?\" \"YES.\""), F("judges")],
 58: [F("fenceA"), F("womenA"), S("\"IMPROVEMENTS\""), F("crowdA")],
 59: [F("fenceA"), Q("Very frequently women would hide their children under the clothes, but of course when we found them we would send the children in to be exterminated.", AFF), F("nurwide")],
 60: [F("dock"), F("counsel"), Q("I understand English as it is written above.", AFF)],
 61: [F("dock"), F("press")],
 62: [F("dock"), Q("That was the low point of the entire trial... That is something that people will talk about for a thousand years.", "Hans Frank, to Gilbert, 15 April 1946"), F("nurwide")],
 63: [F("dock"), S("\"NOT A PRUSSIAN\"")],
 64: [F("dock"), F("judges"), F("nurwide")],
 65: [Ph("cell1"), F("palace")],
 66: [F("nazi"), F("sa"), F("bdm")],
 67: [Q("...just as a Catholic believes in his Church dogma.", HG), F("nazi")],
 68: [F("ss"), Q("...only that I was to be the one to carry it out, frightened me at first.", HG)],
 69: [F("village"), F("family"), F("oldtown")],
 70: [Q("My father was a kind of higher being that I could never approach.", HG), F("town"), F("market")],
 71: [N("2,500,000", "WHAT HÖSS TOLD NUREMBERG"), F("judges"), F("counsel")],
 72: [N("1,130,000", "HIS OWN LIST, WRITTEN IN POLAND"), Q("I regard a total of 2.5 million as far too high.", "Rudolf Höss, in Polish custody"), F("fenceA")],
 73: [N("ABOUT 1.1 MILLION", "AUSCHWITZ MEMORIAL"), F("crowdA"), Ph("aer903")],
 74: [F("palace"), F("town")],
 75: [F("buna"), F("crowdA")],
 76: [Q("...cannot simply throw it away.", "Rudolf Höss, Commandant of Auschwitz"), F("nazi")],
 77: [Ph("guard"), Q("...profoundly shocked by Germany's military defeat, and deeply disillusioned by its former leaders.", BAT)],
 78: [F("nazi"), Q("...unable to join his fellow Nazis in the tendency to deny what had happened.", BAT), F("ss")],
 79: [S("WARSAW · 11–29 MARCH 1947"), F("court2"), S("2 APRIL 1947: DEATH BY HANGING")],
 80: [S("NO APPEAL FOR CLEMENCY"), F("fenceA"), S("WADOWICE PRISON")],
 81: [S("FATHER WŁADYSŁAW LOHN, SJ"), F("fenceA"), F("womenA")],
 82: [F("nur"), F("staff")],
 83: [F("oldtown"), F("market"), F("village")],
 84: [Q("...based on completely wrong premises.", "Höss to his wife, 11 April 1947"), F("nazi")],
 85: [Q("The biggest mistake of my life was that I believed everything faithfully which came from the top.", "Höss to his son, 11 April 1947"), F("bdm")],
 86: [Q("...I have sinned gravely against humanity.", STMT), F("fenceA")],
 87: [Q("I ask the Polish people for forgiveness.", STMT), F("fenceA")],
 88: [S("NOT ONE WORD ABOUT THE JEWS"), F("womenA"), F("crowdA")],
 89: [F("gateA"), S("16 APRIL 1947"), F("fenceA"), Q("...completely calm right up to the end, and expressed no final wishes.", "The official report of the execution"), F("crowdA")],
 90: [Ph("hs_cu", closeup=True), Ph("cell2"), S("\"ENTIRELY NORMAL\"")],
 91: [F("judges"), S("OR THE MAN WHO WEPT?")],
 92: [Ph("gil4"), F("press"), Q("That just didn't enter into it.", HG), Ph("hs_cu2", cap=False)],
}
FALLBACK = {"hoss": ["counsel"], "kauff": ["counsel"], "judges": ["nurwide"], "counsel": ["nurwide", "staff"], "pros": ["counsel"],
            "nurwide": ["press", "counsel"], "dock": ["nurwide"], "goering": ["dock"], "press": ["nurwide"], "staff": ["counsel", "press"],
            "palace": ["nurwide"], "nur": ["nurwide"], "gateA": ["fenceA"], "aerialA": ["fenceA", "buna"], "buna": ["fenceA"],
            "fenceA": ["crowdA", "womenA", "buna"], "womenA": ["crowdA", "liber"], "crowdA": ["womenA", "liber"], "train": ["fenceA"],
            "himmler": ["ss"], "camp30": ["fenceA"], "ss": ["nazi", "sa", "officers"], "nazi": ["sa", "ss", "officers", "bdm"], "sa": ["nazi", "officers"], "officers": ["sa"], "bdm": ["school", "nazi"], "school": ["bdm"],
            "village": ["farm", "town"], "farm": ["village", "town"], "oldtown": ["town"], "town": ["oldtown", "village", "market"], "family": ["market", "town"], "market": ["town", "oldtown"], "ustroops": ["pow"], "pow": ["interrog"],
            "ustroops": [("POW", 27.6, 48, "US TROOPS IN GERMANY · 1945")],
 "pow":      [("POW", 335, 356, "GERMAN PRISONERS IN A US ARMY CAMP · 1945"), ("POW", 180, 200, "GERMAN PRISONERS IN A US ARMY CAMP · 1945"),
              ("POW", 360, 378, "THE US ARMY REGISTERS GERMAN PRISONERS · 1945"), ("POW", 378.2, 398, "THE US ARMY REGISTERS GERMAN PRISONERS · 1945")],
 "interrog": ["pow", "visit"], "visit": ["interrog", "liber"], "liber": ["visit"], "court2": ["counsel"]}
SYNC = {"28s0": ("U74", 20.0, "RUDOLF HÖSS ANSWERS · NUREMBERG, 15 APRIL 1946 (ORIGINAL SOUND)"),
        "39s0": ("U75", 138.0, "THE COURTROOM · SOUND: RUDOLF HÖSS, 15 APRIL 1946"),
        "54s0": ("U74", 186.0, "RUDOLF HÖSS IN THE WITNESS BOX · 15 APRIL 1946 (ORIGINAL SOUND)")}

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

ONE = {"dock", "nurwide", "counsel", "judges", "court2", "goering", "pros", "kauff", "palace", "press", "staff", "hoss"}
MAXUSE = 2          # a static courtroom shot may come back once, never in the next shot
rot = {k: {"i": 0, "pos": {}, "n": collections.Counter()} for k in P}
def take(pool, seg):
    if pool in ONE:
        R = rot[pool]; L = len(P[pool])
        for j in range(L):
            idx = (R["i"] + j) % L; r = P[pool][idx]
            if R["n"][idx] >= MAXUSE: continue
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
    out = f"media/clips/hs_{name}_{hk}.mp4"; p = f"{ENG}/{out}"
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
    out = f"media/photos/hs_{name}.jpg"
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

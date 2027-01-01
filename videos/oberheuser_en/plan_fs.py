# How Nazi Doctor Herta Oberheuser Became a Family Doctor: full-screen footage timeline (Remotion "Main", fullscreen style).
# Film: US Army Signal Corps films of the Doctors' Trial (USHMM copies of NARA films RG-60.2210, 60.2353, 60.2358, 60.2364,
# 60.2365, 60.2300, 60.2306, 60.2990, 60.0007; burned-in timecode cropped), Welt im Film nos. 79 and 215 and the Ravensbrueck
# trial item (US/UK military government newsreel, NARA 111-ADC), US Army films of Landsberg prison (111-ADC-4196a) and
# Bremerhaven (111-ADC-9013), earlier US Army Nuremberg films; all public domain.
# Photos: US Army Signal Corps photographs, Doctors' Trial 1946-47 (USHMM / NARA, public domain).
# Her name only goes on film that shows her. No Ravensbrueck camp film exists in the public domain, so none is shown; the leg
# examinations in RG-60.2306 (after 4:10) and all wound photographs are never used.
# usage: cd videos/oberheuser_en && python3 plan_fs.py [--dry]
import json, os, subprocess, re, sys, collections
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
ENG = "/home/user/Bukky-1/engine/public"
R, PH, ST, H = ("/home/user/footage/ober/raw/", "/home/user/footage/ober/photos/", "/home/user/footage/ober/stills/",
                "/home/user/footage/hoess/raw/")
SRC = dict(S15=R + "FV0015_RG602364.mp4", S16=R + "FV0016_RG602365.mp4", S81=R + "FV0881_RG602300.mp4",
           S232=R + "FV0232_RG600007.mp4", S20=R + "FV0020_RG602210.mp4", S12=R + "FV0012_RG602353.mp4",
           S21=R + "FV0021_RG602376.mp4", S84=R + "FV2384_RG602990.mp4", S06=R + "FV0883_RG602306.mp4", S05=R + "FV0883_RG602305.mp4",
           S13=R + "FV0013_RG602358.mp4", S07=R + "FV2507_RG603214.mp4", LAN=R + "ADC4196a.mp4", W215=R + "WIF215.mp4",
           BRE=R + "ADC9013.mp4", G59=R + "LC44442.mp4",
           EN="/home/user/footage/eich/raw/1945-11-29_Nuremberg_War_Crimes_Trials_Open.mp4", PJ=H + "C5913.mp4")
CROPB = {k: 0.1 for k in ("S05", "S15", "S16", "S81", "S232", "S20", "S12", "S21", "S84", "S06", "S13", "S07")}
A8, D9, D20, J19, A20 = "8 APRIL 1947", "9 DECEMBER 1946", "20 DECEMBER 1946", "19 JULY 1947", "20 AUGUST 1947"
WIF = " (WELT IM FILM)"
def rng(src, a, b, tag, step=None):
    if not step: return [(src, a, b, tag)]
    out, t = [], a
    while t < b - 3: out.append((src, t, min(b, t + step), tag)); t += step
    return out
P = {
 # --- Herta Oberheuser herself
 "ostand":  [("S15", 60.0, 100.5, "HERTA OBERHEUSER ON THE WITNESS STAND · " + A8), ("S15", 134.6, 186.0, "HERTA OBERHEUSER ON THE WITNESS STAND · " + A8),
             ("S15", 336.0, 372.0, "HERTA OBERHEUSER ON THE WITNESS STAND · " + A8), ("S15", 288.0, 306.0, "HERTA OBERHEUSER ON THE WITNESS STAND · " + A8),
             ("S15", 258.0, 268.0, "HERTA OBERHEUSER ON THE WITNESS STAND · " + A8)],
 "ostandW": [("S15", 0.5, 24.0, "HERTA OBERHEUSER ON THE WITNESS STAND · " + A8), ("S15", 372.0, 430.0, "THE WITNESS STAND · " + A8),
             ("S15", 312.0, 330.0, "THE WITNESS STAND · " + A8), ("S15", 270.0, 284.0, "THE WITNESS STAND · " + A8)],
 "o81":     [("S81", 62.0, 70.5, "HERTA OBERHEUSER IN THE DOCK · " + A20), ("S81", 108.0, 114.0, "HERTA OBERHEUSER IN THE DOCK · " + A20)],
 # --- the trial
 "arr":     rng("S84", 24.0, 126.0, "THE DEFENDANTS STAND · ARRAIGNMENT, 21 NOVEMBER 1946", 17),
 "arrd":    [("S84", 0.5, 24.0, "THE DOCK · 21 NOVEMBER 1946")] + rng("S84", 132.0, 264.0, "THE DOCK · 21 NOVEMBER 1946", 22),
 "arrw":    rng("S84", 270.0, 410.0, "THE COURTROOM · 21 NOVEMBER 1946", 20),
 "wif":     [("S21", 18.0, 58.0, "THE DOCTORS' TRIAL OPENS · DECEMBER 1946" + WIF), ("S21", 158.0, 178.0, "THE COURTROOM · DECEMBER 1946" + WIF)],
 "wifd":    [("S21", 64.0, 118.0, "THE DOCK · DECEMBER 1946" + WIF), ("S21", 122.0, 152.0, "A DEFENDANT PLEADS · DECEMBER 1946" + WIF)],
 "bench20": [("S20", 8.0, 66.0, "THE JUDGES · " + D9), ("S20", 144.0, 170.0, "THE JUDGES · " + D9)],
 "dock20":  [("S20", 72.0, 140.0, "THE DOCK · " + D9)] + rng("S20", 174.0, 340.0, "THE DOCK · " + D9, 24),
 "tay":     [("S20", 428.0, 460.0, "TELFORD TAYLOR OPENS THE CASE · " + D9), ("S20", 468.0, 552.0, "TELFORD TAYLOR · " + D9),
             ("S20", 558.0, 636.0, "TELFORD TAYLOR · " + D9)],
 "tay12":   [("S12", 24.0, 120.0, "TELFORD TAYLOR, CHIEF OF COUNSEL · DOCTORS' TRIAL, 1946")],
 "wide12":  [("S12", 126.0, 156.0, "THE COURTROOM · DOCTORS' TRIAL, 1946"), ("S12", 162.0, 192.0, "THE BENCH · DOCTORS' TRIAL, 1946")],
 "dock12":  rng("S12", 198.0, 294.0, "THE DOCK · DOCTORS' TRIAL, 1946", 24) + [("S12", 300.0, 330.0, "A RECESS · DOCTORS' TRIAL, 1946")],
 "pros10":  [("S12", 424.0, 466.0, "THE PROSECUTION PRESENTS ITS CASE · 10 DECEMBER 1946")],
 "wit":     [("S06", 36.0, 88.0, "A POLISH WITNESS ON THE STAND · " + D20), ("S06", 144.0, 172.0, "A POLISH WITNESS ON THE STAND · " + D20)],
 "point":   [("S06", 174.0, 202.0, "A WITNESS POINTS AT THE DOCK · " + D20)],
 "wide06":  [("S06", 0.5, 26.0, "THE COURTROOM · " + D20), ("S06", 90.0, 118.0, "THE COURTROOM · " + D20), ("S06", 204.0, 218.0, "THE COURTROOM · " + D20),
             ("S06", 414.0, 450.0, "THE COURTROOM · " + D20)],
 "dock06":  [("S06", 124.0, 142.0, "THE DOCK · " + D20)],
 "wit2":    [("S05", 84.0, 114.0, "A POLISH WITNESS AND DR. LEO ALEXANDER · DECEMBER 1946"), ("S05", 300.0, 330.0, "A POLISH WITNESS AND DR. LEO ALEXANDER · DECEMBER 1946"),
             ("S05", 444.0, 478.0, "A POLISH WITNESS AND DR. LEO ALEXANDER · DECEMBER 1946")],
 "wide05":  [("S05", 156.0, 192.0, "THE COURTROOM · DECEMBER 1946")],
 "dock05":  [("S05", 192.0, 228.0, "THE DOCK · DECEMBER 1946")],
 "alexF":   [("S06", 222.0, 249.0, "DR. LEO ALEXANDER AND A POLISH WITNESS · " + D20)],
 "geb":     [("S13", 42.0, 88.0, "KARL GEBHARDT ON THE WITNESS STAND · 5 MARCH 1947"), ("S13", 228.0, 312.0, "KARL GEBHARDT ON THE WITNESS STAND · 5 MARCH 1947"),
             ("S13", 372.0, 420.0, "KARL GEBHARDT ON THE WITNESS STAND · 5 MARCH 1947")],
 "gebw":    [("S13", 12.0, 40.0, "KARL GEBHARDT ON THE WITNESS STAND · 5 MARCH 1947"), ("S13", 90.0, 130.0, "KARL GEBHARDT ON THE WITNESS STAND · 5 MARCH 1947"),
             ("S13", 192.0, 222.0, "THE COURTROOM · 5 MARCH 1947"), ("S13", 330.0, 350.0, "THE COURTROOM · 5 MARCH 1947")],
 "dock19":  [("S16", 0.5, 80.0, "THE DOCK · " + J19), ("S16", 140.0, 250.0, "THE DOCK · " + J19)],
 "def19":   [("S16", 324.0, 420.0, "DEFENCE COUNSEL · " + J19), ("S16", 438.0, 590.0, "THE END OF THE DAY'S SESSION · " + J19)],
 "beig":    [("S81", 6.0, 58.0, "WILHELM BEIGLBÖCK HEARS HIS SENTENCE · " + A20)],
 "sent":    rng("S232", 6.0, 630.0, "A DEFENDANT HEARS HIS SENTENCE · " + A20, 18),
 "bench81": [("S81", 210.0, 222.0, "THE JUDGES · " + A20), ("S81", 300.0, 316.0, "THE JUDGES · " + A20)],
 "wide81":  [("S81", 226.0, 240.0, "THE COURTROOM · " + A20), ("S81", 258.0, 300.0, "THE COURTROOM AFTER THE SENTENCES · " + A20)],
 "rav":     [("S07", 12.0, 58.0, "THE RAVENSBRÜCK TRIAL, HAMBURG · 1947" + WIF)],
 # --- places and years
 "nur":     [("EN", 100.2, 111, "NUREMBERG · NOVEMBER 1945"), ("EN", 117.5, 128.5, "NUREMBERG · NOVEMBER 1945"), ("EN", 22.3, 27.7, "NUREMBERG · NOVEMBER 1945")],
 "palace":  [("PJ", 300, 316, "US GUARDS AT THE PALACE OF JUSTICE · 1946"), ("PJ", 420, 470, "US GUARDS AT THE PALACE OF JUSTICE · 1946")],
 "lan":     [("LAN", 6.0, 46.0, "LANDSBERG PRISON, BAVARIA · 1945"), ("LAN", 112.0, 133.0, "LANDSBERG PRISON, BAVARIA · 1945")],
 "mcc":     [("W215", 24.0, 74.0, "THE AMERICAN HIGH COMMISSIONER IN WEST GERMANY · 1949" + WIF)],
 "wg":      rng("W215", 88.0, 250.0, "WEST GERMANY REBUILDS · 1949" + WIF, 14),
 "town":    [("BRE", 24.0, 34.5, "A NORTHERN GERMAN TOWN: BREMERHAVEN · 1951")] + rng("BRE", 96.0, 136.0, "A NORTHERN GERMAN TOWN: BREMERHAVEN · 1951", 10)
            + rng("BRE", 150.0, 262.0, "A NORTHERN GERMAN TOWN: BREMERHAVEN · 1951", 10),
 "g59":     [("G59", 30.0, 48.0, "WEST GERMANY · 1959 (US ARMY FILM)")],
}
NA = "US Army Signal Corps photograph, USHMM / US National Archives (public domain)"
SC = "US Army Signal Corps film (frame), USHMM / NARA"
PHOTO = {  # key -> (file, cap, orig, sub)
 "psent": (PH + "pa1040824.jpg", "HERTA OBERHEUSER HEARS HER SENTENCE", "Nuremberg, 20 August 1947", NA),
 "pwit":  (PH + "pa1040819.jpg", "POLISH SURVIVORS ARRIVE IN NUREMBERG", "15 December 1946", NA),
 "pkar":  (PH + "pa1040822.jpg", "WŁADYSŁAWA KAROLEWSKA ON THE WITNESS STAND", "Nuremberg, December 1946", NA),
 "palex": (PH + "pa1040817.jpg", "DR. LEO ALEXANDER AND MARIA BROEL-PLATER", "Nuremberg, December 1946", NA),
 "pjud":  (PH + "pa12476.jpg", "THE JUDGES OF MILITARY TRIBUNAL I", "Nuremberg, 1946", NA),
 "pmp":   (PH + "pa1040807.jpg", "US MILITARY POLICE IN THE COURTROOM", "Nuremberg, 1946-47", NA),
 "s95":   (ST + "os_95.png", "HERTA OBERHEUSER", "Nuremberg, 8 April 1947", SC),
 "s300":  (ST + "os_300.png", "HERTA OBERHEUSER", "Nuremberg, 8 April 1947", SC),
 "s350":  (ST + "os_350.png", "HERTA OBERHEUSER", "Nuremberg, 8 April 1947", SC),
 "s75":   (ST + "os_75.png", "HERTA OBERHEUSER", "Nuremberg, 8 April 1947", SC),
 "s108":  (ST + "o81_108.png", "HERTA OBERHEUSER", "Nuremberg, 20 August 1947", SC),
}
LIMIT = {}

def F(pool, tag=None, w=1.0): return {"f": pool, "tag": tag, "w": w}
def Ph(k, closeup=False, cap=True, w=1.0): return {"p": k, "closeup": closeup, "cap": cap, "w": w}
def S(t, w=0.8): return {"type": "say", "params": {"t": t}, "w": w}
def N(n, s, w=1.0): return {"type": "num", "params": {"n": n, "s": s}, "w": w}
def Q(text, who, w=1.0): return {"type": "quote", "params": {"text": text, "who": who}, "w": w}
TAY = "Telford Taylor, opening statement, 9 December 1946"
DZ = "Jadwiga Dzido, testimony, Nuremberg, December 1946"
JUD = "Judgment of Military Tribunal I, 20 August 1947"
KAR = "Władysława Karolewska, testimony, December 1946"
CODE = "The Nuremberg Code, in the judgment of 20 August 1947"
PRO = "Prosecution's case, Trials of War Criminals, Vol. I"
JTA = "as reported by the Jewish Telegraphic Agency"

PLAN = {
 0: [F("o81", w=0.8), F("town", w=0.8), F("ostand", w=0.8), F("town", w=0.8), F("o81", w=0.8), F("ostand", w=0.8)],
 1: [F("ostandW"), F("town"), F("ostand"), F("town")],
 2: [F("ostand"), F("town"), F("ostandW")],
 3: [F("wide06"), F("wit"), F("point")],
 4: [F("nur"), F("wif"), F("bench20"), F("arrd")],
 5: [F("arr"), F("arr"), F("dock20"), F("ostand")],
 6: [F("arrw"), N("85", "WITNESSES"), F("wif"), N("~1,500", "DOCUMENTS"), F("tay")],
 7: [F("tay"), Q("...consisted chiefly of utter neglect.", TAY), F("dock20")],
 8: [F("tay12"), Q("These experiments were senseless, sadistic, and utterly savage.", TAY)],
 9: [F("ostand"), S("RAVENSBRÜCK · HOHENLYCHEN"), F("dock12")],
 10: [F("ostandW"), S("COLOGNE 1911 · BONN 1937"), S("NAZI PARTY · AUGUST 1937"), Ph("s95", closeup=True)],
 11: [S("RAVENSBRÜCK · DECEMBER 1940"), F("ostand"), N("29", "YEARS OLD")],
 12: [F("wit"), S("JADWIGA DZIDO · PHARMACY STUDENT, WARSAW"), F("wide06"), Q("Never.", DZ + ", asked if a German court had ever tried her"), F("wit")],
 13: [F("wit"), Q("...nothing but numbers, that we had to forget that we were human beings.", DZ)],
 14: [S("PRAGUE · MAY 1942"), F("geb"), S("4 JUNE 1942: HEYDRICH DIES OF INFECTION")],
 15: [F("gebw"), S("TEST THE DRUGS ON PRISONERS")],
 16: [F("geb"), S("SULFANILAMIDES"), F("gebw")],
 17: [S("29 AUGUST 1942"), N("36", "WOMEN · 3 GROUPS OF 12")],
 18: [S("22 NOVEMBER 1942"), F("wit"), S("EXECUTION? TRANSPORT? OPERATION?")],
 19: [Q("Dr. Oberheuser appeared and told me to undress and examined me.", DZ), F("ostand")],
 20: [F("wit"), Q("Yes... Very much.", DZ)],
 21: [F("ostand"), S("SELECTED · EXAMINED · PREPARED · ASSISTED"), F("ostandW")],
 22: [Q("...deliberately neglecting the patients so that the wounds which had been given the subjects would reach the maximum degree of infection.", JUD, w=1.6), Ph("s300", closeup=True)],
 23: [Ph("pkar"), F("wide06"), F("dock06")],
 24: [Q("Being unable to walk, we had to hop on one leg.", KAR), F("ostand"), S("NO CHANGE OF DRESSING THAT DAY")],
 25: [S("\"THE RABBITS\""), N("74", "POLISH WOMEN · 1 GERMAN · 1 UKRAINIAN"), F("pros10"), S("NONE OF THEM VOLUNTEERED")],
 26: [Ph("palex"), Q("At night we were all alone without any care. I heard only the screaming of my fellow prisoners...", "Maria Broel-Plater, testimony, December 1946", w=1.5)],
 27: [F("ostandW"), S("NO MEDICINE · NO MORPHINE"), F("dock12")],
 28: [S("WERONIKA KRASKA · KAZIMIERA KUROWSKA, 23"), S("ANIELA LEFANOWICZ · ZOFIA KIECOL"), S("ALFREDA PRUS, 21")],
 29: [F("wit2"), S("MARIA KUŚMIERCZUK"), S("OCTOBER 1942 → JUNE 1944"), F("wide05")],
 30: [F("pros10"), Q("...an immediate amputation would have saved her life.", "Sofia Maczka, X-ray technician, testimony (as summarised by the prosecution)")],
 31: [N("6", "SURVIVORS SHOT LATER")],
 32: [S("BONE · MUSCLE · NERVE"), F("dock20"), S("KRYSTINA DABSKA")],
 33: [F("ostand"), Q("That is just what we want to check.", "Herta Oberheuser, as recalled by Sofia Maczka")],
 34: [S("BERLIN · MAY 1943"), N("75", "EXPERIMENTED ON · 3 DEAD"), F("gebw")],
 35: [F("arrd"), S("NO OBJECTION")],
 36: [S("RESULTS NOT ADOPTED"), F("wide12"), S("\"ENTIRELY UNNECESSARY\"")],
 37: [S("AUGUST 1943 · THE WOMEN REFUSE"), F("wit"), Q("Death is victory. You must suffer for it and you will never get out of the camp.", "Dorothea Binz, camp guard, as recalled by " + DZ.split(",")[0], w=1.4)],
 38: [F("ostand"), S("HOHENLYCHEN · JUNE 1943"), F("ostandW")],
 39: [F("rav"), F("rav"), S("HANGED · 2 MAY 1947")],
 40: [F("palace"), Ph("pwit")],
 41: [F("wide06"), F("wit"), F("wide06")],
 42: [F("point")],
 43: [F("dock05"), Q("And who is that, Witness? — Dr. Oberheuser.", "Trial transcript, 20 December 1946"), F("dock06"), S("\"THE RECORD WILL SO SHOW\"")],
 44: [F("wit"), Q("She was not bad.", DZ), F("ostand")],
 45: [F("alexF"), Ph("palex", closeup=True), F("alexF")],
 46: [F("wide05"), S("PHOTOGRAPHS OF THE SCARS · ENTERED AS EVIDENCE"), F("dock06")],
 47: [F("wide12"), F("ostandW")],
 48: [F("town"), S("STOCKSEE · SCHLESWIG-HOLSTEIN"), F("town")],
 49: [F("wg"), S("1957: A COURT THROWS OUT THE CASE"), F("town")],
 50: [F("ostandW"), F("ostand")],
 51: [F("ostandW"), Q("I have myself dispensed five or six injections.", "Herta Oberheuser, sworn statement (quoted by Mitscherlich)"), F("ostand")],
 52: [F("ostand"), S("\"NEIN.\""), F("ostandW")],
 53: [Ph("s350", closeup=True), Q("...medical help for suffering patients in their death agony.", "Herta Oberheuser, 8 April 1947 (our translation)")],
 54: [F("ostand"), S("A MEDAL?")],
 55: [F("geb"), F("gebw"), Q("...more or less volunteers, condemned persons.", "Karl Gebhardt, testimony"), F("geb")],
 56: [F("geb"), S("NO TRIAL · NO CONSENT"), F("dock12")],
 57: [F("gebw"), N("3 × 12", "WOMEN IN THE FIRST OPERATIONS"), F("geb")],
 58: [Ph("s75", closeup=True), S("\"THE POLISH UNDERGROUND\""), F("dock19")],
 59: [S("19 JULY 1947 · DAY 139"), F("dock19"), F("dock19")],
 60: [F("bench81"), Q("The voluntary consent of the human subject is absolutely essential.", CODE, w=1.3), F("def19"),
      Q("It is a personal duty and responsibility...", CODE), S("THE NUREMBERG CODE")],
 61: [N("16", "GUILTY · 7 SENTENCED TO DEATH"), F("wide81")],
 62: [Q("...was thoroughly aware of the nature and purpose of the experiments.", JUD), Ph("s108", closeup=True), Q("...personally committed atrocities...", JUD)],
 63: [F("sent"), F("sent")],
 64: [F("sent"), F("beig"), F("beig")],
 65: [Ph("psent"), N("20", "YEARS")],
 66: [N("5", "YEARS SERVED")],
 67: [F("lan"), F("lan"), S("2 JUNE 1948: SEVEN HANGED")],
 68: [F("lan"), F("wg"), F("wg")],
 69: [F("mcc"), S("A PETITION FOR CLEMENCY"), F("wg")],
 70: [S("JANUARY 1951: CUT TO 10 YEARS"), F("wg"), S("APRIL 1952: RELEASED")],
 71: [F("town"), F("town"), S("A FAMILY DOCTOR"), F("town")],
 72: [F("dock20"), S("FRITZ FISCHER: LIFE → 15 YEARS → FREE, 1954"), F("wg"), S("BOEHRINGER, INGELHEIM")],
 73: [F("town"), S("1957: LICENCE CASE THROWN OUT"), F("town")],
 74: [F("g59"), Q("...a cynical affront to the ideals of the practice of medicine.", "Dr. Eric Townsend, British Medical Association, July 1958 (" + JTA + ")"), F("town")],
 75: [S("KIEL · 6 AUGUST 1958"), F("ostand"), S("\"THREE MERCY KILLINGS\"")],
 76: [F("wg"), S("CAMP SURVIVORS DEMONSTRATE")],
 77: [S("13 AUGUST 1958: LICENCE REVOKED")],
 78: [Ph("pwit", closeup=True), N("35", "WOMEN BROUGHT TO THE US · DECEMBER 1958")],
 79: [S("BRITAIN'S PROTEST?"), F("ostandW"), S("A SURVIVOR WHO RECOGNISED HER?")],
 80: [F("arrw"), F("dock19")],
 81: [S("DECEMBER 1960"), F("g59"), S("LICENCE STAYS REVOKED")],
 82: [Q("...unequivocally determined to express opposition to the medical experimentations undertaken during the Nazi regime.", "West German Medical Association, December 1960 (" + JTA + ")", w=1.5), F("wg")],
 83: [N("13", "YEARS AFTER THE JUDGMENT"), Q("...avoid all unnecessary physical and mental suffering and injury.", CODE + ", point 4"), F("bench81")],
 84: [S("THREE \"MERCY\" KILLINGS"), F("ostandW"), S("NO RECORD OF A TRIAL FOUND")],
 85: [S("20 DECEMBER 1960"), F("town")],
 86: [S("JULY 1961"), S("SHE GIVES UP THE TITLE \"DOCTOR\"")],
 87: [F("town"), S("DIED 24 JANUARY 1978 · LINZ AM RHEIN")],
 88: [F("wit2"), F("wide05")],
 89: [F("wit2"), S("JADWIGA DZIDO · DIED WARSAW, DECEMBER 1985")],
 90: [Ph("pkar", closeup=True), F("dock05")],
 91: [N("20 → 10 → 5", "YEARS"), F("town"), S("LICENCE REVOKED · 1958")],
 92: [F("ostandW"), S("\"LILAC GIRLS\""), F("dock12")],
 93: [S("WAS THAT JUSTICE?"), Ph("psent", closeup=True), F("town"), S("WHAT WOULD YOU HAVE DONE?")],
 94: [F("wit2"), F("point"), Q("Dr. Oberheuser.", "Jadwiga Dzido, 20 December 1946"), F("o81")],
}
FALLBACK = {"ostand": ["ostandW"], "ostandW": ["ostand"], "o81": ["ostand"], "arr": ["arrd"], "arrd": ["dock20", "dock12"], "arrw": ["wide12"],
            "wif": ["arrw"], "wifd": ["dock20"], "bench20": ["wide12"], "dock20": ["dock12", "arrd"], "tay": ["tay12"], "tay12": ["tay"],
            "wide12": ["arrw"], "dock12": ["dock20", "dock19"], "pros10": ["wide12"], "wit": ["wit2", "wide06"], "wit2": ["wit"], "wide05": ["wide06"], "dock05": ["dock06"], "point": ["wit"], "wide06": ["arrw"],
            "dock06": ["dock20"], "alexF": ["wit"], "geb": ["gebw"], "gebw": ["geb"], "dock19": ["dock12"], "def19": ["dock19"],
            "beig": ["sent"], "sent": ["dock19"], "bench81": ["bench20"], "wide81": ["arrw"], "rav": ["wg"], "nur": ["palace"],
            "palace": ["nur"], "lan": ["wg"], "mcc": ["wg"], "wg": ["town"], "town": ["wg"], "g59": ["wg"]}
SYNC = {"7s0": ("S20", 350.9, "TELFORD TAYLOR, CHIEF OF COUNSEL · " + D9 + " (ORIGINAL SOUND)"),
        "51s0": ("S15", 29.5, "HERTA OBERHEUSER IS CROSS-EXAMINED · " + A8 + " (ORIGINAL SOUND)"),
        "53s0": ("S15", 100.9, "HERTA OBERHEUSER IS CROSS-EXAMINED · " + A8 + " (ORIGINAL SOUND)"),
        "54s0": ("S15", 186.4, "HERTA OBERHEUSER IS CROSS-EXAMINED · " + A8 + " (ORIGINAL SOUND)"),
        "59s0": ("S16", 262.4, "HERTA OBERHEUSER'S FINAL STATEMENT · " + J19 + " (ORIGINAL SOUND)"),
        "64s0": ("S81", 70.8, "HERTA OBERHEUSER IS SENTENCED · " + A20 + " (ORIGINAL SOUND)")}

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
MAXU = {"ostand": 9, "ostandW": 6, "wit": 7, "wide06": 6, "town": 4, "geb": 5, "gebw": 5, "tay": 4, "dock20": 4, "o81": 3, "point": 3, "alexF": 2}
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
    out = f"media/clips/ob_{name}_{hk}.mp4"; p = f"{ENG}/{out}"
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
    out = f"media/photos/ob_{name}.jpg"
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

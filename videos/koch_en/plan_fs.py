# How Nazi Killer Ilse Koch Shockingly Got Her Life Sentence Cut: full-screen footage timeline (Remotion "Main", fullscreen style).
# Film: US Army Signal Corps films of the Buchenwald trial at Dachau, April 1947 (USHMM copies of NARA RG-60.2911, 60.2912),
# Welt im Film nos. 112 and 117 (US/UK military government newsreel, NARA 111-ADC, USHMM RG-60.3628), Thomas Dodd at the IMT,
# 13 Dec 1945 (RG-60.2421), German civilians at Buchenwald, 16 Apr 1945 (RG-60.0861), Buchenwald and Dachau, April 1945
# (RG-60.0840), the War Crimes Branch at Dachau, Nov 1945 (RG-60.2791), the Allied Control Council, Dec 1945 (RG-60.2797),
# Landsberg prison (111-ADC-4196a), Welt im Film 215 (1949), Bremerhaven (111-ADC-9013); all public domain.
# Photos: US Army Signal Corps photographs, Buchenwald trial 1947 (USHMM, courtesy of NARA College Park, public domain).
# No graphic material: the skin, head and body shots in RG-60.0840, 60.0861, 60.2797 and Welt im Film 112 (3:28-3:34) are never used.
# Her name only goes on film or photos that show her.
# usage: cd videos/koch_en && python3 plan_fs.py [--dry]
import json, os, subprocess, re, sys, collections
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
ENG = "/home/user/Bukky-1/engine/public"
R, PH, O = "/home/user/footage/koch/raw/", "/home/user/footage/koch/photos/", "/home/user/footage/ober/raw/"
SRC = dict(T12=R + "FV2367_RG602912.mp4", T11=R + "FV2367_RG602911.mp4", WIF=R + "FV2531_RG603628.mp4", DOD=R + "FV2277_RG602421.mp4",
           ACC=R + "FV2341_RG602797.mp4", WEI=R + "FV0833_RG600861.mp4", BUC=R + "FV0827_RG600840.mp4", DWB=R + "FV2340_RG602791.mp4",
           LAN=O + "ADC4196a.mp4", W215=O + "WIF215.mp4", BRE=O + "ADC9013.mp4", G59=O + "LC44442.mp4",
           EN="/home/user/footage/eich/raw/1945-11-29_Nuremberg_War_Crimes_Trials_Open.mp4", PJ="/home/user/footage/hoess/raw/C5913.mp4",
           S41=R + "FV0841_RG602019.mp4", C1=R + "FV0001_RG600003.mp4", B64=R + "FV2264_RG602393.mp4", D96=R + "FV0896_RG602336.mp4", I32=R + "FV0832_RG600858.mp4")
CROPB = {k: 0.1 for k in ("T12", "T11", "WIF", "DOD", "ACC", "WEI", "BUC", "DWB", "S41", "C1", "B64", "D96", "I32")}
AP, AU, WT = "DACHAU, APRIL 1947", "DACHAU, 14 AUGUST 1947", " (WELT IM FILM)"
def rng(src, a, b, tag, step=None):
    if not step: return [(src, a, b, tag)]
    out, t = [], a
    while t < b - 3: out.append((src, t, min(b, t + step), tag)); t += step
    return out
P = {
 # QC 1 Jan 2027: starts moved past reel slates/intertitles and away from graphic shots (WIF 207.7-214.2 shrunken head + tattooed skin;
 # BUC 64-68.4 and 200-205.8 bodies / ash; C1 550-558 exhibit table; B64 144-145.4 bodies). I32 also has in-shot slates at
 # 3-6, 188-190, 305-311, 360-368, 415-420, 499.6-503.5, 587.5-590; BRE 212-214 is black; W215 fades out after ~246.2.
 # --- Ilse Koch herself
 "kdock":  [("T12", 456.0, 478.5, "ILSE KOCH PLEADS NOT GUILTY · " + AP), ("T11", 383.5, 400.5, "ILSE KOCH IN THE DOCK · " + AP)],
 "ksent":  [("WIF", 50.6, 57.7, "ILSE KOCH HEARS HER SENTENCE · " + AU + WT)],
 "kstand": [("WIF", 195.8, 199.9, "ILSE KOCH ON THE WITNESS STAND · DACHAU, 1947" + WT), ("WIF", 228.6, 235.8, "ILSE KOCH IS CROSS-EXAMINED · DACHAU, 1947" + WT),
            ("WIF", 214.3, 216.7, "ILSE KOCH ON THE WITNESS STAND · DACHAU, 1947" + WT)],
 # --- the Dachau courtroom
 "open":   [("T12", 1.5, 57.5, "SPECTATORS ARRIVE · THE BUCHENWALD TRIAL OPENS, " + AP), ("T12", 84.0, 117.5, "THE COURTROOM · " + AP)],
 "oath":   [("T12", 124.0, 167.5, "THE COURT IS SWORN IN · " + AP)],
 "bench":  [("T12", 210.0, 233.5, "THE AMERICAN JUDGES · " + AP), ("T12", 324.0, 341.5, "THE AMERICAN JUDGES · " + AP)],
 "deft":   [("T12", 58.0, 80.0, "DEFENCE COUNSEL · " + AP), ("T12", 168.0, 209.5, "THE DEFENCE TABLES · " + AP), ("T12", 366.0, 383.5, "AN AMERICAN DEFENCE COUNSEL · " + AP)],
 "dock":   [("T12", 276.0, 289.5, "A DEFENDANT · " + AP), ("T12", 300.0, 321.5, "THE DOCK · " + AP), ("T12", 342.0, 359.5, "A DEFENDANT · " + AP),
            ("T11", 276.0, 299.5, "THE DEFENDANTS · " + AP), ("T11", 336.0, 372.0, "THE DEFENDANTS · " + AP)],
 "plead":  [("T12", 384.0, 419.5, "THE DEFENDANTS PLEAD · " + AP), ("T12", 480.0, 521.5, "THE DEFENDANTS PLEAD · " + AP)],
 "hide":   [("T12", 421.0, 450.5, "A DEFENDANT HIDES HIS FACE · " + AP)],
 "cwide":  [("T12", 522.0, 579.5, "THE COURTROOM · " + AP), ("T11", 216.0, 251.5, "THE COURTROOM · " + AP), ("T12", 240.0, 269.5, "THE COURTROOM · " + AP)],
 "cext":   [("T11", 187.3, 209.5, "THE DACHAU COURTHOUSE · " + AP)],
 "sentw":  [("WIF", 10.0, 19.1, "THE DACHAU COURTHOUSE · 14 AUGUST 1947" + WT), ("WIF", 31.5, 50.4, "THE SENTENCES ARE READ · " + AU + WT),
            ("WIF", 68.3, 72.0, "THE JUDGES · " + AU + WT)],
 "wald":   [("WIF", 28.7, 31.3, "JOSIAS, PRINCE OF WALDECK, HEARS HIS SENTENCE · " + AU + WT)],
 "xw":     [("WIF", 185.2, 195.6, "THE BUCHENWALD TRIAL · DACHAU, 1947" + WT), ("WIF", 200.0, 204.6, "THE BUCHENWALD TRIAL · DACHAU, 1947" + WT)],
 "denson": [("WIF", 206.4, 207.6, "WILLIAM DENSON, CHIEF PROSECUTOR · DACHAU, 1947" + WT)],
 "map":    [("WIF", 237.8, 246.4, "A MAP OF BUCHENWALD IN THE DACHAU COURTROOM · 1947" + WT)],
 "dwb":    [("DWB", 409.1, 431.5, "THE WAR CRIMES BRANCH, DACHAU · NOVEMBER 1945"), ("DWB", 432.0, 528.0, "SS PRISONERS ARRIVE FOR TRIAL · DACHAU, NOVEMBER 1945")],
 # --- Nuremberg
 "dodd":   [("DOD", 1.75, 87.5, "THE NUREMBERG TRIAL · 13 DECEMBER 1945"), ("DOD", 108.5, 150.5, "THE NUREMBERG TRIAL · 13 DECEMBER 1945"),
            ("DOD", 207.0, 262.0, "THE NUREMBERG TRIAL · 13 DECEMBER 1945"), ("DOD", 300.0, 338.0, "THE NUREMBERG TRIAL · 13 DECEMBER 1945")],
 "ddock":  [("DOD", 341.0, 362.0, "THE DEFENDANTS AT NUREMBERG · 13 DECEMBER 1945")],
 "nur":    [("EN", 100.2, 111, "NUREMBERG · NOVEMBER 1945"), ("EN", 117.5, 128.5, "NUREMBERG · NOVEMBER 1945"), ("EN", 22.3, 27.7, "NUREMBERG · NOVEMBER 1945")],
 "palace": [("PJ", 300, 316, "US GUARDS AT THE PALACE OF JUSTICE · 1946"), ("PJ", 420, 470, "US GUARDS AT THE PALACE OF JUSTICE · 1946")],
 # --- Buchenwald, April 1945
 "gate":   [("BUC", 8.6, 17.0, "BUCHENWALD · APRIL 1945"), ("BUC", 17.5, 24.0, "THE CAMP GATE: \"JEDEM DAS SEINE\" · BUCHENWALD, APRIL 1945")],
 "surv":   [("BUC", 30.0, 45.5, "SURVIVORS · BUCHENWALD, APRIL 1945"), ("I32", 7.5, 70.0, "SURVIVORS · BUCHENWALD, 26 APRIL 1945"), ("C1", 174.0, 330.0, "SURVIVORS · BUCHENWALD, 16 APRIL 1945"),
            ("I32", 84.0, 120.0, "SURVIVORS · BUCHENWALD, 26 APRIL 1945"), ("BUC", 68.5, 95.5, "SURVIVORS · BUCHENWALD, APRIL 1945"), ("I32", 132.0, 240.0, "SURVIVORS · BUCHENWALD, 26 APRIL 1945"),
            ("I32", 246.0, 450.0, "SURVIVORS · BUCHENWALD, 26 APRIL 1945"), ("I32", 492.0, 650.0, "SURVIVORS · BUCHENWALD, 26 APRIL 1945"), ("B64", 234.0, 262.0, "YOUNG SURVIVORS · BUCHENWALD, APRIL 1945")],
 "camp":   [("B64", 60.0, 100.0, "THE ROLL-CALL SQUARE · BUCHENWALD, APRIL 1945"), ("B64", 294.0, 305.5, "A WATCHTOWER · BUCHENWALD, APRIL 1945"),
            ("C1", 6.8, 46.0, "THE ROLL-CALL SQUARE · BUCHENWALD, 16 APRIL 1945"), ("C1", 354.0, 390.0, "BUCHENWALD · BUCHENWALD, 16 APRIL 1945"), ("B64", 0.5, 40.0, "SURVIVORS LEAVE FOR HOME · BUCHENWALD, APRIL 1945")],
 "memo":   [("B64", 145.5, 162.0, "THE PRISONERS' MEMORIAL TO 51,000 DEAD · BUCHENWALD, APRIL 1945"), ("I32", 474.0, 486.0, "THE PRISONERS' MEMORIAL · BUCHENWALD, 26 APRIL 1945")],
 "lamp":   [("C1", 456.0, 503.0, "A LAMPSHADE ON THE EXHIBIT TABLE · BUCHENWALD, 16 APRIL 1945")],
 "sen":    [("S41", 2.4, 58.0, "US SENATORS AND CONGRESSMEN AT BUCHENWALD · 24 APRIL 1945"), ("S41", 120.0, 240.0, "THE CONGRESSIONAL GROUP · WEIMAR, 24 APRIL 1945")],
 "bunker": [("D96", 0.5, 35.5, "THE PRISON FOR DEFENDANTS · DACHAU, MAY 1946"), ("D96", 42.0, 58.0, "PRISONERS IN THE YARD · DACHAU, MAY 1946"),
            ("D96", 66.0, 110.0, "THE CELL BLOCK · DACHAU, MAY 1946"), ("D96", 150.7, 158.3, "THE CELL BLOCK · DACHAU, MAY 1946")],
 "wei":    [("WEI", 73.8, 113.5, "WEIMAR CIVILIANS MARCHED TO BUCHENWALD · 16 APRIL 1945"), ("WEI", 120.0, 197.5, "WEIMAR CIVILIANS AT BUCHENWALD · 16 APRIL 1945"),
            ("WEI", 342.5, 401.5, "WEIMAR CIVILIANS LEAVE BUCHENWALD · 16 APRIL 1945")],
 "weif":   [("C1", 558.2, 830.0, "WEIMAR CIVILIANS · BUCHENWALD, 16 APRIL 1945"), ("C1", 918.0, 1010.0, "WEIMAR CIVILIANS · BUCHENWALD, 16 APRIL 1945"), ("C1", 396.0, 450.0, "WEIMAR CIVILIANS LINE UP · BUCHENWALD, 16 APRIL 1945"), ("WEI", 206.3, 263.5, "WEIMAR CIVILIANS AT BUCHENWALD · 16 APRIL 1945"), ("BUC", 206.0, 250.0, "GERMAN CIVILIANS AT BUCHENWALD · APRIL 1945"),
            ("BUC", 300.0, 318.0, "GERMAN CIVILIANS AT BUCHENWALD · APRIL 1945")],
 "dachau": [("BUC", 379.1, 419.5, "DACHAU · APRIL 1945"), ("BUC", 438.0, 455.5, "DACHAU SURVIVORS · APRIL 1945")],
 # --- occupation and after
 "acc":    [("ACC", 6.0, 58.0, "THE ALLIED CONTROL COUNCIL, BERLIN · DECEMBER 1945"), ("ACC", 72.0, 118.0, "THE ALLIED CONTROL COUNCIL, BERLIN · DECEMBER 1945"),
            ("ACC", 126.0, 178.0, "THE ALLIED CONTROL COUNCIL, BERLIN · DECEMBER 1945")],
 "sign":   [("ACC", 246.0, 322.0, "OCCUPATION OFFICIALS SIGN · BERLIN, DECEMBER 1945")],
 "lan":    [("LAN", 6.0, 46.0, "LANDSBERG PRISON, BAVARIA · 1945"), ("LAN", 112.0, 133.0, "LANDSBERG PRISON, BAVARIA · 1945")],
 "wg":     rng("W215", 88.0, 250.0, "WEST GERMANY · 1949" + WT, 14),
 "town":   [("BRE", 24.0, 34.5, "A WEST GERMAN TOWN · 1951")] + rng("BRE", 96.0, 136.0, "A WEST GERMAN TOWN · 1951", 10)
           + rng("BRE", 150.0, 262.0, "A WEST GERMAN TOWN · 1951", 10),
 "g59":    [("G59", 33.9, 48.0, "WEST GERMANY · 1959 (US ARMY FILM)")],
}
NA = "US Army Signal Corps photograph, USHMM, courtesy of NARA College Park (public domain)"
PHOTO = {  # key -> (file, cap, orig, sub)
 "pmap":  (PH + "pa1040520.jpg", "ILSE KOCH POINTS OUT PLACES ON A MAP OF BUCHENWALD", "Dachau, 1947", NA),
 "pwalk": (PH + "pa1040528.jpg", "ILSE KOCH WALKS TO THE STAND", "Dachau, 1947", NA),
 "ptest": (PH + "pa1040530.jpg", "ILSE KOCH TESTIFIES", "Dachau, 1947", NA),
 "pface": (PH + "pa1040532.jpg", "ILSE KOCH LEAVES THE COURTROOM", "Dachau, 1947", NA),
 "p31":   (PH + "pa1040539.jpg", "THE 31 BUCHENWALD DEFENDANTS ON THE DAY OF SENTENCING", "Dachau, August 1947", NA),
 "pber":  (PH + "pa1040548.jpg", "A FORMER PRISONER TESTIFIES: KARL BERTHOLD", "Dachau, 1947", NA),
 "pdit":  (PH + "pa1040587.jpg", "WITNESS HORST DITTRICH WITH A DIAGRAM OF THE CAMP STABLE", "Dachau, 1947", NA),
}
LIMIT = {"pface": 5, "ptest": 4, "pwalk": 3, "pmap": 2}

def F(pool, tag=None, w=1.0): return {"f": pool, "tag": tag, "w": w}
def Ph(k, closeup=False, cap=True, w=1.0): return {"p": k, "closeup": closeup, "cap": cap, "w": w}
def S(t, w=0.8): return {"type": "say", "params": {"t": t}, "w": w}
def N(n, s, w=1.0): return {"type": "num", "params": {"n": n, "s": s}, "w": w}
def Q(text, who, w=1.0): return {"type": "quote", "params": {"text": text, "who": who}, "w": w}
JTA = " (as reported by the Jewish Telegraphic Agency)"
BR = "The Buchenwald Report, 1945"
SEN = "Senate investigations subcommittee report, 27 December 1948"
PLAN = {
 0: [F("ksent", w=0.6), F("sign", w=0.6), F("kdock", w=0.6), F("acc", w=0.6), F("ksent", w=0.6), F("sign", w=0.6)],
 1: [F("kdock", w=0.6), F("kstand", w=0.6), F("sentw", w=0.6), F("kstand", w=0.6), Ph("pface", closeup=True, w=0.8)],
 2: [F("acc"), F("surv"), F("cwide"), F("kstand")],
 3: [F("bench"), F("sentw"), F("denson", w=0.7), F("xw")],
 4: [F("deft"), Q("I am completely responsible and I stand on my conscience and before my God.", "Lt. Col. Cleo E. Straight, review board, September 1948" + JTA, w=1.5), F("cwide")],
 5: [F("surv"), F("weif"), F("deft"), F("bench")],
 6: [F("cext"), F("open"), F("dock"), F("plead"), Q("...a creature from some other tortured world.", "William Denson, chief prosecutor, 1947")],
 7: [Ph("ptest"), F("dock"), N("53,000", "DEAD IN BUCHENWALD (NEWSREEL FIGURE)"), F("cwide")],
 8: [F("sentw"), F("sentw"), F("bench")],
 9: [F("wald"), Ph("p31"), F("ksent"), F("sentw")],
 10: [Ph("pface", closeup=True), F("kdock"), S("NAZI PARTY · MAY 1932"), Q("...to serve the party with all my strength.", "Ilse Köhler's party oath, 1932 (Tomaz Jardim, The Ilse Koch Trial)")],
 11: [F("kstand"), S("KARL OTTO KOCH · SS"), F("dwb"), F("dwb")],
 12: [S("25 MAY 1937 · SACHSENHAUSEN"), F("plead"), S("MIDNIGHT · TORCHES · 50+ SS MEN"), F("dock")],
 13: [F("kdock"), S("NO OFFICIAL POST"), Ph("ptest", closeup=True), F("surv")],
 14: [F("wei"), F("wei"), F("camp"), F("map")],
 15: [F("camp"), F("wei"), F("surv"), F("surv")],
 16: [F("surv"), F("gate"), Q("...the wife of the mass murderer Koch and four other SS officers' wives stood at the barbed wire fence and stared lewdly at the naked prisoners.", "Fritz Männchen, survivor, in " + BR, w=1.8), F("surv")],
 17: [F("camp"), S("\"BATHS IN MADEIRA WINE\""), F("surv"), F("surv")],
 18: [F("map"), N("250,000+", "REICHSMARKS · A RIDING HALL"), F("surv")],
 19: [F("surv"), S("NO SALUTE → FLOGGED"), F("weif")],
 20: [F("kstand"), F("gate"), S("DR. ERICH WAGNER · A DISSERTATION ON TATTOOS"), F("surv")],
 21: [F("surv"), F("camp"), F("surv"), F("camp")],
 22: [F("surv"), S("A LAMP · A HANDBAG · LAMPSHADES?"), F("kdock"), F("surv")],
 23: [F("dwb"), F("wald", tag="JOSIAS, PRINCE OF WALDECK · " + AU + WT), F("dock"), F("dwb")],
 24: [F("camp"), S("WALTER KRÄMER · KARL PEIX"), F("surv"), F("dachau"), S("MAJDANEK · 1942"), F("dwb")],
 25: [F("dwb"), S("24 AUGUST 1943: BOTH ARRESTED"), F("kdock")],
 26: [F("acc"), N("200,000+", "RM · KARL"), N("25,000+", "RM · ILSE"), F("dwb")],
 27: [F("sentw"), S("KARL: DEATH · ILSE: ACQUITTED"), F("kstand")],
 28: [F("camp"), S("5 APRIL 1945"), F("memo"), F("town")],
 29: [F("camp"), F("surv"), Ph("pface")],
 30: [F("surv"), F("surv"), F("gate", tag="THE CAMP GATE: \"JEDEM DAS SEINE\" (TO EACH HIS OWN) · BUCHENWALD, APRIL 1945"), F("wei"), F("wei"), F("weif")],
 31: [F("weif"), F("lamp"), F("weif"), Q("...all three specimens are tattooed human skin.", "US Army 7th Medical Laboratory, 25 May 1945", w=1.3)],
 32: [F("sen"), F("sen"), Q("A lampshade was found - and this I saw - made from tattooed human skin.", "Georges Vanier, Canadian ambassador to France, April 1945", w=1.4), F("weif")],
 33: [F("weif"), S("WERE THEY HERS?", w=1.0)],
 34: [F("town"), F("bunker"), F("bunker")],
 35: [F("nur"), F("palace"), F("dodd"), F("dodd")],
 36: [F("dodd"), F("ddock"), Q("...turned over to SS Standartenfuehrer Koch's wife, who had them fashioned into lamp shades and other ornamental household articles.", "Statement of Andreas Pfaffenberger, read at the IMT, 13 December 1945", w=1.8), F("dodd"), F("palace"), F("dodd")],
 37: [Q("We do not wish to dwell on this pathological phase of the Nazi culture...", "Thomas Dodd, IMT, 13 December 1945", w=1.3), F("dodd"), F("ddock")],
 38: [F("dodd"), F("palace"), Q("...it is too easy to draw false conclusions.", "Defence counsel Dr. Kurt Kauffmann, IMT, 14 December 1945", w=1.3), F("ddock"), F("dodd"), S("SHE HAD BEEN ACQUITTED"), F("nur")],
 39: [F("dodd"), F("ddock"), Q("During the period when the camp was commanded by Koch, people who had particularly artistic tattoo marks were killed.", "Victor Dupont, IMT, 28 January 1946", w=1.6), F("dodd")],
 40: [F("dodd"), F("palace"), Q("I was not a witness of the Koch affair.", "Alfred Balachowsky, IMT, 29 January 1946"), F("nur")],
 41: [F("lamp"), F("dodd"), S("EYEWITNESSES IN COURT: NONE", w=1.0)],
 42: [F("dachau"), F("cext"), F("open"), F("oath")],
 43: [F("hide"), F("dock"), F("plead")],
 44: [F("dock"), F("plead"), F("wald", tag="JOSIAS, PRINCE OF WALDECK · " + AU + WT), F("dock")],
 45: [F("open"), F("cwide"), Ph("pber"), F("oath"), Ph("pdit"), F("cwide")],
 46: [F("denson"), F("xw"), S("LAMPSHADE · BRIEFCASE · GLOVES · BOOK COVER"), F("xw")],
 47: [F("surv"), F("cwide"), F("oath")],
 48: [Ph("pwalk"), Ph("pmap"), F("map")],
 49: [F("xw"), Ph("ptest"), F("oath")],
 50: [Ph("pwalk", closeup=True), F("dock"), S("NO RANK · NO POST · NO ORDERS"), F("plead")],
 51: [F("dock"), F("sentw"), F("dock"), F("bench")],
 52: [Ph("p31"), N("1,323", "TRIED AT DACHAU · 1,112 CONVICTED"), F("cwide"), F("dachau"), F("bunker")],
 53: [F("lan"), F("bunker"), S("OCTOBER 1947 · A SON: UWE"), F("lan"), F("bunker")],
 54: [F("deft"), F("bench"), F("cwide")],
 55: [F("deft"), Q("In spite of the extravagant statements made in the newspapers, the record contains little convincing evidence against the accused.", "Review by Harold Kuhn and Richard Schneider, 1948", w=1.6), Q("...the record is especially silent.", "The same review, on the tattooed skin")],
 56: [Ph("pmap", closeup=True), F("cwide"), F("deft")],
 57: [F("bench"), F("deft"), F("acc")],
 58: [Q("I can't see anything on which we honestly can hold the accused.", "Col. J. L. Harbaugh, Judge Advocate, European Command", w=1.4), F("acc"), N("4", "YEARS")],
 59: [F("acc"), F("acc"), F("sign"), F("sign"), F("acc")],
 60: [F("sign"), N("LIFE → 4", "YEARS"), F("acc")],
 61: [F("acc"), Q("There is no convincing evidence that she selected inmates for extermination in order to secure tattooed skin or that she possessed any articles made of human skin.", "Gen. Lucius D. Clay, September 1948" + JTA, w=2.0)],
 62: [Q("I hold no sympathy for Ilse Koch.", "Gen. Lucius D. Clay"), F("surv"), F("acc"), F("camp")],
 63: [F("acc"), Q("...absolutely proven...", "Gen. Lucius D. Clay, years later, on goat skin (his claim)"), F("lamp"), F("weif"), F("acc"), Q("I suppose I received more abuse for that than for anything else I did in Germany.", "Gen. Lucius D. Clay", w=1.4)],
 64: [Ph("ptest", closeup=True), F("sen"), F("surv"), F("weif")],
 65: [F("surv"), F("camp"), Q("...incomprehensible.", "Peter Zenkl, former vice-premier of Czechoslovakia, 1 October 1948" + JTA), F("weif")],
 66: [F("sen"), Q("The Committee feels that Congress and the people are entitled to an explanation...", "Sen. Homer Ferguson, September 1948" + JTA, w=1.5)],
 67: [F("sen"), Q("...a vicious sadist who has killed many prisoners and used human skin to make gloves and lampshades...", "Sen. Homer Ferguson" + JTA, w=1.6)],
 68: [F("bench"), Q("Nor could the accused be tried again for the same offense...", "Kenneth Royall, Secretary of the Army" + JTA), F("cwide"), Q("...the available evidence would justify no other charges.", "Kenneth Royall" + JTA), F("cwide")],
 69: [F("dachau"), F("cwide"), Q("...virtually impossible...", "Clay's war crimes staff, Frankfurt" + JTA)],
 70: [F("dodd"), F("ddock"), F("dodd")],
 71: [F("lan"), F("bunker"), F("lan")],
 72: [F("sen"), F("dodd"), F("palace"), F("deft"), F("nur"), F("sen")],
 73: [F("sen"), S("TRUMAN: \"KNEW NOTHING OF THE MATTER\""), F("cwide")],
 74: [F("deft"), Q("...made a grave mistake...", SEN), Q("...no persuasive mitigating evidence in the record to justify any reduction of sentence.", SEN, w=1.5)],
 75: [Q("...an isolated blemish on the vigilance and certainty...", SEN), F("cwide"), S("\"JURIDICAL FINALITY\""), F("wg")],
 76: [F("wg"), Q("Nothing so quickly arouses the public to the belief of possible impropriety as concealment.", SEN, w=1.6)],
 77: [F("plead"), F("lan"), F("dock"), F("wald", tag="JOSIAS, PRINCE OF WALDECK · " + AU + WT), F("lan")],
 78: [Ph("pwalk"), F("dock")],
 79: [F("lan"), F("bunker"), S("RELEASED · RE-ARRESTED"), F("town")],
 80: [F("wg"), F("wg"), F("wg"), F("wg")],
 81: [F("town"), N("45", "MURDERS · 135 MORE AS ACCOMPLICE"), F("town")],
 82: [F("town"), F("wg"), F("town"), N("~250", "WITNESSES HEARD"), F("wg")],
 83: [F("town"), Q("...to prepare sections of human skin for a lampshade to be given by Koch to her husband.", "Josef Ackermann, testimony, Augsburg 1950" + JTA, w=1.6), F("wg"), F("town")],
 84: [F("town"), F("wg"), Q("I never saw anything at Buchenwald which might have been against humanity... I was too busy raising my two children.", "Ilse Koch, Augsburg 1950" + JTA, w=2.0), F("town")],
 85: [F("wg"), S("15 JANUARY 1951")],
 86: [F("town"), S("LAMPSHADES: CHARGE DROPPED", w=1.0)],
 87: [F("wg"), S("1 MURDER · 1 ATTEMPT · 7 × BODILY HARM"), N("LIFE", "+ LOSS OF CIVIL RIGHTS")],
 88: [F("town"), Q("...consciously suppressed any feeling of compassion and pity she had as a woman.", "Augsburg court, judgment, 15 January 1951", w=1.5)],
 89: [F("g59"), F("wg"), Q("...public opinion wouldn't have any understanding that such an exponent of National Socialism's violent rule... should be released by an act of mercy.", "Bavarian Minister of Justice, 1965 (quoted by Tomaz Jardim)", w=1.8)],
 90: [F("g59"), F("town"), F("wg"), F("town")],
 91: [F("bunker"), F("lan"), N("20+", "YEARS BEHIND BARS")],
 92: [F("town"), Q("There is no other way. Death for me is a release.", "Ilse Koch, last note to her son Uwe", w=1.5), F("wg"), F("town"), Ph("pface", closeup=True)],
 93: [F("surv"), F("memo"), F("deft")],
 94: [F("lamp"), F("surv"), F("dock")],
 95: [F("camp"), N("3", "TRIALS · 2 LIFE SENTENCES"), F("wei")],
 96: [F("weif"), F("surv"), F("memo")],
 97: [S("WAS THAT JUSTICE?"), Ph("pface", closeup=True, cap=False)],
}
FALLBACK = {"kdock": ["kstand"], "kstand": ["kdock"], "ksent": ["kdock"], "open": ["cwide"], "oath": ["cwide"], "bench": ["cwide"], "deft": ["cwide"],
            "dock": ["plead"], "plead": ["dock"], "hide": ["dock"], "cwide": ["open"], "cext": ["dwb"], "sentw": ["cwide"], "wald": ["dock"],
            "xw": ["cwide"], "denson": ["xw"], "map": ["xw"], "dwb": ["cext"], "dodd": ["ddock"], "ddock": ["dodd"], "nur": ["palace"],
            "palace": ["nur"], "gate": ["camp"], "surv": ["camp", "weif"], "wei": ["weif"], "weif": ["wei"], "dachau": ["dwb"], "acc": ["sign"],
            "sign": ["acc"], "lan": ["bunker"], "bunker": ["lan"], "camp": ["gate", "surv"], "memo": ["camp"], "lamp": ["weif"], "sen": ["acc"], "wg": ["town"], "town": ["wg"], "g59": ["wg"]}
SYNC = {"8s0": ("WIF", 19.3, "THE BUCHENWALD VERDICT · " + AU + WT + " (ORIGINAL SOUND)"),
        "8s1": ("WIF", 57.9, "ILSE KOCH IS SENTENCED · " + AU + WT + " (ORIGINAL SOUND)"),
        "36s0": ("DOD", 152.6, "THOMAS DODD READS THE STATEMENT · NUREMBERG, 13 DECEMBER 1945 (ORIGINAL SOUND)"),
        "49s0": ("WIF", 218.3, "ILSE KOCH IS CROSS-EXAMINED · DACHAU, 1947" + WT + " (ORIGINAL SOUND)")}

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
MAXU = {"kdock": 8, "kstand": 8, "ksent": 5, "lamp": 4, "sen": 5, "camp": 5, "bunker": 5, "memo": 3, "surv": 6, "gate": 6, "weif": 6, "wei": 6, "dodd": 6, "dock": 5, "cwide": 5, "acc": 5, "town": 4, "lan": 4, "wald": 4, "xw": 4, "sentw": 4, "deft": 4, "denson": 2}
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
    out = f"media/clips/ko_{name}_{hk}.mp4"; p = f"{ENG}/{out}"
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
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{t:.3f}", "-t", f"{use:.3f}", "-i", src, "-an", "-vf", ",".join(vf),
                        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", p], check=True)
    w, h = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", p]).decode().strip().split(","))
    return out, round(w / h, 3)

def photo(name, path):
    out = f"media/photos/ko_{name}.jpg"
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

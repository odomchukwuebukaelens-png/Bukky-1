# Maria Mandl, the last 33 days: full-screen footage timeline (Remotion "Main", fullscreen style).
# Film: US Government works / NARA CC0 only (Welt im Film no. 137 is held by NARA as 111-ADC-10089, CC0).
# Generic period film always carries an honest tag (what the film really shows, where and when); a named person's
# name is only put on film or photos that really show that person. Nothing graphic: Landsberg gallows footage
# (111-ADC-6009 after 270 s) and bodies in the Auschwitz film are never used.
# usage: python3 videos/mandl_en/plan_fs.py [--dry]
import json, os, subprocess, re, sys, collections
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
ENG = "/home/user/Bukky-1/engine/public"
M = "/home/user/footage/mandl/"; E = "/home/user/footage/eich/"
G, EG, PH = M + "gen/", E + "gen/", M + "photos/"
SRC = dict(W=G + "gov.archives.arc.23851.mpeg", B=G + "111-adc-6009.mp4", BT=G + "111-adc-6491.mp4", MED=G + "111-adc-6563.mp4",
           K=G + "gov.archives.arc.1703685.mpeg", UN=G + "gov.archives.arc.39154.mpeg",
           A=EG + "111-adc-8556.mp4", DM=EG + "111-of-19.mp4", NS=EG + "gov.archives.arc.36068.mpeg", POW=EG + "111-adc-4604.mp4", SE=G + "111-adc-7351.mp4", LB=G + "111-adc-4196.mp4", NV=G + "1946-10-08_21_Nazi_Chiefs_Guilty.mpeg",
           V45=EG + "111-adc-5442.mp4", V47=EG + "111-adc-6539.mp4", RV=EG + "111-adc-1758.mp4", HIG=EG + "HERE_IS_GERMANY.mp4")
KR = "AUSCHWITZ TRIAL · KRAKÓW, 1947"
AU = "AUSCHWITZ-BIRKENAU · JANUARY 1945 (SOVIET FILM)"
P = {
 # --- the Kraków trial itself (Welt im Film no. 137; shots outside the two original-sound clips) ---
 "k_court":  [("W", 463.0, 465.2, "THE TRIBUNAL · " + KR)],
 "k_pros":   [("W", 465.4, 469.0, "IN THE COURTROOM · " + KR)],
 "k_tables": [("W", 469.2, 472.6, "INTERPRETERS' HEADPHONES · " + KR), ("W", 472.8, 476.3, "THE COURTROOM · " + KR)],
 "k_acc":    [("W", 486.8, 490.6, "THE ACCUSED · " + KR), ("W", 490.8, 494.0, "THE ACCUSED · " + KR)],
 "k_judges": [("W", 494.1, 497.9, "THE JUDGES · " + KR)],
 "k_public": [("W", 498.0, 500.6, "THE PUBLIC · " + KR)],
 # --- other courts (generic: tagged with the real court) ---
 "nur46":    [("W", 35.2, 49.8, "THE NUREMBERG TRIAL · 1946"), ("W", 60.2, 77.8, "THE NUREMBERG TRIAL · 1946"), ("W", 79.0, 96.0, "THE NUREMBERG TRIAL · 1946")],
 "maut":     [("W", 105.2, 118.0, "MAUTHAUSEN CAMP STAFF ON TRIAL · DACHAU, 1946"), ("W", 119.0, 140.0, "MAUTHAUSEN CAMP STAFF ON TRIAL · DACHAU, 1946")],
 "nurcell":  [("W", 380.0, 397.0, "THE PRISON AT NUREMBERG · 1945"), ("W", 408.6, 415.5, "CELL DOORS · NUREMBERG PRISON, 1945")],
 "medj":     [("MED", 34.0, 60.0, "JUDGES READ THEIR JUDGMENT · NUREMBERG, AUGUST 1947"), ("MED", 114.0, 150.0, "A JUDGE READS THE JUDGMENT · NUREMBERG, 1947"),
              ("MED", 198.0, 250.0, "JUDGES READ THEIR JUDGMENT · NUREMBERG, 1947"), ("MED", 262.0, 320.0, "A JUDGE READS THE JUDGMENT · NUREMBERG, 1947")],
 "usct":     [("BT", 14.0, 30.0, "A US MILITARY COURT · DACHAU, 1947"), ("BT", 84.0, 100.0, "THE PUBLIC AT A WAR CRIMES TRIAL · DACHAU, 1947"),
              ("BT", 132.0, 160.0, "A US MILITARY COURT · DACHAU, 1947"), ("BT", 180.0, 200.0, "DEFENCE COUNSEL · DACHAU, 1947"),
              ("BT", 395.0, 440.0, "DEFENDANTS IN A WAR CRIMES TRIAL · DACHAU, 1947"), ("BT", 504.0, 560.0, "A US MILITARY COURT · DACHAU, 1947")],
 "rav":      [("RV", 322.0, 334.0, "THE RAVENSBRÜCK TRIAL VERDICT · HAMBURG, 1947"), ("RV", 334.2, 347.5, "WOMEN IN THE DOCK · RAVENSBRÜCK TRIAL, HAMBURG, 1947"),
              ("RV", 373.0, 386.0, "THE RAVENSBRÜCK TRIAL VERDICT · HAMBURG, 1947"), ("RV", 386.2, 400.0, "THE RAVENSBRÜCK TRIAL VERDICT · HAMBURG, 1947")],
 "hadamar":  [("RV", 72.0, 86.0, "THE HADAMAR TRIAL · FRANKFURT, 1947"), ("RV", 86.2, 100.0, "THE HADAMAR TRIAL · FRANKFURT, 1947"), ("RV", 100.2, 116.0, "THE HADAMAR TRIAL · FRANKFURT, 1947")],
 # --- prison (Dachau SS bunker, used by the US Army as a prison, May 1946) ---
 "p_ext":    [("B", 18.5, 35.0, "A PRISON BLOCK · DACHAU, 1946")],
 "p_yard":   [("B", 36.0, 58.0, "PRISONERS IN THE YARD · DACHAU, 1946"), ("B", 58.2, 76.0, "PRISONERS IN THE YARD · DACHAU, 1946")],
 "p_women":  [("B", 77.0, 89.0, "WOMEN PRISONERS · DACHAU, 1946")],
 "p_corr":   [("B", 89.5, 100.0, "A PRISON CORRIDOR · DACHAU, 1946"), ("B", 100.2, 118.0, "A PRISON CORRIDOR · DACHAU, 1946")],
 "p_door":   [("B", 118.5, 132.0, "A CELL DOOR · DACHAU, 1946"), ("B", 132.2, 146.0, "THROUGH THE SPY-HOLE · DACHAU, 1946"),
              ("B", 160.0, 175.0, "A CELL DOOR · DACHAU, 1946"), ("B", 176.0, 186.0, "A CELL · DACHAU, 1946")],
 "p_cell":   [("B", 146.2, 159.8, "A PRISONER IN HIS CELL · DACHAU, 1946"), ("B", 186.2, 200.0, "PRISONERS IN A CELL · DACHAU, 1946"),
              ("B", 214.0, 228.0, "A PRISONER · DACHAU, 1946"), ("B", 228.2, 239.0, "A PRISONER · DACHAU, 1946")],
 "lprison":  [("LB", 20.0, 34.0, "A PRISON · LANDSBERG, BAVARIA, 1945"), ("LB", 35.0, 47.5, "A PRISON · LANDSBERG, BAVARIA, 1945"),
              ("LB", 48.0, 62.0, "PRISON WINDOWS · LANDSBERG, 1945"), ("LB", 125.5, 138.0, "A PRISON · LANDSBERG, 1945"), ("LB", 138.2, 149.5, "A PRISON · LANDSBERG, 1945")],
 "lcell":    [("LB", 85.0, 98.0, "A CELL · LANDSBERG PRISON, 1945")],
 # --- other trials' sentencing (generic, tagged) ---
 "sent48":   [("SE", 24.0, 60.0, "DEFENDANTS IN THE DOCK · NUREMBERG, 1948"), ("SE", 66.0, 118.0, "DEFENDANTS IN THE DOCK · NUREMBERG, 1948"),
              ("SE", 124.0, 180.0, "DEFENDANTS IN THE DOCK · NUREMBERG, 1948"), ("SE", 186.0, 250.0, "DEFENDANTS IN THE DOCK · NUREMBERG, 1948"),
              ("SE", 256.0, 318.0, "DEFENDANTS IN THE DOCK · NUREMBERG, 1948")],
 "nv46":     [("NV", 64.0, 82.0, "THE NUREMBERG VERDICT · OCTOBER 1946"), ("NV", 84.0, 100.0, "THE NUREMBERG VERDICT · OCTOBER 1946"),
              ("NV", 102.0, 128.0, "THE NUREMBERG VERDICT · OCTOBER 1946"), ("NV", 158.0, 180.0, "THE JUDGES · NUREMBERG, OCTOBER 1946"),
              ("NV", 198.0, 236.0, "THE NUREMBERG VERDICT · OCTOBER 1946")],
 # --- Kraków / Poland (a 1960s US government film; always tagged as 1960s) ---
 "altar":    [("K", 200.0, 214.0, "THE ALTAR OF ST MARY'S BASILICA · KRAKÓW, 1960s"), ("K", 214.2, 232.0, "THE ALTAR OF ST MARY'S BASILICA · KRAKÓW, 1960s")],
 "candles":  [("K", 6.0, 22.0, "CANDLES ON GRAVES · POLAND, 1960s"), ("K", 30.0, 38.0, "A CANDLE ON A GRAVE · POLAND, 1960s"), ("K", 48.0, 60.0, "CANDLES ON GRAVES · POLAND, 1960s")],
 "nightchurch": [("K", 76.0, 86.0, "A CHURCH AT NIGHT · POLAND, 1960s"), ("K", 186.0, 196.0, "A CHURCH WINDOW · POLAND, 1960s")],
 "plwomen":  [("K", 262.0, 276.0, "POLISH WOMEN · 1960s")],
 "plfield":  [("K", 278.0, 292.0, "THE POLISH COUNTRYSIDE · 1960s")],
 "trees":    [("K", 164.0, 180.0, "BARE TREES · POLAND, 1960s")],
 "plfaces":  [("K", 318.0, 332.0, "POLAND · 1960s"), ("K", 332.2, 346.0, "POLAND · 1960s")],
 "wreath":   [("K", 526.0, 542.0, "A COMMEMORATION · POLAND, 1960s")],
 # --- winter 1945, Warsaw (US Office of War Information, United News, January 1945) ---
 "winter":   [("UN", 42.0, 56.0, "WINTER · EUROPE, JANUARY 1945"), ("UN", 60.0, 76.0, "WINTER · EUROPE, JANUARY 1945"), ("UN", 150.0, 170.0, "WINTER · EUROPE, JANUARY 1945"), ("UN", 76.0, 95.0, "WINTER · EUROPE, JANUARY 1945"), ("UN", 178.0, 190.0, "WINTER · EUROPE, JANUARY 1945"), ("UN", 96.0, 106.0, "WINTER · EUROPE, JANUARY 1945"), ("UN", 106.2, 118.0, "WINTER · EUROPE, JANUARY 1945"),
              ("UN", 120.0, 132.0, "WINTER · EUROPE, JANUARY 1945"), ("UN", 132.2, 144.0, "WINTER · EUROPE, JANUARY 1945")],
 "warsaw45": [("UN", 288.0, 300.0, "WARSAW IN RUINS · JANUARY 1945"), ("UN", 300.2, 312.0, "WARSAW · JANUARY 1945")],
 "poland39": [("NS", 1650, 1674, "GERMANY INVADES POLAND · SEPTEMBER 1939"), ("NS", 1572, 1583, "POLISH CIVILIANS · 1939")],
 # --- Austria / Germany ---
 "vienna":   [("V47", 112, 124, "AUSTRIA · VIENNA, 1947"), ("V45", 8, 28, "AUSTRIA · VIENNA, 1945"), ("V47", 128, 140, "AUSTRIA · VIENNA, 1947"),
              ("V45", 132, 142, "AUSTRIA · VIENNA, 1945")],
 "bavaria":  [("POW", 27.6, 48, "US TROOPS IN THE AMERICAN ZONE · 1945"), ("POW", 335, 356, "GERMAN PRISONERS IN A US ARMY STOCKADE · AUSTRIA, 1945")],
 "land":     [("HIG", 20, 30, "THE GERMAN COUNTRYSIDE · 1940s")],
 # --- Auschwitz-Birkenau at liberation (never presented as anything else) ---
 "campA":    [("A", 92, 110, "AUSCHWITZ I · JANUARY 1945 (SOVIET FILM)"), ("A", 500, 540, "BIRKENAU · JANUARY 1945 (SOVIET FILM)")],
 "fenceA":   [("A", 44, 62, AU), ("A", 80, 90, AU), ("A", 156, 175, AU), ("A", 200, 215, AU), ("A", 223, 231, AU), ("A", 500, 510, AU)],
 "aerialA":  [("A", 112, 130, AU), ("A", 130.2, 140, AU)],
 "barracks": [("A", 140.2, 155, "BIRKENAU · JANUARY 1945 (SOVIET FILM)")],
 "womenA":   [("A", 232, 260, "WOMEN PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 176, 191, "WOMEN IN A BARRACK · BIRKENAU, JANUARY 1945"),
              ("A", 363, 375, "WOMEN PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 376, 408, "WOMEN PRISONERS · AUSCHWITZ, JANUARY 1945"),
              ("A", 409, 419, "WOMEN PRISONERS · AUSCHWITZ, JANUARY 1945")],
 "crowdA":   [("A", 288, 315, "PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 63, 79, "PRISONERS · AUSCHWITZ, JANUARY 1945"),
              ("A", 420, 438, "PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 546, 556, "CHILDREN · AUSCHWITZ, JANUARY 1945")],
 "gateA":    [("A", 192, 198.5, "AUSCHWITZ I · JANUARY 1945 (SOVIET FILM)")],
}

PD = "PD-Poland · Wikimedia Commons"
PHOTO = {  # key -> (file, cap, orig, sub)
 "arrest45": ("arrest45.jpg", "MARIA MANDL", "Photographed after her arrest by the US Army, 1945", "US Army photograph (PD)"),
 "trial1": ("trial1.jpg", "MARIA MANDL", "Auschwitz trial, Kraków, 24 November 1947", "IPN archive · " + PD),
 "trial2": ("trial2.jpg", "MARIA MANDL", "Auschwitz trial, Kraków, November 1947", "IPN archive · " + PD),
 "frontrow": ("frontrow.jpg", "THE FRONT ROW", "Liebehenschel, Mandl, Grabner · Kraków, November 1947", PD),
 "seated": ("seated.jpg", "MARIA MANDL LISTENING", "Supreme National Tribunal, Kraków, 1947", PD),
 "book46": ("book46.jpg", "HER ENTRY IN A PRISON REGISTER", "5 November 1946", "Document (PD)"),
 "sep44": ("sep44.png", "MARIA MANDL AMONG SS OFFICERS", "Auschwitz area, 1 September 1944", "USHMM · " + PD),
 "bierut47": ("bierut47.png", "BOLESŁAW BIERUT", "President of Poland, 1947", "Polish National Archives · " + PD),
 "brandl": ("brandl.jpg", "THERESE BRANDL", "SS guard, Ravensbrück and Auschwitz", PD),
 "women_sel": ("women_sel.jpg", "WOMEN SELECTED FOR LABOUR", "Birkenau, 1944", "Auschwitz Album · USHMM (PD)"),
 "album_womenkids": ("album_womenkids.jpg", "WOMEN AND CHILDREN ON THE PLATFORM", "Birkenau, May 1944", "Auschwitz Album · Yad Vashem (PD)"),
}
PHX = {"women_sel": E + "photos/", "album_womenkids": E + "photos/"}

def F(pool, tag=None, w=1.0): return {"f": pool, "tag": tag, "w": w}
def Ph(k, closeup=False, cap=True, w=1.0): return {"p": k, "closeup": closeup, "cap": cap, "w": w}
def S(t, w=1.0): return {"type": "say", "params": {"t": t}, "w": w}
def T(a, b, w=1.0): return {"type": "title", "params": {"a": a, "b": b}, "w": w}
def N(n, s, w=1.0): return {"type": "num", "params": {"n": n, "s": s}, "w": w}
def Q(text, who, w=1.0): return {"type": "quote", "params": {"text": text, "who": who}, "w": w}
INT = "Mandl, interrogation, Kraków, May 1947"
EK = "Echo Krakowa, 24 December 1947"
SURV = "testimony, Polish investigation, 1947"
RA = "Stanisława Rachwałowa, \"Meeting with Maria Mandel\""

PLAN = {
 0: [F("vienna"), Ph("arrest45", closeup=True, cap=False), F("vienna")],
 1: [Ph("trial1", cap=False), F("womenA"), F("campA")],
 2: [F("p_corr"), N("33", "DAYS"), F("p_door"), F("altar")],
 3: [F("p_ext"), S("THIS EXECUTION WAS NEVER FILMED"), F("nurcell")],
 4: [F("k_public", w=0.6), F("nv46"), F("usct")],
 5: [F("winter"), S("DAY 1 · 22 DECEMBER 1947"), F("k_court", w=0.6)],
 6: [F("k_tables", w=0.5), F("usct"), F("k_pros", w=0.5), F("hadamar"), F("nur46")],
 7: [F("k_judges", w=0.6), F("medj"), F("usct")],
 8: [Ph("frontrow"), F("k_acc"), Ph("frontrow", closeup=True, cap=False)],
 9: [Ph("seated"), F("womenA"), F("campA")],
 10: [F("bavaria"), Ph("arrest45"), F("bavaria")],
 11: [F("barracks"), Q("I feel guilty that I took part in everything that happened in the concentration camp for women at Auschwitz.", INT, w=1.4)],
 12: [F("fenceA"), Q("During the period when the crematoria were working, I was never on the grounds of any crematorium.", INT, w=1.4)],
 13: [F("p_cell"), F("p_door")],
 14: [Q("I did not kill anyone. I always tried to ease the fate of the prisoners.", "Mandl, letter to the prosecutor, 13 June 1947", w=1.4), Ph("trial2", closeup=True, cap=False)],
 15: [F("medj"), F("k_acc")],
 16: [F("rav"), Q("The accused stand upright, their faces frozen in expectation, betraying an insane nervous tension.", EK, w=1.3)],
 17: [Ph("trial1", closeup=True, cap=False), Q("The woman who condemned prisoners to death with one wave of her hand now cannot calm her racing breath.", EK, w=1.5)],
 18: [F("medj"), F("nv46")],
 19: [N("23", "DEATH SENTENCES"), F("sent48"), F("usct")],
 20: [Ph("seated", closeup=True, cap=False), Ph("brandl"), F("rav")],
 21: [F("p_corr"), S("NO APPEAL · ONLY THE PRESIDENT"), F("p_door")],
 22: [Ph("bierut47"), F("warsaw45"), F("warsaw45")],
 23: [F("winter"), S("\"NOT REVENGE, BUT JUSTICE\""), F("p_ext")],
 24: [S("DAY 3 · CHRISTMAS EVE 1947"), F("altar"), F("candles")],
 25: [F("nightchurch"), F("p_cell"), F("altar")],
 26: [F("p_cell"), F("womenA"), F("barracks")],
 27: [F("p_corr"), F("warsaw45"), F("p_door")],
 28: [F("poland39"), F("p_ext"), F("p_yard")],
 29: [F("womenA"), F("crowdA"), F("campA")],
 30: [F("fenceA"), Q("She beat her victims to death. 'Kill to death' was her favourite phrase, which she often repeated, and carried out.", "Anna Szyller, " + SURV, w=1.5)],
 31: [F("barracks"), Q("Such roll calls lasted two to three hours. Very often the women fainted, and some even died.", "Aglajda Brudkowska, " + SURV, w=1.4)],
 32: [F("aerialA"), Q("Women kneeling on gravel with bare knees, their arms stretched out, weighed down with bricks or stones.", "Zygmunt Janiak, " + SURV, w=1.4)],
 33: [F("womenA"), Q("She made the whole camp tremble, and in fact she ruled it.", "Luba Reiss, " + SURV, w=1.3)],
 34: [Ph("women_sel"), F("crowdA")],
 35: [Ph("sep44"), F("land", "THE COUNTRYSIDE · 1940s")],
 36: [F("vienna"), F("land", "THE COUNTRYSIDE · 1940s"), F("vienna")],
 37: [F("nightchurch"), Q("Both of them belonged to the Catholic Church. They were religious in a peasant way, and went to church on Sundays.", "Mandl, interrogation, 19 May 1947", w=1.5)],
 38: [F("candles"), F("altar"), F("womenA")],
 39: [F("p_door"), F("p_cell")],
 40: [Ph("brandl"), F("rav"), F("p_women")],
 41: [F("p_corr"), F("p_door"), F("p_cell"), F("nurcell")],
 42: [F("p_cell"), S("SHE PRAYED · SHE TAUGHT HERSELF POLISH"), F("p_door")],
 43: [F("womenA"), F("crowdA"), F("p_cell")],
 44: [F("p_door"), F("p_corr"), S("POLISH WILL COME BACK TWICE")],
 45: [F("p_corr"), F("womenA")],
 46: [F("plwomen"), F("poland39"), F("gateA")],
 47: [F("womenA"), Q("At the peak of her career, splendid, elegant, very pretty, driving a car or riding a fine horse.", RA, w=1.5)],
 48: [F("warsaw45"), F("winter"), F("plfield")],
 49: [F("lprison"), N("1947", "RACHWAŁOWA SENTENCED TO DEATH"), F("nurcell")],
 50: [F("lprison"), F("p_yard"), F("lcell")],
 51: [F("p_yard"), Q("In her eyes there was a kind of human sadness, and always an expression of astonishment.", RA, w=1.5)],
 52: [Ph("trial2"), F("p_cell"), F("p_yard")],
 53: [S("THE PRISON BATHHOUSE"), F("p_women")],
 54: [Q("Wet, humble, and streams of tears were flowing from her eyes... 'Ich bitte um Verzeihung.'", RA, w=1.6)],
 55: [F("plwomen"), F("p_cell")],
 56: [Ph("seated", closeup=True, cap=False), F("plwomen"), Ph("trial2", closeup=True, cap=False)],
 57: [F("plfaces"), S("ONE WITNESS · WRITTEN DOWN DECADES LATER"), F("trees")],
 58: [F("crowdA"), F("womenA"), F("candles")],
 59: [F("warsaw45"), Ph("bierut47", cap=False), F("medj")],
 60: [F("usct"), F("aerialA"), F("sent48")],
 61: [F("fenceA"), Q("Compared to this, Dante's Inferno seems almost a comedy.", "Kremer's diary, 2 September 1942", w=1.4)],
 62: [F("usct"), S("KREMER AND BREITWIESER: LIFE · BOTH FREED IN 1958"), F("sent48")],
 63: [F("medj"), F("sent48"), F("medj")],
 64: [F("lprison"), F("winter")],
 65: [F("k_acc"), F("maut"), F("rav")],
 66: [Ph("frontrow", cap=False), F("maut"), F("campA")],
 67: [F("aerialA"), F("sent48")],
 68: [F("lprison"), F("nv46")],
 69: [F("lcell"), S("10 JANUARY 1948 · HER 36TH BIRTHDAY"), F("winter")],
 70: [S("DAY 33 · 24 JANUARY 1948"), F("winter"), F("lprison")],
 71: [F("lprison"), F("winter")],
 72: [F("lprison"), N("7:32", "A.M., ACCORDING TO HER BIOGRAPHER"), F("trees")],
 73: [F("fenceA"), F("campA")],
 74: [F("lprison"), S("NO CAMERA"), F("winter")],
 75: [F("sent48"), N("3", "VERSIONS OF HER LAST WORDS")],
 76: [T("\"POLSKA ŻYJE\"", "\"POLAND LIVES\" · IN POLISH")],
 77: [F("sent48"), T("\"ES LEBE POLEN!\"", "SHOUTED WITH LIEBEHENSCHEL · IN GERMAN")],
 78: [T("\"LONG LIVE POLAND\"", "LANGUAGE NOT RECORDED")],
 79: [F("medj"), S("A RUMOUR AMONG POLISH PROSECUTORS"), F("nur46")],
 80: [F("sent48"), S("THE PROTOCOL IS SILENT")],
 81: [F("sent48"), F("trees"), F("winter")],
 82: [Ph("trial1", closeup=True, cap=False), F("womenA"), F("plwomen")],
 83: [Ph("bierut47", cap=False), F("warsaw45")],
 84: [F("plwomen"), F("altar")],
 85: [F("medj"), F("nv46")],
 86: [Ph("brandl", cap=False), F("winter"), F("trees")],
 87: [F("wreath"), F("candles")],
 88: [F("usct"), F("nv46"), F("medj")],
 89: [F("winter"), F("trees")],
 90: [F("warsaw45", "POLAND · JANUARY 1945"), F("medj", "A COURTROOM · NUREMBERG, 1947")],
 91: [F("winter"), S("SIX WEEKS")],
 92: [F("candles"), S("6 MARCH 1948 · AN UNMARKED SPOT"), F("trees")],
 93: [F("land", "THE COUNTRYSIDE · 1940s"), F("vienna")],
 94: [F("nightchurch"), F("wreath")],
 95: [F("campA"), S("A BODY WITHOUT A GRAVE · A NAME WITHOUT A BODY")],
 96: [F("plwomen"), F("hadamar")],
 97: [Ph("bierut47", cap=False), F("hadamar"), F("plfaces")],
 98: [F("plfaces"), N("10", "YEARS"), F("usct")],
 99: [F("hadamar"), F("candles")],
 100: [F("plfaces"), F("trees"), F("hadamar")],
 101: [F("vienna"), F("nv46"), F("usct")],
 102: [F("bavaria"), S("RIED IM INNKREIS · NOVEMBER 1975"), F("vienna")],
 103: [Ph("arrest45", cap=False), S("\"ADMITTED TO A CAMP IN 1939 — AND DIED THERE\"")],
 104: [F("womenA"), F("campA")],
 105: [F("medj"), N("42", "YEARS IN THE FILES"), F("bavaria")],
 106: [F("usct"), Q("The full file showed that the judge in 1975 should have reached a different conclusion.", "Franz Maier, president, regional court of Ried (ORF, 2017)", w=1.5)],
 107: [F("medj"), S("APRIL 2017 · CANCELLED, NOTHING IN ITS PLACE")],
 108: [F("nur46"), Q("Not a victim, but a perpetrator. Now it is official, too.", "The mayor of Münzkirchen (ORF, 2017)", w=1.5)],
 109: [Ph("trial1", cap=False), F("sent48"), F("nv46")],
 110: [F("usct"), N("69", "MORE YEARS OF PAPERWORK"), F("medj")],
 111: [Ph("album_womenkids"), F("crowdA"), F("womenA")],
 112: [T("\"POLSKA ŻYJE\"?", "WHICH VERSION DO YOU BELIEVE?"), F("crowdA")],
 113: [F("fenceA"), F("crowdA"), S("NEXT: HOW JOSEF MENGELE ESCAPED JUSTICE FOR 34 YEARS")],
}
FALLBACK = {"p_corr": ["p_door", "p_cell"], "p_door": ["p_cell", "p_corr"], "p_cell": ["p_door", "p_yard"], "p_yard": ["p_cell"],
            "p_ext": ["lprison", "nurcell"], "lprison": ["p_ext", "nurcell"], "lcell": ["p_cell"], "nurcell": ["p_ext"], "winter": ["land"], "womenA": ["crowdA"], "crowdA": ["womenA"],
            "fenceA": ["aerialA", "barracks"], "aerialA": ["fenceA"], "barracks": ["fenceA"], "usct": ["nur46", "medj"], "nur46": ["usct"],
            "medj": ["usct", "sent48"], "sent48": ["medj", "nv46"], "nv46": ["sent48", "nur46"], "plwomen": ["womenA"], "plfield": ["land"], "trees":    [("K", 164.0, 180.0, "BARE TREES · POLAND, 1960s")],
 "plfaces":  [("K", 318.0, 332.0, "POLAND · 1960s"), ("K", 332.2, 346.0, "POLAND · 1960s")],
 "wreath": ["candles"], "campA": ["fenceA"], "rav": ["sent48"], "hadamar": ["usct"], "trees": ["winter", "plfield"], "plfaces": ["plwomen", "crowdA"], "land": ["plfield", "vienna"], "k_acc": ["usct"], "candles": ["nightchurch"], "nightchurch": ["candles"], "vienna": ["land"],
            "warsaw45": ["poland39"], "poland39": ["warsaw45"], "maut": ["usct"], "p_women": ["p_cell"], "altar": ["nightchurch"]}
SYNC = {"6s0": ("W", 445.5, "WELT IM FILM NO. 137 · THE AUSCHWITZ TRIAL, KRAKÓW"),
        "18s0": ("W", 476.5, "WELT IM FILM NO. 137 · THE AUSCHWITZ TRIAL, KRAKÓW"),
        "41s0": ("W", 397.4, "THE PRISON AT NUREMBERG · WELT IM FILM, 1945"),
        "68s0": ("W", 18.75, "ROBERT H. JACKSON'S WORDS · WELT IM FILM, 1946")}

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
    out = f"media/clips/mn_{name}.mp4"; p = f"{ENG}/{out}"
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
    out = f"media/photos/mn_{name}.jpg"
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
            if not DRY: sc["media"], sc["aspect"] = photo(it["p"], PHX.get(it["p"], PH) + f)
            stat["photo"] += seg
        else:
            sc.update({k2: v for k2, v in json.loads(json.dumps(it)).items() if k2 != "w"}); stat["card"] += seg
        scenes.append(sc); t += seg

used_ranges.sort()
for x, y in zip(used_ranges, used_ranges[1:]):
    if x[0] == y[0] and y[1] < x[2] - 0.05: problems.append(("OVERLAP", x, y))
for p_, c in photo_uses.items():
    if c > 2: problems.append(("PHOTO USED", p_, c))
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

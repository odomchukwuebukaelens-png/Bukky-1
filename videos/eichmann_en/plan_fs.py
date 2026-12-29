# Eichmann: full-screen footage timeline (Remotion "Main", fullscreen style).
# Every film piece is public domain (US Government / CC0 / Universal Newsreel PD). Generic period film always
# carries an honest tag (what the film really shows, where and when), never a named person's name.
# usage: python3 videos/eichmann_en/plan_fs.py [--dry]
import json, os, subprocess, re, sys, collections
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
ENG = "/home/user/Bukky-1/engine/public"
E = "/home/user/footage/eich/"; G, R, PH = E + "gen/", E + "raw/", E + "photos/"
SRC = dict(T=R + "1961-04-13_Eichmann_trial.mp4", EN=R + "1945-11-29_Nuremberg_War_Crimes_Trials_Open.mp4",
           YJ=G + "111-OF-8.mp4", DM=G + "111-of-19.mp4", A=G + "111-adc-8556.mp4", RV=G + "111-adc-1758.mp4",
           V45=G + "111-adc-5442.mp4", V47=G + "111-adc-6539.mp4", AIR=G + "111-adc-6043.mp4",
           TLV=G + "1957-02-14_Tel_Aviv_Israel.mp4", HIG=G + "HERE_IS_GERMANY.mp4", NS=G + "gov.archives.arc.36068.mpeg",
           PR=G + "gov.fdr.44.mpeg", POW=G + "111-adc-4604.mp4", ARG1=G + "ARG1.mp4", ARG2=G + "ARG2.mp4")

TR = "JERUSALEM · APRIL 1961"
AUSCH = "AUSCHWITZ-BIRKENAU · JANUARY 1945 (SOVIET FILM)"
P = {
 # --- the 1961 trial newsreel (Universal Newsreel, 13 April 1961): single shots, each used once ---
 "t_ext":    [("T", 4.2, 8, "BEIT HA'AM, THE COURTHOUSE · " + TR)],
 "t_wide":   [("T", 8.2, 14, "THE COURTROOM · " + TR)],
 "t_booth":  [("T", 14.2, 18.0, "ADOLF EICHMANN IN THE GLASS BOOTH · " + TR)],
 "t_booth2": [("T", 18.2, 22, "ADOLF EICHMANN IN THE GLASS BOOTH · " + TR)],
 "t_conf":   [("T", 23.8, 28, "EICHMANN WITH HIS DEFENCE COUNSEL · " + TR)],
 "t_stand":  [("T", 30.2, 36, "ADOLF EICHMANN · " + TR)],
 "t_judges": [("T", 36.2, 42, "THE THREE JUDGES · " + TR)],
 "t_pres":   [("T", 42.2, 48, "THE PRESIDING JUDGE, MOSHE LANDAU · " + TR)],
 "t_lect":   [("T", 69.8, 74, "COUNSEL AT THE LECTERN · " + TR)],
 "t_couns":  [("T", 74.2, 78, "THE COURTROOM · " + TR)],
 "t_wide3":  [("T", 78.2, 82, "THE COURTROOM · " + TR)],
 "t_phones": [("T", 82.2, 85.0, "ADOLF EICHMANN · " + TR)],
 "t_phones2":[("T", 85.2, 88, "ADOLF EICHMANN · " + TR)],
 "t_wide4":  [("T", 88.2, 92, "THE COURTROOM · " + TR)],
 "t_write":  [("T", 92.2, 96, "ADOLF EICHMANN TAKES NOTES · " + TR)],
 "t_write2": [("T", 96.2, 99.6, "ADOLF EICHMANN TAKES NOTES · " + TR)],
 "t_guards": [("T", 100.2, 106, "THE GLASS BOOTH · " + TR)],
 "t_press":  [("T", 106.6, 109, "THE PRESS AT THE TRIAL · " + TR)],
 # --- Israel / air travel ---
 "tlv":      [("TLV", 2, 12, "TEL AVIV · 1957"), ("TLV", 12.2, 22, "TEL AVIV · 1957"), ("TLV", 22.2, 33, "TEL AVIV · 1957")],
 "air":      [("AIR", 20, 40, "A PROPELLER AIRLINER · 1946"), ("AIR", 160, 190, "A PROPELLER AIRLINER · 1946"), ("AIR", 252, 264, "A PROPELLER AIRLINER · 1946")],
 # --- Argentina (US Office of Inter-American Affairs film, 1945) ---
 "ba":       [("ARG2", 28, 40, "BUENOS AIRES · 1945"), ("ARG2", 20.2, 27.6, "THE CONGRESS, BUENOS AIRES · 1945"),
              ("ARG2", 40.2, 47.5, "THE PORT OF BUENOS AIRES · 1945")],
 "baport":   [("ARG2", 0.2, 7.6, "THE PORT OF BUENOS AIRES · 1945")],
 "argland":  [("ARG1", 225, 238, "THE ARGENTINE COUNTRYSIDE · 1945"), ("ARG1", 280, 298, "THE ARGENTINE PAMPAS · 1945"),
              ("ARG1", 245, 275, "ARGENTINA · 1945")],
 # --- 1945: US Army, prisoners, Germany ---
 "ustroops": [("POW", 27.6, 48, "US TROOPS IN GERMANY · 1945")],
 "pow":      [("POW", 335, 356, "GERMAN PRISONERS IN A US ARMY STOCKADE · AUSTRIA, 1945"),
              ("POW", 360, 418, "GERMAN PRISONERS REGISTERED BY THE US ARMY · 1945"),
              ("POW", 180, 200, "GERMAN PRISONERS IN A US ARMY STOCKADE · AUSTRIA, 1945")],
 "land":     [("HIG", 20, 30, "THE GERMAN COUNTRYSIDE")],
 "village":  [("YJ", 136, 143.5, "A VILLAGE IN GERMANY · 1930s"), ("YJ", 206, 223.5, "FARM WORK IN GERMANY · 1930s")],
 "ruins":    [("YJ", 472, 487.5, "A GERMAN TOWN · 1945")],
 "town":     [("YJ", 144, 151.5, "AN OLD GERMAN TOWN · 1930s"), ("YJ", 285, 295.5, "AN OLD GERMAN TOWN · 1930s"),
              ("YJ", 176, 183.5, "A GERMAN TOWN · 1930s"), ("YJ", 648.2, 656, "A GERMAN MARKET TOWN · 1930s"),
              ("YJ", 528, 543, "A GERMAN TOWN · 1930s"), ("YJ", 432, 447, "GERMANY · 1930s"), ("YJ", 504, 527, "A GERMAN TOWN · 1930s")],
 "city":     [("HIG", 60, 80, "A GERMAN CITY"), ("HIG", 160, 170, "A GERMAN CITY"), ("HIG", 375, 395, "GERMAN CIVILIANS")],
 "oil":      [("NS", 288, 298, "OIL WELLS · 1930s")],
 # --- the Nazi state ---
 "rally":    [("NS", 96, 114, "NAZI PARTY RALLY, NUREMBERG · 1930s"), ("YJ", 576, 599.5, "NAZI PARTY RALLY · 1930s"),
              ("PR", 568, 600, "NAZI PARTY RALLY · 1930s"), ("YJ", 544, 551, "NAZI PARTY RALLY · 1930s")],
 "ss":       [("YJ", 488, 503, "THE SS · 1930s"), ("YJ", 604, 615, "THE SS · 1930s"), ("NS", 700, 705.8, "SS AND ARMY UNITS · 1930s"),  # 706+ has a VERSAILLES title, then Hindenburg
              ("NS", 900, 936, "A NAZI PARADE · 1930s")],
 "reichstag":[("PR", 720, 728, "THE REICHSTAG, BERLIN · 1930s")],
 "officers": [("NS", 738, 750, "GERMAN OFFICERS · 1930s")],
 "himmler":  [("NS", 690.2, 695.6, "HEINRICH HIMMLER, HEAD OF THE SS")],
 "anschluss":[("NS", 990, 1006, "GERMAN TROOPS ENTER AUSTRIA · MARCH 1938")],
 "vienna":   [("V45", 8, 28, "VIENNA · 1945"), ("V47", 112, 124, "VIENNA · 1947"), ("V47", 128, 140, "VIENNA · 1947"),
              ("V45", 132, 142, "VIENNA · 1945"), ("V45", 208, 222, "VIENNA · 1945")],
 "prague":   [("NS", 1380, 1385.2, "PRAGUE · MARCH 1939")],
 "poland":   [("NS", 1650, 1674, "GERMANY INVADES POLAND · SEPTEMBER 1939"), ("NS", 1704, 1710, "GERMAN TROOPS · POLAND, 1939")],
 "polciv":   [("NS", 1572, 1583, "POLISH CIVILIANS · 1939")],
 "warsaw":   [("NS", 2004, 2034, "WARSAW · SEPTEMBER 1939")],
 "offpol":   [("NS", 2082, 2090, "GERMAN OFFICERS · POLAND, 1939")],
 "polpow":   [("NS", 2172, 2190, "POLISH PRISONERS OF WAR · 1939")],
 "train":    [("NS", 828.3, 831.9, "A GERMAN FREIGHT TRAIN · 1930s")],
 "sa":       [("PR", 480, 487, "NAZI SUPPORTERS · GERMANY, EARLY 1930s"), ("PR", 500, 516, "AN SA PARADE · 1930s"), ("PR", 516, 526, "SA LEADERS · 1930s")],
 "sea":      [("NS", 792, 798, "A WARSHIP AT SEA · 1930s")],
 # --- camps (filmed at liberation; never presented as the camp named in the narration) ---
 "gateA":    [("A", 192, 198.5, "AUSCHWITZ · JANUARY 1945 (SOVIET FILM)")],
 "aerialA":  [("A", 112, 130, AUSCH)],
 "fenceA":   [("A", 44, 62, AUSCH), ("A", 80, 90, AUSCH), ("A", 156, 175, AUSCH), ("A", 200, 215, AUSCH),
              ("A", 223, 231, AUSCH), ("A", 448, 455, AUSCH), ("A", 500, 510, AUSCH), ("A", 320, 327, AUSCH), ("A", 464, 477, AUSCH)],
 "womenA":   [("A", 232, 260, "WOMEN PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 376, 408, "WOMEN PRISONERS · AUSCHWITZ, JANUARY 1945")],
 "buna":     [("A", 95, 111.5, "AUSCHWITZ III (BUNA-MONOWITZ) · JANUARY 1945")],
 "crowdA":   [("A", 288, 315, "PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 63, 79, "PRISONERS · AUSCHWITZ, JANUARY 1945"),
              ("A", 420, 445, "PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 512, 545, "CHILDREN · AUSCHWITZ, JANUARY 1945"),
              ("A", 346, 354.5, "PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 356, 363, "PRISONERS · AUSCHWITZ, JANUARY 1945")],
 "dmcamp":   [("DM", 88, 96, "A CONCENTRATION CAMP AT LIBERATION · 1945"), ("DM", 104, 119.5, "A CONCENTRATION CAMP AT LIBERATION · 1945"),
              ("DM", 120, 127.5, "LIBERATION · 1945"), ("DM", 612, 616, "A CONCENTRATION CAMP AT LIBERATION · 1945")],
 "visit":    [("DM", 272, 283, "ALLIED OFFICERS IN A LIBERATED CAMP · 1945"), ("DM", 304, 320, "GERMAN CIVILIANS ARE MADE TO SEE A CAMP · 1945")],
 "interrog": [("DM", 648, 666, "ALLIED INTERROGATIONS · 1945"), ("DM", 668, 686.5, "ALLIED INTERROGATIONS · 1945")],
 "liber":    [("DM", 136, 142.8, "LIBERATED PRISONERS · 1945"), ("DM", 160, 176, "LIBERATED PRISONERS · 1945")],
 # --- courts ---
 "nur":      [("EN", 100.6, 111, "THE NUREMBERG TRIAL · NOVEMBER 1945"), ("EN", 117.5, 128.5, "THE NUREMBERG TRIAL · NOVEMBER 1945"),
              ("EN", 22.3, 27.7, "NUREMBERG · NOVEMBER 1945"), ("EN", 32, 38.6, "NUREMBERG · NOVEMBER 1945")],
 "court2":   [("RV", 176, 200, "A DENAZIFICATION TRIBUNAL · NUREMBERG, 1947"), ("RV", 216, 230, "A DENAZIFICATION TRIBUNAL · NUREMBERG, 1947"),
              ("RV", 236, 248, "A DENAZIFICATION TRIBUNAL · NUREMBERG, 1947"), ("RV", 164, 176, "A DENAZIFICATION TRIBUNAL · NUREMBERG, 1947")],
 "rv":       [("RV", 348, 360, "A BRITISH MILITARY COURT · HAMBURG, 1947"), ("RV", 360, 372, "A BRITISH MILITARY COURT · HAMBURG, 1947")],
}

GPO = "National Photo Collection of Israel, GPO"
AA = "Auschwitz Album, SS photographers · Yad Vashem (PD)"
PHOTO = {  # key -> (file, cap, orig, sub)
 "e42": ("e42.jpg", "ADOLF EICHMANN", "SS officer, c. 1942", "Photographer unknown (PD)"),
 "less": ("less.jpg", "AVNER WERNER LESS", "Chief inspector, Israel Police · 1961", GPO + " D412-001 (PD)"),
 "trial61": ("trial61.jpg", "ADOLF EICHMANN", "On trial, Jerusalem, 1961", GPO + " D482-067 (PD)"),
 "ramle": ("ramle.jpg", "ADOLF EICHMANN", "Ramla prison, 1961", "Milli John · " + GPO + " D3-067 (PD)"),
 "yard": ("yard.jpg", "IN THE PRISON YARD", "Ramla, April 1961", GPO + " D3-065 (PD)"),
 "notes": ("notes.jpg", "EICHMANN TAKES NOTES", "Jerusalem, 1961", "Israel GPO · USHMM 65268 (PD)"),
 "passport": ("passport.jpg", "THE RED CROSS TRAVEL DOCUMENT", "Issued to \"Ricardo Klement\", Genoa, 1950", "ICRC document (PD)"),
 "redcross": ("redcross.jpg", "\"RICARDO KLEMENT\"", "The photograph in the Red Cross document, 1950", "Photographer unknown (PD)"),
 "ssdoc": ("ssdoc.jpg", "EICHMANN'S OWN CV", "Handwritten for his SS personnel file", "US National Archives (PD)"),
 "order60": ("order60.jpg", "THE FIRST DETENTION ORDER", "Tel Aviv magistrate's court, 23 May 1960", "Israel State Archives (PD)"),
 "arrest61": ("arrest61.jpg", "A HEARING ON HIS DETENTION", "Israel, 9 March 1961", GPO + " D412-001 (PD)"),
 "wien39": ("wien39.jpg", "A LETTER SIGNED BY EICHMANN", "Central Office for Jewish Emigration, Vienna, 1939", "Published by Jenő Lévai (PD)"),
 "wannsee1": ("wannsee1.gif", "THE WANNSEE MINUTES", "Page 1 · Berlin, 20 January 1942", "German government document (PD)"),
 "hu_platform": ("hu_platform.png", "HUNGARIAN JEWS ON THE PLATFORM", "Birkenau, 1944", AA),
 "album_may44": ("album_may44.jpg", "JEWS FROM CARPATHIAN RUTHENIA, THEN PART OF HUNGARY", "Birkenau, May 1944", AA),
 "album_platform": ("album_platform.jpg", "THE ARRIVAL PLATFORM", "Birkenau, May 1944", AA),
 "album_ruthenia": ("album_ruthenia.jpg", "JEWISH MEN FROM CARPATHIAN RUTHENIA", "Birkenau, May 1944", AA),
 "album_men": ("album_men.jpg", "MEN ON THE PLATFORM", "Birkenau, May 1944", AA),
 "album_mother": ("album_mother.jpg", "A MOTHER AND CHILD AFTER LEAVING THE TRAIN", "Birkenau, May 1944", AA),
 "album_sel": ("album_sel.jpg", "THE SELECTION ON THE PLATFORM", "Birkenau, May 1944", AA),
 "album_womenkids": ("album_womenkids.jpg", "WOMEN AND CHILDREN ON THE PLATFORM", "Birkenau, May 1944", AA),
 "album_disembark": ("album_disembark.jpg", "LEAVING THE TRAIN", "Birkenau, May 1944", AA),
 "women_sel": ("women_sel.jpg", "WOMEN SELECTED FOR LABOUR", "Birkenau, 1944", "Auschwitz Album · USHMM (PD)"),
 "kanada": ("kanada.jpg", "THE DEPORTEES' BELONGINGS", "Birkenau, May 1944", AA),
 "judges": ("judges.jpg", "THE JUDGES", "Benjamin Halevy, Moshe Landau, Yitzhak Raveh · 1961", GPO + " (PD)"),
 "trialB": ("trialB.jpg", "THE GLASS BOOTH", "Jerusalem, April 1961", "Milli John · " + GPO + " D3-064 (PD)"),
 "servatius": ("servatius.jpg", "ROBERT SERVATIUS", "Defence counsel · Jerusalem, 1961", GPO + " D409-060 (PD)"),
 "denur": ("denur.jpg", "YEHIEL DE-NUR (KA-TZETNIK)", "On the witness stand, 7 June 1961", GPO + " D409-026 (PD)"),
 "sentenced": ("sentenced.jpg", "THE SENTENCE", "Jerusalem, 15 December 1961", GPO + " D410-005 (PD)"),
 "ashes": ("ashes.jpg", "THE POLICE LOG", "Ramla, 1 June 1962", "Israel Police (PD)"),
}

def F(pool, tag=None, w=1.0): return {"f": pool, "tag": tag, "w": w}
def Ph(k, closeup=False, cap=True, w=1.0): return {"p": k, "closeup": closeup, "cap": cap, "w": w}
def S(t, w=1.0): return {"type": "say", "params": {"t": t}, "w": w}
def T(a, b, w=1.0): return {"type": "title", "params": {"a": a, "b": b}, "w": w}
def N(n, s, w=1.0): return {"type": "num", "params": {"n": n, "s": s}, "w": w}
def Q(text, who, w=1.0): return {"type": "quote", "params": {"text": text, "who": who}, "w": w}
TL = "Eichmann to Avner Less, police interrogation, 1960–61"

PLAN = {
 0: [F("t_stand"), Ph("arrest61", closeup=True, cap=False), F("t_phones", w=0.6), F("tlv", "ISRAEL · 1957")],
 1: [N("275", "HOURS OF QUESTIONING"), F("t_write"), T("WHAT ADOLF EICHMANN TOLD", "HIS ISRAELI INTERROGATOR")],
 2: [Ph("e42"), Ph("less"), Ph("trial61", closeup=True, cap=False)],
 3: [Ph("ramle"), S("EVERY WORD RECORDED ON TAPE"), F("fenceA"), Ph("notes")],
 4: [F("ba"), F("baport"), Ph("sentenced")],
 5: [F("nur"), F("court2")],
 6: [F("ruins"), F("ustroops")],
 7: [F("pow"), F("interrog"), S("\"OTTO ECKMANN\"", w=0.7), F("pow")],
 8: [F("land"), S("\"OTTO HENINGER\"", w=0.7), F("nur"), F("village")],
 9: [Ph("passport"), Ph("redcross", closeup=True), F("ba")],
 10: [F("argland"), F("argland"), F("ba")],
 11: [F("city", "A GERMAN CITY"), S("THE SASSEN TAPES · 1956–57"), F("aerialA"), F("argland")],
 12: [F("ba"), F("dmcamp"), F("argland")],
 13: [F("town"), S("FRITZ BAUER → ISSER HAREL · 1957"), F("tlv", "ISRAEL · 1957")],
 14: [F("air"), F("argland", "ARGENTINA · 1945"), Ph("ssdoc", closeup=True, cap=False)],
 15: [S("11 MAY 1960"), F("argland", "ARGENTINA · 1945"), F("argland", "ARGENTINA · 1945")],
 16: [F("air"), S("\"ZEEV ZICHRONI\" · EL AL CREW"), F("air")],
 17: [F("air"), Ph("order60"), F("tlv", "ISRAEL · 1957")],
 18: [S("UN SECURITY COUNCIL · JUNE 1960"), Ph("yard")],
 19: [Ph("less", closeup=True, cap=False), F("city"), F("sa"), F("tlv", "TEL AVIV · 1957")],
 20: [Ph("arrest61"), S("EVERY SESSION RECORDED, TYPED, CHECKED"), F("interrog")],
 21: [S("THE DOCUMENT ON THE TABLE"), Ph("wien39", closeup=True, cap=False)],
 22: [Ph("trialB"), F("interrog"), F("visit")],
 23: [F("train", w=0.75), Q("But that's horrible, Herr Hauptmann! That's horrible!", "Eichmann, as Avner Less recalled it", w=1.4)],
 24: [S("THE MAN WHO RAN THE TRAINS"), Ph("e42", closeup=True, cap=False)],
 25: [F("town"), F("village"), F("town")],
 26: [F("town"), F("oil"), F("town")],
 27: [N("889,895", "HIS NAZI PARTY NUMBER"), F("rally"), F("ss")],
 28: [F("nur"), S("KALTENBRUNNER · HANGED 1946")],
 29: [F("city"), Ph("ssdoc"), F("ss")],
 30: [F("sa"), S("1937 · HAIFA, THEN CAIRO"), F("ss")],
 31: [F("anschluss"), F("vienna"), Ph("wien39")],
 32: [Q("I have them completely in my hands, they dare not take a step without first consulting me.", "Eichmann, letter to Herbert Hagen, quoted at his trial", w=1.3), F("vienna")],
 33: [N("~100,000", "JEWS HAD LEFT AUSTRIA BY MAY 1939"), F("prague"), F("poland")],
 34: [S("GESTAPO SECTION IV B 4"), F("ss"), F("officers")],
 35: [F("polciv"), F("poland"), Q("We said to ourselves, this can be a solution for some time.", TL, w=1.3)],
 36: [S("THE MADAGASCAR PLAN · 1940"), F("sea"), F("rally")],
 37: [S("SUMMER 1941", w=0.7), F("rally")],
 38: [Q("The Fuehrer has ordered the physical destruction of the Jews.", "Heydrich, as Eichmann quoted him to the police", w=1.4), F("officers")],
 39: [F("offpol"), S("LUBLIN · ODILO GLOBOCNIK"), F("polpow")],
 40: [F("fenceA"), S("BELZEC · SOBIBOR · TREBLINKA"), F("buna")],
 41: [F("poland"), F("warsaw"), S("MINSK, OCCUPIED BELARUS")],
 42: [Q("Young marksmen were shooting into the pit.", TL), Q("I can still see a woman, her arms behind her.", TL)],
 43: [Q("How can this be possible? To shoot like that at a woman and children.", TL, w=1.3), Ph("trial61")],
 44: [S("HIS SYMPATHY: FOR THE SHOOTERS"), F("poland")],
 45: [S("TREBLINKA"), F("fenceA")],
 46: [F("fenceA"), Q("All the time, this comes back to the gas. I never had anything to do with gas.", TL, w=1.4)],
 47: [S("THE WETZEL MEMO · OCTOBER 1941"), F("crowdA"), F("womenA")],
 48: [Q("Yes, to this I can only say, it is all described with accuracy.", TL, w=1.3), F("fenceA")],
 49: [S("OCCUPIED SERBIA · AUTUMN 1941"), Q("Eichmann proposes to kill them by shooting.", "Franz Rademacher, note on the Foreign Office file", w=1.4), F("polpow")],
 50: [Q("I did not myself give the order to kill by shooting, but the order by my superiors was at the time in fact: to kill by shooting.", TL, w=1.5), Ph("judges", closeup=True, cap=False), F("court2")],
 51: [Ph("wannsee1"), N("11,000,000", "JEWS COUNTED FOR THE MEETING"), F("city")],
 52: [Ph("wannsee1", closeup=True, cap=False), Q("Various ways of killing were discussed.", "Eichmann, at his trial, 1961", w=1.2), F("city")],
 53: [Ph("notes", closeup=True, cap=False), S("\"A TRANSPORT OFFICER\""), F("crowdA")],
 54: [Q("Except for the Jewish functionaries, with whom I worked all those years, I did not decide a single personal fate.", TL, w=1.5), F("dmcamp")],
 55: [S("2 DECEMBER 1942 · ROGER MASSE, BORN 1884"), F("gateA"), F("fenceA")],
 56: [Q("Herr Hauptmann, it's a form letter.", TL), F("crowdA"), Q("This letter had no effect on the fate of the man concerned.", TL)],
 57: [Q("Of course not, because he wasn't sent back. Quite right.", "Avner Less")],
 58: [F("aerialA"), F("crowdA"), S("A MAN WHO NEVER CAME HOME")],
 59: [F("ss"), S("\"TO SET THE PACE\""), F("sa")],
 60: [Q("By exterminating them?", "Avner Less"), Q("Yes.", "Adolf Eichmann")],
 61: [F("himmler"), Q("only Himmler's exterior signboard for people abroad, and nothing else", TL, w=1.4), F("liber"), F("crowdA")],
 62: [F("officers"), Q("even if I stayed there for twenty years", TL)],
 63: [S("\"THE BANALITY OF EVIL\""), F("t_press", w=0.45), F("court2"), F("visit")],
 64: [N("725,000", "JEWS IN HUNGARY, 1944"), F("ss"), Ph("hu_platform")],
 65: [N("437,000", "DEPORTED, MAY TO JULY 1944"), Ph("album_may44"), Ph("album_platform")],
 66: [Ph("album_ruthenia"), Ph("album_womenkids"), Ph("album_men")],
 67: [Ph("album_sel"), Ph("album_disembark"), Ph("women_sel"), Ph("kanada")],
 68: [N("10,000", "TRUCKS FOR A MILLION LIVES"), Ph("album_mother"), F("womenA")],
 69: [F("crowdA"), Q("the chief stimulating force in implementing the Final Solution in Hungary", "The judgment, Jerusalem, 1961", w=1.4)],
 70: [S("HOW MANY?"), F("crowdA"), F("liber")],
 71: [F("nur"), S("DIETER WISLICENY · NUREMBERG, 1946"), F("rv")],
 72: [Q("I will laugh when I jump into the grave, because of the feeling that I killed five million Jews.", "Eichmann, as Dieter Wisliceny recalled it")],
 73: [F("court2"), S("HIS VERSION: \"FIVE MILLION\""), F("fenceA")],
 74: [F("gateA"), S("RUDOLF HÖSS · MEMOIRS, 1947"), F("aerialA")],
 75: [Q("I will not shoulder the blame for things I didn't do, Herr Hauptmann.", TL, w=1.4), F("womenA")],
 76: [Q("I have a lot on my conscience. I know that, Herr Hauptmann.", TL), F("pow", "GERMAN PRISONERS · 1945"), Q("I never killed a Jew, but I never killed a non-Jew either.", TL)],
 77: [Q("I obeyed. Regardless of what I was ordered to do, I would have obeyed.", TL, w=1.3), F("ss")],
 78: [Ph("judges"), F("t_judges"), F("t_wide3", w=0.8)],
 79: [F("t_conf"), Ph("servatius"), F("t_lect")],
 80: [N("112", "WITNESSES FOR THE PROSECUTION"), Ph("trialB", closeup=True, cap=False), F("liber")],
 81: [Ph("denur"), Ph("denur", closeup=True, cap=False)],
 82: [F("t_couns", w=0.7), Q("There is no doubt that the Statement was given by the Accused of his own free will.", "The judgment, Jerusalem, 1961", w=1.4)],
 83: [F("t_phones2", w=0.5), Q("...one of the gravest crimes in the history of mankind.", "Eichmann, in evidence, 1961", w=1.3)],
 84: [Q("from which I was not released", "Eichmann, on his oath of loyalty")],
 85: [F("vienna"), F("tlv", "ISRAEL · 1957")],
 86: [N("15", "COUNTS · GUILTY ON ALL"), Q("He was not a puppet in the hands of others. His place was amongst those who pulled the strings.", "The judgment, December 1961", w=1.6), F("t_pres")],
 87: [Q("out of an inner identification with the orders that he was given", "The judgment"), Ph("sentenced")],
 88: [S("29 MAY 1962 · APPEAL REJECTED"), Q("and as such do not feel myself guilty", "Eichmann's plea for clemency, 1962", w=1.3), F("t_wide4", "THE COURTROOM · JERUSALEM, 1961")],
 89: [S("RAMLA · 1 JUNE 1962"), Ph("yard", cap=False)],
 90: [Q("Long live Germany. Long live Argentina. Long live Austria.", "Eichmann's last words"), Q("I die believing in God.", "Eichmann's last words")],
 91: [Ph("ashes"), S("NO GRAVE")],
 92: [S("AVNER LESS · 1916–1987"), F("t_write2"), F("interrog")],
 93: [S("ALMOST EVERYTHING"), F("fenceA"), F("crowdA")],
 94: [F("crowdA"), Q("But that's horrible, Herr Hauptmann.", "Adolf Eichmann", w=1.3), Ph("ramle", cap=False)],
}
FALLBACK = {"town": ["village", "city"], "village": ["town", "land"], "ss": ["rally", "officers"], "rally": ["ss"],
            "fenceA": ["aerialA", "dmcamp", "crowdA"], "crowdA": ["liber", "dmcamp"], "aerialA": ["fenceA"], "nur": ["court2"],
            "court2": ["nur"], "tlv": ["air"], "ba": ["baport", "argland"], "argland": ["ba"], "train": ["poland"],
            "officers": ["offpol", "ss"], "city": ["town"], "vienna": ["anschluss"], "poland": ["polpow", "warsaw"],
            "liber": ["dmcamp"], "dmcamp": ["liber"], "pow": ["ustroops"], "land": ["village"], "gateA": ["fenceA"]}
SYNC = {"1s0": ("T", 4.2, "UNIVERSAL NEWSREEL · JERUSALEM, APRIL 1961"),
        "71s0": ("EN", 76.0, "US CHIEF PROSECUTOR ROBERT H. JACKSON · NUREMBERG, 21 NOVEMBER 1945"),
        "78s0": ("T", 48.4, "THE INDICTMENT · JERUSALEM, APRIL 1961"),
        "84s0": ("T", 99.8, "UNIVERSAL NEWSREEL · JERUSALEM, 1961")}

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
    out = f"media/clips/ei_{name}.mp4"; p = f"{ENG}/{out}"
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
    out = f"media/photos/ei_{name}.jpg"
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
            if not DRY: sc["media"], sc["aspect"] = photo(it["p"], PH + f)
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

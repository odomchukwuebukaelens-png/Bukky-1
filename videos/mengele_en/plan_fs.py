# How Josef Mengele Escaped Justice for 34 Years: full-screen footage timeline (Remotion "Main", fullscreen style).
# Film: US Government works / NARA CC0 / Prelinger public-domain dedications only.
# Generic period film always carries an honest tag (what the film really shows, where and when); a named person's
# name is only put on film or photos that really show that person. Nothing graphic: no bodies, no medical images.
# usage: python3 videos/mengele_en/plan_fs.py [--dry]
import json, os, subprocess, re, sys, collections
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
ENG = "/home/user/Bukky-1/engine/public"
MG, E, M = "/home/user/footage/meng/gen/", "/home/user/footage/eich/", "/home/user/footage/mandl/gen/"
EG, ER, PH = E + "gen/", E + "raw/", "/home/user/footage/meng/photos/"
SRC = dict(PAR=MG + "gov.archives.arc.47001.mpeg", BZ=MG + "111-adc-4337.mp4", BS=MG + "BrazilSo1948_edit.mp4",
           BW=MG + "Brazilat1943_edit.mp4", SP=MG + "SP1943_512kb.mp4",
           A=EG + "111-adc-8556.mp4", DM=EG + "111-of-19.mp4", POW=EG + "111-adc-4604.mp4", YJ=EG + "111-OF-8.mp4",
           HIG=EG + "HERE_IS_GERMANY.mp4", NS=EG + "gov.archives.arc.36068.mpeg", ARG1=EG + "ARG1.mp4", ARG2=EG + "ARG2.mp4",
           AIR=EG + "111-adc-6043.mp4", TLV=EG + "1957-02-14_Tel_Aviv_Israel.mp4", T=ER + "1961-04-13_Eichmann_trial.mp4",
           EN=ER + "1945-11-29_Nuremberg_War_Crimes_Trials_Open.mp4",
           NV=M + "1946-10-08_21_Nazi_Chiefs_Guilty.mpeg", MED=M + "111-adc-6563.mp4", RV=EG + "111-adc-1758.mp4")
AU = "AUSCHWITZ-BIRKENAU · JANUARY 1945 (SOVIET FILM)"
SPT = 0.12   # São Paulo film: crop the burnt-in archive timecode at the bottom
P = {
 # --- Auschwitz at liberation (Soviet film held by NARA) ---
 "aerialA":  [("A", 112, 121, AU), ("A", 121.2, 130, AU)],
 "fenceA":   [("A", 44, 62, AU), ("A", 80, 90, AU), ("A", 156, 175, AU), ("A", 200, 215, AU), ("A", 223, 231, AU), ("A", 500, 510, AU), ("A", 448, 455, AU)],
 "gateA":    [("A", 192, 198.5, "THE GATE OF AUSCHWITZ I · JANUARY 1945 (SOVIET FILM)")],
 "kidsA":    [("A", 512, 528, "CHILDREN AT AUSCHWITZ · JANUARY 1945 (SOVIET FILM)"), ("A", 528.2, 545, "CHILDREN AT AUSCHWITZ · JANUARY 1945 (SOVIET FILM)"),
              ("A", 546, 556, "CHILDREN AT AUSCHWITZ · JANUARY 1945 (SOVIET FILM)")],
 "crowdA":   [("A", 288, 315, "PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 63, 79, "PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 420, 445, "PRISONERS · AUSCHWITZ, JANUARY 1945")],
 "womenA":   [("A", 232, 260, "WOMEN PRISONERS · AUSCHWITZ, JANUARY 1945"), ("A", 376, 408, "WOMEN PRISONERS · AUSCHWITZ, JANUARY 1945")],
 "liber":    [("DM", 136, 142.8, "LIBERATED PRISONERS · 1945"), ("DM", 160, 176, "LIBERATED PRISONERS · 1945")],
 # --- Germany 1945 ---
 "pow":      [("POW", 335, 356, "GERMAN PRISONERS IN A US ARMY CAMP · 1945"), ("POW", 180, 200, "GERMAN PRISONERS IN A US ARMY CAMP · 1945")],
 "powreg":   [("POW", 360, 378, "THE US ARMY REGISTERS GERMAN PRISONERS · 1945"), ("POW", 378.2, 398, "THE US ARMY REGISTERS GERMAN PRISONERS · 1945"),
              ("POW", 398.2, 418, "THE US ARMY REGISTERS GERMAN PRISONERS · 1945")],
 "ustroops": [("POW", 27.6, 48, "US TROOPS IN GERMANY · 1945")],
 "interrog": [("DM", 648, 666, "ALLIED INTERROGATIONS · 1945"), ("DM", 668, 686.5, "ALLIED INTERROGATIONS · 1945")],
 "farm":     [("YJ", 206, 214.5, "FARM WORK IN BAVARIA · 1930s"), ("YJ", 214.7, 223.5, "FARM WORK IN GERMANY · 1930s")],
 "village":  [("YJ", 136, 143.5, "A VILLAGE IN GERMANY · 1930s")],
 "town":     [("YJ", 144, 153, "AN OLD GERMAN TOWN · 1930s"), ("YJ", 470, 481, "A GERMAN TOWN · 1930s"), ("YJ", 648.2, 656, "A GERMAN MARKET TOWN · 1930s"),
              ("YJ", 285.5, 289.5, "A GERMAN TOWN · 1930s")],
 "land":     [("HIG", 20, 30, "A GERMAN TOWN ON A RIVER · 1940s")],
 "city":     [("HIG", 56, 67, "A GERMAN CITY · 1940s"), ("HIG", 380, 394, "A GERMAN CITY · 1940s"), ("HIG", 394.2, 402, "A GERMAN CITY · 1940s")],
 "officers": [("NS", 738, 750, "GERMAN OFFICERS · 1930s")],
 # --- courts ---
 "nur":      [("EN", 100.6, 111, "THE NUREMBERG TRIAL · NOVEMBER 1945"), ("EN", 117.5, 128.5, "THE NUREMBERG TRIAL · NOVEMBER 1945")],
 "nv46":     [("NV", 64.0, 82.0, "THE NUREMBERG VERDICT · OCTOBER 1946")],
 "medj":     [("MED", 35.3, 47, "THE DOCTORS' TRIAL · NUREMBERG, 1947"), ("MED", 47.2, 60.0, "THE DOCTORS' TRIAL · NUREMBERG, 1947"),
              ("MED", 114.0, 126, "THE DOCTORS' TRIAL · NUREMBERG, 1947"), ("MED", 126.2, 138, "THE DOCTORS' TRIAL · NUREMBERG, 1947"),
              ("MED", 198.0, 210, "THE DOCTORS' TRIAL JUDGMENT · NUREMBERG, AUGUST 1947"), ("MED", 262.0, 275, "THE DOCTORS' TRIAL JUDGMENT · NUREMBERG, AUGUST 1947")],
 "court2":   [("RV", 176, 188, "A WEST GERMAN TRIBUNAL · LATE 1940s"), ("RV", 216, 230, "A WEST GERMAN TRIBUNAL · LATE 1940s")],
 # --- the Eichmann trial (Universal Newsreel, 13 April 1961; the original-sound clip uses 30.5-48) ---
 "t_booth":  [("T", 14.2, 18.0, "ADOLF EICHMANN IN THE GLASS BOOTH · JERUSALEM, 1961"), ("T", 18.2, 22, "ADOLF EICHMANN IN THE GLASS BOOTH · JERUSALEM, 1961")],
 "t_wide":   [("T", 8.2, 14, "THE COURTROOM · JERUSALEM, APRIL 1961"), ("T", 74.2, 82, "THE COURTROOM · JERUSALEM, APRIL 1961"), ("T", 88.2, 92, "THE COURTROOM · JERUSALEM, APRIL 1961")],
 "t_press":  [("T", 106.6, 109, "THE PRESS AT THE TRIAL · JERUSALEM, 1961")],
 "t_write":  [("T", 92.2, 96, "ADOLF EICHMANN TAKES NOTES · JERUSALEM, 1961"), ("T", 96.2, 99.6, "ADOLF EICHMANN TAKES NOTES · JERUSALEM, 1961")],
 # --- Italy 1945-49 (US Army film, Bolzano, May 1945) ---
 "bolz":     [("BZ", 14, 26, "REFUGEES · BOLZANO, SOUTH TYROL, MAY 1945"), ("BZ", 26.2, 42, "REFUGEES · BOLZANO, SOUTH TYROL, MAY 1945"),
              ("BZ", 82, 96, "BOLZANO, SOUTH TYROL · MAY 1945"), ("BZ", 96.2, 114, "BOLZANO, SOUTH TYROL · MAY 1945"),
              ("BZ", 130, 146, "REFUGEES · BOLZANO, SOUTH TYROL, MAY 1945"), ("BZ", 146.2, 162, "REFUGEES · BOLZANO, SOUTH TYROL, MAY 1945"),
              ("BZ", 162.2, 176, "REFUGEES · BOLZANO, SOUTH TYROL, MAY 1945"), ("BZ", 178, 196, "REFUGEES · BOLZANO, SOUTH TYROL, MAY 1945")],
 "alps":     [("BZ", 382, 398, "THE ALPS ABOVE BOLZANO · MAY 1945"), ("BZ", 410, 424, "THE ALPS · SOUTH TYROL, MAY 1945"), ("BZ", 424.2, 438, "THE ALPS · SOUTH TYROL, MAY 1945")],
 "shipdeck": [("BS", 17.5, 25.5, "ON A SHIP TO SOUTH AMERICA · 1948")],
 "ships":    [("BW", 227, 236, "A SHIP IN PORT · BRAZIL, 1943"), ("BW", 236.2, 246, "A SHIP IN PORT · BRAZIL, 1943")],
 # --- Argentina (US Office of Inter-American Affairs film, 1945) ---
 "ba":       [("ARG2", 28, 40, "BUENOS AIRES · 1945"), ("ARG2", 20.2, 27.6, "THE CONGRESS, BUENOS AIRES · 1945")],
 "baport":   [("ARG2", 0.2, 7.6, "THE PORT OF BUENOS AIRES · 1945"), ("ARG2", 40.2, 47.5, "THE PORT OF BUENOS AIRES · 1945")],
 "argland":  [("ARG1", 225, 238, "THE ARGENTINE COUNTRYSIDE · 1945"), ("ARG1", 245, 260, "ARGENTINA · 1945"),
              ("ARG1", 260.2, 275, "ARGENTINA · 1945")],
 "air":      [("AIR", 160, 172, "A PROPELLER AIRLINER · 1946"), ("AIR", 252, 264, "A PROPELLER AIRLINER · 1946")],
 "tlv":      [("TLV", 2, 12, "TEL AVIV · 1957"), ("TLV", 12.2, 22, "TEL AVIV · 1957")],
 # --- Paraguay (US Office of Inter-American Affairs film, 1945; the original-sound clip uses 306.9-318.2) ---
 "asun":     [("PAR", 346, 358, "A BUSINESS STREET · ASUNCIÓN, PARAGUAY, 1945")],
 "parsold":  [("PAR", 386, 398, "PARAGUAYAN ARMY CADETS · 1945")],
 "parriver": [("PAR", 470, 482, "ON THE PARAGUAY RIVER · 1945"), ("PAR", 482.2, 494, "ON THE PARAGUAY RIVER · 1945")],
 "parfarm":  [("PAR", 594, 606, "SETTLERS' FARMS · PARAGUAY, 1945"), ("PAR", 606.2, 620, "SETTLERS' FARMS · PARAGUAY, 1945"), ("PAR", 620.2, 638, "SETTLERS' FARMS · PARAGUAY, 1945"),
              ("PAR", 442, 454, "A FARMER · PARAGUAY, 1945")],
 "parcattle":[("PAR", 642, 658, "CATTLE · PARAGUAY, 1945")],
 "parforest":[("PAR", 678, 692, "CLEARING THE FOREST · PARAGUAY, 1945"), ("PAR", 692.2, 706, "CLEARING THE FOREST · PARAGUAY, 1945")],
 # --- Brazil (US Government films 1943-44; Prelinger travelogue 1948; the original-sound clip uses BS 380.8-393.8) ---
 "rio":      [("BS", 26, 38, "THE BAY OF RIO DE JANEIRO · 1948"), ("BS", 58, 76, "RIO DE JANEIRO · 1948"), ("BS", 210, 240, "RIO DE JANEIRO FROM ABOVE · 1948")],
 "santos":   [("BS", 250, 266, "THE PORT OF SANTOS, BRAZIL · 1948"), ("BS", 266.2, 290, "THE PORT OF SANTOS, BRAZIL · 1948")],
 "coast":    [("BS", 342, 358, "THE COAST OF SÃO PAULO STATE · 1948")],
 "beach":    [("BS", 134, 141, "A BEACH · BRAZIL, 1948"), ("BS", 141.2, 147, "A BEACH · BRAZIL, 1948")],
 "spcity":   [("SP", 26, 34, "SÃO PAULO · 1944", SPT), ("SP", 34.2, 44, "SÃO PAULO · 1944", SPT), ("SP", 146, 160, "SÃO PAULO · 1944", SPT),
              ("SP", 162, 174, "SÃO PAULO · 1944", SPT), ("SP", 178, 190, "SÃO PAULO · 1944", SPT), ("SP", 538, 545.5, "SÃO PAULO · 1944", SPT),
              ("SP", 594, 606, "SÃO PAULO · 1944", SPT), ("SP", 606.2, 620, "SÃO PAULO · 1944", SPT), ("SP", 622, 640, "SÃO PAULO · 1944", SPT), ("SP", 762, 776, "SÃO PAULO · 1944", SPT), ("BS", 398, 420, "SÃO PAULO · 1948")],
 "spsub":    [("SP", 562, 570, "A SUBURB OF SÃO PAULO · 1944", SPT), ("SP", 570, 578, "A SUBURB OF SÃO PAULO · 1944", SPT),
              ("SP", 578, 586, "HOUSES IN SÃO PAULO · 1944", SPT), ("SP", 586, 594, "HOUSES IN SÃO PAULO · 1944", SPT)],
 "coffee":   [("BS", 298, 312, "COFFEE SACKS AT SANTOS · 1948"), ("BS", 312.2, 340, "COFFEE SACKS AT SANTOS · 1948")],
 "brfarm":   [("BW", 117, 127, "COWBOYS ON A BRAZILIAN FARM · 1943"), ("BW", 127.2, 136, "A PLANTATION · BRAZIL, 1943"),
              ("BW", 517, 532, "FARM WORK · BRAZIL, 1943"), ("BS", 538, 552, "A CATTLE FARM · BRAZIL, 1948"), ("BS", 552.2, 560, "A CATTLE FARM · BRAZIL, 1948")],
 "brforest": [("BW", 497, 516, "FOREST · BRAZIL, 1943"), ("BS", 502, 518, "FOREST · BRAZIL, 1948"), ("BS", 518.2, 535, "FOREST · BRAZIL, 1948")],
 "brcrowd":  [("BW", 72, 81, "A CROWD · RIO DE JANEIRO, 1943"), ("SP", 686, 700, "A STADIUM · SÃO PAULO, 1944", SPT)],
 "brkids":   [("SP", 702, 720, "CHILDREN IN A PARK · SÃO PAULO, 1944", SPT), ("BW", 102, 111, "SCHOOLCHILDREN · BRAZIL, 1943")],
 "brnight":  [("SP", 734, 760, "AN EVENING OUT · SÃO PAULO, 1944", SPT)],
 "brair":    [("SP", 786, 798, "AN AIRPORT · SÃO PAULO, 1944", SPT)],
 "lake":     [("BS", 474, 490, "A LAKE · SÃO PAULO, 1948")],
 "church":   [("SP", 546, 562, "CHURCHES · SÃO PAULO, 1944", SPT), ("BW", 112, 117, "A CHURCH · BRAZIL, 1943")],
 "dirtroad": [("ARG2", 145, 153, "A DIRT ROAD · SOUTH AMERICA, 1940s"), ("ARG2", 153.2, 165, "A DIRT ROAD · SOUTH AMERICA, 1940s"),
              ("ARG2", 173, 181, "A RIDER ON A COUNTRY ROAD · SOUTH AMERICA, 1940s")],
 "riverport":[("ARG2", 55, 60.5, "A RIVER PORT · SOUTH AMERICA, 1940s"), ("ARG2", 61, 68, "SHIPS AT DUSK · SOUTH AMERICA, 1940s")],
 "bapark":   [("ARG2", 69, 76, "A CITY PARK · SOUTH AMERICA, 1940s"), ("ARG2", 76.2, 82.5, "A CITY PARK · SOUTH AMERICA, 1940s")],
 "argroad":  [("ARG1", 0.5, 10, "A ROAD · ARGENTINA, 1940s"), ("ARG1", 50.5, 56, "A ROAD · ARGENTINA, 1940s")],
 "argfarm":  [("ARG1", 282, 300, "FARM MACHINERY · ARGENTINA, 1940s"), ("ARG1", 337, 352, "PLOUGHING · ARGENTINA, 1940s")],
 "surf":     [("ARG1", 356, 370, "SURF ON A SOUTH AMERICAN COAST · 1940s")],
}

AA = "Auschwitz Album · Yad Vashem (PD)"
PHOTO = {  # key -> (file, cap, orig, sub)
 "m44": ("hocker_mengele.jpg", "JOSEF MENGELE", "Solahütte, near Auschwitz, 1944", "Höcker album · USHMM (PD)"),
 "three": ("hocker_three.jpg", "RICHARD BAER, JOSEF MENGELE, RUDOLF HÖSS", "Solahütte, near Auschwitz, 1944", "Höcker album · USHMM (PD)"),
 "five": ("hocker_five.jpg", "SS OFFICERS OF AUSCHWITZ, MENGELE AMONG THEM", "Solahütte, 1944", "Höcker album · USHMM (PD)"),
 "m56": ("mengele1956.jpg", "JOSEF MENGELE", "Identity photograph, Buenos Aires, c. 1956", "Photographer unknown (PD)"),
 "mbr": ("brasil_an.jpg", "JOSEF MENGELE", "Photograph held by Brazil's National Archive", "Arquivo Nacional (PD)"),
 "skull": ("navy_p10.jpg", "THE SKULL FROM EMBU", "Examined by forensic experts, São Paulo, 1985", "US Navy Medicine, 1986 (PD)"),
 "helmer": ("navy_p12c.jpg", "SKULL-FACE SUPERIMPOSITION", "Richard Helmer's comparison, 1985", "US Navy Medicine, 1986 (PD)"),
 "stroess": ("stroessner.jpg", "ALFREDO STROESSNER", "Dictator of Paraguay, 1954-1989", "Public domain"),
 "peron": ("peron.jpg", "JUAN PERÓN", "President of Argentina, 1946-1955", "Public domain"),
 "wies": ("wiesenthal.jpg", "SIMON WIESENTHAL", "1982", "Nationaal Archief / Anefo (CC0)"),
 "klars": ("klarsfeld.jpg", "BEATE KLARSFELD (CENTRE)", "1971", "Nationaal Archief / Anefo (CC0)"),
 "hausner": ("hausner.jpg", "GIDEON HAUSNER (RIGHT)", "Prosecuting Eichmann, Jerusalem, 1961", "Israel GPO · USHMM (PD)"),
 "taylor": ("taylor.jpg", "TELFORD TAYLOR", "Chief prosecutor, the Doctors' Trial, Nuremberg, 1946", "US Army · NARA (PD)"),
 "dock": ("dock.jpg", "THE DOCK AT THE DOCTORS' TRIAL", "Nuremberg, 1946-47", "USHMM (PD)"),
 "court": ("courtroom.jpg", "THE DOCTORS' TRIAL", "Nuremberg, 1947", "USHMM (PD)"),
 "kids": ("children.jpg", "CHILD SURVIVORS OF AUSCHWITZ", "Photographed after liberation, 1945", "USHMM (PD)"),
 "album_sel": ("album_sel.jpg", "THE SELECTION ON THE PLATFORM", "Birkenau, May 1944", AA),
 "album_platform": ("album_platform.jpg", "THE ARRIVAL PLATFORM", "Birkenau, May 1944", AA),
 "album_womenkids": ("album_womenkids.jpg", "WOMEN AND CHILDREN ON THE PLATFORM", "Birkenau, May 1944", AA),
 "album_disembark": ("album_disembark.jpg", "LEAVING THE TRAIN", "Birkenau, May 1944", AA),
 "album_mother": ("album_mother.jpg", "A MOTHER AND CHILD AFTER LEAVING THE TRAIN", "Birkenau, May 1944", AA),
 "hu_platform": ("hu_platform.png", "HUNGARIAN JEWS ON THE PLATFORM", "Birkenau, 1944", AA),
 "passport": ("passport.jpg", "A RED CROSS TRAVEL DOCUMENT", "The one issued in Genoa to Adolf Eichmann, 1950", "ICRC document (PD)"),
 "e42": ("e42.jpg", "ADOLF EICHMANN", "SS officer, c. 1942", "Photographer unknown (PD)"),
 "trial61": ("trial61.jpg", "ADOLF EICHMANN", "On trial, Jerusalem, 1961", "Israel GPO D482-067 (PD)"),
}
PHX = {k: E + "photos/" for k in ("album_sel", "album_platform", "album_womenkids", "album_disembark", "album_mother", "hu_platform", "passport", "e42", "trial61")}

def F(pool, tag=None, w=1.0): return {"f": pool, "tag": tag, "w": w}
def Ph(k, closeup=False, cap=True, w=1.0): return {"p": k, "closeup": closeup, "cap": cap, "w": w}
def S(t, w=1.0): return {"type": "say", "params": {"t": t}, "w": w}
def T(a, b, w=1.0): return {"type": "title", "params": {"a": a, "b": b}, "w": w}
def N(n, s, w=1.0): return {"type": "num", "params": {"n": n, "s": s}, "w": w}
def Q(text, who, w=1.0): return {"type": "quote", "params": {"text": text, "who": who}, "w": w}

EK = "Eva Mozes Kor, recalling Mengele's words at Auschwitz"
PLAN = {
 0: [Ph("mbr", w=1.1), N("$3,000,000", "ON ONE MAN'S HEAD · 1985", w=0.8), T("DEAD", "FOR SIX YEARS", w=0.6), Ph("skull", w=1.5)],
 1: [Ph("m44", closeup=True), F("aerialA")],
 2: [T("HOW DID HE ESCAPE JUSTICE", "FOR 34 YEARS?"), F("beach")],
 3: [F("pow"), Ph("passport"), F("dirtroad")],
 4: [Ph("kids")],
 5: [F("fenceA")],
 6: [F("fenceA"), F("fenceA")],
 7: [Ph("three"), Ph("album_sel")],
 8: [Ph("album_platform"), Ph("hu_platform"), Ph("album_womenkids")],
 9: [F("kidsA"), Ph("album_mother"), F("crowdA")],
 10: [Ph("album_disembark"), F("womenA")],
 11: [F("crowdA"), Q("Too bad. She is so young. She has only two weeks to live.", EK, w=1.3)],
 12: [F("gateA"), F("liber")],
 13: [F("kidsA"), F("kidsA")],
 14: [Ph("five"), F("land")],
 15: [F("ustroops"), F("pow")],
 16: [F("powreg"), S("EVERY SS MAN: A BLOOD-GROUP TATTOO")],
 17: [F("powreg"), F("powreg")],
 18: [Ph("three", closeup=True, cap=False), S("NO TATTOO")],
 19: [F("liber"), F("interrog")],
 20: [F("pow"), S("DISCHARGED · \"FRITZ ULLMANN\"")],
 21: [F("interrog")],
 22: [F("farm"), F("village")],
 23: [F("farm"), F("town")],
 24: [F("nur"), F("nv46")],
 25: [F("medj"), Ph("dock")],
 26: [F("town"), F("medj"), F("town")],
 27: [F("alps"), F("bolz")],
 28: [F("ships"), F("bolz")],
 29: [F("bolz"), F("bolz"), F("bolz")],
 30: [F("shipdeck"), F("baport"), F("ba")],
 31: [F("alps"), F("bolz")],
 32: [Ph("peron"), F("ba"), F("argland")],
 33: [F("argland"), F("argfarm"), F("argfarm")],
 34: [S("SEPTEMBER 1955 · PERÓN OVERTHROWN"), F("argland")],
 35: [S("BUENOS AIRES, 1956 · THE WEST GERMAN EMBASSY"), T("THE NAME HE GAVE:", "JOSEF MENGELE"), F("argroad")],
 36: [Ph("m56"), F("argland")],
 37: [S("THREE YEARS · HIS REAL NAME AND ADDRESS ON FILE"), F("city")],
 38: [F("city"), F("court2"), F("officers")],
 39: [S("THE SWISS ALPS · 1956"), F("alps")],
 40: [T("NOT HIS UNCLE.", "HIS FATHER."), S("ROLF MENGELE · TWELVE YEARS OLD")],
 41: [S("BUENOS AIRES · 1958"), F("bapark"), F("riverport")],
 42: [F("riverport"), S("1958 · ARRESTED, THEN RELEASED"), Ph("m56", closeup=True, cap=False)],
 43: [F("court2"), S("5 JUNE 1959 · A WARRANT FOR HIS ARREST")],
 44: [S("BONN ASKS ARGENTINA TO HAND HIM OVER"), F("parriver")],
 45: [Ph("stroess"), F("parsold")],
 46: [F("parfarm"), F("parcattle"), F("parfarm")],
 47: [Ph("e42"), F("bapark")],
 48: [S("11 MAY 1960 · GARIBALDI STREET, BUENOS AIRES"), Ph("e42", closeup=True, cap=False), F("argroad")],
 49: [S("HIS OLD ADDRESS · EMPTY"), F("argland")],
 50: [F("air"), F("air")],
 51: [F("t_wide"), F("t_wide")],
 52: [Ph("hausner"), Ph("trial61", closeup=True, cap=False)],
 53: [F("rio"), F("brforest")],
 54: [F("parriver"), S("ASUNCIÓN: HE IS NO LONGER HERE")],
 55: [F("brfarm"), S("\"PETER HOCHBICHLER\" · A SWISS FARMHAND")],
 56: [F("brfarm"), F("brforest")],
 57: [F("brfarm"), F("brfarm")],
 58: [F("coffee"), F("brfarm")],
 59: [S("THOUSANDS OF PAGES · NOT ONE WORD OF REMORSE"), Ph("mbr", closeup=True, cap=False)],
 60: [F("dirtroad"), F("dirtroad"), F("dirtroad")],
 61: [S("THE ORDER: STOP")],
 62: [S("EGYPT · ROCKETS BUILT WITH GERMAN SCIENTISTS"), F("tlv")],
 63: [S("MOSSAD FILES · RELEASED 2017"), F("tlv")],
 69: [S("1971 · WOLFGANG GERHARD'S IDENTITY CARD"), F("spcity"), F("spcity")],
 70: [F("spsub"), F("spsub")],
 71: [F("spsub"), F("spcity")],
 72: [F("spcity"), F("spcity")],
 64: [Ph("wies"), F("parforest"), F("brforest")],
 65: [Ph("klars"), F("asun"), F("parfarm")],
 67: [S("1978 · THE BOYS FROM BRAZIL"), T("GREGORY PECK AS MENGELE", "A HOLLYWOOD FANTASY")],
 68: [F("spsub"), S("THE REAL MENGELE · AN OLD MAN IN A BUNGALOW")],
 73: [F("spcity"), F("brkids"), F("spcity")],
 66: [S("1977 · BEGIN REOPENS THE HUNT"), F("town"), F("city")],
 74: [F("brair"), S("ROLF MENGELE · ON A BORROWED PASSPORT")],
 75: [F("spcity"), S("A TREMBLING OLD MAN, IN TEARS")],
 76: [F("spcity"), Ph("album_sel", cap=False)],
 77: [S("HE INSISTED HE HAD HARMED NO ONE"), F("fenceA"), Ph("m44", closeup=True, cap=False)],
 78: [F("spcity"), S("HE NEVER TOLD THE POLICE")],
 79: [F("coast"), F("surf")],
 80: [F("beach"), S("7 FEBRUARY 1979 · DEAD AT 67")],
 81: [F("church"), S("EMBU · BURIED AS \"WOLFGANG GERHARD\"")],
 82: [F("coast"), S("SIX YEARS OF SILENCE")],
 83: [Ph("stroess", cap=False), S("AUGUST 1979 · PARAGUAY REVOKES HIS CITIZENSHIP")],
 84: [F("fenceA"), F("crowdA"), S("JANUARY 1985 · THE TWINS RETURN")],
 85: [Ph("kids", closeup=True, cap=False), S("MORE THAN 100 TWINS ANSWERED")],
 86: [S("JERUSALEM · FEBRUARY 1985"), F("kidsA")],
 87: [Ph("taylor"), Ph("hausner", closeup=True, cap=False)],
 88: [S("ISRAEL · WEST GERMANY · THE UNITED STATES"), F("city"), S("MORE THAN $3,000,000 IN REWARDS")],
 89: [F("town"), S("31 MAY 1985 · A POLICE SEARCH IN GÜNZBURG")],
 90: [S("AN ADDRESS IN BRAZIL · WOLFRAM AND LISELOTTE BOSSERT"), F("spcity"), F("church")],
 91: [F("brkids"), S("DIARIES · LETTERS · PHOTOGRAPHS"), F("spcity")],
 92: [S("6 JUNE 1985 · THE GRAVE IS OPENED"), Ph("skull")],
 93: [Ph("helmer"), Ph("helmer", closeup=True, cap=False), S("EYE SOCKETS · JAW · TEETH: A MATCH")],
 94: [S("AN OLD HIP FRACTURE · RECORDED IN HIS SS FILE"), Ph("five", closeup=True, cap=False)],
 95: [S("21 JUNE 1985 · \"WITHIN A REASONABLE SCIENTIFIC CERTAINTY\""), F("spcity"), F("spcity")],
 99: [F("rio")],
 96: [S("1992 · US JUSTICE DEPARTMENT REPORT"), F("ustroops")],
 97: [S("1992 · BRITISH SCIENTISTS COMPARE DNA"), S("THE BONES · ROLF · HIS MOTHER"), F("spcity")],
 98: [F("argfarm"), F("argfarm")],
 100: [T("NOT BY GENIUS.", "NOT BY DISGUISE."), F("fenceA")],
 101: [F("pow"), Ph("passport", cap=False)],
 102: [S("SOMEBODY ELSE'S PROBLEM"), F("crowdA")],
 103: [F("womenA"), S("1995 · AUSCHWITZ · EVA FORGIVES"), F("fenceA")],
 104: [S("EVA MOZES KOR · 1934-2019"), F("crowdA")],
 105: [S("2011 · THE DIARIES SOLD AT AUCTION"), F("spcity")],
 106: [F("spcity")],
 107: [F("aerialA"), F("fenceA")],
}
FALLBACK = {"spcity": ["spsub", "rio"], "spsub": ["spcity"], "town": ["village", "city"], "city": ["town"], "fenceA": ["barracks", "aerialA"],
            "crowdA": ["womenA"], "womenA": ["crowdA"], "kidsA": ["crowdA"], "pow": ["powreg", "ustroops"], "powreg": ["pow"], "ustroops": ["pow"],
            "bolz": ["alps"], "alps": ["bolz"], "argland": ["argroad", "argfarm"], "argroad": ["argland"], "ba": ["baport", "bapark"], "baport": ["riverport"],
            "bapark": ["ba"], "riverport": ["baport"], "brfarm": ["coffee", "brforest"], "brforest": ["brfarm", "parforest"], "parfarm": ["parcattle"],
            "asun": ["parriver"], "parriver": ["asun"], "beach": ["surf", "coast"], "surf": ["beach"], "church": ["spcity"], "air": ["brair"], "brair": ["air"],
            "t_wide": ["t_write"], "t_booth": ["t_write"], "medj": ["nur"], "court2": ["medj"], "liber": ["crowdA"], "interrog": ["court2"], "farm": ["village", "land"],
            "rio": ["santos"], "tlv": ["air"], "brkids": ["spcity"], "dirtroad": ["argroad"], "coffee": ["santos"]}
SYNC = {"24s0": ("NV", 213.3, "UNIVERSAL NEWSREEL · THE NUREMBERG VERDICT, OCTOBER 1946"),
        "44s0": ("PAR", 306.9, "ASUNCIÓN, PARAGUAY · \"PARAGUAY\", US OFFICE OF INTER-AMERICAN AFFAIRS, 1945"),
        "51s0": ("T", 30.5, "UNIVERSAL NEWSREEL · THE EICHMANN TRIAL, JERUSALEM, APRIL 1961"),
        "54s0": ("BS", 380.8, "SÃO PAULO · \"BRAZIL: SOUTH AMERICAN MEDLEY\", 1948")}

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
    out = f"media/clips/mg_{name}_{hk}.mp4"; p = f"{ENG}/{out}"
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
    out = f"media/photos/mg_{name}.jpg"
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

# film segments: name -> (path, start_s, end_s, description). Sources: US Government films (public domain):
# US Army "Nuremberg: Its Lesson for Today" (NARA 111-M-7596 / ARC 35957), Why We Fight (US Army, NARA ARC 36067/36068/36071),
# Signal Corps Nuremberg reels (111-ADC), and Universal Newsreel (donated to the National Archives, public domain).
# Footage of German forces inside these US films is shown illustratively (never captioned as a named person's unit).
R = "/home/user/footage/hitler/raw/"
J = "/home/user/footage/jsold/raw/"
R2 = R + "gov.archives.arc.35957.r2.usa.mpeg"
R3 = R + "gov.archives.arc.35957.r3.usa.mpeg"
R4 = R + "gov.archives.arc.35957.r4.usa.mpeg"
R6 = R + "gov.archives.arc.35957.r6.usa.mpeg"
R8 = R + "gov.archives.arc.35957.r8.usa.mpeg"
P33 = R + "1933-03-16_Hitlerites_Parade_In_Rain.mpeg"
FDR = R + "1938-11-16_FDR_Leads_Nation_Against_Nazi_Persecutions.mpeg"
RU = R + "1941-06-23_Nazis_War_On_Russia.mpeg"
GGU = R + "1945-05-08_Germany_Gives_Up.mpeg"
FP = R + "1945-05-10_Funeral_Pyres_of_Nazidom.mpeg"
EN = R + "1945-11-29_Nuremberg_War_Crimes_Trials_Open.mpeg"
DC = R + "1945-12-06_Nazis_Face_War_Crime_Evidence.mpeg"
V46 = R + "1946-10-08_21_Nazi_Chiefs_Guilty.mpeg"
SEG = {
    "r3_reich":   (R3, 6.0, 13.0, "Reichstag session, Berlin, 1930s (US Army film 'Nuremberg', 1948)"),
    "r3_march":   (R3, 252.0, 259.0, "German troops parade through a city street, late 1930s"),
    "r3_town":    (R3, 363.0, 373.0, "troops parading through a German town"),
    "r3_tanks":   (R3, 385.5, 398.0, "German armoured columns on the move, 1939"),
    "r3_poland":  (R3, 447.0, 482.0, "the invasion of Poland, September 1939: guns, tanks, motorcyclists, dive bombers"),
    "r3_fields":  (R3, 513.0, 536.0, "German infantry advance across open country, 1939"),
    "r3_ships":   (R3, 549.0, 566.0, "German troops and transport ships, spring 1940"),
    "r3_column":  (R3, 567.0, 578.0, "German troops march through a city, 1940"),
    "r4_april":   (R4, 27.0, 44.5, "'9 April 1940': German aircraft and paratroops over Norway"),
    "r4_may":     (R4, 85.5, 92.5, "'10 May 1940': the attack in the West"),
    "r4_advance": (R4, 159.0, 176.5, "German soldiers advance under fire, 1940"),
    "r4_snow":    (R4, 471.0, 512.0, "German soldiers on the Eastern Front in winter"),
    "r2_nbg":     (R2, 398.0, 440.0, "Nazi party parades at Nuremberg, 1930s"),
    "r2_reich2":  (R2, 321.0, 329.5, "Reichstag session, Kroll Opera House, Berlin"),
    "r2_rally2":  (R2, 575.0, 588.0, "Nazi party rally at night, 1930s"),
    "r2_docs":    (R2, 480.0, 500.0, "captured Nazi documents (US Army film 'Nuremberg', 1948)"),
    "r6_files":   (R6, 327.0, 341.0, "captured German files piled up for the prosecution"),
    "r6_court":   (R6, 362.0, 470.0, "the Nuremberg courtroom, 1946"),
    "r8_court":   (R8, 9.0, 60.0, "the Nuremberg courtroom, 1946"),
    "p33_gate":   (P33, 8.3, 38.0, "Nazi columns march through the Brandenburg Gate in the rain, 1933"),
    "ru_ranks":   (RU, 4.2, 16.0, "German troops, tanks and planes, June 1941 (Universal Newsreel)"),
    "ggu_ruins":  (GGU, 68.5, 79.5, "a ruined German city, 1945"),
    "ggu_crowd":  (GGU, 44.0, 68.0, "crowds celebrate victory in Europe, May 1945"),
    "fp_ruins":   (FP, 4.5, 55.0, "the ruins of Nuremberg, April 1945"),
    "en_court":   (EN, 17.3, 21.5, "the Nuremberg courtroom, wide, November 1945"),
    "en_jackson": (EN, 52.0, 100.0, "Robert Jackson at the Nuremberg tribunal, November 1945"),
    "dc_press":   (DC, 20.0, 40.0, "translators and press at Nuremberg, 1945"),
    "v_street":   (V46, 4.3, 15.8, "guarded streets of Nuremberg, October 1946"),
}

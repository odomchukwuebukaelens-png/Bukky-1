# film segments: name -> (path, start_s, end_s, description). Sources: US Government films (public domain: US Army
# Signal Corps, NARA 238/111) and Universal Newsreel (donated to the National Archives, public domain).
R = "/home/user/footage/hitler/raw/"
R1 = R + "gov.archives.arc.35957.r1.usa.mpeg"          # NARA "Nuremberg" (US Army, 1948), reels 1-8
R2 = R + "gov.archives.arc.35957.r2.usa.mpeg"
R6 = R + "gov.archives.arc.35957.r6.usa.mpeg"
R8 = R + "gov.archives.arc.35957.r8.usa.mpeg"
C5693 = R + "111-adc-5693.mp4"                         # NARA 111-ADC-5693, Signal Corps, Nuremberg, 3 Jan 1946
C5870 = R + "111-adc-5870.mp4"                         # NARA 111-ADC-5870, Signal Corps, Nuremberg, 16 Apr 1946
EN = R + "1945-11-29_Nuremberg_War_Crimes_Trials_Open.mpeg"   # Universal Newsreel
DC = R + "1945-12-06_Nazis_Face_War_Crime_Evidence.mpeg"
V46 = R + "1946-10-08_21_Nazi_Chiefs_Guilty.mpeg"
EI = R + "1961-04-13_Eichmann_trial.mpeg"
GA = R + "1942-01-07_Gen_Adolph_Takes_Over.mpeg"       # Hitler footage inside: Content ID risk
P33 = R + "1933-03-16_Hitlerites_Parade_In_Rain.mpeg"
FDR = R + "1938-11-16_FDR_Leads_Nation_Against_Nazi_Persecutions.mpeg"
RU = R + "1941-06-23_Nazis_War_On_Russia.mpeg"
BN = R + "1941-12-24_Big_News_of_1941.mpeg"
GGU = R + "1945-05-08_Germany_Gives_Up.mpeg"
FP = R + "1945-05-10_Funeral_Pyres_of_Nazidom.mpeg"
SEG = {
    "r1_palace":   (R1, 118.5, 129.5, "Palace of Justice, Nuremberg, exterior (1945)"),
    "r1_indict":   (R1, 135.0, 188.0, "the indictment: names of the accused"),
    "r1_jackson":  (R1, 200.0, 216.6, "Robert Jackson opens for the prosecution, 21 Nov 1945"),
    "r2_goering":  (R2, 243.0, 251.5, "Hermann Göring in the dock at Nuremberg (US Army film, 1948)"),
    "r2_nbg":      (R2, 398.0, 440.0, "Nazi party parades at Nuremberg, 1930s"),
    "r2_reich2":   (R2, 321.0, 329.5, "Reichstag session, Kroll Opera House, Berlin"),
    "r2_chanc":    (R2, 451.0, 474.0, "the Reich Chancellery, Berlin"),
    "r6_files":    (R6, 327.0, 341.0, "captured German files piled up for the prosecution"),
    "r6_files2":   (R6, 341.0, 348.5, "captured German files for the prosecution"),
    "r6_reader":   (R6, 349.0, 362.0, "the Nuremberg courtroom, 1946"),
    "r6_court":    (R6, 362.0, 470.0, "Nuremberg courtroom, 1946"),
    "r8_court":    (R8, 9.0, 60.0, "Nuremberg courtroom, 1946"),
    "r8_dock":     (R8, 516.0, 545.0, "the defendants' dock, Nuremberg"),
    "c_ohl":       (C5693, 177.0, 199.5, "Otto Ohlendorf in the witness box, Nuremberg, 3 Jan 1946"),
    "c_court16":   (C5870, 80.0, 108.0, "Nuremberg courtroom, April 1946"),
    "en_jackson":  (EN, 52.0, 100.0, "Robert Jackson at the Nuremberg tribunal, Nov 1945"),
    "r2_docs":     (R2, 480.0, 500.0, "captured Nazi documents (US Army film 'Nuremberg', 1948)"),
    "r2_sa":       (R2, 120.0, 140.0, "SA men in Germany, 1930s (US Army film 'Nuremberg', 1948)"),
    "r2_rally2":   (R2, 575.0, 588.0, "Nazi party rally at night, 1930s"),
    "r6_court2":   (R6, 470.0, 590.0, "Nuremberg courtroom, 1946"),
    "r8_court2":   (R8, 60.0, 330.0, "Nuremberg courtroom, 1946"),
    "v_def2":      (V46, 156.0, 184.0, "the defendants hear the verdicts, Nuremberg, Oct 1946"),
    "v_def3":      (V46, 256.0, 264.0, "the defendants' dock, Oct 1946"),
    "en_gate":     (EN, 8.6, 12.6, "guard at the gate of the Nuremberg Palace of Justice"),
    "en_court":    (EN, 17.3, 21.5, "the Nuremberg courtroom, wide"),
    "en_defend":   (EN, 38.9, 51.5, "the defendants' dock at Nuremberg"),
    "dc_dock":     (DC, 4.3, 19.5, "defendants in the dock, Dec 1945"),
    "dc_press":    (DC, 20.0, 40.0, "translators and press at Nuremberg"),
    "v_street":    (V46, 4.3, 15.8, "guarded streets of Nuremberg, Oct 1946"),
    "v_dock":      (V46, 68.0, 92.0, "the defendants' dock, Nuremberg, 1946"),
    "ei_head":     (EI, 79.5, 86.6, "Adolf Eichmann with headphones, Jerusalem, 1961"),
    "ei_judges":   (EI, 36.0, 45.0, "the judges of the Eichmann trial, Jerusalem, 1961"),
    "ei_calm":     (EI, 102.0, 107.5, "Adolf Eichmann in court, Jerusalem, 1961"),
    "ei_stand":    (EI, 47.5, 52.5, "Adolf Eichmann standing in court, Jerusalem, 1961"),
    "ga_title":    (GA, 0.3, 9.6, "Universal Newsreel title: 'Gen. Adolf Takes Over - By Intuition!' (Jan 1942)"),
    "ga_parade":   (GA, 10.3, 35.5, "Hitler and SS columns (Universal Newsreel, 1942)"),
    "ga_speech":   (GA, 36.2, 41.0, "Hitler speaking (Universal Newsreel, 1942)"),
    "ga_march":    (GA, 41.0, 52.0, "SS columns marching (Universal Newsreel, 1942)"),
    "p33_title":   (P33, 0.4, 7.4, "Newsreel title, March 1933: 'Hitlerites parade in rain to demonstrate great Nazi strength'"),
    "p33_gate":    (P33, 8.3, 38.0, "Nazi columns march through the Brandenburg Gate in the rain, 1933"),
    "fdr_desk":    (FDR, 4.2, 8.0, "President Roosevelt at his desk, November 1938"),
    "ru_ranks":    (RU, 4.2, 16.0, "German troops, tanks and planes, June 1941 (Universal Newsreel)"),
    "ru_para":     (RU, 20.0, 31.0, "paratroops over the eastern front, 1941"),
    "bn_pearl":    (BN, 367.0, 381.0, "Pearl Harbor burning, 7 Dec 1941"),
    "bn_head":     (BN, 383.5, 388.0, "headlines: 'War is declared'"),
    "ggu_title":   (GGU, 0.3, 3.8, "Universal Newsreel title: 'Germany Gives Up!' (May 1945)"),
    "ggu_crowd":   (GGU, 44.0, 68.0, "crowds celebrate victory in Europe, May 1945"),
    "ggu_ruins":   (GGU, 68.5, 79.5, "ruined German city, 1945"),
    "ggu_rally":   (GGU, 97.0, 118.0, "Nazi rally with swastika banners (newsreel retrospective)"),
    "fp_ruins":    (FP, 4.5, 55.0, "the ruins of Nuremberg, April 1945"),
}

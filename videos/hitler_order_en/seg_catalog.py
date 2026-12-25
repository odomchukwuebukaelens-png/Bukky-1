# film segments: name -> (path, start_s, end_s, description). All reels are US Government (public domain) or Universal Newsreel
# (released to the public domain via the National Archives). Paths under /home/user/footage/hitler/raw/.
R = "/home/user/footage/hitler/raw/"
R1 = R + "gov.archives.arc.35957.r1.usa.mpeg"          # NARA 238.2 "Nuremberg" (US Army, 1948), reel 1
EN = R + "1945-11-29_Nuremberg_War_Crimes_Trials_Open.mpeg"   # Universal Newsreel, 29 Nov 1945
EI = R + "1961-04-13_Eichmann_trial.mpeg"              # Universal Newsreel, 13 Apr 1961
GA = R + "1942-01-07_Gen_Adolph_Takes_Over.mpeg"       # Universal Newsreel, 7 Jan 1942 (Hitler footage inside: Content ID risk)
SEG = {
    "r1_palace":   (R1, 118.5, 129.5, "Palace of Justice, Nuremberg, exterior (1945)"),
    "r1_indict":   (R1, 135.0, 188.0, "the indictment: names of the accused"),
    "r1_crest":    (R1, 195.2, 199.6, "Nuremberg courtroom, judges' bench"),
    "r1_jackson":  (R1, 200.0, 216.6, "Robert Jackson opens for the prosecution, 21 Nov 1945"),
    "en_gate":     (EN, 8.6, 12.6, "guard at the Nuremberg prison gate"),
    "en_paper":    (EN, 12.9, 17.0, "a trial pass held in hand"),
    "en_court":    (EN, 17.3, 21.5, "the Nuremberg courtroom, wide"),
    "en_defend":   (EN, 38.9, 51.5, "the defendants' dock at Nuremberg"),
    "ei_booth":    (EI, 14.5, 21.5, "Eichmann's glass booth, Jerusalem, 1961"),
    "ei_stand":    (EI, 47.5, 66.0, "Adolf Eichmann standing in court, Jerusalem, 1961"),
    "ga_speech":   (GA, 36.2, 41.0, "Hitler speaking (Universal Newsreel, 1942)"),
    "ga_march":    (GA, 41.0, 52.0, "SS columns marching (Universal Newsreel, 1942)"),
}

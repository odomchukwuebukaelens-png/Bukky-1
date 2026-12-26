# film segments: name -> (path, start_s, end_s, description). All US Government films or Universal/United newsreels
# held by the US National Archives (public domain). Ranges must not overlap with the SYNC ranges in desk_plan.py.
R = "/home/user/footage/hitler/raw/"
EI = R + "1961-04-13_Eichmann_trial.mpeg"              # Universal Newsreel, April 1961
A10005 = R + "111-adc-10005.mp4"                       # NARA 111-ADC-10005, Signal Corps, Nuremberg judgment
R5 = R + "gov.archives.arc.35957.r5.usa.mpeg"          # NARA "Nuremberg" (US Army, 1948), reel 5
C5870 = R + "111-adc-5870.mp4"                         # NARA 111-ADC-5870, Signal Corps, Nuremberg, April 1946
UN = "/home/user/footage/vrba/raw/un_1006.mpeg"        # United News 1006 (NARA ARC 39125), June 1944
PO = "/home/user/footage/pope/src/un39130.mp4"         # United News (NARA ARC 39130), June 1944
FD = "/home/user/footage/fdr_src/sotu42.mp4"           # FDR Library / NARA, State of the Union, 6 Jan 1942
SEG = {
    "ei_box":    (EI, 31.4, 36.2, "Adolf Eichmann in the prisoner's box, Jerusalem, 1961"),
    "un_b17a":   (UN, 36.0, 46.0, "US heavy bombers in flight, June 1944 (United News)"),
    "un_bombs":  (UN, 53.5, 60.0, "US bombers over marshalling yards in Hungary, June 1944 (United News)"),
    "un_b17b":   (UN, 62.0, 72.0, "a B-17 releasing bombs, June 1944 (United News)"),
    "un_smoke":  (UN, 72.0, 81.0, "bomb smoke over rail targets, June 1944 (United News)"),
    "po_aud":    (PO, 319.0, 327.8, "Pope Pius XII receives Allied soldiers, Rome, June 1944 (United News)"),
    "fdr_spk":   (FD, 200.0, 224.0, "President Roosevelt addresses Congress, 1942"),
    "c5870_gal": (C5870, 196.0, 228.0, "the press and visitors' gallery at Nuremberg, April 1946"),
}

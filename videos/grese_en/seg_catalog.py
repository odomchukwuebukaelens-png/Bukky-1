# film segments: name -> (path, start_s, end_s, description). Public domain only:
# - NARA 111-ADC-10263 "Belsen Concentration Camp" (US Army Signal Corps; the Belsen section of the US film shown at
#   Nuremberg, made from British army footage). Only non-graphic ranges are listed; everything else is excluded.
# - NARA 111-ADC-4427 (US Army Signal Corps, Hameln, 1945): only the street shot; the rest is a US parade / Lorient.
# - Universal Newsreel, 29 Nov 1945, "Nuremberg War Crimes Trial Opens" (public domain, Internet Archive). Ranges
#   8-22 and 38.9-100 were used in earlier videos (gcy_en, hitler_order_en, jsold_en) and are not listed.
R = "/home/user/footage/grese/raw/"
B10 = R + "B10263.mp4"
HAM = R + "H18228.mp4"
EN = R + "1945-11-29_Nuremberg_War_Crimes_Trials_Open.mpeg"
# United News newsreel 176, 1945 (US Office of War Information; NARA 208-UN-176, ARC 39084, CC0), part 5 "Belsen Death
# Camp Leaders Meet Justice": the British military court at Lüneburg. 379-383 (Kramer close-up, same shot as the
# Belsen reel) and 430+ (atrocity footage) are excluded.
UN = R + "UN176.mpeg"
SEG = {
    # Belsen, April 1945 (111-ADC-10263)
    "b_kramer":  (B10, 272.2, 279.8, "Josef Kramer under British guard, Belsen, April 1945"),
    "b_kramer2": (B10, 280.3, 291.6, "Kramer is led out by British soldiers, Belsen, April 1945"),
    "b_road":    (B10, 266.2, 271.6, "the camp road and a watchtower, Belsen, April 1945"),
    "b_ss":      (B10, 292.3, 299.8, "SS men of the Belsen staff lined up under British guard, April 1945"),
    "b_ssman":   (B10, 300.2, 304.8, "an SS man of the Belsen staff, April 1945"),
    "b_sswomen": (B10, 494.2, 508.6, "SS women of the Belsen staff at a hut door, under British guard, April 1945"),
    # Hameln (111-ADC-4427)
    "h_road":    (HAM, 10.4, 17.2, "a road in Hameln, 1945 (US Army Signal Corps)"),
    # Nuremberg, November 1945 (Universal Newsreel)
    "e_mp":      (EN, 22.3, 27.7, "defendants and US military police, Nuremberg, November 1945 (Universal Newsreel)"),
    "e_bench":   (EN, 32.0, 38.6, "the bench of the International Military Tribunal, Nuremberg, November 1945"),
    "e_court":   (EN, 100.2, 111.0, "the Nuremberg courtroom, November 1945"),
    "e_dockw":   (EN, 117.5, 128.5, "the defendants' dock at Nuremberg, November 1945"),
    # Lüneburg, autumn 1945 (United News 176)
    "u_door":    (UN, 371.2, 373.8, "British guards at the courtroom door, Belsen trial, Lüneburg, 1945 (United News)"),
    "u_truck":   (UN, 374.2, 378.6, "the accused arrive by lorry at the court, Lüneburg, 1945"),
    "u_unload":  (UN, 383.2, 386.8, "male accused climb down under British guard, Lüneburg, 1945"),
    "u_women":   (UN, 389.2, 396.8, "the women accused climb down from the lorry, Lüneburg, 1945"),
    "u_women2":  (UN, 397.2, 402.6, "women accused walk into the court under British guard, Lüneburg, 1945"),
    "u_dock":    (UN, 403.2, 408.8, "the converted gymnasium: the dock and the court, Lüneburg, 1945"),
    "u_dock2":   (UN, 409.2, 411.8, "the accused in the dock, Lüneburg, 1945"),
    "u_dock3":   (UN, 412.2, 417.8, "the 45 accused in the dock, Lüneburg, 1945"),
    "u_bench":   (UN, 418.2, 420.8, "the British military court at its bench, Lüneburg, 1945"),
    "u_kramer":  (UN, 421.2, 425.6, "Josef Kramer (No. 1) in the dock, Lüneburg, 1945"),
    "u_grese":   (UN, 426.0, 429.4, "Irma Grese (No. 9) and Ilse Lothe (No. 10) in the dock, Lüneburg, 1945"),
}

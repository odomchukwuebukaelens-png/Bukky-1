# film segments: name -> (path, start_s, end_s, description). All US Government films (public domain):
# US Army Signal Corps unedited reels of the Nuremberg trial (NARA RG 111-ADC). The two USHMM copies
# (111-ADC-5874, 5875; "To the best of the Museum's knowledge, this material is in the public domain") are
# cropped to remove the burned-in time code (U5874c / U5875c).
H = "/home/user/footage/hoess/raw/"
U74 = H + "U5874c.mp4"   # 111-ADC-5874, Munich 105, 15 April 1946: Kauffmann questions Höss; CU Höss; judges
U75 = H + "U5875c.mp4"   # 111-ADC-5875, Munich 120, April 1946: tribunal, dock (Göring, Hess, Frank, Rosenberg...)
C70 = H + "C5870.mp4"    # 111-ADC-5870, Munich 111, 16 April 1946
C50 = H + "C5850.mp4"    # 111-ADC-5850, Munich 102, 12 April 1946
C71 = H + "C5871.mp4"    # 111-ADC-5871, Munich 112, April 1946
C52 = H + "C5852.mp4"    # 111-ADC-5852, Munich 13, Feb 1946
PJG = "/home/user/footage/gcy/raw/A5913.mp4"   # 111-ADC-5913, Palace of Justice guards, Nuremberg, 15 April 1946 (ranges not used in the Göring video)
C27 = H + "C5727.mp4"    # 111-ADC-5727, Paris 489/510: Der Stürmer pages shown in court; courtroom
SEG = {
    # 15 April 1946: Höss in court (111-ADC-5874)
    "u_lect":   (U74, 1.0, 24.5, "Kaltenbrunner's counsel Dr. Kurt Kauffmann at the lectern, 15 April 1946"),
    "u_box":    (U74, 49.5, 68.0, "Rudolf Höss in the witness box between two guards, 15 April 1946"),
    "u_room":   (U74, 69.0, 88.0, "the courtroom, US military police behind the dock, 15 April 1946"),
    "u_lect2":  (U74, 90.0, 108.0, "counsel at the lectern, 15 April 1946"),
    "u_def":    (U74, 110.0, 128.0, "defence counsel at their desks, 15 April 1946"),
    "u_room2":  (U74, 129.0, 162.0, "the courtroom, 15 April 1946"),
    "u_lect3":  (U74, 164.0, 183.5, "counsel at the lectern, 15 April 1946"),
    "u_lect4":  (U74, 286.0, 330.0, "counsel at the lectern before the bench, April 1946"),
    "u_wide2":  (U74, 334.0, 398.0, "the courtroom: counsel, secretaries and the bench, April 1946"),
    # 186.0-222.9 is the archive-sound clip (Höss's own voice over his close-up); 229-268 the judges (sound clip picture)
    # April 1946 courtroom (111-ADC-5875)
    "v_bench":  (U75, 1.0, 14.5, "the tribunal at the bench, April 1946"),
    "v_court":  (U75, 16.0, 40.0, "the courtroom from above, April 1946"),
    "v_pros":   (U75, 42.0, 66.0, "the prosecution at work, April 1946"),
    "v_court2": (U75, 82.0, 108.0, "the courtroom, April 1946"),
    "v_goering": (U75, 167.0, 184.5, "Göring in the dock, hand over his eyes; Hess beside him, April 1946"),
    "v_gall":   (U75, 186.0, 206.0, "the courtroom and gallery, April 1946"),
    "v_goer2":  (U75, 371.0, 400.0, "Göring making notes in the dock, April 1946"),
    "v_dockrow": (U75, 448.0, 490.0, "the second row of the dock: Frank (dark glasses), Rosenberg and others, April 1946"),
    # 16 April 1946 (111-ADC-5870); ranges chosen to avoid 80-108 (Hitler-order video) and 196-228 (Vrba video)
    "w_wide":   (C70, 342.0, 372.0, "the courtroom, 16 April 1946"),
    "w_press":  (C70, 172.0, 195.0, "the press gallery listening on headphones, April 1946"),
    "w_press2": (C70, 229.0, 240.0, "journalists in the press gallery, April 1946"),
    "w_court":  (C70, 270.0, 330.0, "the courtroom, April 1946"),
    # 12 April 1946 (111-ADC-5850)
    "x_wide":   (C50, 16.0, 40.0, "the courtroom, 12 April 1946"),
    "x_court":  (C50, 106.0, 140.0, "the courtroom, April 1946"),
    "x_box":    (C50, 141.0, 168.0, "the witness box and the courtroom, April 1946"),
    "x_table":  (C50, 322.0, 356.0, "lawyers' tables, April 1946"),
    # April 1946 (111-ADC-5871)
    "y_wide":   (C71, 17.0, 58.0, "the courtroom from the gallery, April 1946"),
    "y_dock":   (C71, 112.0, 140.0, "the dock, April 1946"),
    "y_bench":  (C71, 228.0, 262.0, "the bench and the flags of the four powers, April 1946"),
    "y_dock2":  (C71, 420.0, 474.0, "defendants reading in the dock, an MP beside them, April 1946"),
    # Der Stürmer shown in court (111-ADC-5727)
    "z_sturmer": (C27, 18.0, 50.0, "pages of Der Stürmer shown as evidence at Nuremberg"),
    "c_dock":   (C27, 82.0, 130.0, "the defendants in the dock, white-helmeted US guards behind them, 1946"),
    "c_tables": (C27, 332.0, 380.0, "counsel at their tables in the Nuremberg courtroom, 1946"),
    "c_bench":  (C27, 492.0, 540.0, "the tribunal's bench and the four flags, 1946"),
    # Palace of Justice, 15 April 1946 (111-ADC-5913)
    "j_facade": (PJG, 292.0, 302.0, "the Palace of Justice, Nuremberg, flags over the entrance, 15 April 1946"),
    "j_drill":  (PJG, 150.0, 190.0, "white-helmeted US guards in the courtyard of the Palace of Justice, 15 April 1946"),
    "j_march":  (PJG, 200.0, 250.0, "US guards march across the courtyard of the Palace of Justice, 15 April 1946"),
    "j_guards": (PJG, 378.0, 418.0, "US guards line up outside the Palace of Justice, 15 April 1946"),
}

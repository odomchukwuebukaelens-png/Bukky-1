# film segments: name -> (path, start_s, end_s, description). All US Government films (public domain):
# US Army Signal Corps reels (NARA RG 111-ADC), the US Army film "Nuremberg: Its Lesson for Today" (NARA ARC 35957),
# and Universal Newsreel (donated to the National Archives, public domain).
G = "/home/user/footage/gcy/raw/"
R = "/home/user/footage/hitler/raw/"
CAP = G + "A4420.mp4"     # 111-ADC-4420: Goering, Kitzbuhel, Austria; Goering at Seventh US Army (May 1945)
FAM = G + "A9771.mp4"     # 111-ADC-9771: Mrs. Hermann Goering and daughter (1945)
PJG = G + "A5913.mp4"     # 111-ADC-5913: Palace of Justice guards, Nuremberg (15 April 1946)
SEC = G + "A10012.mp4"    # 111-ADC-10012: Sentencing of Nazi leaders at Nuremberg (Oct 1946): security around the court
D21 = G + "A10021.mp4"    # 111-ADC-10021: final verdict, roll 3 (Sept/Oct 1946)
D16 = G + "A10016.mp4"    # 111-ADC-10016: sentencing reel, the dock
D17 = G + "A10017.mp4"
D07 = G + "A10007.mp4"
D14 = G + "A10014.mp4"
D19 = G + "A10019.mp4"
D11 = G + "A10011.mp4"
D09 = G + "A10009.mp4"
R3 = R + "gov.archives.arc.35957.r3.usa.mpeg"
R8 = R + "gov.archives.arc.35957.r8.usa.mpeg"
EN = R + "1945-11-29_Nuremberg_War_Crimes_Trials_Open.mpeg"
DC = R + "1945-12-06_Nazis_Face_War_Crime_Evidence.mpeg"
LOOT = R + "1945-06-04_Allies_Sieze_German_Loot_and_Criminals.mpeg"
FDR = R + "1938-11-16_FDR_Leads_Nation_Against_Nazi_Persecutions.mpeg"
SEG = {
    # May 1945: Goering in American hands (Signal Corps)
    "g_balc1":  (CAP, 17.0, 31.0, "Göring with American officers on a balcony, Kitzbühel, May 1945 (US Army Signal Corps)"),
    "g_close":  (CAP, 31.5, 52.0, "Göring, smiling, wearing his Knight's Cross, May 1945"),
    "g_balc2":  (CAP, 52.5, 61.5, "Göring and US officers on the balcony, May 1945"),
    "g_luft":   (CAP, 116.0, 137.5, "Göring with a Luftwaffe officer and Americans, May 1945"),
    "g_point":  (CAP, 68.6, 83.0, "a US officer shows Göring inside, May 1945"),
    "g_hq":     (CAP, 87.0, 106.0, "a street at US Seventh Army headquarters, May 1945; Göring's car arrives"),
    "g_car":    (CAP, 106.0, 115.8, "Göring beside his car at Seventh Army headquarters, May 1945"),
    "g_car2":   (CAP, 170.5, 186.0, "American soldiers at Göring's car, May 1945"),
    "g_car3":   (CAP, 186.0, 199.5, "American soldiers search Göring's car, May 1945"),
    "g_walk":   (CAP, 199.8, 207.0, "Göring is led away by American soldiers, May 1945"),
    "g_room":   (CAP, 207.2, 221.0, "Göring seated indoors under guard, May 1945"),
    "g_walk2":  (CAP, 221.5, 237.0, "Göring walks between American soldiers, May 1945"),
    "g_door":   (CAP, 237.5, 253.5, "an American soldier carries items into Göring's quarters, May 1945 (not Göring)"),
    "g_guard":  (CAP, 254.0, 273.5, "an American sentry posted outside Göring's quarters, May 1945"),
    "g_door2":  (CAP, 274.0, 287.0, "an American guard at the door of Göring's quarters, May 1945"),
    "e_table":  (FAM, 20.0, 28.0, "Emmy Göring and her daughter Edda, filmed by the US Army, 1945"),
    "e_emmy":   (FAM, 28.5, 34.0, "Emmy Göring, 1945"),
    "e_edda":   (FAM, 34.5, 40.0, "Edda Göring, 1945"),
    "e_stairs": (FAM, 40.5, 50.5, "Emmy and Edda Göring with American soldiers, 1945"),
    "e_garden": (FAM, 51.0, 76.0, "Emmy and Edda Göring at a garden table, 1945"),
    "loot":     (LOOT, 69.0, 81.5, "paintings and sculpture from Göring's looted collection, found by US troops, 1945 (Universal Newsreel)"),
    "fdr_shop": (FDR, 7.8, 13.6, "a damaged Jewish-owned shop in Germany after the November 1938 pogrom (Universal Newsreel, Nov 1938)"),
    # Nuremberg 1945-46
    "p_sentry": (PJG, 18.0, 31.0, "the guard post at the Palace of Justice, Nuremberg, April 1946 (US Army Signal Corps)"),
    "p_sentry2":(PJG, 34.0, 59.5, "a white-helmeted sentry at the Palace of Justice gate, April 1946"),
    "p_gate":   (PJG, 60.0, 67.5, "guards check people at the court gate, April 1946"),
    "p_sentry3":(PJG, 68.0, 100.0, "visitors pass the sentry box at the Palace of Justice, April 1946"),
    "p_cp":     (PJG, 100.5, 113.0, "sign: 'Command Post, Enclave Nürnberg-Fürth', April 1946"),
    "p_bn":     (PJG, 113.5, 126.0, "the guard post of the 3rd Battalion, 26th Infantry Regiment, Nuremberg, April 1946"),
    "p_mp":     (PJG, 418.0, 470.0, "white-helmeted American guards in formation outside the Palace of Justice, April 1946"),
    "en_ext":   (EN, 8.0, 12.0, "the Palace of Justice, Nuremberg, November 1945 (Universal Newsreel)"),
    "en_court": (EN, 17.9, 22.0, "the Nuremberg courtroom, November 1945"),
    "en_dock":  (EN, 40.0, 52.0, "the defendants in the dock, Göring at the front, November 1945"),
    "dc_dock":  (DC, 6.5, 19.5, "the defendants in the dock confer, December 1945 (Universal Newsreel)"),
    "dc_chart": (DC, 48.0, 56.0, "the prosecution's chart of the Nazi leadership in the courtroom, December 1945"),
    "r3_court": (R3, 303.8, 336.0, "the Nuremberg courtroom during the trial (US Army film 'Nuremberg', 1948)"),
    "r3_docs":  (R3, 337.0, 345.5, "captured German documents used as evidence at Nuremberg"),
    # the judgment, Sept-Oct 1946
    "s_guards": (SEC, 8.0, 15.0, "American guards outside the court, October 1946 (US Army Signal Corps)"),
    "s_box":    (SEC, 15.0, 23.0, "military police at the court gate, October 1946"),
    "s_jeep":   (SEC, 26.0, 35.0, "a military police jeep patrols, October 1946"),
    "s_rifles": (SEC, 40.0, 47.5, "armed guards at the courthouse, October 1946"),
    "s_tank":   (SEC, 48.0, 59.5, "an armoured car and infantry outside the Palace of Justice, October 1946"),
    "s_line":   (SEC, 60.0, 67.5, "a line of American guards, October 1946"),
    "s_tank2":  (SEC, 72.0, 87.5, "armoured cars guard the court, October 1946"),
    "s_traffic":(SEC, 88.0, 95.5, "street barricades around the court, October 1946"),
    "s_pass":   (SEC, 96.0, 120.0, "guards check passes at the court, October 1946"),
    "s_street": (SEC, 124.0, 135.5, "traffic halted outside the court, October 1946"),
    "s_queue":  (SEC, 136.0, 147.5, "people queue at a checkpoint near the court, October 1946"),
    "s_check":  (SEC, 148.0, 163.5, "a pass office outside the Palace of Justice, October 1946"),
    "s_halt":   (SEC, 164.0, 171.5, "a 'Stop - Halt - Detour' barricade, October 1946"),
    "s_facade": (SEC, 215.2, 236.5, "the Palace of Justice and the Allied flags, October 1946"),
    "s_tank3":  (SEC, 184.0, 199.5, "an armoured car at the courthouse railings, October 1946"),
    "s_mps":    (SEC, 200.0, 215.5, "military policemen on an armoured car, October 1946"),
    "d21_g1":   (D21, 17.0, 43.5, "Göring in the dock, headphones on, during the reading of the judgment, 1946"),
    "d21_g2":   (D21, 59.6, 70.0, "Göring in the dock in dark glasses and headphones, during the judgment, 1946"),
    "d21_g3":   (D21, 277.0, 290.0, "Göring (front left, dark glasses) in the dock, 1946"),
    "d21_wide": (D21, 70.5, 90.0, "the dock during the reading of the judgment, Sept-Oct 1946"),
    "d21_court":(D21, 93.0, 113.0, "the courtroom during the reading of the judgment, 1946"),
    "d16_dock": (D16, 10.0, 160.0, "the defendants in the dock, Göring at the front left, during the judgment, 1946"),
    "d17_dock": (D17, 70.0, 130.0, "Göring and the defendants in the dock, 1946"),
    "d17_dock2":(D17, 130.0, 200.0, "the defendants listen to the judgment, 1946"),
    "d07_dock": (D07, 106.0, 150.0, "defendants in the dock during the judgment, 1946"),
    "d07_judge":(D07, 214.0, 276.0, "Lord Justice Lawrence, president of the tribunal, at the bench, 1946"),
    "d07_rise": (D07, 330.0, 400.0, "the defendants rise and leave the dock after the judgment, 1946"),
    "d14_bench":(D14, 78.0, 105.5, "the judges of the tribunal at the bench, 1946"),
    "d14_read": (D14, 425.0, 500.0, "a judge reads the judgment, 1946"),
    "d19_bench":(D19, 70.0, 184.0, "the judges read the judgment, 1946"),
    "d11_bench":(D11, 160.0, 330.0, "the British and American judges at the bench, 1946"),
    "d09_dock": (D09, 40.0, 125.0, "the dock under guard during the judgment, 1946"),
    # the prison at night (US Army film 'Nuremberg', 1948)
    "r8_corr":  (R8, 614.6, 621.5, "the Nuremberg prison corridor at night (US Army film 'Nuremberg', 1948)"),
    "r8_win":   (R8, 621.6, 627.5, "a barred cell window of the Nuremberg prison"),
    "r8_wall":  (R8, 628.0, 641.0, "the wall of the Nuremberg prison"),
}

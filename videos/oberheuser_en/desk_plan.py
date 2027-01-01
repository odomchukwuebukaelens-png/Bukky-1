"""Settings read by tools/desk/post_cta.py for the Oberheuser video (the picture is built by plan_fs.py)."""
GAP = 0.9
CTA = [(1, 1.0, 3.0), (80, "subscribe", "bell")]  # beat 1: visual-only call (seconds into the beat); beat 80: spoken open-loop call
SYNC = {6: [("7s0", 350.9, 426.3)], 51: [("51s0", 29.5, 57.6)], 53: [("53s0", 100.9, 133.6)], 54: [("54s0", 186.4, 249.2)],
        59: [("59s0", 262.4, 309.0)], 64: [("64s0", 70.8, 106.3)]}
# Original sound from the Doctors' Trial (US army film, USHMM/NARA, public domain). English speech is subtitled as spoken
# (checked against the official English text in Trials of War Criminals, Vols. I-II, where it survives);
# her German answers are our own translation, marked as such; her final statement uses the official English translation (Vol. II).
SUBS = {
    "7s0": [(0.9, 4.2, "TELFORD TAYLOR: The victims of these crimes are numbered in the hundreds of thousands."),
            (5.5, 12.2, "A handful only are still alive; a few of the survivors will appear in this courtroom."),
            (14.1, 21.7, "But most of these miserable victims were slaughtered outright or died in the course of the tortures to which they were subjected."),
            (23.7, 26.1, "For the most part they are nameless dead."),
            (27.5, 32.2, "To their murderers, these wretched people were not individuals at all."),
            (33.4, 37.1, "They came in wholesale lots and were treated worse than animals."),
            (38.7, 48.6, "They were 200 Jews in good physical condition, 50 gypsies, 500 tubercular Poles, or 1,000 Russians."),
            (50.3, 63.7, "The victims of these crimes are numbered among the anonymous millions who met death at the hands of the Nazis and whose fate is a hideous blot on the page of modern history."),
            (65.8, 70.4, "The charges against these defendants are brought in the name of the United States of America."),
            (72.0, 74.9, "They are being tried by a court of American judges.")],
    "53s0": [(0.5, 12.7, "PROSECUTOR: Well, do you consider the cases wherein you injected persons as being typical euthanasia cases, as you know euthanasia from this courtroom?"),
             (22.5, 32.2, "OBERHEUSER: I can only say that in my case it was medical help for suffering patients in their death agony. [our translation]")],
    "51s0": [(2.4, 15.6, "PROSECUTOR: And in your affidavit in connection with these lethal injections, you admit that you gave five or six lethal injections, is that correct?"),
             (18.6, 20.0, "OBERHEUSER: Nein. [No.]"),
             (26.4, 27.8, "OBERHEUSER: Nein. [No.]")],
    "54s0": [(0.4, 6.6, "PROSECUTOR: Miss Oberheuser, were you ever awarded the Iron Cross?"),
             (10.7, 11.8, "OBERHEUSER: Nein. [No.]"),
             (12.4, 18.3, "Were you ever given any awards or medals?"),
             (20.6, 21.8, "OBERHEUSER: Ja. [Yes.]"),
             (22.4, 24.7, "What did you get, what award?"),
             (29.2, 34.6, "OBERHEUSER: If I remember correctly, I believe it was the War Merit Medal. [our translation]"),
             (38.2, 41.8, "And for what reason did you receive that medal?"),
             (46.4, 47.8, "OBERHEUSER: I don't know. [our translation]"),
             (48.6, 53.3, "Was it for your participation in the sulfanilamide experiments?"),
             (57.6, 58.8, "OBERHEUSER: Certainly not that. [our translation]"),
             (59.0, 62.7, "PROSECUTOR: I have no further questions.")],
    "59s0": [(0.7, 19.8, "OBERHEUSER: I have nothing to add to the statements I have made from the witness box under oath."),
             (21.0, 31.9, "In administering therapeutical care, following established medical principles, as a woman in a difficult position, I did the best I could."),
             (33.4, 46.0, "Moreover, I fully agree with the statements made by my defense counsel and will refrain, at this late stage of the trial, from making any further statements.")],
    "64s0": [(0.6, 7.7, "PRESIDING JUDGE: Herta Oberheuser, Military Tribunal I has found and adjudged you guilty of war crimes and crimes against humanity"),
             (7.7, 13.4, "as charged under the indictment heretofore filed against you."),
             (14.7, 18.5, "For your said crimes on which you have been and now stand convicted,"),
             (19.4, 23.2, "Military Tribunal I sentences you, Herta Oberheuser,"),
             (23.8, 28.9, "to imprisonment for a term of twenty years, to be served at such prison or prisons,"),
             (29.4, 35.0, "or other appropriate place of confinement, as shall be determined by competent authority.")],
}

# the Taylor clip is id "7s0" but follows beat 6
SYNC[7] = SYNC[6]

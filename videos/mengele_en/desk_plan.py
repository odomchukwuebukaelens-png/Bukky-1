"""Settings read by tools/desk/post_cta.py for the Mengele video (the picture is built by plan_fs.py)."""
GAP = 0.9
CTA = [(5, "subscribe", "bell"), (99, "subscribe", "bell")]
SYNC = {24: [("24s0", 213.3, 230.9)], 44: [("44s0", 306.9, 318.2)], 51: [("51s0", 30.5, 48.0)], 54: [("54s0", 380.8, 393.8)]}
# Archive sound, in English; subtitled so the words can be read as well as heard.
SUBS = {
    "24s0": [(0.1, 1.9, "Sir Geoffrey Lawrence pronounces sentence."),
             (2.1, 4.6, "\"Defendant Hermann Wilhelm Göring.\""),
             (5.6, 10.3, "\"On the counts of the indictment on which you have been convicted,\""),
             (11.7, 17.5, "\"the International Military Tribunal sentences you to death by hanging.\"")],
    "44s0": [(0.2, 6.7, "On the east bank of the Paraguay River lies Asunción, capital of Paraguay,"),
             (6.9, 11.0, "and its chief centre of population, industry and culture.")],
    "51s0": [(0.2, 5.0, "Eichmann himself is impassive, as the three judges who will decide his fate enter."),
             (5.2, 10.8, "Now, after 15 years in hiding, and one year after his sensational abduction from Argentina,"),
             (11.1, 17.5, "Adolf Eichmann is indicted on 15 counts of crimes against the Jewish people and crimes against humanity.")],
    "54s0": [(0.0, 6.0, "An amazing city, São Paulo. Though the capital, Rio de Janeiro, is less than 300 miles away,"),
             (6.4, 12.8, "São Paulo is really the commercial and industrial centre, not only of Brazil, but of all South America.")],
}

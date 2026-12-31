"""Settings read by tools/desk/post_cta.py for the Höss redo (the picture is built by plan_fs.py).
The older desk-cut plan of the first version is in git history."""
GAP = 0.9
CTA = [(3, "subscribe", "bell"), (82, "subscribe", "bell")]
SYNC = {28: [("28s0", 20.0, 55.4)], 39: [("39s0", 138.0, 175.9)], 54: [("54s0", 186.0, 244.9)]}
# Höss's own voice (German), 15 April 1946. English subtitles use the wording of the official IMT English transcript
# (Trial of the Major War Criminals, Vol. 11, pp. 398, 401-402). Times are relative to the clip start.
SUBS = {
    "28s0": [(0.2, 2.2, "No, never."),
             (2.2, 6.2, "I was with Obergruppenführer Kaltenbrunner on only one single occasion."),
             (6.2, 9.6, "KAUFFMANN: When was that?"),
             (9.6, 19.0, "That was one day after his birthday in the year 1944."),
             (19.0, 25.0, "KAUFFMANN: What position did you hold in the year 1944?"),
             (25.0, 35.4, "In the year 1944 I was the head of Department E1 in the Main Economic and Administrative Office in Berlin.")],
    "39s0": [(0.3, 9.3, "At the end of 1942 my wife's curiosity was aroused by remarks made by the then Gauleiter of Upper Silesia,"),
             (9.3, 18.3, "regarding happenings in my camp."),
             (19.3, 28.6, "She asked me whether this was the truth,"),
             (28.6, 30.6, "and I admitted that it was."),
             (30.6, 37.9, "That was my only breach of the promise I had given to the Reichsführer.")],
    "54s0": [(0.0, 10.0, "Until the outbreak of war in 1939, the situation in the camps"),
             (10.0, 19.7, "regarding feeding, accommodations, and treatment of internees,"),
             (20.7, 28.6, "was the same as in any other prison or penitentiary in the Reich."),
             (29.7, 35.9, "The internees were treated severely,"),
             (38.2, 46.5, "but methodical beatings or ill-treatments were out of the question."),
             (47.1, 58.9, "Feeding and billeting at that time were on the same basis as those of other prisoners under legal administration.")],
}

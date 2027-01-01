"""Settings read by tools/desk/post_cta.py for the Hess video (the picture is built by plan_fs.py)."""
GAP = 0.9
CTA = [(3, 1.0, 3.0), (95, "subscribe", "bell")]  # beat 3: visual-only call over the flight film (seconds into the beat)
SYNC = {40: [("42s0", 149.0, 174.6)], 43: [("45s0", 270.8, 293.8)], 49: [("51s0", 321.8, 406.8)],
        50: [("52s0", 442.8, 504.6)], 82: [("84s0", 230.2, 243.8)]}
# Original sound, 30 November 1945 and 1 October 1946. English subtitles use the wording of the official IMT English
# transcript (Trial of the Major War Criminals, Vol. 2, pp. 483-496; Vol. 22, p. 588; Avalon page 587-588). Times are relative to the clip start.
SUBS = {
    "42s0": [(0.4, 12.8, "THE PRESIDENT: Is it not consistent with all the medical opinions that the defendant is capable of understanding the course of the proceedings,"),
             (13.8, 24.8, "and that the only defect from which he is suffering is forgetfulness about what happened before he flew to England?")],
    "45s0": [(0.6, 13.6, "MR. JUSTICE JACKSON: So we feel that so long as Hess refuses the ordinary, simple expedients, even if his amnesia is genuine,"),
             (14.6, 18.6, "that he is not in a position to continue to assert that he must not be brought to trial."),
             (18.6, 22.6, "We think he should be tried, not in absentia, but that this trial should proceed.")],
    "51s0": [(0.8, 8.8, "HESS: At the beginning of the proceedings this afternoon I gave my defense counsel a note"),
             (8.8, 20.8, "saying that I thought the proceedings could be shortened if I would be allowed to speak."),
             (20.8, 25.0, "I wish to say the following:"),
             (25.0, 31.0, "In order to forestall the possibility of my being pronounced incapable of pleading,"),
             (31.0, 39.6, "in spite of my willingness to take part in the proceedings"),
             (39.6, 46.6, "and to hear the verdict alongside my comrades,"),
             (46.6, 53.2, "I would like to make the following declaration before the Tribunal,"),
             (53.2, 59.2, "although, originally, I intended to make it during a later stage of the trial:"),
             (59.2, 67.9, "Henceforth my memory will again respond to the outside world."),
             (67.9, 84.5, "The reasons for simulating loss of memory were of a tactical nature.")],
    "52s0": [(0.7, 16.9, "I emphasize that I bear full responsibility for everything that I did, signed or co-signed."),
             (16.9, 36.8, "My fundamental attitude that the Tribunal is not competent, is not affected by the statement I have just made."),
             (36.8, 54.5, "I also simulated loss of memory in consultations with my officially appointed defense counsel."),
             (54.5, 61.1, "He has, therefore, represented it in good faith.")],
    "84s0": [(0.3, 8.9, "THE PRESIDENT: Defendant Rudolf Hess, on the Counts of the Indictment on which you have been convicted,"),
             (8.9, 12.9, "the Tribunal sentences you to imprisonment for life.")],
}

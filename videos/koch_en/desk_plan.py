"""Settings read by tools/desk/post_cta.py for the Ilse Koch video (the picture is built by plan_fs.py)."""
GAP = 0.9
CTA = [(1, 1.0, 3.0), (78, "subscribe", "bell")]  # beat 1: visual-only call (seconds into the beat); beat 78: spoken open-loop call
SYNC = {8: [("8s0", 19.3, 27.9), ("8s1", 57.9, 67.0)], 36: [("36s0", 152.6, 206.2)], 49: [("49s0", 218.3, 227.0)]}
# Original sound. German newsreel narration (Welt im Film, US/UK military government newsreel, NARA 111-ADC / USHMM, public
# domain) is our own translation, marked as such. Thomas Dodd at the IMT (US Army film, USHMM / NARA, public domain) is
# subtitled with the official English text (Trial of the Major War Criminals, Vol. III, 13 December 1945).
SUBS = {
    "8s0": [(0.4, 8.4, "NEWSREEL: Presided over by General Kiel, the American military court found all 31 defendants guilty. [our translation]")],
    "8s1": [(0.5, 8.6, "NEWSREEL: Ilse Koch, the only woman in this trial, the so-called \"Kommandeuse\" of Buchenwald, was sentenced to life imprisonment. [our translation]")],
    "36s0": [(0.5, 10.3, "THOMAS DODD: \"Preamble. The author of this account is PW Andreas Pfaffenberger, 1 Coy, 9 Landesschützen Bn.,"),
             (13.0, 17.9, "43 years old and of limited education. He is a butcher by trade."),
             (19.6, 32.1, "The substantial agreement of the details of his story with those found in PWIB (H)/LF/36 establishes the validity of his testimony."),
             (33.1, 42.1, "PW has not been questioned on statements which, in the light of what is known, are apparently erroneous in certain details,"),
             (43.1, 53.2, "nor has any effort been made to alter the subjective character of the PW's account, which he wrote without being told anything of the intelligence already known.\"")],
    "49s0": [(0.4, 8.5, "NEWSREEL: Under cross-examination, Ilse Koch denied every charge against her, despite witness testimony to the contrary. [our translation]")],
}

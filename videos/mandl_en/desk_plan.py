"""Settings read by tools/desk/post_cta.py for the Mandl video (the picture is built by plan_fs.py)."""
GAP = 0.9
CTA = [(4, "subscribe", "bell"), (101, "subscribe", "bell")]
SYNC = {6: [("6s0", 445.5, 462.3)], 18: [("18s0", 476.5, 486.6)], 41: [("41s0", 397.4, 408.2)], 68: [("68s0", 18.75, 34.3)]}
# Archive sound: Welt im Film (US/UK newsreel for occupied Germany), NARA 111-ADC-10089, CC0. German, so English subtitles.
SUBS = {
    "6s0": [(0.0, 2.8, "[Newsreel title: ATONEMENT FOR AUSCHWITZ]"),
            (3.1, 11.0, "In Kraków, the trial of those chiefly responsible for the Auschwitz concentration camp has ended before a Polish court."),
            (11.1, 16.3, "The accused are German camp guards or members of the German administrative staff.")],
    "18s0": [(0.1, 10.0, "The court sentenced 23 defendants to death, six to life imprisonment, ten to long prison terms. One was acquitted.")],
    "41s0": [(0.0, 5.9, "In this yard, the defendants may walk in the open air for 20 minutes a day."),
             (6.0, 10.7, "At all other times they are kept in their cells, under strict guard.")],
    "68s0": [(0.1, 7.0, "The Nazi regime, said Jackson, was not only the tyranny of the chief defendants present here."),
             (7.1, 15.4, "\"A thousand little Führers ruled. A thousand imitation Görings strutted. A thousand Schirachs incited the youth.\"")],
}

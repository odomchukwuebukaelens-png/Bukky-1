"""Settings read by tools/desk/post_cta.py for the Grese video (the picture is built by plan_fs.py).
The older desk-cut plan is in git history."""
GAP = 0.9
CTA = [(3, "subscribe", "bell"), (76, "subscribe", "bell")]
SYNC = {28: [("28s0", 14.0, 82.6)], 29: [("29s0", 99.0, 143.6)]}
# Archive sound, in English; subtitled so the words can be read as well as heard (times relative to clip start).
SUBS = {
    "28s0": [(0.0, 6.9, "I am the officer commanding the regiment of Royal Artillery guarding this camp."),
             (7.5, 15.8, "Our most unpleasant task has been making the SS, of which there are about 50, bury the dead."),
             (17.3, 27.0, "Up to press, we have buried about 17,000 people, and we expect to bury about half as much again."),
             (28.6, 32.6, "When we came here, conditions were indescribable."),
             (33.9, 39.3, "The people had had no food for six days, and were eating turnips."),
             (42.0, 48.7, "The cookhouses have now been organised, and although they have to be guarded"),
             (48.9, 55.2, "so that everybody gets a fair share of the food, things are now going fairly well."),
             (56.6, 63.2, "The officers and men regard this job as a duty that has to be performed,"),
             (63.8, 68.3, "and none of us are likely to forget what the German people have done here.")],
    "29s0": [(0.2, 5.0, "This is the doctor in charge of the female section of the concentration camp, Bergen-Belsen."),
             (5.6, 7.3, "She was a prisoner at this camp."),
             (11.7, 13.0, "She says..."),
             (19.6, 23.8, "...there were no covers, straw sacks or beds of any kind."),
             (24.5, 26.6, "Persons had to lie directly on the ground."),
             (27.4, 31.2, "They were given one twelfth of a loaf of bread and some watery soup daily."),
             (33.0, 36.1, "Almost 75 percent of the people were bloated from hunger."),
             (37.2, 39.4, "An epidemic of typhus broke out."),
             (40.0, 44.5, "250 women and thousands of men died daily.")],
}

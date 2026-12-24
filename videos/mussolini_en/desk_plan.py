"""Shot plan for 'What Mussolini REALLY Thought About Jews' (desk engine).

Rules enforced here (the build stops if one breaks):
- no stretch of film is used twice (each catalogue segment is consumed, never rewound)
- no photo or document page is used twice
- every shot starts on a word of the line it illustrates
Writes desk_shots.json, desk_vo.wav, beat_table.md.
"""
import json
import os
import re
import subprocess

EP = os.path.dirname(os.path.abspath(__file__))
GAP = 0.55
LEAD = 0.5
SRC = "/dev/shm/mu_src/"
DOC = "/dev/shm/mu_docs/"
PH = EP + "/media/photos/"
TG = json.load(open(EP + "/doc_targets.json"))

# ---------------- film catalogue (seconds, from contact sheets) ----------------
SEG = {
    "speech_white": ("muobit45", 3.2, 12.0, "Mussolini speaking, white uniform (Universal, 1945 obituary reel)"),
    "walk_hitler": ("muobit45", 15.2, 21.0, "Mussolini walking with Hitler"),
    "balcony_salute": ("muobit45", 24.2, 27.0, "Mussolini salutes from a balcony"),
    "piazza_crowd": ("muobit45", 27.2, 30.0, "crowd in a piazza"),
    "hitler_greets43": ("muobit45", 30.2, 36.0, "Hitler greets Mussolini, 1943"),
    "duce_close": ("duce33", 60.2, 75.0, "Mussolini close-ups with Blackshirts, 1933 (Prelinger)"),
    "rome_steps": ("ethiopia35", 6.2, 9.0, "crowd on steps in Rome, 1935"),
    "duce_1935": ("ethiopia35", 9.2, 12.0, "Mussolini speaking, 1935"),
    "venezia_crowd": ("ethiopia35", 12.2, 18.0, "huge crowd in Piazza Venezia, 1935"),
    "league": ("ethiopia35", 45.2, 54.0, "League of Nations assembly"),
    "colonial_troops": ("ethiopia35", 72.2, 90.0, "Italian colonial troops marching"),
    "desert_troops": ("ethiopia35", 93.2, 97.3, "troops in the desert, Ethiopia"),
    "italy_quits": ("italysurr43", 42.2, 51.0, "ITALY QUITS headline and New York celebration, Sept 1943"),
    "bombers": ("italysurr43", 111.2, 126.0, "Allied bombers over Italy, 1943"),
    "duce_close43": ("italysurr43", 324.2, 333.0, "Mussolini close-up and salute"),
    "defaced": ("italysurr43", 336.0, 339.0, "defaced DUCE poster, 1943"),
    "duce_walls": ("italysurr43", 339.2, 345.0, "crowds and DUCE painted on walls"),
    "sicily_map": ("italysurr43", 352.6, 360.0, "animated map: Allied landings in Sicily"),
    "fleet": ("italysurr43", 384.2, 399.0, "Italian fleet surrenders, Sept 1943"),
    "germans_colosseum": ("romecap44", 6.2, 18.0, "German troops at the Colosseum, 1943-44"),
    "palazzo_venezia": ("romecap44", 141.2, 156.0, "Palazzo Venezia, Mussolini's balcony, empty"),
    "rome_streets44": ("nazirome44", 54.2, 105.0, "Rome streets, 1944"),
    "seaplanes": ("balbo33", 7.4, 11.7, "Balbo's seaplanes in formation, 1933"),
    "balbo_lake": ("balbo33", 22.0, 30.5, "Balbo's seaplanes over Lake Michigan, Chicago 1933"),
    "chicago_crowd": ("balbo33", 42.2, 51.0, "crowds in Chicago greet Balbo, 1933"),
    "rostrum38": ("crisis38", 123.4, 138.6, "Mussolini on a rostrum, September 1938"),
    "prel_crowd": ("prelude42", 456.2, 461.5, "fascist crowd, Italy"),
    "prel_bikes": ("prelude42", 468.2, 473.5, "Blackshirts marching"),
    "prel_march": ("prelude42", 480.2, 485.5, "Blackshirt columns march"),
    "prel_tophat": ("prelude42", 486.2, 491.5, "Mussolini in morning dress, early 1920s"),
    "prel_balcony": ("prelude42", 750.2, 757.5, "Mussolini on a balcony, pointing"),
    "montecitorio": ("prelude42", 780.2, 783.4, "Palazzo Montecitorio, the Italian parliament"),
    "chamber": ("prelude42", 786.2, 788.6, "the Chamber of Deputies"),
    "fascio_torino": ("prelude42", 883.7, 887.5, "speaker under the banner 'Fascio di Combattimento Torino'"),
    "school_mussolini": ("prelude42", 1160.0, 1163.5, "pupil at the 'Benito Mussolini' state elementary school"),
    "balilla": ("prelude42", 1224.2, 1235.0, "Italian schoolchildren in fascist youth uniform"),
    "germany37": ("prelude42", 1884.2, 1895.5, "Mussolini's state visit to Germany, 1937"),
    "berlin_crowd37": ("prelude42", 1902.2, 1907.5, "mass rally with flags, Berlin 1937"),
    "empire_map": ("prelude42", 2004.2, 2033.5, "animated map: Italy's empire in Africa (Prelude to War)"),
    "rome_panorama": ("romelib44", 36.2, 41.5, "Rome skyline with St Peter's"),
    "rome_people": ("romelib44", 42.2, 47.5, "people in a Rome street"),
    "venezia_sign": ("romelib44", 72.2, 77.5, "street sign: Piazza Venezia"),
    "it_troops": ("romelib44", 126.2, 131.5, "Italian troops march with their flag"),
    "stukas": ("romelib44", 132.2, 137.5, "German aircraft on an airfield"),
    "german_tanks": ("romelib44", 150.2, 155.5, "German armour moves into Italy"),
    "refugees": ("romelib44", 402.2, 413.5, "Italian civilians carrying bundles"),
    "priest": ("romelib44", 1128.2, 1133.5, "a priest crosses a Rome street"),
    "newspapers": ("romelib44", 1152.2, 1157.5, "Romans reading newspapers"),
    "old_woman": ("romelib44", 1188.2, 1193.5, "an elderly Roman woman"),
    "selassie": ("ethiopia35", 99.2, 104.0, "Emperor Haile Selassie"),
    "rome_aerial": ("romecap44", 186.0, 189.5, "Rome from the air"),
    "prel_youth": ("prelude42", 888.2, 893.5, "Italian boys in fascist youth uniform saluting"),
    "stpeter_crowd": ("romelib44", 1164.2, 1169.5, "Romans crowd St Peter's Square, 1944"),
}
cursor = {k: v[1] for k, v in SEG.items()}
PROBLEMS = []

# ---------------- shot constructors ----------------
def F(seg, on=None, **kw):
    return dict(kind="film", seg=seg, on=on, **kw)


def P(name, on=None, focus=None, focus_on=None, crop=None):
    s = dict(kind="photo", src=PH + name + ".jpg", photo=name, on=on)
    if focus:
        s["focus"] = {"box": focus, "on": focus_on}
    if crop:
        s["crop"] = crop
    return s


def T(lines, on=None, marks=(), size=64):
    return dict(kind="type", lines=lines, on=on, size=size,
                marks=[dict(type=t, words=w, on=o) for t, w, o in marks])


def N(text, kicker="", on=None):
    return dict(kind="number", text=text, kicker=kicker, on=on)


def M(view, on=None, spots=(), pins=(), routes=()):
    return dict(kind="map", view=view, on=on,
                spots=[dict(id=i, label=l, on=o) for i, l, o in spots],
                pins=[dict(ll=ll, label=l, on=o, dx=(d[0] if d else 1)) for ll, l, o, *d in pins],
                routes=[dict(pts=p, on=o, dur=d) for p, o, d in routes])


def Dc(page, on=None, views=(), marks=(), reveal=None, crop=None, fill=0.9):
    """page like '264_2' -> /dev/shm/mu_docs/p264-02.png ; targets from doc_targets.json"""
    iss, pg = page.split("_")
    s = dict(kind="doc", src=f"{DOC}p{iss}-{int(pg):02d}.png", page=page, on=on, fill=fill,
             views=[dict(box=tbox(page, b) if isinstance(b, str) else b, on=o) for b, o in views],
             marks=[dict(type=t, box=tbox(page, b), on=o) for t, b, o in marks])
    if crop:
        s["crop"] = crop
    if reveal:
        s["reveal"] = dict(on=reveal[0], phrases=[dict(box=tbox(page, b), on=o) for b, o in reveal[1]])
    return s


def tbox(page, key):
    return TG[f"{page}_{key}"]


def around(b, mx=0.22, my=0.10):
    return [max(0, b[0] - mx), max(0, b[1] - my), min(1, b[2] + mx), min(1, b[3] + my)]


EUROPE = [-11, 34, 32, 58]
ITALY = [5.5, 36.0, 19.5, 47.6]
IT, DE, FR, HR, GR, ET, LY = "380", "276", "250", "191", "300", "231", "434"
ROME, MILAN, TURIN, TRIESTE, FLORENCE, VENICE, FERRARA = [12.50, 41.90], [9.19, 45.46], [7.69, 45.07], [13.78, 45.65], [11.26, 43.77], [12.33, 45.44], [11.62, 44.84]
AUSCHWITZ = [19.20, 50.03]

# ---------------- the plan: beat id -> shots ----------------
PLAN = {
    0: [P("mu_mezzobusto", focus=[0.25, 0.08, 0.75, 0.55], focus_on="Jewish"),
        Dc("209_1", on="Six", views=[(None, None), ("date", "years")], marks=[("circle", "date", "schools")]),
        M([2, 36, 26, 54], on="And", spots=[(IT, "ITALY", None)], pins=[(ROME, "Rome", "police"), (AUSCHWITZ, "Auschwitz", "trains", -1)],
          routes=[([ROME, [11.3, 46.5], [14.5, 48.5], AUSCHWITZ], "handing", 1.6)])],
    1: [F("speech_white"), F("walk_hitler", on="Was"), F("duce_close", on="Or")],
    2: [T(["WHAT DID MUSSOLINI", "REALLY THINK", "ABOUT JEWS?"], marks=[("highlight", "REALLY THINK", "argue")], size=78),
        T(["THE EVIDENCE:", "his own words", "his own signatures", "the diaries of the men around him"], on="using",
          marks=[("underline", "words", "words"), ("underline", "signatures", "signatures"), ("underline", "diaries", "diaries")])],
    3: [N("EXHIBIT 1", "FOR THE DEFENCE: THE JEWISH FASCISTS")],
    4: [P("march_rome22", focus=[0.2, 0.15, 0.8, 0.7], focus_on="king"), F("prel_march", on="According"),
        N("230", "JEWS IN THE MARCH ON ROME (DE FELICE)", on="about")],
    5: [M(ITALY, spots=[(IT, "ITALY", None)],
          pins=[(ROME, "Rome", "Rome"), (MILAN, "Milan", "Milan"), (TURIN, "Turin", "Turin", -1), (TRIESTE, "Trieste", "Trieste"),
                (FLORENCE, "Florence", "Florence"), (VENICE, "Venice", "Venice", -1), (FERRARA, "Ferrara", "Ferrara")]),
        ],
    6: [T(["AMONG THE MOST INTEGRATED", "JEWS IN EUROPE", "they fought in the wars", "that unified Italy"],
          marks=[("highlight", "INTEGRATED", "integrated"), ("underline", "unified Italy", "unified")]),
        F("montecitorio", on="sat"),
        T(["LUIGI LUZZATTI", "prime minister, 1910", "", "ERNESTO NATHAN", "mayor of Rome, 1907"], on="Italy",
          marks=[("underline", "LUIGI LUZZATTI", "Luzzatti"), ("underline", "ERNESTO NATHAN", "Nathan")])],
    7: [N("1915-1918", "THOUSANDS OF ITALIAN JEWS IN UNIFORM"),
        T(["\"A MUTILATED VICTORY\"", "the cry of the angry veterans"], on="Some", marks=[("highlight", "MUTILATED VICTORY", "betrayed")])],
    8: [P("mu_psi", focus=[0.2, 0.05, 0.8, 0.6], focus_on="journalist"), F("fascio_torino", on="founded"),
        T(["MILAN, 23 MARCH 1919", "Fasci Italiani di Combattimento"], on="Historians", marks=[("underline", "Combattimento", "joined")])],
    9: [P("mu_blackshirts")],
    10: [T(["ALDO FINZI", "aviator, war hero", "Undersecretary of the Interior", "Mussolini's first government, 1922"],
           marks=[("circle", "FINZI", "Finzi"), ("underline", "Undersecretary", "undersecretary")]),
         F("prel_tophat", on="Mussolini's")],
    11: [T(["GUIDO JUNG", "businessman, Palermo", "Minister of Finance", "1932-1935"],
           marks=[("circle", "JUNG", "Jung"), ("highlight", "Minister of Finance", "minister")])],
    12: [M([9.0, 43.3, 14.0, 46.4], spots=[(IT, "", None)], pins=[(FERRARA, "Ferrara", "Ferrara")]),
         T(["RENZO RAVENNA", "lawyer", "mayor (podesta) of Ferrara", "from 1926"], on="Renzo",
           marks=[("circle", "RAVENNA", "Ravenna"), ("underline", "Ferrara", "lawyer")])],
    13: [P("balbo", focus=[0.25, 0.05, 0.75, 0.5], focus_on="aviator"), F("seaplanes", on="squadron"), F("balbo_lake", on="Chicago")],
    14: [F("chicago_crowd"), T(["REMEMBER THIS NAME:", "ITALO BALBO"], on="Remember", marks=[("underline", "BALBO", "name")], size=90)],
    15: [M([5.5, 43.6, 10.5, 46.6], spots=[(IT, "", None)], pins=[(TURIN, "Turin", "Turin")]),
         T(["ETTORE OVAZZA", "banker, Turin", "1934: founds the newspaper", "LA NOSTRA BANDIERA", "(\"Our Flag\")"], on="Jewish",
           marks=[("circle", "OVAZZA", "banker")]),
         F("prel_bikes", on="devoted"),
         T(["1934: LA NOSTRA BANDIERA", "(\"Our Flag\")", "a Jew can be", "a perfect fascist"], on="founded",
           marks=[("highlight", "NOSTRA BANDIERA", "newspaper"), ("underline", "perfect fascist", "perfect")])],
    16: [P("mu_fez", focus=[0.15, 0.05, 0.85, 0.65], focus_on="closest")],
    17: [T(["MARGHERITA SARFATTI", "born Venice, 1880", "art critic, writer", "Mussolini's lover and adviser"],
           marks=[("circle", "SARFATTI", "Sarfatti")]),
         F("duce_close", on="lover")],
    18: [N("DUX", "THE BIOGRAPHY, 1926 - BY MARGHERITA SARFATTI"),
         T(["translated into many languages", "made him famous abroad"], on="translated", marks=[("underline", "famous abroad", "famous")])],
    19: [T(["THE DEFENCE ARGUES:", "a man surrounded by Jews", "could not be their enemy"], marks=[("highlight", "could not be their enemy", "enemy")]),
         F("rome_steps", on="more"), F("duce_1935", on="own")],
    20: [T(["EMIL LUDWIG", "German Jewish writer", "conversations with Mussolini", "Rome, 1932"],
           marks=[("circle", "LUDWIG", "Ludwig")]),
         F("rome_aerial", on="Rome")],
    21: [T(["\"Anti-Semitism does not exist", "in Italy.\"", "", "- Mussolini to Emil Ludwig, 1932"], marks=[("highlight", "does not exist", "antisemitism")]),
         T(["Italian Jews:", "good citizens", "brave soldiers"], on="and", marks=[("underline", "citizens", "citizens"), ("underline", "brave soldiers", "soldiers")])],
    22: [N("1933", "HITLER TAKES POWER IN GERMANY"), F("duce_close43", on="And")],
    23: [M(ITALY, spots=[(IT, "ITALY", None)], pins=[([16.87, 41.12], "Bari", "Bari")]),
         F("speech_white", on="he")],
    24: [T(["\"Thirty centuries of history", "allow us to look with supreme pity", "on certain doctrines", "from beyond the Alps.\"",
            "- Mussolini, Bari, 6 September 1934"], marks=[("highlight", "supreme pity", "pity"), ("underline", "beyond the Alps", "Alps")], size=58)],
    25: [P("weizmann", focus=[0.2, 0.05, 0.8, 0.6], focus_on="Weizmann"),
         M([9.5, 40.5, 14.5, 43.5], on="Betar", spots=[(IT, "", None)], pins=[([11.80, 42.09], "Civitavecchia", "Civitavecchia"), (ROME, "Rome", "north", -1)])],
    26: [F("duce_close", on=None), T(["EXHIBIT 1, IN SHORT", "Jewish founders", "Jewish ministers", "a Jewish biographer", "\"racism is a German disease\""],
          on="Jewish", marks=[("underline", "founders", "founders"), ("underline", "ministers", "ministers"), ("underline", "biographer", "biographer"),
                              ("highlight", "German disease", "German")])],
    27: [N("1934 > 1938", "WHAT CHANGED IN FOUR YEARS?")],
    28: [N("EXHIBIT 2", "FOR THE PROSECUTION: THE MANIFESTO")],
    29: [F("empire_map"), F("league", on="League"), F("germany37", on="1936")],
    30: [F("germany37", on=None), F("berlin_crowd37", on="parades"), T(["MAY 1938", "HITLER IN ROME"], on="May", marks=[("underline", "ROME", "Rome")], size=90)],
    31: [M([5, -2, 50, 46], spots=[(IT, "ITALY", None), (ET, "ETHIOPIA", "Ethiopia")]),
         F("desert_troops", on="conquest"),
         T(["APRIL 1937", "a crime for an Italian in the colonies", "to live as husband or wife", "with an African", "", "a race apart"], on="decree",
           marks=[("underline", "crime", "crime"), ("highlight", "a race apart", "apart")])],
    32: [T(["IL GIORNALE D'ITALIA", "Rome, 14 July 1938", "front page"], marks=[("circle", "14 July 1938", "fourteenth"), ("underline", "front page", "front")]),
         T(["presented as the work of", "\"a group of fascist", "university scholars\""], on="presented", marks=[("highlight", "university scholars\"", "scientists")])],
    33: [T(["THE MANIFESTO OF RACE", "Italians: an \"Aryan\" race"], marks=[("highlight", "\"Aryan\"", "Aryan")], size=72),
         T(["POINT 9", "\"Gli ebrei non appartengono", "alla razza italiana.\"", "(The Jews do not belong to the Italian race.)"], on="ninth", size=58,
           marks=[("circle", "9", "ninth"), ("highlight", "non appartengono", "did")])],
    34: [P("ciano", focus=[0.2, 0.05, 0.8, 0.55], focus_on="Ciano"),
         T(["CIANO'S DIARY", "14 July 1938", "Mussolini says he wrote", "almost all of it himself."], on="And",
           marks=[("highlight", "almost all of it himself.", "written")])],
    35: [T(["PROSECUTION, EVIDENCE 1", "Who claimed to have written", "the manifesto?"], marks=[("underline", "written", "forced")]),
         N("MUSSOLINI", "BY HIS OWN ACCOUNT", on="man")],
    36: [T(["22 AUGUST 1938", "A SPECIAL CENSUS", "OF JEWS"], marks=[("circle", "22 AUGUST 1938", "twenty-second")], size=78),
         T(["surname . . . . . . . . . . .", "address . . . . . . . . . . ."], on="counted",
           marks=[("underline", "surname", "name"), ("underline", "address", "address")], size=70)],
    37: [M(ITALY, spots=[(IT, "ABOUT 47,000", None)]), N("1 IN 1,000", "OF ITALY'S PEOPLE", on="Roughly"),
         T(["the list", "would matter", "five years later"], on="That", marks=[("underline", "five years later", "five")])],
    38: [F("rostrum38"), M([11.5, 44.8, 15.0, 46.6], on="a", spots=[(IT, "", None)], pins=[(TRIESTE, "Trieste", "Trieste")]),
         F("rostrum38", on="explained")],
    39: [T(["\"l'ebraismo mondiale e stato,", "durante sedici anni,", "un nemico irreconciliabile", "del fascismo\"",
            "- Mussolini, Trieste, 18 September 1938"], marks=[("highlight", "nemico irreconciliabile", "irreconcilable")], size=60)],
    40: [N("EXHIBIT 3", "FOR THE PROSECUTION: THE LAWS")],
    41: [Dc("209_6", views=[(around(tbox("209_6", "title")), None), (around(tbox("209_6", "art2"), 0.25, 0.08), "expelled")],
            marks=[("underline", "title", "decrees")], reveal=("expelled", [("art2", "children"), ("art2b", "state")])),
         T(["Jewish teachers and professors:", "DISMISSED"], on="teachers", marks=[("highlight", "DISMISSED", "dismissed")], size=72)],
    42: [Dc("208_7", views=[(around(tbox("208_7", "title"), 0.15, 0.08), None), (around(tbox("208_7", "six"), 0.3, 0.06), "within"),
                            (around(tbox("208_7", "art3"), 0.25, 0.06), "Those")],
            marks=[("underline", "title", "Foreign"), ("circle", "six", "six"), ("underline", "art3", "citizenship")])],
    43: [F("prel_crowd"), T(["EXPELLED", "from the National Fascist Party", "", "\"my war medals . . .", "member since . . .\""], on="Hundreds",
                            marks=[("underline", "medals", "medals"), ("underline", "since", "year")])],
    44: [F("palazzo_venezia"), T(["6 OCTOBER 1938", "GRAND COUNCIL OF FASCISM", "declaration on race"], on="approved",
                                 marks=[("highlight", "declaration on race", "declaration")])],
    45: [T(["ITALO BALBO", "friend of Ferrara's Jewish mayor"], marks=[("circle", "BALBO", "Balbo")], size=72),
         T(["\"he argued against", "the measures\"", "- several accounts"], on="According", marks=[("underline", "argued against", "argued")], size=72)],
    46: [Dc("264_1", views=[(None, None), (around(tbox("264_1", "somm"), 0.15, 0.08), "laws")], marks=[("circle", "somm", "defence")]),
         Dc("264_2", on="They", views=[(around(tbox("264_2", "art1a"), 0.15, 0.07), None)], reveal=("banned", [("art1a", "marriages"), ("art1b", "Italians")])),
         Dc("264_3", on="Jews", views=[(around(tbox("264_3", "art10"), 0.12, 0.08), None), (around(tbox("264_3", "dom"), 0.2, 0.07), "employ")],
            marks=[("underline", "art10", "could"), ("circle", "dom", "servants")])],
    47: [Dc("264_4", views=[(around(tbox("264_4", "king"), 0.2, 0.08), None)],
            marks=[("underline", "duce", "Mussolini"), ("circle", "king", "king")]),
         P("vittorio3", on="Victor", focus=[0.2, 0.05, 0.8, 0.6], focus_on="Victor")],
    48: [T(["EXEMPTIONS", "families of men killed in war", "war volunteers", "early party members"],
           marks=[("underline", "killed", "killed"), ("underline", "volunteers", "volunteers"), ("underline", "early", "early")]),
         N("\"DISCRIMINATO\"", "SPARED SOME OF THE RULES", on="discriminated"),
         T(["applying to the state", "to be treated as", "less Jewish"], on="It", marks=[("highlight", "less Jewish", "less")])],
    49: [T(["\"discriminare,", "non perseguitare\"", "(discriminate, not persecute)"], marks=[("highlight", "non perseguitare", "persecute")], size=80),
         T(["a child's school", "a father's job", "a family's citizenship"], on="The",
           marks=[("underline", "school", "school"), ("underline", "job", "job"), ("underline", "citizenship", "citizenship")])],
    50: [T(["AUTUMN 1938", "the first day of school"], marks=[("underline", "first day of school", "autumn")], size=80),
         F("school_mussolini", on="Jewish"),
         T(["Jewish pupils:", "NOT ADMITTED"], on="told", marks=[("highlight", "NOT ADMITTED", "could")], size=84),
         T(["JEWISH SCHOOLS", "taught by the teachers", "who had just been fired"], on="Their",
           marks=[("underline", "just been fired", "fired")])],
    51: [T(["RENZO RAVENNA", "mayor of Ferrara", "LEFT OFFICE"], marks=[("highlight", "LEFT OFFICE", "left")], size=72),
         T(["ALDO FINZI", "once in Mussolini's government", "now: \"an inferior race\""], on="Aldo", marks=[("highlight", "inferior race", "inferior")], size=64),
         T(["ETTORE OVAZZA", "the perfect fascist", "had his answer"], on="Ettore", marks=[("underline", "had his answer", "answer")], size=72)],
    52: [M([-70, -40, 25, 50], spots=[(IT, "ITALY", None), ("032", "ARGENTINA", "South")],
           routes=[([[12.5, 41.9], [-5, 36], [-30, 0], [-58.4, -34.6]], "left", 2.0)])],
    53: [T(["RITA LEVI-MONTALCINI", "Turin", "dismissed from the university, 1938", "a laboratory in her bedroom"],
           marks=[("circle", "LEVI-MONTALCINI", "Levi-Montalcini"), ("underline", "bedroom", "bedroom")]),
         N("1986", "NOBEL PRIZE IN MEDICINE", on="Decades")],
    54: [T(["ENRICO FERMI", "not Jewish", "his wife, LAURA FERMI: Jewish"], marks=[("underline", "not Jewish", "not"), ("highlight", "LAURA FERMI: Jewish", "wife")]),
         M([-80, 25, 30, 65], on="December", spots=[(IT, "ITALY", None), ("752", "SWEDEN", "Stockholm"), ("840", "UNITED STATES", "New")],
           routes=[([[12.5, 41.9], [18.07, 59.33]], "travelled", 1.0), ([[18.07, 59.33], [0, 55], [-40, 48], [-74, 40.7]], "sailed", 1.6)])],
    55: [M([8.5, 43.6, 12.5, 45.8], spots=[(IT, "", None)], pins=[([10.93, 44.65], "Modena", "Modena")]),
         T(["ANGELO FORTUNATO FORMIGGINI", "publisher, Modena", "29 November 1938"], on="Jewish",
           marks=[("circle", "FORMIGGINI", "Formiggini")])],
    56: [F("refugees"), T(["left", "converted", "stayed"], on="Some",
                          marks=[("underline", "converted", "converted"), ("highlight", "stayed", "stayed")], size=90)],
    57: [T(["THE DEFENCE REPLIES", "and it is a serious reply"], marks=[("underline", "serious", "serious")]),
         T(["WHY DID HE DO IT?"], on="Why", marks=[("highlight", "WHY", "Why")], size=96)],
    58: [T(["RENZO DE FELICE", "historian, 1929-1996", "a matter of foreign policy:", "a price paid to align with Hitler"],
           marks=[("circle", "DE FELICE", "De"), ("highlight", "foreign policy:", "foreign")]),
         ],
    59: [T(["MICHELE SARFATTI", "historian", "years in the documents"], marks=[("circle", "SARFATTI", "Sarfatti")]),
         T(["no evidence that Germany", "ever asked Italy", "to pass these laws"], on="evidence", marks=[("highlight", "no evidence", "evidence"), ("underline", "ever asked", "asked")])],
    60: [T(["GIORGIO FABRE", "historian", "hostility to Jews in", "Mussolini's writings", "long before 1938"],
           marks=[("circle", "FABRE", "Fabre"), ("underline", "long before 1938", "long")])],
    61: [T(["THE PROSECUTION'S CASE", "nobody forced", "Mussolini's hand"], marks=[("highlight", "nobody forced", "Nobody")]),
         T(["wrote the manifesto", "ordered the census", "gave the speech", "signed the laws"], on="wrote",
           marks=[("underline", "manifesto", "manifesto"), ("underline", "census", "census"),
                  ("underline", "speech", "speech"), ("underline", "signed", "signed")], size=70)],
    62: [T(["IN THE NEXT FIVE YEARS", "something almost nobody predicted"], marks=[("underline", "nobody predicted", "nobody")]),
         F("it_troops", on="places")],
    63: [N("EXHIBIT 4", "FOR THE DEFENCE: THE ZONES")],
    64: [P("mu_hitler_jun40", focus=[0.15, 0.1, 0.85, 0.75], focus_on="side"),
         M([-5, 35, 25, 49], on="Within", spots=[(HR, "BALKAN COAST", "Balkan"), (GR, "GREECE", "Greece"), (FR, "FRANCE", "November")])],
    65: [M([-5, 38, 22, 50], spots=[(IT, "", None)],
           routes=[([[2.35, 48.86], [5.0, 45.5], [7.27, 43.70]], "Jews", 1.2), ([[15.98, 45.81], [15.5, 44.5], [16.44, 43.51]], "Into", 1.0)])],
    66: [M([12, 41.5, 21, 46.8], spots=[(HR, "CROATIA", None)]),
         T(["Jews who reached", "the Italian zone", "were not handed over"], on="Jews", marks=[("highlight", "not handed over", "not")])],
    67: [T(["NOT AN ARMY", "OF SAINTS"], marks=[("underline", "SAINTS", "saints")], size=96),
         T(["villages burned", "tens of thousands of Slovene", "and Croatian civilians", "interned in camps"], on="burning",
           marks=[("underline", "villages burned", "villages"), ("highlight", "interned in camps", "camps")]),
         T(["so why were the Jews", "of their zone spared?"], on="That", marks=[("highlight", "spared?", "harder")], size=76)],
    68: [T(["SUMMER 1942", "Germany asks Rome", "to hand over the Jews", "of the Italian zone of Croatia"],
           marks=[("underline", "hand over", "hand"), ("circle", "Rome", "Rome")]),
         F("prel_balcony", on="request")],
    69: [T(["THE PROSECUTION", "STANDS UP"], marks=[("underline", "STANDS UP", "stands")], size=96),
         T(["Jonathan Steinberg", "published the document"], on="historian", marks=[("underline", "Steinberg", "Steinberg")]),
         N("\"NULLA OSTA\"", "MUSSOLINI, 21 AUGUST 1942: NO OBJECTION", on="two")],
    70: [T(["the generals and diplomats", "asked questions", "made lists", "kept delaying"], marks=[("underline", "questions", "questions"),
           ("underline", "lists", "lists"), ("underline", "delaying", "delaying")]),
         M([13.5, 43.8, 16.5, 45.8], on="including", spots=[(HR, "", None)], pins=[([14.76, 44.76], "Rab", "Rab")])],
    71: [T(["\"ALL OR NOTHING\"", "Jonathan Steinberg, 1990", "a quiet, collective refusal"], marks=[("highlight", "collective refusal", "collective")])],
    72: [M([19, 36.5, 27, 42], spots=[(GR, "GREECE", None)], pins=[([22.94, 40.64], "Thessaloniki", "Thessaloniki"), ([23.73, 37.98], "Athens", "Athens")]),
         T(["GUELFO ZAMBONI", "Italian consul, Thessaloniki", "papers declaring Jews Italian"], on="handed", marks=[("highlight", "Jews Italian", "Italian")])],
    73: [M([-2, 42, 9, 49.5], spots=[(FR, "FRANCE", None)], pins=[([7.27, 43.70], "Nice", "Nice")],
           routes=[([[2.35, 48.86], [4.8, 45.8], [7.27, 43.70]], "crowded", 1.4), ([[-0.58, 44.84], [3.9, 43.6], [7.27, 43.70]], "French", 1.2)])],
    74: [T(["FEBRUARY 1943", "JOACHIM VON RIBBENTROP", "Hitler's foreign minister", "presses Mussolini in Rome"],
           marks=[("circle", "RIBBENTROP", "Ribbentrop"), ("underline", "presses", "pressed")])],
    75: [T(["GUIDO LOSPINOSO", "Italian police inspector", "sent to Nice"], marks=[("circle", "LOSPINOSO", "Lospinoso")]),
         T(["in practice:", "very little", "to help the Germans"], on="there", marks=[("highlight", "very little", "little")])],
    76: [T(["ANGELO DONATI", "banker from Modena"], marks=[("circle", "DONATI", "Donati")]),
         M([-2, 30, 16, 47], on="out", spots=[(FR, "", None)], pins=[([7.27, 43.70], "Nice", "France")],
           routes=[([[7.27, 43.70], [9.0, 44.4]], "Italy", 0.8), ([[9.0, 44.4], [9.5, 40], [10.2, 36.8]], "North", 1.0)])],
    77: [P("armistice43", focus=[0.2, 0.2, 0.8, 0.8], focus_on="armistice"), F("italy_quits", on="Allies"),
         F("germans_colosseum", on="German")],
    78: [T(["FOR THE DEFENCE", "where Italian soldiers ruled,", "Jews were safer"], marks=[("highlight", "Jews were safer", "safer")])],
    79: [T(["FOR THE PROSECUTION", "\"nulla osta\" - Mussolini", "the rescuers ignored him"], marks=[("underline", "Mussolini", "Mussolini"),
           ("highlight", "ignored him", "ignored")])],
    80: [N("EXHIBIT 5", "FOR THE DEFENCE: THE TRAINS THAT DID NOT LEAVE")],
    81: [T(["THE DEFENCE'S", "STRONGEST POINT"], marks=[("highlight", "STRONGEST", "strongest")], size=84),
         T(["1938 - SUMMER 1943", "jobs, schools, rights: taken", "the Nazi camps: no"], on="From",
           marks=[("underline", "taken", "took"), ("highlight", "the Nazi camps: no", "send")])],
    82: [M([-6, 35, 28, 56], spots=[(FR, "FRANCE", "France"), ("528", "NETHERLANDS", "Netherlands"), ("056", "BELGIUM", "Belgium"),
                                     (GR, "GREECE", "Greece"), (IT, "ITALY: NO TRAIN", "no")])],
    83: [M([12.5, 37.5, 18.6, 41.5], spots=[(IT, "", None)], pins=[([16.23, 39.56], "Ferramonti di Tarsia", "Ferramonti")]),
         N("~2,000", "INTERNEES, SEPTEMBER 1943", on="By")],
    84: [T(["FERRAMONTI", "schools", "a synagogue", "weddings", "concerts"], marks=[("underline", "schools", "schools"),
           ("underline", "synagogue", "synagogue"), ("underline", "weddings", "weddings"), ("underline", "concerts", "concerts")])],
    85: [T(["who put them", "behind barbed wire?"], marks=[("highlight", "barbed wire?", "barbed")], size=84),
         T(["1942: FORCED LABOUR", "for Italian Jews"], on="And", marks=[("underline", "FORCED LABOUR", "forced")], size=72)],
    86: [M([8, 26, 26, 37.5], spots=[(LY, "LIBYA", None)], pins=[([12.02, 31.87], "Giado", "Giado"), ([13.19, 32.89], "Tripoli", "camp", -1)])],
    87: [F("sicily_map"), F("bombers", on="Rome"), F("palazzo_venezia", on="And")],
    88: [T(["25 JULY 1943", "the king dismisses Mussolini", "arrested as he leaves"],
           marks=[("underline", "dismisses", "dismissed"), ("highlight", "arrested", "arrested")]),
         F("duce_walls", on="For")],
    89: [F("fleet"), M([12.5, 41.0, 15.5, 43.2], on="On", spots=[(IT, "", None)], pins=[([13.56, 42.44], "Gran Sasso", "Gran")])],
    90: [M([6, 40.5, 22, 55], spots=[(DE, "GERMANY", "Germany")], pins=[([13.56, 42.44], "Gran Sasso", None)],
           routes=[([[13.56, 42.44], [12.5, 45.5], [11.58, 48.14]], "flown", 1.2)]),
         F("hitler_greets43", on="Hitler"),
         M([9.5, 44.8, 12.5, 46.6], on="It", spots=[(IT, "", None)], pins=[([10.49, 45.61], "Salo", "Salò")])],
    91: [M([11.6, 41.4, 13.4, 42.4], spots=[(IT, "", None)], pins=[(ROME, "Rome", "Rome")]),
         T(["HERBERT KAPPLER", "German security police, Rome"], on="Herbert", marks=[("circle", "KAPPLER", "Kappler")]),
         N("50 KG", "OF GOLD IN 36 HOURS", on="fifty")],
    92: [T(["rings", "chains", "watches"], marks=[("underline", "rings", "rings"), ("underline", "chains", "chains"), ("underline", "watches", "watches")], size=90),
         F("old_woman", on="The")],
    93: [F("rome_panorama"), T(["SATURDAY 16 OCTOBER 1943", "after 5 a.m., in the rain"], on="Saturday", marks=[("underline", "in the rain", "rain")], size=70),
         T(["PORTICO OF OCTAVIA", "the old Jewish quarter of Rome"], on="Portico", marks=[("circle", "PORTICO OF OCTAVIA", "Portico")], size=70),
         T(["door to door", "with lists of", "names and addresses"], on="door", marks=[("highlight", "names and addresses", "names")], size=76)],
    94: [N("1,259", "TAKEN FROM THEIR HOMES"),
         T(["18 OCTOBER 1943", "TIBURTINA STATION", "a train to Auschwitz"], on="Two", marks=[("underline", "TIBURTINA STATION", "Tiburtina")], size=72),
         N("16", "CAME BACK", on="Sixteen")],
    95: [F("rome_people"), T(["rooftops", "cellars", "warned by neighbours"], on="Some",
                             marks=[("underline", "rooftops", "rooftops"), ("underline", "cellars", "cellars"), ("highlight", "neighbours", "neighbours")])],
    96: [T(["THE DEFENCE:", "a German operation", "ordered from Berlin", "carried out by German police"],
           marks=[("underline", "ordered from Berlin", "Berlin"), ("underline", "German police", "police"), ("highlight", "a German operation", "true")])],
    97: [T(["ONE EXHIBIT LEFT", "Mussolini's new state", "after the train left Rome"], marks=[("underline", "new state", "new")])],
    98: [N("EXHIBIT 6", "FOR THE PROSECUTION: SALO")],
    99: [M([9.5, 44.6, 12.5, 46.2], spots=[(IT, "", None)], pins=[([10.99, 45.44], "Verona", "Verona")]),
         N("18 POINTS", "THE VERONA PROGRAMME, NOVEMBER 1943", on="eighteen")],
    100: [T(["POINT 7", "\"Gli appartenenti alla razza ebraica", "sono stranieri. Durante questa guerra", "appartengono a nazionalita nemica.\""],
            marks=[("highlight", "sono stranieri.", "foreigners"), ("underline", "nemica.\"", "enemy")], size=58)],
    101: [T(["POLICE ORDER No. 5", "30 November 1943", "Guido Buffarini Guidi"], marks=[("circle", "No. 5", "Five")]),
          T(["\"Tutti gli ebrei . . .", "debbono essere inviati", "in appositi campi di concentramento\"",
             "(All Jews ... must be sent to concentration camps)"], on="All", marks=[("highlight", "campi di concentramento\"", "camps")], size=56)],
    102: [T(["not from Berlin", "from Mussolini's government"], marks=[("underline", "Mussolini's government", "Mussolini's")], size=76),
          N("ITALIAN", "THE POLICE WHO CARRIED IT OUT", on="police")],
    103: [F("rome_streets44"), T(["THE 1938 CENSUS", "names", "addresses"], on="They",
                                 marks=[("underline", "names", "names"), ("underline", "addresses", "addresses")])],
    104: [T(["informers", "a flat, a shop", "a reward for every Jew"], marks=[("underline", "informers", "informers"),
            ("underline", "flat,", "flat"), ("highlight", "reward", "reward")]),
          T(["a letter", "a phone call"], on="Many", marks=[("underline", "letter", "letter"), ("underline", "phone", "phone")], size=84)],
    105: [M([8, 43.5, 21, 51.5], spots=[(IT, "", None)], pins=[([10.88, 44.80], "Fossoli", "Fossoli"), (AUSCHWITZ, "Auschwitz", "Auschwitz", -1)],
            routes=[([[10.88, 44.80], [11.4, 46.5], [14.5, 48.5], AUSCHWITZ], "trains", 1.6)])],
    106: [M([6.5, 44.8, 9.0, 46.2], spots=[(IT, "", None)], pins=[([7.32, 45.74], "Aosta valley", "Aosta")]),
          T(["a young chemist from Turin", "\"I am Jewish\""], on="He", marks=[("highlight", "\"I am Jewish\"", "Jewish")])],
    107: [T(["THE LAST NIGHT", "AT FOSSOLI"], marks=[("underline", "LAST NIGHT", "last")], size=96),
          T(["the mothers prepared food", "washed the children's clothes", "and hung the washing on the wire"], on="mothers",
            marks=[("underline", "food", "food"), ("underline", "washed", "washing"), ("highlight", "on the wire", "wire")])],
    108: [N("~650", "JEWS ON THE TRAIN FROM FOSSOLI, FEBRUARY 1944"), T(["PRIMO LEVI", "If This Is a Man"], on="His",
                                                                       marks=[("circle", "PRIMO LEVI", "Primo"), ("underline", "If This Is a Man", "If")], size=84)],
    109: [M([8.0, 44.9, 10.6, 46.2], spots=[(IT, "", None)], pins=[(MILAN, "Milan Central", "Milan")]),
          T(["30 JANUARY 1944", "Milan Central Station", "a platform under the main hall", "LILIANA SEGRE, 13"], on="from",
            marks=[("underline", "under the main hall", "underneath"), ("circle", "SEGRE,", "Liliana")])],
    110: [N("2018", "LILIANA SEGRE: SENATOR FOR LIFE")],
    111: [T(["ETTORE OVAZZA", "founded a newspaper to prove", "a Jew could be a perfect fascist"], on=None,
            marks=[("circle", "OVAZZA", "Ovazza"), ("underline", "perfect fascist", "perfect")]),
          M([7.5, 45.3, 9.6, 46.4], on="murdered", spots=[(IT, "", None)], pins=[([8.60, 45.95], "Lake Maggiore", "Lake")])],
    112: [T(["ALDO FINZI", "joined the resistance"], marks=[("underline", "resistance", "resistance")]),
          N("335", "KILLED AT THE ARDEATINE CAVES, MARCH 1944", on="three")],
    113: [M([5, 43.5, 13, 48.5], spots=[("756", "SWITZERLAND", "Switzerland")], pins=[(FERRARA, "Ferrara", "Ferrara")],
            routes=[([FERRARA, [10.2, 45.6], [8.95, 46.0]], "escaped", 1.2)])],
    114: [N("7,000+", "JEWS LIVING IN ITALY KILLED (PICCIOTTO)")],
    115: [N("4 IN 5", "SURVIVED"), T(["one of the highest survival rates", "in occupied Europe"], on="That", marks=[("highlight", "highest", "highest")])],
    116: [T(["HOW?", "ordinary Italians", "hid them"], marks=[("highlight", "hid them", "hid")], size=84),
          F("priest", on="Priests"), T(["CONVENTS AND MONASTERIES", "in Rome alone:", "thousands sheltered"], on="Convents", marks=[("highlight", "thousands sheltered", "thousands")], size=70),
          N("HUNDREDS", "ITALIANS HONOURED AS RIGHTEOUS AMONG THE NATIONS", on="Italians")],
    117: [T(["GERMAN POLICE REPORT", "TO BERLIN"], marks=[("underline", "TO BERLIN", "Berlin")], size=80),
          F("stpeter_crowd", on="population"),
          T(["\"passive resistance\"", "Jews hidden", "in Italian homes"], on="passive", marks=[("highlight", "\"passive resistance\"", "passive"), ("underline", "Italian homes", "homes")])],
    118: [T(["the rescuers", "were not Mussolini"], marks=[("highlight", "not Mussolini", "not")], size=84),
          F("newspapers", on="very")],
    119: [P("mu_milan45", focus=[0.2, 0.1, 0.8, 0.7], focus_on="escape"),
          M([8.6, 45.6, 9.8, 46.4], on="On", spots=[(IT, "", None)], pins=[([9.28, 46.14], "Dongo", "Dongo")])],
    120: [P("petacci", focus=[0.2, 0.05, 0.8, 0.6], focus_on="Petacci")],
    121: [T(["JUNE 1946", "AMNESTY", "for crimes of the fascist period"], marks=[("circle", "AMNESTY", "amnesty")], size=76),
          F("rome_streets44", on="Most")],
    122: [N("THE VERDICT", "SIX EXHIBITS, ONE LAST TIME")],
    123: [T(["DEFENCE 1", "founders, ministers, leading figures", "mocked German racism"], marks=[("underline", "mocked German racism", "mocked")])],
    124: [T(["DEFENCE 4", "France, Croatia, Greece:", "Jews protected"], marks=[("highlight", "Jews protected", "protected")])],
    125: [T(["DEFENCE 5", "no train while he ruled"], marks=[("highlight", "no train", "no")])],
    126: [T(["PROSECUTION 2", "the racial campaign", "\"wrote most of it himself\""], marks=[("underline", "himself\"", "wrote")]),
          F("rostrum38", on="private")],
    127: [T(["PROSECUTION 3", "schools, jobs, army, public life", "no German demand found"], marks=[("underline", "schools,", "schools"), ("highlight", "no German demand found", "without")])],
    128: [T(["PROSECUTION 6", "enemies - arrest - the trains"], marks=[("underline", "arrest", "arrest"), ("underline", "the trains", "trains")])],
    129: [T(["EXHIBIT 1", "before he turned"], marks=[("underline", "before he turned", "before")], size=84),
          T(["EXHIBITS 4 & 5", "lives saved by others", "often against his wishes"], on="four", marks=[("highlight", "against his wishes", "against")])],
    130: [T(["the manifesto", "the census", "the laws", "the order of November 1943"],
            marks=[("underline", "manifesto", "manifesto"), ("underline", "census", "census"), ("underline", "laws", "laws"), ("underline", "order", "order")]),
          N("HIS NAME", "ON EVERY ONE", on="Every")],
    131: [T(["why he did it", "when the hatred began", "how much he cared"], marks=[("underline", "why", "Why"),
            ("underline", "hatred", "hatred"), ("underline", "cared", "cared")]), T(["on the record:", "most of them agree"], on="But",
            marks=[("highlight", "agree", "agree")], size=80)],
    132: [P("mu_fasci_anniv", focus=[0.2, 0.1, 0.8, 0.7], focus_on="Mussolini"),
          T(["1932: friendly", "1934: mocking Hitler's racism", "1938: \"irreconcilable enemy\""], on="words",
            marks=[("underline", "friendly", "friendly"), ("underline", "mocking", "mocking"), ("highlight", "\"irreconcilable enemy\"", "irreconcilable")]),
          T(["what did not change:", "what he signed"], on="What", marks=[("highlight", "what he signed", "signed")], size=84)],
    133: [T(["the best that can be said:", "he did not want them dead"], marks=[("underline", "did not want them dead", "dead")]),
          T(["the worst that must be said:", "he gave his name", "to the laws and the lists"], on="The", marks=[("highlight", "the laws and the lists", "lists")])],
    134: [F("venezia_crowd"), T(["THE MYTH", "\"Italiani brava gente\"", "(Italians, good people)"], on="led",
                               marks=[("highlight", "\"Italiani brava gente\"", "survives")])],
    135: [T(["the verdict is yours", "but first, one more witness"], marks=[("underline", "one more witness", "one")])],
    136: [N("22", "SETTIMIA SPIZZICHINO, 16 OCTOBER 1943"),
          M([8, 40.5, 22, 51.5], on="taken", spots=[(IT, "", None)], pins=[(ROME, "Rome", "Rome"), (AUSCHWITZ, "Auschwitz", "Auschwitz", -1)],
            routes=[([ROME, [12.0, 44.5], [13.0, 47.5], [16.5, 49.5], AUSCHWITZ], "train", 1.6)])],
    137: [N("1 OF 16", "THE ONE WOMAN WHO CAME BACK"), F("balilla", on="She")],
    138: [T(["SETTIMIA SPIZZICHINO", "1921-2000"], marks=[("underline", "1921-2000", "died")], size=84),
          T(["the children's questions", "= your questions"], on="the", marks=[("highlight", "your questions", "same")])],
    139: [T(["Who sent the train?", "Who wrote the lists?", "Who signed the laws?", "Who hid a neighbour?"], size=76,
            marks=[("underline", "sent", "sent"), ("underline", "wrote", "wrote"), ("underline", "signed", "signed"), ("highlight", "hid a neighbour?", "hide")])],
    140: [T(["THE COURT", "IS ADJOURNED."], size=110)],
}


# ---------------- timing ----------------
def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def norm(w):
    return re.sub(r"[^\w]", "", w.lower().replace("’", "'"))


def main():
    beats = json.load(open(EP + "/beats.json"))
    t = LEAD
    info = []
    for b in beats:
        a = f"{EP}/audio/beats/beat_{b['id']:03d}.mp3"
        d = dur(a)
        ws = json.load(open(a[:-4] + ".json"))[0]["words"]
        words = [(norm(w["text"]), t + w["start"]) for w in ws if w.get("type", "word") == "word" and norm(w["text"])]
        info.append(dict(id=b["id"], text=b["text"], start=t, dur=d, audio=a, words=words))
        t += d + GAP
    total = t + 1.2

    def wt(bi, word, after=0.0):
        k = norm(word)
        for w, tt in bi["words"]:
            if tt >= after - 1e-6 and (w == k or w.startswith(k)):
                return tt
        PROBLEMS.append(f"beat {bi['id']}: word {word!r} not found after +{after - bi['start']:.1f}s :: {bi['text']}")
        return after + 0.7

    shots = []
    used_photo, used_page = set(), set()
    for k, bi in enumerate(info):
        plan = PLAN[bi["id"]]
        end = info[k + 1]["start"] - 0.05 if k + 1 < len(info) else total
        starts = []
        cur = bi["start"] - (GAP * 0.6 if k else LEAD)
        for j, s in enumerate(plan):
            if j == 0:
                starts.append(max(0.0, cur))
            else:
                starts.append(wt(bi, s["on"], starts[-1] + 0.6) - 0.08)
        for j, s in enumerate(plan):
            s = json.loads(json.dumps(s))
            t0, t1 = starts[j], (starts[j + 1] if j + 1 < len(plan) else end)
            if t1 - t0 < 1.2:
                PROBLEMS.append(f"beat {bi['id']} shot {j} too short ({t1 - t0:.2f}s)")
            s["t0"], s["t1"], s["beat"] = round(t0, 3), round(t1, 3), bi["id"]
            # resolve word times to shot-relative "at"
            for m in s.get("marks", []):
                m["at"] = round(wt(bi, m.pop("on"), t0) - t0, 3)
            if s.get("reveal"):
                rv = s["reveal"]
                rv["at"] = round(wt(bi, rv.pop("on"), t0) - t0 - 0.2, 3)
                for p in rv["phrases"]:
                    p["at"] = round(max(rv["at"] + 0.95, wt(bi, p.pop("on"), t0) - t0), 3)
            if s.get("focus"):
                s["focus"]["at"] = round(wt(bi, s["focus"].pop("on"), t0) - t0 - 0.3, 3) if s["focus"].get("on") else 0.6
            vs = []
            for v in s.get("views", []):
                vs.append({"box": v["box"], "at": 0 if v["on"] is None else round(wt(bi, v["on"], t0) - t0 - 0.3, 3)})
            if vs:
                s["views"] = vs
            for key in ("spots", "pins", "routes"):
                for p in s.get(key, []):
                    o = p.pop("on")
                    p["at"] = 0.22 if (o is None and key == "spots" and k) else (0.0 if o is None else round(wt(bi, o, t0) - t0, 3))
            if s["kind"] == "film":
                reel, a, b, desc = SEG[s["seg"]]
                need = t1 - t0 + 0.3
                ss = cursor[s["seg"]]
                if ss + need > b + 0.6:
                    PROBLEMS.append(f"beat {bi['id']}: film {s['seg']} needs {need:.1f}s, has {b - ss:.1f}s")
                cursor[s["seg"]] = ss + need
                s["src"], s["ss"], s["desc"] = SRC + reel + ".mp4", round(ss, 2), desc
                if j and plan[j - 1]["kind"] == "film":
                    s["tr"] = "cut"
            if s["kind"] == "photo":
                assert s["photo"] not in used_photo, f"photo {s['photo']} used twice"
                used_photo.add(s["photo"])
            if s["kind"] == "doc":
                assert s["page"] not in used_page, f"page {s['page']} used twice"
                used_page.add(s["page"])
            s.pop("on", None)
            shots.append(s)
    if PROBLEMS:
        raise SystemExit("\n".join(PROBLEMS))
    # no overlapping film ranges across the whole video
    rng = {}
    for s in shots:
        if s["kind"] == "film":
            rng.setdefault(s["src"], []).append((s["ss"], s["ss"] + s["t1"] - s["t0"]))
    for src, rs in rng.items():
        rs.sort()
        for (a0, a1), (b0, b1) in zip(rs, rs[1:]):
            assert b0 >= a1 - 0.05, f"overlapping film in {src}: {a0}-{a1} / {b0}-{b1}"
    json.dump({"duration": round(total, 2), "shots": shots}, open(EP + "/desk_shots.json", "w"), indent=0)
    # VO track
    lst = EP + "/audio/desk_vo_list.txt"
    with open(lst, "w") as f:
        for bi in info:
            f.write(f"file '{bi['audio']}'\ninpoint 0\n")
    filt = []
    inputs = []
    for n, bi in enumerate(info):
        inputs += ["-i", bi["audio"]]
        filt.append(f"[{n}:a]aresample=48000,adelay={int(bi['start'] * 1000)}|{int(bi['start'] * 1000)}[a{n}]")
    filt.append("".join(f"[a{n}]" for n in range(len(info))) + f"amix=inputs={len(info)}:normalize=0,apad,atrim=0:{total}[out]")
    open(EP + "/audio/desk_vo_filter.txt", "w").write(";\n".join(filt))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y"] + inputs + ["-filter_complex_script", EP + "/audio/desk_vo_filter.txt",
                    "-map", "[out]", "-ac", "1", EP + "/audio/desk_vo.wav"], check=True)
    # stats + beat table
    kinds = {}
    for s in shots:
        kinds[s["kind"]] = kinds.get(s["kind"], 0) + s["t1"] - s["t0"]
    lens = [s["t1"] - s["t0"] for s in shots]
    print(f"{len(shots)} shots, {total / 60:.2f} min, mean shot {sum(lens) / len(lens):.1f}s, max {max(lens):.1f}s")
    print({k: f"{v / total * 100:.0f}%" for k, v in kinds.items()})
    rows = ["| # | time | beat | kind | visual | line |", "|---|---|---|---|---|---|"]
    for n, s in enumerate(shots):
        bi = next(b for b in info if b["id"] == s["beat"])
        vis = {"film": lambda: s.get("desc", ""), "photo": lambda: s["photo"], "doc": lambda: "Gazzetta Ufficiale p" + s["page"],
               "map": lambda: "map " + ", ".join(x["label"] for x in s["spots"] + s["pins"] if x["label"]),
               "type": lambda: " / ".join(l for l in s["lines"] if l), "number": lambda: s["text"] + " " + s["kicker"]}[s["kind"]]()
        mm, ss = divmod(int(s["t0"]), 60)
        rows.append(f"| {n} | {mm}:{ss:02d} | {s['beat']} | {s['kind']} | {vis[:70]} | {bi['text'][:60]}... |")
    open(EP + "/beat_table.md", "w").write("# Beat table: What Mussolini REALLY Thought About Jews\n\n" + "\n".join(rows) + "\n")


if __name__ == "__main__":
    main()

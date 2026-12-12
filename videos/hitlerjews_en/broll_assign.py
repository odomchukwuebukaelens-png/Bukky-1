"""Explicit beat-by-beat visuals for "Why did Hitler hate the Jews?".
Every shot is chosen to match the sentence it plays under. Narration beats open on a matching
photo or film shot (no static text cards); where nothing fitting exists, fewer (longer) shots are used.
Writes: beats.json (visual types only), footage_plan.json, photo_overrides.json, broll.json."""
import json, math, subprocess, os, re
os.chdir('/home/user/Bukky-1/videos/hitlerjews_en')
GAP = float(os.environ.get('GAP', '1.4'))
beats = json.load(open('beats_orig.json'))
fp = json.load(open('footage_plan_base.json'))
META = {}
SJ = json.load(open('media/photos/search.json'))
for k, v in SJ.items():
    for c in v:
        if isinstance(c, dict) and c.get('file'): META[c['file']] = c
for extra in ('media/photos/reuse.json', 'media/photos/loc.json'):
    if os.path.exists(extra): META.update(json.load(open(extra)))

def _p(f, cap=None):
    m = META[f]
    d = {"file": f, **{k: re.sub(r'<[^>]+>', '', str(m.get(k, ''))).split(chr(10))[0].replace('commons: ', '').strip() for k in ('title', 'page', 'license', 'artist')}}
    if cap: d['_cap'] = cap
    return d
def ok_file(f): return f in META and os.path.exists('media/photos/' + f)
def P(*names, cap=None):           # photo that must exist
    out = []
    for n in names:
        f = n + '.jpg'
        assert ok_file(f), f
        out.append(_p(f, cap))
    return out
def Q(query, i, cap=None):         # photo still being fetched: used only if it arrived
    f = re.sub(r'[^A-Za-z0-9]+', '_', query)[:50] + f'_{i}.jpg'
    return [_p(f, cap)] if ok_file(f) and f not in DUP else []
def F(s, *ts, cb=None):
    fn = s if '.' in s else s + '.mp4'
    return [dict({"foot": [fn, t]}, **({"cropb": cb} if cb else {})) for t in ts]
NP = lambda *t: F('naziplan45', *t)       # The Nazi Plan (1945): Rosenberg 264-312, early party 340-450, 1929 rally 490-610, 1932 625-660, boycott 968-1036, Goebbels 1044-1076, book burning 1131-1196, rallies 1200-1970, Reichstag 1939 5073-5112, Poland 5772-5844, Himmler at Minsk 6828-6876, Reichstag Dec 1941 6924
PR = lambda *t: F('prelude42', *t)        # Prelude to War: Cologne cathedral 928/936, Rosenberg 968, Goebbels 1040, "Ja" ballot 1600, Mein Kampf window 1608
WB = lambda *t: F('westerbork44', *t)     # Westerbork deportation trains 1944, 260-516
A57 = lambda *t: F('ausch_ex8557', *t)    # Soviet Auschwitz film: children 8, prisoners 40, suitcases 352-368
DM = lambda *t: F('deathmills45', *t)     # Death Mills: fences 96, survivors 144-150, crowd 168
ML = lambda *t: F('mills45', *t)          # Universal newsreel Apr 1945: survivor faces 252
NU = lambda *t: F('nuremb45', *t)         # IMT courtroom 8-72
BOR = lambda *t: F('BattleOfRussiaI', *t) # German invasion 1941: 1284, 1502, 1620-1640
SO = lambda *t: F('somme16', *t)          # Battle of the Somme 1916: 1932-2180
YJ = lambda *t: F('yourjob45', *t)        # German army, First World War 244
FK = lambda *t: F('freik19', *t)          # Freikorps photographs 1919
NS = lambda *t: F('nazistrike43', *t)     # Poland 1939 1704-1746
HAV = lambda *t: F('hav39', *t)           # Havana harbour 1939
DEP = lambda *t: F('deport42.webm', *t)   # occupied Poland 1942, deportation

# same picture as another file, or wrong subject
DUP = {'Alfred_Rosenberg_1930s_0.jpg', 'Gottfried_Feder_2.jpg', 'Adolf_Hitler_as_infant_1.jpg', 'Adolf_Hitler_as_infant_2.jpg',
       'Protocols_of_the_Elders_of_Zion_1912_Nilus_1.jpg', 'r_Protocols_of_the_Elders_of_Zion_0.jpg', 'Martin_Luther_On_the_Jews_and_Their_Lies_1543_2.jpg',
       'Hofbr_uhaus_Munich_0.jpg', 'Hofbr_uhaus_Munich_1.jpg', 'r_Gottfried_Feder_0.jpg', 'r_Mein_Kampf_first_edition_1925_0.jpg',
       'Mayer_Amschel_Rothschild_1.jpg', 'Hitler_DAP_membership_card_1.jpg', 'Dietrich_Eckart_1.jpg', 'Georg_von_Sch_nerer_1.jpg',
       'Landsberg_prison_Hitler_cell_1924_0.jpg', 'Olympic_Games_Berlin_1936_opening_1.jpg', 'r_Mayer_Amschel_Rothschild_1.jpg',
       'Expulsion_of_the_Jews_from_Spain_painting_1.jpg', 'Expulsion_of_the_Jews_from_Spain_painting_2.jpg', 'Rhineland_massacres_1096_1.jpg', 'Leopoldstadt_Vienna_1910_1.jpg', 'Black_Death_Jews_burned_1349_1.jpg', 'Edict_of_Expulsion_1290_1.jpg', 'Nuremberg_Chronicle_burning_of_Jews_1.jpg', 'Nuremberg_Chronicle_burning_of_Jews_2.jpg', 'Proclamation_of_the_German_Empire_1871_Versailles_1.jpg', 'German_revolution_November_1918_Berlin_0.jpg', 'Adolf_Hitler_watercolour_Vienna_0.jpg', 'Adolf_Hitler_watercolour_Vienna_1.jpg', 'Adolf_Hitler_watercolour_Vienna_2.jpg',
       'Graz_historical_view_0.jpg', 'Graz_historical_view_1.jpg', 'Graz_historical_view_2.jpg', 'Richard_Wagner_1871_2.jpg', 'Arthur_de_Gobineau_2.jpg', 'Madagascar_map_0.jpg', 'Madagascar_map_1.jpg', 'Madagascar_map_2.jpg', 'F_hrerbunker_1.jpg', 'F_hrerbunker_2.jpg', 'J_rg_Lanz_von_Liebenfels_2.jpg', 'Hartheim_Castle_2.jpg', 'Charles_Darwin_1880_1.jpg', 'Charles_Darwin_1880_2.jpg', 'Das_Judenthum_in_der_Musik_2.jpg', 'Der_St_rmer_Die_Juden_sind_unser_Ungl_ck_2.jpg', 'German_Jewish_soldiers_First_World_War_0.jpg', 'German_Jewish_soldiers_First_World_War_2.jpg', 'Heinrich_Heine_portrait_1.jpg', 'Mainz_Jewish_cemetery_Judensand_1.jpg', 'Mainz_Jewish_cemetery_Judensand_2.jpg', 'NSDAP_25_point_programme_0.jpg', 'Reichstag_Nuremberg_1935_2.jpg', 'Strasbourg_1349_pogrom_1.jpg', 'Treblinka_memorial_1.jpg', 'Treblinka_memorial_2.jpg', 'unemployed_Germany_1932_0.jpg', 'unemployed_Germany_1932_1.jpg', 'unemployed_Germany_1932_2.jpg', 'Wannsee_Conference_minutes_0.jpg',
       'Bavarian_Soviet_Republic_1919_0.jpg', 'Freikorps_Munich_1919_1.jpg', 'Hitler_List_Regiment_1914_1.jpg', 'Hindenburg_Hitler_1933_Potsdam_0.jpg',
       'Karl_Mayr_1919_0.jpg', 'Karl_Mayr_1919_1.jpg', 'Klara_Hitler_0.jpg', 'Klara_Hitler_1.jpg', 'Leopold_P_tsch_0.jpg', 'Leopold_P_tsch_1.jpg',
       'Linz_Landstrasse_1900_0.jpg', 'Linz_Landstrasse_1900_1.jpg', 'Linz_Landstrasse_1900_2.jpg', 'Juden_unerw_nscht_sign_1.jpg'}

# leads: for 'say' beats the first item is the opening shot; footage leads open the beat (no tag)
plan = {
 0: NP(5104),
 1: A57(8) + WB(276) + NP(1395) + NP(1335),
 3: NP(1945) + NP(1485),
 4: P('r_Frankfurt_Judengasse_2') + WB(300),
 6: Q('Worms synagogue Rashi', 0) + PR(928) + Q('Speyer Judenhof mikveh', 0) + Q('Worms synagogue Rashi', 1),
 7: Q('medieval Jews pointed hat manuscript', 0) + PR(936) + Q('medieval Jews pointed hat manuscript', 1),
 8: Q('Rhineland massacres 1096', 0) + Q('Speyer Judenhof mikveh', 1) + Q('Mainz Jewish cemetery Judensand', 0) + Q('Rhineland massacres 1096', 1),
 9: Q('Fourth Lateran Council', 0) + Q('Jewish badge medieval', 0) + Q('medieval Jews pointed hat manuscript', 2) + Q('Jewish badge medieval', 1),
 10: P('Judensau_Wittenberg_Stadtkirche_relief_1', 'Judensau_Wittenberg_Stadtkirche_relief_2'),
 11: Q('William of Norwich', 0) + Q('Simon of Trent blood libel woodcut', 0) + Q('William of Norwich', 1) + Q('Simon of Trent blood libel woodcut', 1),
 12: Q('Black Death Jews burned 1349', 0, cap=('Strasbourg, 1349', 'Burning of the Jews of Strasbourg', '14 February 1349')) + Q('Jewish badge medieval', 1) + Q('Nuremberg Chronicle burning of Jews', 0) + Q('Black Death Jews burned 1349', 1) + Q('Strasbourg 1349 pogrom', 0),
 13: Q('medieval Jewish moneylender', 0) + Q('medieval Jewish moneylender', 1) + Q('Edict of Expulsion 1290', 1),
 14: Q('Shylock Merchant of Venice', 0) + P('l_shylock', cap=('Shylock', 'Macklin as Shylock', 'The Merchant of Venice, engraving c. 1789')) + Q('Shylock Merchant of Venice', 1) + Q('medieval Jewish moneylender', 2),
 15: P('r_Frankfurt_Judengasse_0', 'r_Frankfurt_Judengasse_1') + Q('Frankfurt Judengasse', 1),
 16: Q('Edict of Expulsion 1290', 0) + Q('Expulsion of the Jews from Spain painting', 0) + Q('Expulsion of the Jews from Spain painting', 1),
 17: Q('Martin Luther Cranach portrait', 0, cap=('Martin Luther', 'Martin Luther', 'portrait by Lucas Cranach')) + P('Martin_Luther_On_the_Jews_and_Their_Lies_1543_1'),
 18: P('r_Kristallnacht_synagogue_1') + Q('Martin Luther Cranach portrait', 1) + Q('Von den Juden und ihren Lügen', 1),
 19: Q('Moses Mendelssohn', 0, cap=('Moses Mendelssohn', 'Moses Mendelssohn', 'philosopher of the Jewish Enlightenment')) + Q('Proclamation of the German Empire 1871 Versailles', 0) + Q('Proclamation of the German Empire 1871 Versailles', 1),
 20: Q('New Synagogue Berlin Oranienburger Strasse', 0) + Q('Wertheim department store Berlin Leipziger Platz', 0) + Q('New Synagogue Berlin Oranienburger Strasse', 1) + Q('Wertheim department store Berlin Leipziger Platz', 1),
 21: P('Wilhelm_Marr_1') + Q('New Synagogue Berlin Oranienburger Strasse', 2),
 22: P('Wilhelm_Marr_2'),
 23: Q('Wiener Börse Krach 1873', 0) + Q('Wiener Börse Krach 1873', 1) + Q('Wertheim department store Berlin Leipziger Platz', 2),
 24: P('Mayer_Amschel_Rothschild_2', 'r_Nathan_Mayer_Rothschild_1'),
 25: P('Heinrich_von_Treitschke_2') + Q('Der Stürmer Die Juden sind unser Unglück', 0) + Q('Der Stürmer Die Juden sind unser Unglück', 1),
 26: Q('Arthur de Gobineau', 0, cap=('Arthur de Gobineau', 'Joseph Arthur de Gobineau', 'French writer on race')) + Q('Charles Darwin 1880', 0) + Q('Arthur de Gobineau', 1),
 27: P('Houston_Stewart_Chamberlain_1', 'Houston_Stewart_Chamberlain_2'),
 28: Q('Alfred Dreyfus degradation 1895', 0) + P('l_dreyfus_officers') + Q('Kishinev pogrom 1903', 0) + P('l_kishinev_cartoon'),
 29: P('r_Protocols_of_the_Elders_of_Zion_1') + Q('Maurice Joly Dialogue aux enfers', 0),
 30: Q('Maurice Joly Dialogue aux enfers', 1) + Q('Maurice Joly Dialogue aux enfers', 2, cap=('The Times, 1921', 'The Times', 'exposes the Protocols as a forgery, August 1921')) + SO(1990) + NP(1960),
 32: Q('Hitler birth house Braunau', 0) + Q('Alois Hitler', 0, cap=('Alois Hitler', 'Alois Hitler', "Hitler's father, Austrian customs official")) + Q('Hitler birth house Braunau', 1),
 33: P('r_Hans_Frank_0', cap=('Hans Frank', 'Hans Frank', "Hitler's lawyer, later Governor-General of occupied Poland")) + NU(68),
 34: P('l_graz1910', cap=('Graz', 'Graz, Hauptplatz', 'Styria, c. 1910')) + P('l_grazmur') + Q('Graz historical view', 0) + Q('Graz historical view', 1),
 35: P('l_linz1898', cap=('Linz', 'Linz, Franz-Josefs-Platz', 'Upper Austria, 1898')) + Q('Linz Landstrasse 1900', 0) + Q('Leopold Pötsch', 0, cap=('Leopold Pötsch', 'Leopold Pötsch', "Hitler's history teacher in Linz")) + Q('Linz Landstrasse 1900', 1),
 36: Q('Richard Wagner 1871', 0, cap=('Richard Wagner', 'Richard Wagner', 'composer')) + Q('Das Judenthum in der Musik', 0) + Q('Richard Wagner 1871', 1),
 37: Q('Alois Hitler', 1) + Q('Linz Landstrasse 1900', 2),
 38: Q('Eduard Bloch', 0, cap=('Dr Eduard Bloch', 'Dr. Eduard Bloch', 'Jewish family doctor, Linz')) + Q('Eduard Bloch', 1),
 39: Q('Eduard Bloch', 2) + P('r_Central_Office_for_Jewish_Emigration_Vienna_0'),
 40: P('r_Ringstrasse_Vienna_1900_1'),
 41: P('r_Sigmund_Freud_1900_0', 'r_Gustav_Mahler_1907_2') + Q('Leopoldstadt Vienna 1910', 0),
 42: Q('Academy of Fine Arts Vienna building', 0, cap=('Academy of Fine Arts', 'Akademie der bildenden Künste', 'Vienna')),
 43: Q('Academy of Fine Arts Vienna building', 1) + Q('Academy of Fine Arts Vienna building', 2),
 44: Q('Männerheim Meldemannstraße', 0) + Q('Adolf Hitler watercolour Vienna', 2) + Q('Männerheim Meldemannstraße', 1),
 45: P('r_Ringstrasse_Vienna_1900_0') + Q('Männerheim Meldemannstraße', 2),
 46: P('Karl_Lueger_0', cap=('Karl Lueger', 'Dr. Karl Lueger', 'Mayor of Vienna 1897–1910')) + P('Karl_Lueger_1'),
 47: P('Georg_von_Sch_nerer_2'),
 48: P('r_Leopoldst_dter_Tempel_0') + Q('Leopoldstadt Vienna 1910', 1) + Q('Leopoldstadt Vienna 1910', 2),
 49: Q('Ostara Lanz von Liebenfels', 0) + Q('Jörg Lanz von Liebenfels', 0, cap=('Jörg Lanz von Liebenfels', 'Jörg Lanz von Liebenfels', 'editor of Ostara')) + Q('Jörg Lanz von Liebenfels', 1) + Q('Ostara Lanz von Liebenfels', 1),
 50: Q('Leopoldstadt Vienna 1910', 0, cap=('Leopoldstadt', 'Vienna-Leopoldstadt', 'the Jewish quarter, c. 1910')),
 51: Q('Brigitte Hamann', 0) + P('r_Landsberg_prison_1'),
 52: P('Hofbr_uhaus_Munich_2', cap=('Hofbräuhaus, Munich', 'Hofbräuhaus', 'watercolour by Adolf Hitler')) + Q('Munich Marienplatz 1910', 0),
 53: P('r_Berlin_1914_mobilization_crowd_0', 'r_Berlin_1914_mobilization_crowd_1'),
 55: Q('Hitler List Regiment 1914', 1) + Q('German Jewish soldiers First World War', 1) + YJ(244),
 56: P('Hugo_Gutmann_0', cap=('Hugo Gutmann', 'Hugo Gutmann', 'adjutant, 16th Bavarian Reserve Infantry Regiment')) + P('Hugo_Gutmann_1'),
 57: Q('Judenzählung 1916', 0),
 58: Q('Judenzählung 1916', 1, cap=('Adolf Wild von Hohenborn', 'Adolf Wild von Hohenborn', 'Prussian War Minister, ordered the 1916 census')) + P('r_Kriegsanleihe_poster_1'),
 59: Q('Pasewalk Lazarett', 0) + SO(2100) + Q('German revolution November 1918 Berlin', 0),
 60: P('l_kaiser_hind_lud', 'r_Erich_Ludendorff_1'),
 61: P('r_Paul_von_Hindenburg_1919_0', 'r_Stab_in_the_back_cartoon_1', 'r_Erich_Ludendorff_0'),
 62: P('r_Stab_in_the_back_cartoon_0') + NP(1955),
 63: P('l_versailles_table', 'l_versailles_bigthree'),
 65: P('Kurt_Eisner_0', cap=('Kurt Eisner', 'Kurt Eisner', 'Bavarian prime minister 1918–1919')) + P('Kurt_Eisner_1'),
 66: Q('Bavarian Soviet Republic 1919', 0) + Q('Gustav Landauer', 0) + Q('Eugen Leviné', 0) + Q('Bavarian Soviet Republic 1919', 1),
 67: FK(18, 75),
 68: FK(105, 90),
 69: P('r_Adolf_Hitler_1921_1'),
 70: P('Gottfried_Feder_1'),
 71: Q('Freikorps Munich 1919', 0, cap=('Munich, 1919', 'Munich, 1919', 'armed volunteers in the streets')) + Q('Gemlich Brief Hitler', 0) + Q('Gemlich letter Hitler 1919', 0) + Q('Gemlich letter Hitler 1919', 1),
 72: NP(1100),
 73: P('Hitler_DAP_membership_card_0') + Q('Anton Drexler', 0, cap=('Anton Drexler', 'Anton Drexler', "founder of the German Workers' Party")) + Q('Anton Drexler', 1),
 74: P('Hofbr_uhaus_Festsaal_1') + Q('NSDAP 25 point programme', 0),
 75: NP(340, 432),
 76: P('Dietrich_Eckart_2'),
 77: PR(968),
 78: P('r_Henry_Ford_1919_0', 'r_Der_internationale_Jude_Ford_2', 'r_The_International_Jew_Dearborn_0'),
 79: NP(1495),
 80: Q('Max Erwin von Scheubner-Richter', 0, cap=('Max Erwin von Scheubner-Richter', 'Max Erwin von Scheubner-Richter', 'Baltic German, early Nazi fundraiser')) + P('r_Protocols_of_the_Elders_of_Zion_1'),
 81: P('r_German_inflation_1923_banknotes_2', 'r_German_inflation_1923_banknotes_0'),
 82: P('r_Beer_Hall_Putsch_1923_0', 'r_B_rgerbr_ukeller_Munich_0', 'r_Erich_Ludendorff_1'),
 83: P('r_Adolf_Hitler_1923_1'),
 84: PR(1608),
 85: NP(1325),
 86: SO(2140, 2156),
 87: NP(1120) + Q('Saul Friedländer', 0),
 89: NP(390, 445),
 90: NP(530, 1350),
 91: P('r_Wall_Street_crash_1929_2') + Q('unemployed Germany 1932', 0) + NP(625, 640),
 92: PR(1600) + P('r_Nazi_election_poster_1932_2') + NP(1490),
 93: P('Fackelzug_30_Januar_1933_Berlin_0') + NP(683),
 94: NP(1028) + P('r_Boycott_Jewish_shops_1933_2'),
 95: Q('Hindenburg Hitler 1933 Potsdam', 0) + NP(1300) + Q('Hindenburg Hitler 1933 Potsdam', 1),
 96: P('Albert_Einstein_1930s_0', 'Albert_Einstein_1930s_2'),
 97: NP(1184) + Q('Heinrich Heine portrait', 0),
 98: Q('Reichstag Nuremberg 1935', 0) + NP(1910),
 99: P('Nuremberg_Laws_chart_1935_1') + Q('Reichstag Nuremberg 1935', 1),
 100: Q('Aryanisation Jewish shop 1938', 0) + Q('Aryanisation Jewish shop 1938', 1) + P('r_German_passport_J_stamp_1938_0'),
 101: P('l_olymp_greekteam', 'l_olymp_eastgate') + Q('Juden unerwünscht sign', 0),
 102: P('r_Vienna_1938_Jews_forced_to_scrub_0', 'r_Heldenplatz_1938_1'),
 103: P('r_art_Interior_view_of_the_destroyed_Fasanenstrasse_Synagogue_Berl', 'Herschel_Grynszpan_0'),
 104: P('r_Hermann_G_ring_0') + Q('Kristallnacht destroyed shop Magdeburg', 0),
 105: P('r_Evian_Conference_1938_0', 'r_Kindertransport_children_arrival_1939_0'),
 106: HAV(496) + P('r_StLouisHamburg'),
 108: NP(5780) + P('r_Bundesarchiv_Krakau_Ghetto_1') + Q('Łódź Ghetto 1940', 0) + Q('Warsaw Ghetto 1941', 0),
 109: P('m_madagascar_plan'),
 110: P('l_hadamar', cap=('Hadamar', 'Hadamar, Hesse', 'town of a T4 killing centre (view c. 1900)')) + Q('Hadamar euthanasia centre', 0) + Q('Hartheim Castle', 0) + Q('Hadamar euthanasia centre', 1) + Q('Hadamar euthanasia centre', 2) + Q('Hartheim Castle', 1),
 111: BOR(1620, 1632),
 112: Q('Babi Yar', 0) + Q('Einsatzgruppen shooting 1941', 0) + Q('Babi Yar', 1) + Q('Einsatzgruppen shooting 1941', 1),
 113: NP(6924) + P('r_Joseph_Goebbels_0') + NP(1046),
 114: P('r_Reinhard_Heydrich_0', 'r_Adolf_Eichmann_1942_0') + Q('Wannsee Conference minutes', 0) + P('Wannsee_Conference_house_villa_1'),
 115: WB(292, 412) + P('r_Auschwitz_aerial_photograph_1944_1', 'r_Zyklon_B_cans_Auschwitz_museum_0') + Q('Treblinka memorial', 0),
 116: NP(6840),
 117: Q('Reserve Police Battalion 101', 0) + DEP(2) + WB(436),
 118: P('Stroop_Report_Warsaw_Ghetto_Uprising_1') + Q('Warsaw Ghetto 1941', 1),
 119: P('r_Auschwitz_Album_Hungarian_Jews_1', 'r_Auschwitz_Album_Hungarian_Jews_2', 'r_Auschwitz_Album_1944_1', 'r_Birkenau_ramp_1944_2', 'r_Auschwitz_Album_1944_2'),
 120: Q('Ian Kershaw', 0) + NP(1480, 1340),
 121: NP(1200, 1970),
 122: ML(252) + P('r_Bergen_Belsen_1945_1', 'r_Elie_Wiesel_Buchenwald_1945_0'),
 123: Q('Führerbunker', 0) + Q('Hitler political testament 1945', 0) + Q('Hitler political testament 1945', 2) + Q('Hitler political testament 1945', 1),
 124: NU(68) + P('r_Nuremberg_trial_1946_0'),
 126: NP(1088),
 127: Q('Jewish badge medieval', 2) + Q('Rhineland massacres 1096', 2) + Q('Der Stürmer Die Juden sind unser Unglück', 1),
 128: F('versailles19', 320) + P('r_Wall_Street_crash_1929_2'),
 129: NP(1965),
 130: NP(1345) + WB(484),
 131: NP(5112),
 132: P('r_Memorial_to_the_Murdered_Jews_of_Europe_0') + Q('Yad Vashem Hall of Names', 0) + P('r_Pinkas_Synagogue_names_1', 'r_Memorial_to_the_Murdered_Jews_of_Europe_2'),
}
# lead pictures for photo beats and for converted foot beats (no film exists for these moments)
OVR = {
 10: P('Judensau_Wittenberg_Stadtkirche_relief_0'), 17: P('Martin_Luther_On_the_Jews_and_Their_Lies_1543_0'),
 22: P('Wilhelm_Marr_0'), 24: P('Mayer_Amschel_Rothschild_0'), 25: P('Heinrich_von_Treitschke_0'),
 27: P('Houston_Stewart_Chamberlain_0'), 29: P('Protocols_of_the_Elders_of_Zion_1912_Nilus_0'),
 32: P('Adolf_Hitler_as_infant_0'), 38: P('August_Kubizek_1'), 41: P('r_Ringstrasse_Vienna_1900_2'),
 47: P('Georg_von_Sch_nerer_0'), 53: Q('Odeonsplatz 2 August 1914', 0) or P('r_Odeonsplatz_Munich_1923_1'),
 55: Q('Hitler List Regiment 1914', 0) or SO(1932), 60: Q('German revolution November 1918 Berlin', 1) or P('r_Kriegsanleihe_poster_1'),
 69: Q('Karl Mayr 1919', 0) or P('r_Adolf_Hitler_1921_1'), 70: P('Gottfried_Feder_0'), 74: P('Hofbr_uhaus_Festsaal_0'),
 76: P('Dietrich_Eckart_0'), 78: P('r_Der_internationale_Jude_Ford_0'), 83: P('r_Hitler_1924_Landsberg_release_0'),
 84: P('Mein_Kampf_first_edition_1925_0'), 91: P('r_Wall_Street_crash_1929_1'), 93: P('Fackelzug_30_Januar_1933_Berlin_1'),
 96: P('Albert_Einstein_1930s_1'), 98: P('Nuremberg_Laws_chart_1935_0'), 101: P('Olympic_Games_Berlin_1936_opening_0'),
 103: P('r_Kristallnacht_synagogue_2'), 106: P('r_StLouisHamburg'), 114: P('Wannsee_Conference_house_villa_0'),
 116: P('r_Heinrich_Himmler_1944_0'), 118: P('Stroop_Report_Warsaw_Ghetto_Uprising_0'), 119: P('r_Auschwitz_Album_Hungarian_Jews_0'),
}
FOOTLEAD_TAG = {}   # say beats opening on film get no date tag (dates only on memorable moments)
# foot beats whose film plan is kept in footage_plan_base; 77 opens on film of Rosenberg himself
fp["77"] = {"src": "naziplan45.mp4", "t": 266, "t2": 292, "tag": "ALFRED ROSENBERG"}
for k in ('53', '55', '60', '93', '101', '103', '41', '106', '118', '119', '91'):
    fp.pop(k, None)

from PIL import Image
def big(f):
    with Image.open('media/photos/' + f) as im: return min(im.size) >= 700
def dur(i):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + GAP
used_files, used_foot = set(), []
taken = lambda: [(v['src'], v['t']) for v in fp.values()] + [(v['src'], v['t2']) for v in fp.values() if 't2' in v]
def ok(x):
    if 'file' in x: return x['file'] not in used_files and x['file'] not in DUP
    s, t = x['foot']
    if any(s == a and b - 6 <= t <= b + 14 for a, b in taken()): return False
    return all(not (s == a and abs(t - b) < 7) for a, b in used_foot)
def use(x):
    if 'file' in x: used_files.add(x['file'])
    else: used_foot.append(tuple(x['foot']))

overrides = {}
# 1) fixed leads first so b-roll never steals them
for i, lst in OVR.items():
    x = lst[0]
    if 'file' in x:
        assert ok(x), (i, x)
        use(x); overrides[str(i)] = {k: v for k, v in x.items() if k != '_cap'}
    else:   # film lead for a converted beat
        fp[str(i)] = {"src": x['foot'][0], "t": x['foot'][1], "tag": ""}
for v in fp.values():
    used_foot.append((v['src'], v['t']))
# 2) say beats: promote the first available item to lead
for b in beats:
    i = b['id']
    if b['type'] == 'foot' and str(i) not in fp:
        b['type'] = 'photo'
    if b['type'] != 'say': continue
    lst = [x for x in plan.get(i, []) if ok(x)]
    if not lst: continue
    x = lst[0]
    if 'file' in x:
        b['type'] = 'photo'; use(x)
        overrides[str(i)] = {k: v for k, v in x.items() if k != '_cap'}
        if x.get('_cap'):
            c = x['_cap']; b['params'].update({"cap": c[0], "orig": c[1], "sub": c[2]})
    else:
        fp[str(i)] = {"src": x['foot'][0], "t": x['foot'][1], "tag": ""}; use(x)
    plan[i] = [y for y in plan[i] if y is not x]

br, short, skipped, cards = {}, [], [], []
for b in beats:
    i = b['id']
    if b['type'] == 'say' and str(i) not in fp: cards.append(i)
    if b['type'] not in ('say', 'photo', 'foot'): continue
    n = math.ceil(dur(i) / 5.6)
    infp = str(i) in fp
    need = min(n - 1 - infp, 6)
    if n < 2 or need <= 0: continue
    got = []
    for x in plan.get(i, []):
        if len(got) >= need: break
        if not ok(x): skipped.append((i, x.get('file') or tuple(x['foot']))); continue
        got.append({k: v for k, v in x.items() if k != '_cap'}); use(x)
    # still short: add a close-up (detail framing) right after a photo already in this beat
    if len(got) < need:
        room = need - len(got); out = []
        cu = lambda x: {**{kk: vv for kk, vv in x.items() if kk != '_cap'}, 'closeup': 1}
        lead = overrides.get(str(i)) if not infp else None
        if lead and big(lead['file']): out.append(cu(lead)); room -= 1
        for x in got:
            out.append(x)
            if room > 0 and 'file' in x and big(x['file']): out.append(cu(x)); room -= 1
        got = out
    if len(got) < need: short.append((i, need - len(got)))
    if got:
        if infp:
            br[str(i)] = {"more": got}
        else:
            e = got[0]
            if len(got) > 1: e['more'] = got[1:]
            br[str(i)] = e
json.dump(beats, open('beats.json', 'w'), ensure_ascii=False, indent=1)
json.dump(fp, open('footage_plan.json', 'w'), ensure_ascii=False, indent=1)
json.dump(overrides, open('photo_overrides.json', 'w'), ensure_ascii=False, indent=1)
json.dump(br, open('broll.json', 'w'), ensure_ascii=False, indent=1)
print('say cards left', cards)
print('short', short)
print('skipped', skipped)
print('entries', len(br), 'foot', sum(json.dumps(v).count('"foot"') for v in br.values()), 'photo', sum(json.dumps(v).count('"file"') for v in br.values()), 'fp', len(fp), 'ovr', len(overrides))

"""Explicit beat-by-beat visuals for "Why Hitler Never Invaded Switzerland".
Every shot is chosen to match the sentence it plays under; narration beats open on a matching
photo or film shot (no static text cards). Where nothing fitting exists, fewer (longer) shots are used.
Writes: beats.json (visual types only), footage_plan.json, photo_overrides.json, broll.json."""
import json, math, subprocess, os, re
os.chdir('/home/user/Bukky-1/videos/swiss_hitler')
GAP = float(os.environ.get('GAP', '1.3'))
beats = json.load(open('beats_orig.json'))
fp = json.load(open('footage_plan_base.json'))
META = {}
SJ = json.load(open('media/photos/search.json'))
for k, v in SJ.items():
    for c in v:
        if isinstance(c, dict) and c.get('file'): META[c['file']] = c
for extra in ('media/photos/reuse.json', 'media/photos/loc.json', 'media/photos/art.json', 'media/photos/euro.json'):
    if os.path.exists(extra): META.update({k: v for k, v in json.load(open(extra)).items() if isinstance(v, dict) and v.get('file')})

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
def O(n, cap=None):                # optional photo (still being fetched): used only if it arrived
    f = n + '.jpg'
    return [_p(f, cap)] if ok_file(f) and f not in DUP else []
def F(s, *ts, cb=None):
    fn = s if '.' in s else s + '.mp4'
    return [dict({"foot": [fn, t]}, **({"cropb": cb} if cb else {})) for t in ts]
PAR = lambda *t: F('paris40', *t, cb=0.2)      # Germans in Paris June 1940: tanks 20-50, Arc 242-266, parade 296-320
DIV = lambda *t: F('divide43', *t)             # fall of France: Ardennes map 2258, tanks 2294-2426, river 2486, refugees 2942, Compiègne 3074-3110
BOB = lambda *t: F('bob43', *t)                # Battle of Britain: AA guns 396, bombers 760-788, formation 1236, munitions 1320, dogfight 1880-1936
WAC = lambda *t: F('wacswiss45', *t)           # US Army film, Switzerland 1945: Lucerne waterfront 164-182, lake+flag 191, streets 200-245, steamer 254-272, lake shore 479-533
SCH = lambda *t: F('schaff30', *t)             # 1930s home movie: Schaffhausen square 590, street 604, town 674, farmland 744-760
S50 = lambda *t: F('swiss50', *t)              # 1950s Switzerland: steamer 13, Lucerne 167-211, Alps 409-585
ANS = lambda *t: F('anschluss38', *t, cb=0.2)  # Anschluss newsreel: troops 74-128, crowds 164, motorcade 218-227, Italian Alpine troops 488-506
AUS = lambda *t: F('austria38', *t, cb=0.2)    # Vienna March 1938
PL = lambda *t: F('afs_ploesti44.mpeg', *t)    # USAAF 1944: refinery 144-168, B-24s 240-348, bombs 360, target 648-672, airmen 732-768
LOOT = lambda *t: F('loot45', *t)              # 1945: Goering collection 92-127, captured German generals 142-147
NP = lambda *t: F('naziplan45', *t)            # The Nazi Plan: rallies 1200-1970, Reichstag 1939 5073-5112
BOR = lambda *t: F('BattleOfRussiaI', *t)      # German invasion of USSR 1941: 1284, 1502, 1620-1640
NS = lambda *t: F('nazistrike43', *t)          # Poland 1939: 1704-1746
WB = lambda *t: F('westerbork44', *t)          # Westerbork deportation trains 1944: 260-516
A57 = lambda *t: F('ausch_ex8557', *t)         # Soviet Auschwitz film: children 8, prisoners 40
DM = lambda *t: F('deathmills45', *t)          # Death Mills: survivors 144-150
CA = lambda *t: F('cairo43', *t)               # Cairo/Tehran 1943: Big Three 448/536
TU = lambda *t: F('turkey_breaks44', *t)       # United News 1944: Istanbul 40, France 1944 472-560

# same picture as another file, or wrong subject
DUP = {'Swiss_soldiers_1940_border_0.jpg', 'Matterhorn_1.jpg', 'Matterhorn_2.jpg', 'Jungfrau_Eiger_M_nch_1.jpg', 'Jungfrau_Eiger_M_nch_2.jpg',
       'e_Davos_1936_0.jpg', 'e_Davos_1936_1.jpg', 'e_Davos_1936_2.jpg', 'e_Gustloff_0.jpg', 'e_Gustloff_1.jpg', 'e_R_tli_1.jpg', 'e_R_tli_2.jpg', 'e_R_tli_3.jpg',
       'e_Mobilmachung_1.jpg', 'e_Rationierung_0.jpg', 'e_Rationierung_1.jpg', 'e_Rationierung_2.jpg', 'e_Rationierung_3.jpg',
       'e_Landesausstellung_1939_1.jpg', 'e_Grenzbesetzung_1.jpg', 'e_Bunker_Schweiz_0.jpg', 'e_Bunker_Schweiz_1.jpg', 'e_Bunker_Schweiz_3.jpg', 'e_Genf_1944_0.jpg', 'e_Bern_1940_0.jpg', 'e_Simplon_tunnel_1.jpg', 'e_A_79.jpg', 'e_A_83.jpg', 'e_A_85.jpg', 'e_A_47.jpg'}

L = lambda n, cap=None: P('l_' + n, cap=cap)
R = lambda n, cap=None: P('r_' + n, cap=cap)
E = lambda n, cap=None: O('e_' + n, cap=cap)
AK = lambda *ns: sum((E(f'Aktivdienst_{n}') for n in ns), [])

# leads: for 'say' beats the first item is the opening shot; footage leads open the beat (no tag)
A = lambda *ns: sum((E(f'A_{n}') for n in ns), [])
S_ = lambda *ns: sum((E(f'S_{n}') for n in ns), [])
plan = {
 0: PAR(320, 182, 212) + P('German_troops_Arc_de_Triomphe_Paris_1940_1') + DIV(3230),
 1: P('a_Operation_Tannenbaum_0') + P('Franz_Halder_0', cap=('Franz Halder', 'Franz Halder', 'Chief of the German Army General Staff')) + P('Franz_Halder_1') + PAR(332),
 2: WAC(191) + S50(178) + WAC(164) + S50(13),
 4: P('Swiss_army_rifle_K31_0') + AK(25) + A(11) + P('Schweizerische_Nationalbank_Bern_0'),
 5: P('Lake_Lucerne_R_tli_meadow_1') + AK(11) + S_(147) + E('Simplon_tunnel_0') + A(37),
 6: P('Adolf_Hitler_1940_portrait_2') + AK(23) + A(138),
 7: P('Matterhorn_0', 'Jungfrau_Eiger_M_nch_0') + S_(80) + S50(530) + S_(73),
 8: P('R_tlischwur_F_ssli_painting_0', cap=('The Rütli oath', 'Der Rütlischwur', 'painting by Johann Heinrich Füssli, 1780')) + E('R_tli_0') + P('Lake_Lucerne_R_tli_meadow_0') + WAC(515),
 9: L('lucerne_lion') + O('a_Switzerland_during_the_World_Wars_7') + P('Lake_Lucerne_R_tli_meadow_2') + S50(24),
 10: L('bern_federal_palace') + S50(123) + S50(145) + S50(156) + S50(299),
 11: L('swiss_trench1915', cap=('Swiss border, 1915', 'Swiss soldiers entrenched on the frontier', 'First World War')) + L('swiss_howitzer') + E('Grenzbesetzung_0') + L('swiss_bridge_soldiers'),
 12: O('a_Switzerland_during_the_World_Wars_0') + E('Grenzbesetzung_3') + E('Grenzbesetzung_2'),
 13: L('swiss_mtn_soldiers') + O('Swiss_army_rifle_K31_1') + S_(20) + A(15),
 14: AK(29) + E('Grenzbesetzung_4') + A(87),
 15: R('Hindenburg_Hitler_1933_Potsdam_0') + NP(1200) + NP(1300),
 16: NP(1250) + NP(1600) + NP(1400) + NP(1800),
 17: NP(1500) + R('Bahnhofstrasse_Z_rich_historical_0') + NP(1350) + NP(1450),
 18: L('zurich_limmat') + L('stgallen_kloster') + S50(266) + S50(277),
 19: L('davos_wald') + S50(431) + S50(420),
 20: S50(464) + S50(486),
 21: L('davos', cap=('Davos', 'Davos', 'Graubünden')) + S50(497) + S50(475) + S50(453),
 22: E('Gustloff_2', cap=('Wilhelm Gustloff', 'KdF-Schiff „Wilhelm Gustloff“', 'launched 1937')) + NP(1700) + NP(1750),
 23: L('bern_federal_central') + S50(189) + S50(200) + S50(211),
 24: E('Z_rich_Landi_3') + E('Z_rich_Landi_5') + E('Z_rich_Landi_6'),
 25: R('Basel_1950s_0', cap=('Basel', 'Basel, Mittlere Brücke', 'on the German border')) + S50(288) + S50(310),
 26: O('a_Switzerland_during_the_World_Wars_3') + NP(1850) + NP(1900),
 27: L('thomas_mann37', cap=('Thomas Mann', 'Thomas Mann', 'Nobel Prize-winning novelist, in exile from 1933')) + L('thomas_mann45') + S50(233) + S50(255),
 28: ANS(164, 236) + R('art_Anschluss_Heldenplatz1_jpg') + ANS(254),
 31: R('Vienna_1938_Jews_forced_to_scrub_0', cap=('Vienna, March 1938', 'Vienna, März 1938', 'Jews forced to scrub the pavement')) + AUS(232, 280) + R('Anschluss_sterreich_1938_Wien_0') + R('Anschluss_sterreich_1938_Wien_1'),
 32: L('bern_oldtown') + S50(46) + S50(57),
 33: R('German_passport_J_stamp_1938_0', cap=('The J stamp', 'Reisepass', 'German passport stamped "J", 1938')) + AUS(184, 136) + A(125),
 34: A(124) + S50(35) + S50(387),
 35: L('stgallen_kloster') + S50(398) + S50(541),
 36: E('Z_rich_Landi_1') + E('Landesausstellung_1939_2') + E('Z_rich_Landi_2') + E('Landesausstellung_1939_3') + E('Z_rich_Landi_4') + E('Z_rich_Landi_7'),
 37: NS(1704) + NS(1730) + L('bern_federal_central') + NS(1746),
 38: E('General_Guisan_1') + R('art_Guisan_in_Liestal_D2_7531_jpg') + A(139) + A(86),
 39: E('Mobilmachung_0') + NS(1720) + E('Mobilmachung_2') + S_(7) + A(39) + S_(215) + R('Swiss_army_1939_mobilization_0'),
 40: AK(0, 27) + S_(52) + S_(148) + S_(136),
 41: AK(37, 14, 35) + S_(6) + A(153),
 42: AK(25) + E('Mobilmachung_4') + A(23) + E('Panzersperre_Schweiz_2') + R('Zurich_1945_1'),
 43: S_(55) + E('Fliegerabwehr_Schweiz_0'),
 44: AK(28, 10) + A(40) + A(61),
 45: DIV(2426, 2486, 2258, 2318),
 46: DIV(2942, 2954) + R('Bahnhofstrasse_Z_rich_historical_0') + DIV(2930),
 47: BOB(760) + S_(95) + BOB(1250) + S_(147),
 48: BOB(1880, 1908, 1936) + BOB(1404),
 49: R('Hermann_G_ring_2') + BOB(1264) + A(60),
 50: NP(5089) + AK(12) + A(108),
 51: DIV(3098, 3122) + DIV(3038) + DIV(3062),
 52: E('Mobilmachung_3') + L('schollenen') + S_(173) + S_(108),
 53: DIV(3134, 3146) + DIV(2690),
 56: S50(519) + A(81),
 57: PAR(56, 134) + PAR(344) + DIV(3014),
 58: AK(2, 3, 4) + A(103) + A(109),
 59: AK(5, 6) + A(42),
 60: L('amsteg_bridge') + A(43) + A(49) + A(48),
 61: P('a_Operation_Tannenbaum_1') + P('Wilhelm_List_Generalfeldmarschall_0', cap=('Wilhelm List', 'Wilhelm List', 'commander of Army Group C, 1940')) + P('Wilhelm_Ritter_von_Leeb_0') + PAR(20, 44),
 65: R('Benito_Mussolini_1940_0') + ANS(488, 497) + ANS(569) + L('lugano_pessina'),
 66: P('Adolf_Hitler_1940_portrait_1') + P('Wilhelm_Ritter_von_Leeb_2') + PAR(356),
 67: BOR(1284, 1502, 1620),
 68: S_(46) + P('Lake_Lucerne_R_tli_meadow_1') + WAC(524) + WAC(533),
 69: WAC(264, 272) + E('R_tli_0') + WAC(398),
 70: R('art_Henri_Guisan_Brunnen_SZ_PK_007959_jpg', cap=('General Guisan', 'General Henri Guisan', 'Brunnen, on Lake Lucerne')) + E('General_Guisan_3') + WAC(407) + A(138),
 71: P('a_Switzerland_during_the_World_Wars_2') + AK(9) + A(45) + A(89) + S50(409 + 21),
 72: NP(5095) + NP(5105) + R('art_Guisan_Soldatenweihnacht_1944_jpg'),
 75: AK(31, 33, 8) + A(59, 62) + S_(130),
 76: P('a_Schweiz_im_Zweiten_Weltkrieg_2') + AK(36) + E('Bunker_Schweiz_2') + S_(56) + E('Panzersperre_Schweiz_1') + S_(90) + E('Panzersperre_Schweiz_3'),
 77: L('gotthard_train') + E('Simplon_tunnel_0') + L('axenstrasse') + S_(86),
 78: L('amsteg_bridge') + S_(81) + A(48),
 79: L('goschenen_bridge') + L('simplon') + AK(21) + A(80),
 80: AK(15, 18) + A(64) + A(65) + A(94),
 81: P('a_National_Redoubt_Switzerland__0') + A(60) + A(124) + S_(79),
 82: E('Anbauschlacht_1') + SCH(744) + SCH(760) + SCH(705),
 83: P('a_Schweiz_im_Zweiten_Weltkrieg_1') + E('Verdunkelung_0') + A(51) + S_(68) + S_(165),
 84: L('bern_federal_central') + E('Panzersperre_Schweiz_0') + S_(64),
 85: R('Bahnhofstrasse_Z_rich_historical_0') + R('Zurich_1945_2') + S_(89),
 86: P('a_Schweiz_im_Zweiten_Weltkrieg_3') + S_(152) + S_(93),
 87: AK(20) + A(103) + S_(11),
 88: NP(1485) + NP(1550) + NP(1650),
 89: S_(179) + PL(156) + L('goschenen_bridge') + S_(81) + S_(178),
 90: R('art_Bundesarchiv_Bild_183_H29131_Reichsbank_Sitzung_der_Transfer') + S_(86) + BOB(592, 620),
 91: R('art_Bundesarchiv_Bild_183_R1215_506_Berlin_Reichsbank_Geldauflie') + BOB(1320) + BOB(1348),
 92: S_(95) + BOB(424) + S_(147),
 93: BOB(1320) + BOB(1292) + S_(6) + A(47),
 94: E('Uhrenfabrik_1940_0') + L('watchmaker') + SCH(604) + SCH(590),
 95: DIV(2966) + DIV(2978) + PL(72) + TU(40),
 98: TU(40) + PL(144, 168) + TU(60),
 99: P('Schweizerische_Nationalbank_Bern_1') + R('Swiss_National_Bank_Bern_building_0') + R('Reichsbank_Berlin_2'),
 102: R('Reichsbank_Berlin_2') + LOOT(112, 122) + LOOT(102) + R('art_Bundesarchiv_Bild_183_R1215_506_Berlin_Reichsbank_Geldauflie'),
 103: R('art_Bundesarchiv_Bild_102_00131_Berlin_Reichsbank_Geldtransport_') + LOOT(107) + LOOT(127),
 104: DM(144) + LOOT(117) + A57(352) + DM(160),
 105: P('Schweizerische_Nationalbank_Bern_2') + R('Swiss_National_Bank_Bern_building_0') + LOOT(87),
 106: R('Bank_for_International_Settlements_Basel_0') + R('Bank_for_International_Settlements_Basel_building_0') + R('Basel_1950s_0'),
 107: R('art_Emil_Puhl_DPLA_d8e6aa21103c624978288df3115ed0bd_jpg', cap=('Emil Puhl', 'Emil Puhl', 'Vice-President of the Reichsbank')) + R('Emil_Puhl_Reichsbank_0') + R('art_Bundesarchiv_Bild_183_H29131_Reichsbank_Sitzung_der_Transfer'),
 108: L('bern_federal_palace') + S_(178) + A(61) + NP(5073) + DIV(3026),
 109: WAC(230) + S_(86) + L('gotthard_train') + WAC(245) + WAC(101),
 111: WB(276, 300) + A(125) + A(60) + WB(320),
 112: WB(350, 380) + A(81),
 113: A(124) + WB(400) + WB(420) + WB(440),
 114: WB(500) + WB(470) + A57(40) + WB(516),
 115: A57(8, 40) + A57(70),
 116: S_(18) + PL(732, 756) + PL(744),
 117: L('lugano39', cap=('Ticino', 'Lugano', 'Italian-speaking Switzerland')) + ANS(506) + L('lugano_pessina') + A(67) + A(153),
 118: R('art_Swiss_Schutzpass_29_April_1944_jpg') + R('art_Carl_Lutz_letter_of_protection_jpg') + R('Carl_Lutz_2'),
 119: L('icrc_hq', cap=('Geneva', 'International Committee of the Red Cross', 'headquarters')) + R('art_Carl_Burckhardt_jpg', cap=('Carl J. Burckhardt', 'Carl Jacob Burckhardt', 'leading member of the ICRC')) + L('dunant') + A57(100),
 120: O('a_Switzerland_during_the_World_Wars_6') + PL(768) + PL(780) + PL(792),
 121: S50(190) + WAC(92, 110, 128),
 122: WAC(11, 38) + WAC(119),
 123: WAC(170) + S50(167) + BOR(1640) + WAC(182),
 124: AK(1) + A(40) + A(42) + A(108),
 125: WAC(137) + WAC(155) + A(61),
 126: AK(34) + AK(22) + A(60) + A(87),
 127: WAC(240) + WAC(47, 65),
 128: PL(276, 348, 360) + R('B_24_Liberator_1944_0'),
 129: L('schaffhausen_munot') + SCH(674, 590) + SCH(618),
 130: PL(660) + SCH(630) + SCH(645) + PL(672),
 131: R('Zurich_1945_1') + R('Zurich_1945_2') + WAC(74),
 132: TU(472, 500, 540) + TU(520),
 133: CA(448) + R('art_Teheran_conference_1943_jpg') + R('Winston_Churchill_1944_1') + CA(536),
 134: R('art_Allied_leaders_at_the_1943_Tehran_Conference_jpg') + R('art_Roosevelt_In_n_and_Churchill_in_Cairo_cph_3b15312_jpg') + WAC(281) + WAC(290),
 135: LOOT(142, 152) + LOOT(157, 167) + WAC(371),
 136: AK(22) + A(87) + WAC(452),
 137: BOB(1488) + BOR(1300) + BOR(1520),
 138: S50(552) + AK(32) + A(45) + S_(56) + E('Panzersperre_Schweiz_2'),
 139: S_(81) + P('Schweizerische_Nationalbank_Bern_1') + BOB(1376) + S_(86),
 140: WB(330) + S_(68) + E('Verdunkelung_0') + P('a_Schweiz_im_Zweiten_Weltkrieg_3'),
 141: WAC(520) + A(87) + S_(80),
 142: R('art_Guisan_Soldatenweihnacht_1944_jpg') + WAC(173) + A(49) + WAC(416),
 143: E('General_Guisan_2') + A(139) + R('art_Guisan_in_Liestal_D2_7531_jpg'),
 144: P('Schweizerische_Nationalbank_Bern_2') + R('Swiss_National_Bank_Bern_building_0') + LOOT(82),
 145: R('Paradeplatz_Z_rich_Credit_Suisse_0') + R('Bank_for_International_Settlements_Basel_building_0') + R('Zurich_1945_2'),
 146: R('art_Bundeshaus_in_Bern_2022_jpg') + L('bern_federal_palace') + DM(150),
 147: WAC(236) + E('General_Guisan_0') + A(94) + WAC(56),
 148: S50(2) + S50(563),
}
# lead pictures for photo beats and for converted foot beats (no film exists for these moments)
OVR = {
 20: L('davos_chalet', cap=('Davos', 'Davos', 'where Wilhelm Gustloff built the Nazi party organisation in Switzerland')),
 32: R('art_Bundeshaus_Bern_20180827_2_jpg', cap=('Bern', 'Federal Palace', 'seat of the Swiss government')),
 34: R('art_Memorial_plaque_to_Paul_Gr_ninger_jpg', cap=('Paul Grüninger', 'Paul Grüninger (1891–1972)', 'police commander of St. Gallen')),
 36: E('Z_rich_Landi_0', cap=('Zurich, 1939', 'Landi 39', 'Swiss National Exhibition')),
 38: R('art_Guisan_Visp_1942_D2_8916_jpg', cap=('Henri Guisan', 'General Henri Guisan', 'Commander-in-Chief of the Swiss Army, 1939–1945')),
 43: P('a_Schweiz_im_Zweiten_Weltkrieg_0', cap=('Messerschmitt Bf 109 E', 'Messerschmitt Bf 109 E-3', 'Swiss Air Force')),
 49: R('Hermann_G_ring_0', cap=('Hermann Göring', 'Hermann Göring', 'Commander of the Luftwaffe')),
 56: L('bern_zytglogge', cap=('Bern', 'Bern, Zytglogge', '25 June 1940: President Pilet-Golaz speaks to the nation on the radio')),
 69: WAC(254),
 75: E('Aktivdienst_30', cap=('The Réduit', 'Aktivdienst', 'Swiss soldiers in the Alps')),
 78: L('goschenen_station', cap=('Göschenen', 'Göschenen, Gotthard tunnel', 'northern portal of the Gotthard railway tunnel')),
 82: E('Anbauschlacht_0', cap=('The Wahlen Plan', 'Anbauschlacht', 'poster of the battle for cultivation')),
 88: L('lucerne_reuss', cap=('Lucerne', 'Luzern', 'home town of SS officer Franz Riedweg')),
 92: BOB(396),
 103: R('Reichsbank_Berlin_1', cap=('Berlin', 'Reichsbank', 'the German central bank')),
 112: R('art_Eduard_von_Steiger_Portrait_dans_l_annuaire_des_Autorit_s_f_', cap=('Eduard von Steiger', 'Eduard von Steiger', 'Swiss Minister of Justice and Police, 1941–1951')),
 118: R('art_Carl_Lutz_fortepan_105824_jpg', cap=('Carl Lutz', 'Carl Lutz', 'Swiss vice-consul in Budapest')),
 122: L('dulles1920', cap=('Allen Dulles', 'Allen Welsh Dulles', 'OSS station chief in Bern, 1942–1945')),
 125: L('bern_oldtown', cap=('Bern', 'Bern', 'Masson and Schellenberg met in and around Bern, 1942–1943')),
 130: L('schaffhausen2', cap=('Schaffhausen', 'Schaffhausen mit dem Munot', 'bombed in error by US aircraft, 1 April 1944')),
}
for k in list(plan):
    if k in OVR and OVR[k] and 'file' in OVR[k][0]:
        plan[k] = [x for x in plan[k] if x.get('file') != OVR[k][0]['file']]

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
byid = {b['id']: b for b in beats}
# 1) fixed leads first so b-roll never steals them
for i, lst in OVR.items():
    assert lst, ('missing lead', i)
    x = lst[0]
    if 'file' in x:
        assert ok(x), (i, x)
        use(x); overrides[str(i)] = {k: v for k, v in x.items() if k != '_cap'}
        if x.get('_cap'):
            c = x['_cap']; byid[i]['params'].update({"cap": c[0], "orig": c[1], "sub": c[2]})
        if byid[i]['type'] == 'foot':
            byid[i]['type'] = 'photo'; fp.pop(str(i), None)
    else:   # film lead for a converted beat
        fp[str(i)] = {"src": x['foot'][0], "t": x['foot'][1], "tag": ""}
        if x.get('cropb'): fp[str(i)]['cropb'] = x['cropb']
        byid[i]['type'] = 'foot'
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
        if x.get('cropb'): fp[str(i)]['cropb'] = x['cropb']
    plan[i] = [y for y in plan[i] if y is not x]

br, short, skipped, cards = {}, [], [], []
for b in beats:
    i = b['id']
    if b['type'] == 'say' and str(i) not in fp: cards.append(i)
    if b['type'] == 'photo' and str(i) not in overrides: cards.append(('photo-no-lead', i))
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

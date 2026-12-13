"""Hand-picked, beat-by-beat visuals for "Why Japan Attacked Pearl Harbor".
Real film first; photos only for people/events with no film. Every film range is used once (checked).
Writes beats.json, footage_plan.json, photo_overrides.json, broll.json; prints a report."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/pearl_harbor')
GAP = float(os.environ.get('GAP', '1.3'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in ('media/photos/loc.json', 'media/photos/art.json', 'media/photos/reuse.json'):
    if not os.path.exists(f): continue
    J = json.load(open(f))
    for k, v in J.items():
        for c in (v if isinstance(v, list) else [v]):
            if isinstance(c, dict) and c.get('file'): META[c['file']] = c

SRC = dict(D='dec7_43', K='kye45', O='ourenemy43', W='wcta45', C='china44', NP='newsparade42', MW='midway42',
           SU='surrender45', MO='missouri45', KI='kimmel46', JN='jpnnews42', JP='jpnph42', BN='bignews41',
           PA='panay37', BA='barbarossa41', RE='relocation43', DO='doolittle42', JS='jpnsing42', HU='hull40',
           KU='kurusu', MS='manchu_sold', AZ='arizona42', CW='chinawar', PR='prelude42', VE='versailles19',
           DV='divide43', F38='fdr38', F39='fdr39', UN='ARC-38922', LL='lendlease_bill1941')
CROP = {'MS': 0.27}
def F(code, t, tag=None):
    return {'foot': [SRC[code] + '.mp4', t], 'code': code, **({'cropb': CROP[code]} if code in CROP else {}), **({'tag': tag} if tag else {})}

def slug(title): return re.sub(r'[^A-Za-z0-9]+', '_', title)[:40]
used_photo = set()
def P(*names, cap=None):
    """first existing, unused photo among names ('loc_x_0', 'r_...', or 'wiki:Title:n')."""
    for n in names:
        if n.startswith('wiki:'):
            _, t, i = n.split(':'); f = f'a_{slug(t)}_{i}.jpg'
        else:
            f = n if n.endswith('.jpg') else n + '.jpg'
        if f in used_photo or not os.path.exists('media/photos/' + f) or f not in META: continue
        used_photo.add(f)
        m = META[f]
        d = {'file': f, **{k: re.sub(r'<[^>]+>', '', str(m.get(k, ''))).split('\n')[0].strip() for k in ('title', 'page', 'license', 'artist')}}
        if cap: d['_cap'] = cap
        return d
    return {'missing': names[0]}

def WK(t, *ns): return [f'wiki:{t}:{n}' for n in (ns or (0, 1, 2))]

plan = {
 0: [F('W', 3613, 'OAHU · 7 DECEMBER 1941'), F('D', 431), F('D', 121), F('D', 147)],
 1: [F('D', 444), F('D', 467), F('W', 3593.5), F('NP', 39)],
 2: [F('C', 3193), F('UN', 219), F('C', 3204.8), F('PR', 2073.8)],
 4: [F('O', 305), F('JP', 340), F('O', 1150)],
 5: [F('K', 1602), F('K', 2416), F('VE', 300), F('PR', 2369), F('CW', 117), F('W', 3064), F('O', 278)],
 6: [F('K', 1624.5, 'EDO BAY · JULY 1853'), F('K', 1632.5), F('K', 1648.2)],
 7: [F('K', 1562.5), F('K', 1574.2), F('K', 1641), F('K', 1656.4)],
 8: [F('K', 1612), F('C', 1110), F('PR', 2712), F('K', 2380)],
 9: [F('K', 1698), F('K', 1672), F('K', 1705), F('K', 1607), F('K', 2280), F('K', 3039.5)],
 10: [P('loc_meiji_0', 'loc_meiji_1', *WK('Emperor Meiji'), cap=('Emperor Meiji', '明治天皇', 'reigned 1867–1912')), F('K', 883), F('K', 2373.6), F('K', 2385.6)],
 13: [F('K', 2392, 'MANCHURIA · 1904'), P('r_art_RUSSOJAPANESEWARIMAGE_jpg', *WK('Russo-Japanese War')), P(*WK('Russo-Japanese War'), *WK('First Sino-Japanese War'))],
 14: [F('K', 2403, 'TSUSHIMA · 27 MAY 1905'), F('K', 2410), P('r_art_Battle_of_Tsushima_1905_by_T_j_Sh_tar_jpg'), F('K', 2422)],
 15: [F('K', 2474.2), P(*WK('Isoroku Yamamoto', 1, 2, 3), cap=('Isoroku Takano', '高野五十六', 'later Admiral Isoroku Yamamoto')), P('r_art_Portrait_of_Yamamoto_Isoroku_cropped_jpg')],
 16: [P('loc_portsmouth_0', *WK('Treaty of Portsmouth'), cap=('Portsmouth, 1905', 'Treaty of Portsmouth', 'Russian and Japanese envoys with Theodore Roosevelt')), P('r_art_Theodore_Roosevelt_by_the_Pach_Bros_4x5_cropped_3_jpg'), P('loc_witte_0', 'loc_portsmouth_1', *WK('Treaty of Portsmouth', 1, 2)), F('PR', 2400)],
 17: [P(*WK('Hibiya incendiary incident'), *WK('Hibiya riot'), cap=('Tokyo, September 1905', '日比谷焼打事件', 'the Hibiya riots')), F('K', 1850), P(*WK('Hibiya incendiary incident', 1, 2), *WK('Hibiya riot', 1, 2)), F('K', 693)],
 18: [P('loc_whitefleet_0', *WK('Great White Fleet'), cap=('The Great White Fleet', 'U.S. Atlantic Fleet', 'world cruise, 1907–1909')), P('loc_whitefleet_1', *WK('Great White Fleet', 1, 2)), P('loc_whitefleet_2', 'loc_whitefleet_3'), F('K', 2483.2)],
 19: [F('PR', 2280), F('JN', 239), F('UN', 21), F('K', 2898)],
 21: [F('VE', 7, 'VERSAILLES · 1919'), F('VE', 126), F('VE', 272), F('VE', 364)],
 22: [P('loc_makino_0', *WK('Makino Nobuaki'), cap=('Makino Nobuaki', '牧野伸顕', 'Japanese delegate at the Paris Peace Conference')), F('VE', 148), P('r_art_Thomas_Woodrow_Wilson_Harris_Ewing_bw_photo_portrait_1919_cr'), F('K', 2456), F('VE', 391)],
 23: [F('W', 2085), F('RE', 199), F('RE', 270), F('K', 1202)],
 24: [P('loc_navalconf_0', *WK('Washington Naval Treaty'), cap=('Washington, 1922', 'Washington Naval Conference', 'Britain, the United States, Japan, France and Italy')), F('PR', 1403), F('PR', 1414), F('PR', 1408.5), F('K', 2368.1)],
 25: [F('K', 2122), F('O', 368), F('K', 2586), F('VE', 330), F('K', 2149)],
 26: [F('O', 660), F('K', 1900), F('O', 438), F('O', 480), F('O', 1100)],
 27: [F('K', 116), F('K', 1959), F('C', 683), F('PR', 2412)],
 28: [F('PR', 2373, 'MUKDEN · 18 SEPTEMBER 1931'), F('C', 850), F('PR', 2389), F('C', 862)],
 30: [F('PR', 2424, 'PUYI · MANCHUKUO · 1932'), F('C', 912), P('r_art_Puyi_Manchukuo_period_cropped_jpg'), F('C', 900), F('C', 1046)],
 31: [F('PR', 2486), F('PR', 2495), P('loc_lytton_0', *WK('Lytton Report'), *WK('Victor Bulwer-Lytton, 2nd Earl of Lytton')), F('C', 893)],
 32: [P('r_art_Plenipotentiary_Matsuoka_Yosuke_circa_1933_cropped_b_2_jpg', cap=('Yosuke Matsuoka', '松岡洋右', 'head of the Japanese delegation, Geneva 1933')), F('PR', 2500), P('r_art_Japan_withdrawal_from_League_of_Nations_1933_Tokyo_Asahi_Shi'), F('PR', 714)],
 33: [F('K', 2241), P('loc_inukai_0', *WK('Inukai Tsuyoshi'), cap=('Inukai Tsuyoshi', '犬養毅', 'Prime Minister of Japan, 1931–1932')), F('K', 1041), F('K', 1825), F('K', 2248)],
 34: [F('K', 2220), F('K', 2227), P(*WK('May 15 incident'), *WK('Inukai Tsuyoshi', 1, 2)), F('K', 2130), F('O', 1160)],
 35: [F('K', 1758, 'TOKYO · 26 FEBRUARY 1936'), F('K', 1790), F('K', 2256), P(*WK('Takahashi Korekiyo'), *WK('February 26 incident'), cap=('Takahashi Korekiyo', '高橋是清', 'Finance Minister, murdered 26 February 1936')), F('PR', 902)],
 36: [F('K', 418), F('K', 1806), F('O', 1094), F('K', 1816)],
 37: [P(*WK('Hirohito'), 'loc_hirohito_0', cap=('Emperor Hirohito', '昭和天皇', 'Emperor of Japan, 1926–1989')), F('O', 99), F('PR', 665), F('W', 1749), F('K', 551)],
 38: [F('C', 948, 'MARCO POLO BRIDGE · 7 JULY 1937'), F('CW', 72), F('CW', 105), F('CW', 111)],
 39: [F('K', 243), P(*WK('Hajime Sugiyama'), cap=('Sugiyama Hajime', '杉山元', 'War Minister, 1937')), F('C', 651), F('C', 1061), F('CW', 179)],
 40: [F('C', 1290, 'SHANGHAI · 1937'), F('C', 1473), P(*WK('Bloody Saturday (photograph)')), F('PR', 2656), F('K', 3204)],
 41: [F('C', 1535), F('C', 1611), F('C', 1625), F('C', 1654), F('C', 1716)],
 42: [F('PA', 551, 'USS PANAY · 12 DECEMBER 1937'), F('PA', 607), F('C', 1512), F('PA', 810), F('C', 1530)],
 43: [F('K', 986), F('PR', 1434), F('PR', 1460), F('PR', 1501), F('PA', 850)],
 44: [F('F38', 6), P('loc_fdr37_0', 'loc_fdr37_1', cap=('Franklin D. Roosevelt', 'Franklin Delano Roosevelt', 'President of the United States, 1933–1945')), F('PR', 1475), F('PR', 1517)],
 46: [F('C', 1866), F('K', 1071), F('K', 1053), F('K', 3015)],
 47: [P('loc_konoye_0', *WK('Fumimaro Konoe'), cap=('Fumimaro Konoe', '近衛文麿', 'Prime Minister of Japan')), F('PR', 2729), P('r_art_Greater_East_Asia_Conference_JPG'), F('JS', 437), F('C', 754)],
 49: [F('F39', 18, 'WASHINGTON · 1939'), F('W', 3093), F('F39', 80), F('O', 385)],
 50: [F('DV', 2294, 'WESTERN FRONT · MAY 1940'), F('DV', 2330), F('W', 2400), F('DV', 2690), F('JS', 15)],
 53: [F('W', 2917, 'BERLIN · 27 SEPTEMBER 1940'), F('W', 2930), F('W', 2941), F('W', 2966)],
 54: [F('MS', 311), F('K', 2609), F('PR', 720), F('O', 351)],
 55: [F('PR', 2068.6), P('r_art_Admiral_Yamamoto_and_Robert_Craigie_jpg'), F('UN', 262), F('UN', 227), F('UN', 243)],
 56: [F('PR', 2079), P('loc_konoye_1', *WK('Fumimaro Konoe', 1, 2), cap=('Fumimaro Konoe', '近衛文麿', 'Prime Minister of Japan')), F('K', 3030), F('JN', 305)],
 57: [F('UN', 31, 'THE US PACIFIC FLEET'), F('D', 62), F('D', 128), P('loc_richardson_0', *WK('James O. Richardson'), cap=('James O. Richardson', 'Admiral James Otto Richardson', 'Commander-in-Chief, U.S. Fleet, 1940–1941')), F('D', 177)],
 58: [P(*WK('Husband E. Kimmel'), 'loc_kimmel_0', cap=('Husband E. Kimmel', 'Admiral Husband Edward Kimmel', 'Commander-in-Chief, U.S. Pacific Fleet, 1941')), F('KI', 114), F('W', 3667), F('JP', 58)],
 59: [P(*WK('Battle of Taranto'), *WK('Fairey Swordfish', 0), *WK('Taranto harbour', 0), cap=('Taranto, 11 November 1940', 'Battle of Taranto', 'the first all-aircraft attack on a fleet in harbour')), F('MW', 566), F('MW', 612), P(*WK('Battle of Taranto', 1, 2), *WK('HMS Illustrious 1940'), *WK('Fairey Swordfish', 1, 2)), P(*WK('Battle of Taranto', 2), *WK('Taranto harbour', 1, 2), *WK('Fairey Swordfish', 1, 2), *WK('HMS Illustrious 1940', 1, 2)), F('JP', 380)],
 60: [P(*WK('Isoroku Yamamoto', 0, 1, 2, 3)), F('W', 3585.5), F('JP', 10)],
 61: [P(*WK('Minoru Genda'), cap=('Minoru Genda', '源田実', 'air staff officer, Imperial Japanese Navy')), F('CW', 30), P(*WK('Japanese aircraft carrier Akagi')), F('C', 2365)],
 62: [F('AZ', 384), F('JP', 138), F('C', 2375), F('C', 2385)],
 63: [F('C', 3123), F('C', 3228), F('JN', 245), F('JN', 290)],
 64: [P(*WK('Isoroku Yamamoto', 0, 1, 2, 3), 'a_Yamamoto_Isoroku_more_2', cap=('Isoroku Yamamoto', '山本五十六', 'Commander-in-Chief, Combined Fleet')), P(*WK('Osami Nagano'), cap=('Osami Nagano', '永野修身', 'Chief of the Naval General Staff')), F('PR', 2091)],
 65: [P(*WK('Kichisaburō Nomura'), 'loc_nomura_0', cap=('Kichisaburo Nomura', '野村吉三郎', 'Japanese Ambassador to the United States, 1941')), F('W', 3543), P('loc_nomura_1', *WK('Kichisaburō Nomura', 1, 2)), F('PR', 2611)],
 66: [F('HU', 5, 'CORDELL HULL · SECRETARY OF STATE'), F('W', 3620), P('r_art_HULL_CORDELL_HONORABLE_LCCN2016862713_cropped_2_jpg'), F('HU', 26)],
 67: [P(*WK('William F. Friedman'), 'loc_friedman_0', cap=('William F. Friedman', 'William Frederick Friedman', 'U.S. Army cryptanalyst')), P(*WK('Type B Cipher Machine')), P(*WK('Type B Cipher Machine', 1, 2), 'loc_friedman_1'), F('HU', 16)],
 68: [F('LL', 6), F('W', 3146), P(*WK('Claire Lee Chennault'), 'loc_chennault_0', cap=('Claire Chennault', 'Claire Lee Chennault', 'leader of the American Volunteer Group')), F('C', 3478), F('C', 3486)],
 69: [P('a_Matsuoka_1941_0', 'a_Matsuoka_1941_1', cap=('Yosuke Matsuoka', '松岡洋右', 'with Hitler in Berlin, March 1941')), F('BA', 99), F('BA', 105), F('BA', 153)],
 70: [F('BA', 13, 'SOVIET UNION · 22 JUNE 1941'), F('BA', 19), F('BA', 64), F('BA', 72), F('MS', 316.8)],
 71: [F('C', 3198.4), F('O', 735), F('JS', 120), F('JS', 127)],
 73: [F('W', 3070, 'WASHINGTON · 26 JULY 1941'), F('O', 239), F('O', 250), F('O', 285)],
 74: [P(*WK('Dean Acheson'), 'loc_acheson_0', cap=('Dean Acheson', 'Dean Gooderham Acheson', 'Assistant Secretary of State, 1941')), F('W', 3105), P('loc_acheson_1', *WK('Dean Acheson', 1, 2)), P('loc_tanker_0', 'loc_tanker_1')],
 75: [F('O', 705), F('K', 2056), F('O', 291), F('K', 2811)],
 76: [P(*WK('Osami Nagano', 1, 2)), F('O', 152.8), F('O', 146), F('PR', 2604)],
 77: [F('K', 280), P('r_art_COLLECTIE_TROPENMUSEUM_Japanse_invasie_op_Java_TMnr_10001990'), F('K', 3060)],
 78: [P('loc_konoye_2', *WK('Fumimaro Konoe', 2), cap=('Prince Fumimaro Konoe', '近衛文麿', 'Prime Minister, 1937–39 and 1940–41')), F('K', 990), F('W', 2610)],
 79: [F('F39', 100), F('HU', 36), F('K', 515), F('K', 522)],
 80: [F('O', 105, 'TOKYO · 6 SEPTEMBER 1941'), F('O', 313), F('O', 320), F('K', 3070)],
 81: [F('K', 446), P(*WK('Hajime Sugiyama', 1, 2)), F('C', 1913), F('PR', 2302), F('PR', 2331)],
 82: [F('C', 719), P('loc_meiji_1', *WK('Emperor Meiji', 1, 2)), F('K', 505), F('O', 745), F('K', 3080)],
 83: [F('K', 2579.5, 'HIDEKI TOJO'), P('loc_konoye_3', *WK('Fumimaro Konoe', 1, 2, 3), *WK('Konoe cabinet')), P(*WK('Kiyomizu-dera'), *WK('Kiyomizu stage')), P(*WK('Kiyomizu-dera', 1, 2), *WK('Kiyomizu stage', 1, 2))],
 84: [P('r_art_Hideki_Tojo_Portrait_1941_3x4_cropped_2_jpg', cap=('Hideki Tojo', '東條英機', 'Prime Minister of Japan from 18 October 1941')), F('K', 3470), F('K', 3479.5)],
 85: [F('O', 262), F('O', 900), P('r_art_Torpedoed_Japanese_destroyer_Yamakaze_sinking_on_25_June_194'), F('K', 3489.5)],
 86: [F('JP', 355), F('JP', 106), F('JP', 390), F('K', 2904)],
 87: [F('W', 3507, 'SABURO KURUSU · NOVEMBER 1941'), F('W', 2960), F('KU', 7), F('W', 3515)],
 88: [F('W', 3815), F('C', 1826), F('CW', 21), F('CW', 66)],
 89: [F('K', 2735, 'WASHINGTON · 26 NOVEMBER 1941'), F('W', 3556), P(*WK('Hull note')), F('C', 1852)],
 90: [F('O', 400), F('C', 905), P(*WK('Shigenori Tōgō'), cap=('Togo Shigenori', '東郷茂徳', 'Foreign Minister of Japan, 1941')), F('K', 1210)],
 91: [P(*WK('Hitokappu Bay'), *WK('Japanese aircraft carrier Akagi', 1, 2), cap=('Hitokappu Bay, November 1941', '単冠湾', 'the strike force at anchor in the Kuril Islands')), F('CW', 6), P(*WK('Chūichi Nagumo'), cap=('Chuichi Nagumo', '南雲忠一', 'commander of the carrier strike force'))],
 93: [P('a_Tojo_Hideki_more_0', 'a_Tojo_Hideki_more_1', cap=('Hideki Tojo', '東條英機', 'Prime Minister, with his cabinet')), F('K', 452), P(*WK('Isoroku Yamamoto', 0, 1, 2, 3), 'a_Yamamoto_Isoroku_more_3'), F('JP', 310)],
 94: [F('CW', 37), F('D', 86), F('D', 70)],
 95: [F('O', 66, 'JOSEPH C. GREW · U.S. AMBASSADOR IN TOKYO'), P(*WK('Joseph Grew'), 'loc_grew_0'), F('O', 78), F('D', 372)],
 96: [F('D', 811), P(*WK('Takeo Yoshikawa'), cap=('Takeo Yoshikawa', '吉川猛夫', 'Japanese naval intelligence officer in Honolulu')), F('W', 3651), F('D', 457)],
 97: [F('D', 822), F('D', 380), P(*WK('Husband E. Kimmel', 1, 2), 'loc_kimmel_1'), F('D', 830)],
 98: [F('D', 390, 'WASHINGTON · 27 NOVEMBER 1941'), F('PR', 2575), F('D', 400), F('JS', 55)],
 99: [P(*WK('Walter Short'), 'loc_short_0', cap=('Walter C. Short', 'Lieutenant General Walter Campbell Short', 'commander of the U.S. Army in Hawaii')), F('D', 134), F('D', 172), F('D', 483)],
 100: [F('MW', 572), F('D', 153), F('D', 186)],
 101: [F('D', 164), F('D', 1963), F('D', 1946)],
 102: [F('O', 413), P(*WK('Type B Cipher Machine', 2), 'loc_friedman_2'), F('W', 3076), F('O', 420)],
 103: [F('D', 140), P('r_art_General_George_C_Marshall_official_military_photo_1946_cropp', cap=('George C. Marshall', 'General George Catlett Marshall', 'U.S. Army Chief of Staff')), F('D', 410), F('D', 420)],
 104: [P(*WK('USS Ward (DD-139)'), *WK('Ward DD139'), cap=('USS Ward', 'USS Ward (DD-139)', 'fired the first American shots, 6:45 a.m.')), F('JP', 42), F('JP', 282), F('AZ', 390.5)],
 106: [F('W', 3600, 'FIRST WAVE · 7:49 AM'), F('W', 3630), P('r_art_Attack_on_Pearl_Harbor_Japanese_planes_view_jpg'), F('W', 3642)],
 107: [F('D', 198), F('D', 215), F('W', 3675), F('D', 692), F('D', 525)],
 108: [F('D', 646, 'USS ARIZONA · 8:06 AM'), F('D', 652.5), F('NP', 208), F('NP', 273)],
 109: [F('D', 674, 'USS OKLAHOMA'), F('D', 1492), F('NP', 116), F('NP', 149)],
 110: [P(*WK('Doris Miller'), 'loc_miller_0', cap=('Doris "Dorie" Miller', 'Doris Miller', 'mess attendant, USS West Virginia')), F('D', 1141), F('D', 886), P(*WK('Doris Miller', 1, 2), 'loc_miller_1')],
 111: [F('D', 778), P(*WK('Husband E. Kimmel', 1, 2, 3), 'loc_kimmel_2'), F('D', 863)],
 112: [F('D', 997, 'SECOND WAVE · 8:54 AM'), F('D', 875), F('D', 921), F('D', 929)],
 113: [F('D', 1082, 'HICKAM FIELD'), F('NP', 74), F('NP', 103), F('D', 1172), F('D', 1018)],
 114: [F('D', 797), F('D', 803.5), F('W', 3890)],
 115: [P(*WK('Kazuo Sakamaki'), *WK('Sakamaki HA19'), cap=('Kazuo Sakamaki', '酒巻和男', 'the first Japanese prisoner of the war')), F('D', 1040), F('D', 1052), P(*WK('Kazuo Sakamaki', 1, 2), *WK('Sakamaki HA19', 1, 2))],
 116: [P(*WK('Japanese aircraft carrier Akagi', 0, 1, 2)), F('D', 740), P(*WK('Chūichi Nagumo', 1, 2))],
 117: [F('D', 1756), F('D', 1510), F('D', 1600), F('D', 1650), F('AZ', 1)],
 118: [F('W', 3725, 'WASHINGTON · 7 DECEMBER 1941'), F('W', 3574), F('W', 3838)],
 119: [F('W', 3761, 'CORDELL HULL · 7 DECEMBER 1941'), F('W', 3776), F('W', 3755), F('W', 3800)],
 121: [F('BN', 432, 'WASHINGTON · 8 DECEMBER 1941'), F('BN', 381), F('BN', 438), F('BN', 386.5), P(*WK('Jeannette Rankin'), 'loc_rankin_0', cap=('Jeannette Rankin', 'Jeannette Rankin', 'the only vote against war'))],
 122: [F('W', 2696), F('W', 2702.5), F('UN', 251), F('UN', 270)],
 123: [F('O', 426, 'TOKYO · 8 DECEMBER 1941'), F('K', 397), F('K', 405), F('K', 3457)],
 124: [F('BN', 396, 'BERLIN · 11 DECEMBER 1941'), F('BN', 402), P('a_Churchill_1941_0', cap=('Winston Churchill', 'Prime Minister of the United Kingdom', 'December 1941')), P('a_Churchill_1941_1')],
 125: [F('K', 3222, 'SINGAPORE · 15 FEBRUARY 1942'), F('JS', 176), F('JS', 430), F('C', 3253), F('JS', 437 + 8)],
 126: [F('DO', 31, 'THE DOOLITTLE RAID · 18 APRIL 1942'), F('DO', 91), F('DO', 115), P('r_art_B_25_bomber_by_James_Doolittle_took_off_from_the_USS_Hornet_'), F('PR', 2084.5)],
 127: [F('MW', 70, 'MIDWAY · JUNE 1942'), F('MW', 117), F('MW', 211), F('MW', 599)],
 128: [F('MW', 704), F('MW', 685), F('MW', 410), F('MW', 450), F('MW', 1029)],
 129: [P(*WK('Isoroku Yamamoto', 0, 1, 2, 3), *WK('Operation Vengeance')), F('JS', 33), F('K', 1080), P(*WK('Operation Vengeance', 1, 2), 'a_Yamamoto_Isoroku_more_0')],
 130: [F('RE', 184, 'EXECUTIVE ORDER 9066 · 1942'), F('RE', 241), F('RE', 298), F('RE', 306), F('RE', 331)],
 131: [F('KI', 31, 'PEARL HARBOR HEARINGS · 1946'), P(*WK('Walter Short', 1, 2), 'loc_short_1'), F('KI', 60), F('KI', 80)],
 132: [F('F39', 140), F('KI', 95), P('r_art_FDR_1944_Campaign_Portrait_3x4_retouched_cropped_jpg'), F('D', 1186)],
 133: [F('K', 3650, 'JAPAN · 1945'), F('K', 3638), P('r_loc_atomic_cloud_1', cap=('Hiroshima, 6 August 1945', 'Atomic bomb', 'the mushroom cloud')), P('r_loc_hiroshima_0')],
 134: [F('SU', 44, 'USS MISSOURI · 2 SEPTEMBER 1945'), F('MO', 42), F('SU', 285), P('r_art_Surrender_of_Japan_USS_Missouri_restored_jpg')],
 135: [F('CW', 202), F('CW', 209), P('r_Standard_Oil_New_Jersey_0'), F('W', 3607)],
 136: [F('W', 3685), F('JS', 422), F('PR', 1481.5), F('W', 3850)],
 137: [F('D', 1320), F('C', 1400), F('K', 3371), F('RE', 315), F('K', 1110)],
 138: [P(*WK('Mitsuo Fuchida'), cap=('Mitsuo Fuchida', '淵田美津雄', 'leader of the air attack on Pearl Harbor')), F('NP', 243), P(*WK('Mitsuo Fuchida', 1, 2))],
 139: [P(*WK('USS Arizona Memorial'), cap=('Pearl Harbor today', 'USS Arizona Memorial', 'built over the wreck of the Arizona')), F('AZ', 17), P(*WK('USS Arizona Memorial', 1, 2)), P(*WK('USS Arizona Memorial', 2))],
}

def adur(i):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + GAP
fdur = {}
def filmlen(fn):
    if fn not in fdur:
        fdur[fn] = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'media/footage_src/' + fn]))
    return fdur[fn]

fp, ovr, br, used, missing, problems, nudged = {}, {}, {}, [], [], [], []
SD = '/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/phs/'
SHOTS = {}
for fn in set(v + '.mp4' for v in SRC.values()):
    for nm in (fn[:-4], {'dec7_43': 'dec7'}.get(fn[:-4], '')):
        if nm and os.path.exists(SD + nm + '.json'): SHOTS[fn] = json.load(open(SD + nm + '.json')); break
tot_film = tot_photo = 0.0
first180 = []
t0 = 0.0
for b in beats:
    i = b['id']; D = adur(i)
    if b['type'] in ('mapanim', 'title'):
        if t0 < 180: first180.append((i, b['type']))
        t0 += D; continue
    items = [x for x in plan.get(i, []) if 'missing' not in x]
    missing += [(i, x['missing']) for x in plan.get(i, []) if 'missing' in x]
    if not items: problems.append(('NO VISUALS', i)); t0 += D; continue
    seg = D / len(items)
    if seg < 3.0 or seg > 9.5: problems.append(('seg', i, round(seg, 1), len(items)))
    for x in items:
        if 'foot' in x:
            fn, t = x['foot']
            if t + seg > filmlen(fn) - 0.2: problems.append(('past end', i, fn, t))
            clash = lambda tt: [(j, a) for (j, f2, a, e) in used if f2 == fn and min(e, tt + seg) - max(a, tt) > 0.6]
            if clash(t):
                sh = next((s for s in SHOTS.get(fn, []) if s[0] - 0.5 <= t < s[1]), None)
                cands = []
                if sh:
                    ends = sorted({e for (j, f2, a, e) in used if f2 == fn and sh[0] - 1 <= e <= sh[1]} | {sh[0]})
                    cands = [c for c in ends if c + seg <= sh[1] + 1.0 and not clash(c)]
                if cands:
                    nt = min(cands, key=lambda c: abs(c - t)); nudged.append((i, fn, t, round(nt, 1))); t = round(nt, 2); x['foot'][1] = t
                else:
                    problems.append(('REUSE', i, fn, t, 'with', clash(t), 'shot', sh))
            used.append((i, fn, t, t + seg)); tot_film += seg
            if t0 < 180: first180.append((i, 'film'))
        else:
            tot_photo += seg
            if t0 < 180: first180.append((i, 'PHOTO'))
    lead, rest = items[0], items[1:]
    clean = lambda x: {k: v for k, v in x.items() if k not in ('_cap', 'code', 'tag')}
    for k in ('cap', 'orig', 'sub', 'tag', 'q'): b['params'].pop(k, None)
    if 'foot' in lead:
        b['type'] = 'foot'
        fp[str(i)] = {'src': lead['foot'][0], 't': lead['foot'][1], 'tag': lead.get('tag', '')}
        if lead.get('cropb'): fp[str(i)]['cropb'] = lead['cropb']
    else:
        b['type'] = 'photo'; ovr[str(i)] = clean(lead)
        if lead.get('_cap'): c = lead['_cap']; b['params'].update({'cap': c[0], 'orig': c[1], 'sub': c[2]})
    if rest:
        e = clean(rest[0])
        if len(rest) > 1: e['more'] = [clean(x) for x in rest[1:]]
        br[str(i)] = e
    t0 += D

json.dump(beats, open('beats.json', 'w'), ensure_ascii=False, indent=1)
json.dump(fp, open('footage_plan.json', 'w'), ensure_ascii=False, indent=1)
json.dump(ovr, open('photo_overrides.json', 'w'), ensure_ascii=False, indent=1)
json.dump(br, open('broll.json', 'w'), ensure_ascii=False, indent=1)
print('problems:'); [print(' ', p) for p in problems]
print('nudged:', nudged)
print('missing photos:', missing)
print(f'film share {tot_film / (tot_film + tot_photo):.0%}  film {tot_film:.0f}s photo {tot_photo:.0f}s')
print('first 3 min:', [x for x in first180 if x[1] == 'PHOTO'])

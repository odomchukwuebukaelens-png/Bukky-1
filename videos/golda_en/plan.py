"""Beat-by-beat visuals for "Golda Meir in Moscow, 1948".
Real film (Universal/United News, NARA, US War Dept 'Battle of Russia') and Commons/LOC photos of the actual people.
Rules: no date/place tag on illustrative film; a named person is only shown in a photo of that person."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/golda_en')
GAP = float(os.environ.get('GAP', '0.9'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in sorted(os.listdir('media/photos')):
    if not f.endswith('.json'): continue
    for k, v in json.load(open('media/photos/' + f)).items():
        if isinstance(v, dict) and v.get('file') and os.path.exists('media/photos/' + v['file']) and os.path.getsize('media/photos/' + v['file']) > 10000:
            META[v['file']] = v

SRC = {f[:-4]: f[:-4] for f in os.listdir('media/footage_src') if f.endswith('.mp4')}
CROP = {}

def F(code, t, tag=None):
    if code not in SRC: return {'missing': 'FILM ' + code}
    return {'foot': [SRC[code] + '.mp4', t], 'code': code, **({'tag': tag} if tag else {})}

used_photo = set()
def _ph(f, cap, params):
    m = META[f]
    d = {'file': f, **{k: re.sub(r'<[^>]+>', '', str(m.get(k, ''))).split('\n')[0].strip() for k in ('title', 'page', 'license', 'artist')}}
    if cap: d['_cap'] = cap
    if params: d['_params'] = params
    return d

def P(*names, cap=None, **params):
    """first available photo not used before"""
    for n in names:
        f = n if n.endswith('.jpg') else n + '.jpg'
        if f in used_photo or f not in META: continue
        used_photo.add(f); return _ph(f, cap, params)
    return {'missing': names[0]}

def R(*names, cap=None, **params):
    """photo that may repeat (same person seen again later in the story)"""
    for n in names:
        f = n if n.endswith('.jpg') else n + '.jpg'
        if f in META: used_photo.add(f); return _ph(f, cap, params)
    return {'missing': names[0]}

def X(pool, tag=None): return {'pool': pool, **({'tag': tag} if tag else {})}

def _dur(i):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + GAP

def S(i, *items):
    """about one shot every 5.6 s; only film pools are cycled to fill, photos are never doubled"""
    n = max(1, round(_dur(i) / 5.6))
    its = [X(x) if isinstance(x, str) else (X(*x) if isinstance(x, tuple) else x) for x in items]
    its = [x for x in its if 'missing' not in x] + [x for x in its if 'missing' in x]
    good = [x for x in its if 'missing' not in x]
    pools = [x for x in good if 'pool' in x]
    out = list(its)
    k = 0
    while len([x for x in out if 'missing' not in x]) < n and pools:
        out.append({'pool': pools[k % len(pools)]['pool']}); k += 1
    return out

# ---------------- verified film takes (source, start, end), from contact sheets ----------------
POOLS = {
 # Moscow, May 1945 (United News): Stalin, Red Square
 'rs_banners': [('maymoscow45', 47.5, 56)],
 'stalin_walk': [('maymoscow45', 62.5, 68.5)],
 'stalin_trib': [('maymoscow45', 71.8, 80.5)],
 'spasskaya': [('maymoscow45', 80.8, 83.8)],
 'rs_parade': [('maymoscow45', 83.8, 89.8), ('maymoscow45', 149.8, 152.8)],
 'stalin_salute': [('maymoscow45', 89.8, 92.8), ('maymoscow45', 131.8, 134.8), ('maymoscow45', 192.5, 195.5)],
 'rs_march': [('maymoscow45', 92.8, 103.5), ('maymoscow45', 108.5, 119.5), ('maymoscow45', 136.5, 147.5), ('maymoscow45', 156.5, 171.5), ('maymoscow45', 120, 123.5)],
 'red_square': [('maymoscow45', 84.5, 91.5), ('maymoscow45', 104.5, 107.5), ('maymoscow45', 124.5, 131.5), ('maymoscow45', 148.5, 155.5), ('maymoscow45', 176.5, 183.5), ('maymoscow45', 204.2, 207.5),
                ('mayday58', 12.5, 17.5), ('mayday58', 84.5, 89.5), ('mayday58', 108.5, 113.5), ('mayday58', 342, 357), ('mayday58', 802, 808), ('mayday58', 832, 847), ('mayday58', 1052, 1058), ('mayday58', 1072, 1078), ('mayday58', 1086, 1098)],
 'mm_officers': [('maymoscow45', 172.5, 175.5)],
 'truman': [('maymoscow45', 474, 500), ('maymoscow45', 506, 530)],
 # Moscow crowds, streets and Kremlin, 1958 (illustrative, never tagged)
 'msk_faces': [('mayday58', 490, 498), ('mayday58', 500, 508), ('mayday58', 510, 518), ('mayday58', 520, 528), ('mayday58', 560, 568),
               ('mayday58', 570, 578), ('mayday58', 640, 648), ('mayday58', 650, 658), ('mayday58', 690, 698), ('mayday58', 700, 708),
               ('mayday58', 730, 738), ('mayday58', 530, 548), ('mayday58', 580, 588), ('mayday58', 670, 678), ('mayday58', 126.5, 131.5), ('mayday58', 18, 23.8), ('mayday58', 48, 53.8), ('mayday58', 90, 95.8), ('mayday58', 126, 131.8), ('mayday58', 162, 167.8)],
 'msk_crowd': [('mayday58', 400, 408), ('mayday58', 452, 458), ('mayday58', 592, 598), ('mayday58', 162.5, 167.5), ('mayday58', 18.5, 23.5), ('bor43', 2620, 2628), ('bor43', 3770, 3778), ('bor43', 3830, 3838)],
 'black_car': [('mayday58', 720, 728)],
 'msk_street': [('mayday58', 660, 668), ('mayday58', 740, 748), ('mayday58', 712, 718), ('bor43', 770, 778), ('bor43', 780, 788), ('bor43', 3060, 3068)],
 'kremlin': [('mayday58', 430, 438), ('mayday58', 460, 468), ('mayday58', 1040, 1048), ('mayday58', 96.5, 101.5), ('mayday58', 30.5, 35.5), ('bor43', 2210, 2218), ('bor43', 2260, 2268), ('bor43', 120, 128), ('bor43', 810, 818)],
 # 'The Battle of Russia' (US War Department, 1943): Soviet people at war, non-graphic ranges only
 'sov_crowd': [('bor43', 1800, 1808)],
 'sov_faces': [('bor43', 1810, 1818), ('bor43', 1830, 1838), ('bor43', 620, 628), ('bor43', 680, 688), ('bor43', 740, 748), ('bor43', 2610, 2618), ('bor43', 3040, 3048), ('bor43', 1990, 2008), ('bor43', 790, 798), ('bor43', 3800, 3808), ('bor43', 3750, 3758)],
 'stalin_bor': [('bor43', 1820, 1828)],
 'sov_workers': [('bor43', 1860, 1868), ('bor43', 3450, 3458), ('bor43', 3020, 3038), ('bor43', 3310, 3328), ('bor43', 3410, 3418), ('bor43', 1890, 1898)],
 'bor_factory': [('bor43', 1880, 1888)],
 'bor_lab': [('bor43', 820, 828)],
 'war_burn': [('bor43', 1920, 1928), ('bor43', 1960, 1968)],
 'war_refugees': [('bor43', 1850, 1858), ('bor43', 2010, 2018), ('bor43', 3630, 3638), ('bor43', 2600, 2608), ('bor43', 3050, 3058)],
 'war_soldiers': [('bor43', 1630, 1645), ('bor43', 2050, 2058), ('bor43', 3010, 3018), ('bor43', 2300, 2318), ('bor43', 1980, 1988)],
 'war_tanks': [('bor43', 2930, 2938), ('bor43', 1670, 1678)],
 'grieving': [('bor43', 2810, 2827), ('bor43', 2510, 2518), ('bor43', 2540, 2558)],
 'train_bor': [('bor43', 3610, 3628)],
 'bor_village': [('bor43', 1840, 1848)],
 'bor_taiga': [('bor43', 490, 498), ('bor43', 4840, 4848)],
 'bor_river': [('bor43', 480, 488), ('bor43', 750, 758)],
 'bor_hills': [('bor43', 520, 528), ('bor43', 700, 708), ('bor43', 690, 698)],
 'printing': [('bor43', 960, 968)],
 'leningrad': [('bor43', 3310, 3328)],
 # United Nations, 1946 (Universal)
 'gromyko': [('gromyko46', 2.8, 8.8)],
 'un_council': [('gromyko46', 11.8, 14.8), ('gromyko46', 35.8, 56.8), ('gromyko46', 62.8, 68.8)],
 'un_delegates': [('gromyko46', 14.8, 22.8), ('gromyko46', 23.8, 29.8)],
 'un_hall': [('unga46', 5.8, 9.8), ('unga46', 11.8, 19.8), ('unga46', 29.8, 35.8), ('unny46', 18, 29.5), ('unny46', 69, 86.5)],
 'molotov_un': [('unga46', 20.8, 28.8)],
 'ny_aerial': [('unny46', 30, 35.5)],
 'ny_streets': [('unny46', 39, 44.5)],
 # New York, 1941 (Universal): a mass rally in Central Park
 'us_crowd': [('amday41', 8, 15.5), ('amday41', 16, 19.5), ('amday41', 24, 43)],
 # Yalta / Crimea 1945, Potsdam 1945
 'livadia': [('yalta45', 81, 86.9)],
 'big3_yalta': [('yalta45', 128.5, 134.5), ('yalta45', 137.5, 146.5)],
 'molotov_yalta': [('yalta45', 54, 65.5)],
 'potsdam': [('potsdam45', 12, 17.8), ('potsdam45', 20.5, 23.8)],
 # Tehran conference, 1943 (FDR Library, filmed by US Navy, CC0)
 'stalin_teh': [('teh330', 168, 179.5), ('teh330', 180, 191.5), ('teh330', 216, 221.5), ('teh330', 426, 437.5), ('teh330', 456, 467.5)],
 'stalin_molotov': [('teh330', 42, 47.5)],
 'big3_teh': [('teh330', 264, 275.5), ('teh330', 282, 293.5), ('teh330', 318, 335.5), ('teh330', 336, 359.5), ('teh330', 378, 395.5), ('teh330', 408, 425.5), ('teh330', 438, 455.5), ('teh330', 468, 479.5)],
 'msk_winter': [('bor43', 4500, 4508), ('bor43', 4510, 4518), ('bor43', 3260, 3268), ('bor43', 3300, 3308)],
 # Molotov in the United States, 1945 (NARA)
 'molotov_us': [('molotov45', 8, 19), ('molotov45', 192, 207.5), ('molotov45', 92, 95.5), ('molotov45', 116, 119.5), ('molotov45', 128, 131.5), ('molotov45', 164, 167.5)],
 # Jewish refugees landing in Palestine, 1946; Israel 1957; Berlin 1948; Korea 1950; Suez 1956
 'pal_ref': [('palref46', 312, 323.8), ('palref46', 324, 332.8)],
 'israel_crowd': [('telaviv57', 12, 31)],
 'blockade': [('berlin48', 9, 20.5), ('berlin48', 42, 47.5)],
 'airlift': [('airlift', 8, 20), ('airlift', 36, 47), ('airlift', 84, 104)],
 'korea': [('korea50', 80, 89)],
 'nasser': [('egypt56', 28, 35)],
 'suez_ships': [('egypt56', 16, 24), ('egypt56', 56, 63)],
}

C_CROWD = ('Outside the Choral Synagogue', 'Moscow', 'October 1948')
plan = {
 0: S(0, 'msk_crowd', 'msk_faces'),
 1: S(1, 'black_car', 'msk_faces'),
 2: S(2, P('cm_golda_haifa47', cap=('Golda Meyerson', 'later Golda Meir', 'speaking in 1947')), P('loc_golda_un66', cap=('Golda Meir', 'at the United Nations', '1960s'))),
 3: S(3, R('cm_golda_moscow48', cap=C_CROWD), 'msk_faces', 'msk_crowd'),
 4: S(4, 'kremlin', 'msk_faces'),
 5: S(5, P('cm_stalin_potsdam45', cap=('Joseph Stalin', 'Soviet leader', 'Potsdam, 1945'))),
 6: S(6, 'msk_street', 'printing', 'kremlin'),
 7: S(7, R('cm_crowd_c2')),
 10: S(10, P('cm_mikhoels36', 'cm_mikhoels43_c')),
 11: S(11, P('cm_mikhoels38', 'cm_mikhoels43_c', cap=('Solomon Mikhoels', 'People\'s Artist of the USSR', '1938')), R('cm_mikhoels43_c', cap=('Solomon Mikhoels', 'on tour in America', '1943'))),
 12: S(12, 'msk_street', 'msk_faces'),
 13: S(13, 'kremlin', 'stalin_bor', P('cm_tsanava_decree', cap=('Secret decree', 'awarding Tsanava the Order of Lenin', '28 October 1948')), 'msk_street'),
 14: S(14, P('cm_svetlana67', cap=('Svetlana Alliluyeva', 'Stalin\'s daughter', 'photographed in 1967')), P('cm_stalin_svetlana35', cap=('Stalin with Svetlana', '', '1935'))),
 15: S(15, 'sov_faces', 'sov_workers'),
 16: S(16, 'war_soldiers', 'war_burn'),
 17: S(17, 'ny_aerial', 'us_crowd', R('cm_mikhoels43_c', cap=('Solomon Mikhoels', 'in America', '1943'))),
 18: S(18, 'us_crowd'),
 19: S(19, P('cm_einstein_feffer_mikhoels43', cap=('Itzik Feffer, Albert Einstein, Solomon Mikhoels', '', 'United States, 1943')), R('cm_feffer_c', cap=('Itzik Feffer', 'poet', '1943'))),
 20: S(20, 'war_tanks', 'war_soldiers', 'rs_march'),
 21: S(21, 'ny_streets', 'sov_crowd', 'msk_faces'),
 22: S(22, 'war_burn', 'war_refugees', 'grieving'),
 23: S(23, P('cm_ehrenburg46', cap=('Ilya Ehrenburg', 'writer and war correspondent', '1946')), P('cm_grossman41', cap=('Vasily Grossman', 'writer and war correspondent', ''))),
 24: S(24, 'sov_faces', 'grieving', 'kremlin'),
 25: S(25, 'livadia', 'kremlin', 'stalin_trib', P('cm_delo_eak', cap=('The case file', 'of the Jewish Anti-Fascist Committee', ''))),
 27: S(27, 'bor_taiga', 'bor_river', 'bor_hills'),
 28: S(28, 'train_bor', 'war_refugees', 'bor_hills'),
 29: S(29, 'stalin_bor', 'stalin_teh'),
 30: S(30, R('cm_mikhoels36', 'cm_mikhoels43_c'), R('cm_einstein_feffer_mikhoels43'), R('cm_delo_eak'), 'kremlin'),
 31: S(31, 'un_hall', 'un_delegates'),
 32: S(32, 'gromyko', 'un_council', 'un_delegates'),
 33: S(33, 'un_hall', 'un_delegates'),
 34: S(34, 'truman', P('cm_israel_decl48', cap=('David Ben-Gurion declares independence', 'Tel Aviv', '14 May 1948')), P('cm_bengurion_crowd48', cap=('Crowds around Ben-Gurion\'s car', 'Tel Aviv', '14 May 1948')), 'kremlin'),
 35: S(35, P('cm_idf48a', cap=('Israeli soldiers', '', 'July 1948')), P('cm_haganah48'), P('cm_idf48b')),
 36: S(36, 'stalin_teh', 'big3_yalta', 'big3_teh', 'stalin_salute'),
 37: S(37, 'blockade', 'airlift', 'airlift', 'stalin_walk'),
 38: S(38, 'israel_crowd', 'truman', 'un_hall', 'un_council'),
 40: S(40, 'war_refugees', 'grieving', 'pal_ref'),
 41: S(41, 'spasskaya', 'msk_street'),
 42: S(42, P('cm_golda_child', cap=('Golda Mabovitch', 'as a child', '')), 'bor_village'),
 43: S(43, P('cm_golda_milwaukee14', cap=('Golda Mabovitch', 'Milwaukee', 'c. 1914')), P('cm_golda_merhavia', cap=('Golda at Kibbutz Merhavia', '', '1920s')), 'pal_ref'),
 44: S(44, 'us_crowd', P('loc_golda_uja73', cap=('Golda Meir', 'speaking for the United Jewish Appeal', 'photographed in 1973'))),
 45: S(45, P('cm_israel_decl48b', cap=('The Declaration of Independence', 'Tel Aviv', '14 May 1948')), 'spasskaya', 'sov_faces', 'kremlin'),
 46: S(46, 'msk_street', 'msk_faces', R('cm_crowd_c1')),
 47: S(47, 'printing', 'msk_street'),
 48: S(48, R('cm_ehrenburg46'), 'stalin_teh'),
 49: S(49, 'msk_faces', 'pal_ref', 'msk_crowd'),
 50: S(50, 'kremlin', 'msk_faces'),
 51: S(51, 'msk_faces', 'un_hall', 'msk_crowd'),
 52: S(52, 'msk_street'),
 53: S(53, P('cm_synagogue_a', 'cm_synagogue_b', cap=('The Moscow Choral Synagogue', '', '')), 'msk_faces', P('cm_synagogue_b'), 'msk_street'),
 54: S(54, R('cm_golda_moscow48', cap=C_CROWD), 'msk_crowd', 'msk_faces'),
 55: S(55, 'msk_faces', 'msk_faces', 'msk_faces'),
 56: S(56, R('cm_crowd_c1'), 'msk_faces'),
 57: S(57, 'msk_faces', R('cm_crowd_c2')),
 58: S(58, P('loc_golda1973', cap=('Golda Meir', '', '1973'))),
 59: S(59, 'msk_crowd', 'msk_faces', 'red_square'),
 60: S(60, 'msk_faces', 'pal_ref'),
 61: S(61, 'kremlin', 'stalin_teh', 'msk_crowd'),
 62: S(62, 'spasskaya'),
 63: S(63, 'rs_parade', 'molotov_us'),
 64: S(64, P('cm_polina36', cap=('Polina Zhemchuzhina', 'wife of Vyacheslav Molotov', '1936')), P('cm_molotov45', cap=('Vyacheslav Molotov', 'Soviet Foreign Minister', '1945'))),
 65: S(65, 'molotov_us', R('cm_golda_merhavia')),
 66: S(66, 'stalin_molotov', 'molotov_un'),
 67: S(67, 'msk_winter'),
 68: S(68, 'red_square', P('cm_jac_plaque')),
 69: S(69, 'sov_workers', P('cm_kvitko_book2', cap=('A Yiddish book', 'by Leib Kvitko', ''))),
 70: S(70, 'msk_street', 'msk_winter'),
 71: S(71, R('cm_feffer_c'), 'msk_winter', R('cm_markish49', cap=('Peretz Markish', 'prison photograph', '1949'))),
 72: S(72, P('cm_markish40s', 'cm_marshak_markish_bergelson')),
 73: S(73, P('cm_bergelson_son')),
 74: S(74, P('cm_kvitko_book', cap=('A children\'s book', 'by Leib Kvitko', ''))),
 75: S(75, P('cm_zuskin_dybbuk', cap=('Benjamin Zuskin', 'drawn by Arno Nadel', ''))),
 76: S(76, P('cm_lozovsky26')),
 77: S(77, P('cm_lina_stern', cap=('Lina Stern', 'biochemist', '')), 'bor_lab', P('cm_lina_stern_nlm', cap=('Lina Stern', '', '1878–1968'))),
 78: S(78, R('cm_delo_eak'), P('cm_lozovsky_order49', cap=('Detention order', 'for Solomon Lozovsky', '26 January 1949')), 'msk_winter'),
 79: S(79, 'msk_street', 'msk_faces'),
 80: S(80, 'msk_faces', 'sov_workers', 'sov_faces'),
 81: S(81, 'sov_workers', 'msk_faces'),
 82: S(82, P('cm_marshak_markish_bergelson', cap=('Samuil Marshak, Peretz Markish, David Bergelson', '', '1942–43'))),
 83: S(83, P('cm_molotov53', 'cm_molotov45'), 'molotov_us'),
 84: S(84, 'bor_factory', R('cm_polina36'), 'sov_workers'),
 85: S(85, R('cm_polina36', cap=('Polina Zhemchuzhina', 'arrested', '1949')), P('cm_molotov53'), 'molotov_us'),
 86: S(86, 'red_square', 'molotov_yalta'),
 87: S(87, P('cm_golda_kids50', cap=('Golda Meyerson', 'back in Israel', 'c. 1950')), P('cm_cabinet51', cap=('Israel\'s government', '', '1951'))),
 88: S(88, 'msk_winter'),
 89: S(89, R('cm_jac_plaque', 'cm_delo_eak'), R('cm_markish49'), R('cm_polina36'), R('cm_golda_kids50')),
 90: S(90, P('cm_lubyanka', cap=('The Lubyanka', 'secret police headquarters', 'photographed in 2010')), 'msk_winter'),
 91: S(91, R('cm_lozovsky_order49'), R('cm_livadia_map', 'cm_delo_eak')),
 92: S(92, R('cm_einstein_feffer_mikhoels43'), R('cm_ehrenburg46'), 'livadia'),
 93: S(93, P('cm_shimeliovich', cap=('Boris Shimeliovich', 'chief physician, Botkin Hospital', '')), R('cm_lubyanka')),
 94: S(94, 'ny_streets', R('cm_grossman41'), 'livadia', R('cm_delo_eak')),
 95: S(95, R('cm_feffer_c'), R('cm_markish49')),
 96: S(96, 'stalin_teh', 'korea', 'leningrad'),
 97: S(97, 'stalin_teh', 'big3_teh', R('cm_stalin_potsdam45')),
 98: S(98, 'kremlin'),
 99: S(99, R('cm_delo_eak'), R('cm_lozovsky_order49'), 'big3_teh'),
 100: S(100, 'kremlin', R('cm_lubyanka')),
 101: S(101, R('cm_markish40s', 'cm_marshak_markish_bergelson'), R('cm_bergelson_son')),
 102: S(102, R('cm_delo_eak')),
 103: S(103, R('cm_shimeliovich')),
 104: S(104, R('cm_lozovsky26'), R('cm_lozovsky_order49')),
 105: S(105, R('cm_kvitko_book2'), R('cm_marshak_markish_bergelson')),
 106: S(106, 'red_square', 'stalin_teh'),
 107: S(107, R('cm_lozovsky_order49'), 'big3_teh', 'msk_winter'),
 108: S(108, 'kremlin'),
 109: S(109, 'stalin_teh', 'potsdam'),
 110: S(110, 'msk_winter'),
 111: S(111, R('cm_lina_stern_nlm', 'cm_lina_stern'), 'bor_hills'),
 112: S(112, R('cm_lubyanka')),
 113: S(113, R('cm_markish40s', 'cm_marshak_markish_bergelson')),
 114: S(114, R('cm_bergelson_son')),
 115: S(115, R('cm_kvitko_book')),
 116: S(116, R('cm_zuskin_dybbuk')),
 117: S(117, R('cm_lozovsky26'), R('cm_shimeliovich')),
 118: S(118, R('cm_feffer_c')),
 119: S(119, R('cm_marshak_markish_bergelson'), R('cm_delo_eak'), R('cm_einstein_feffer_mikhoels43')),
 120: S(120, 'msk_street', 'kremlin'),
 121: S(121, R('cm_ehrenburg46'), R('cm_bergelson_son'), R('cm_feffer_c'), 'big3_teh'),
 122: S(122, 'war_soldiers', 'stalin_teh', 'msk_faces', R('cm_ehrenburg46')),
 123: S(123, 'stalin_teh', R('cm_golda_moscow48'), 'red_square'),
 124: S(124, R('cm_kvitko_book2'), R('cm_mikhoels38', 'cm_mikhoels43_c'), R('cm_delo_eak')),
 125: S(125, R('cm_mikhoels36', 'cm_mikhoels43_c'), 'msk_crowd', R('cm_crowd_c2'), 'stalin_teh'),
 126: S(126, 'msk_winter', 'msk_street', 'msk_faces'),
 127: S(127, R('cm_ehrenburg46'), 'stalin_teh', 'msk_faces'),
 128: S(128, 'israel_crowd', 'red_square'),
 129: S(129, 'stalin_teh', 'kremlin'),
 130: S(130, 'red_square', R('cm_mikhoels43_c'), 'msk_street', 'spasskaya'),
 131: S(131, R('cm_polina36'), R('cm_molotov53', 'cm_molotov45'), R('cm_lozovsky26'), 'red_square'),
 132: S(132, R('cm_grossman41'), R('cm_ehrenburg46'), 'msk_street'),
 133: S(133, P('cm_golda_kennedy62', cap=('Golda Meir with John F. Kennedy', '', '1962')), R('loc_golda_uja73')),
 134: S(134, 'nasser', 'suez_ships', 'israel_crowd', 'red_square'),
 135: S(135, P('loc_freesovjews80a', cap=('Rally for Soviet Jews', 'New York', '1980')), P('loc_freesovjews80c'), P('loc_freesovjews80b')),
 136: S(136, R('cm_golda_moscow48', cap=C_CROWD), R('cm_crowd_c1'), 'msk_faces'),
 137: S(137, R('cm_crowd_c2'), R('cm_marshak_markish_bergelson')),
}

FB = {'kremlin': ['red_square', 'rs_banners', 'spasskaya'], 'spasskaya': ['kremlin', 'red_square'], 'msk_faces': ['msk_crowd', 'sov_faces'],
      'msk_crowd': ['msk_faces', 'sov_crowd'], 'msk_street': ['msk_faces', 'kremlin'], 'printing': ['msk_street'], 'sov_faces': ['msk_faces'],
      'stalin_bor': ['stalin_teh', 'stalin_trib', 'stalin_walk'], 'stalin_trib': ['stalin_teh', 'stalin_bor', 'stalin_walk', 'stalin_salute'], 'stalin_salute': ['stalin_trib', 'stalin_teh'],
      'stalin_walk': ['stalin_teh', 'stalin_trib'], 'stalin_teh': ['big3_teh', 'stalin_trib'], 'big3_teh': ['big3_yalta', 'potsdam'], 'potsdam': ['big3_teh'], 'big3_yalta': ['big3_teh'], 'un_hall': ['un_council', 'un_delegates'], 'un_delegates': ['un_council', 'un_hall'], 'us_crowd': ['ny_streets', 'ny_aerial'],
      'ny_aerial': ['ny_streets', 'us_crowd'], 'ny_streets': ['ny_aerial', 'us_crowd'], 'war_refugees': ['grieving', 'war_burn'], 'grieving': ['war_refugees'],
      'pal_ref': ['israel_crowd'], 'israel_crowd': ['pal_ref'], 'livadia': ['bor_hills'], 'bor_hills': ['bor_taiga', 'bor_river'], 'airlift': ['blockade'],
      'molotov_us': ['molotov_yalta', 'molotov_un'], 'war_soldiers': ['war_tanks'], 'war_tanks': ['war_soldiers', 'rs_march']}
# --- allocate pool pieces, rotating through the takes of each pool ---
_cur = {k: [list(r) for r in v] for k, v in POOLS.items()}
POOL_SHORT = []
for i in sorted(plan):
    items = plan[i]; good = [x for x in items if 'missing' not in x]
    seg = _dur(i) / max(1, len(good))
    for k, x in enumerate(items):
        if 'pool' not in x: continue
        if x['pool'] not in _cur: POOL_SHORT.append((i, x['pool'], 'NO POOL')); items[k] = {'missing': 'POOL ' + x['pool']}; continue
        rs = _cur[x['pool']]; got = None
        for j, r in enumerate(rs):
            if r[2] - r[1] >= seg + 0.2:
                got = (r[0], round(r[1], 2)); r[1] += seg + 0.35
                rs.append(rs.pop(j)); break
        if not got:
            for alt in FB.get(x['pool'], []):
                for j, r in enumerate(_cur.get(alt, [])):
                    if r[2] - r[1] >= seg + 0.2:
                        got = (r[0], round(r[1], 2)); r[1] += seg + 0.35; _cur[alt].append(_cur[alt].pop(j)); break
                if got: POOL_SHORT.append((i, x['pool'], '->', alt)); break
        if not got: POOL_SHORT.append((i, x['pool'], round(seg, 1))); items[k] = {'missing': 'POOL ' + x['pool']}; continue
        items[k] = F(got[0], got[1], x.get('tag'))
print('POOL SHORT:', POOL_SHORT)
print('POOL LEFT:', {k: round(sum(r[2] - r[1] for r in v), 1) for k, v in _cur.items()})

def adur(i): return _dur(i)
fdur = {}
def filmlen(fn):
    if fn not in fdur:
        try: fdur[fn] = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'media/footage_src/' + fn], stderr=subprocess.DEVNULL))
        except Exception: fdur[fn] = 9999
    return fdur[fn]

fp, ovr, br, used, missing, problems = {}, {}, {}, [], [], []
tot_film = tot_photo = 0.0
first180 = []
t0 = 0.0
for b in beats:
    i = b['id']; D = adur(i)
    if b['type'] in ('map', 'mapanim', 'title'):
        if t0 < 180: first180.append((i, b['type']))
        t0 += D; continue
    items = [x for x in plan.get(i, []) if 'missing' not in x]
    missing += [(i, x['missing']) for x in plan.get(i, []) if 'missing' in x]
    if not items: problems.append(('NO VISUALS', i)); t0 += D; continue
    seg = D / len(items)
    if seg < 2.0 or seg > 9.6: problems.append(('seg', i, round(seg, 1), len(items)))
    for x in items:
        if 'foot' in x:
            fn, t = x['foot']
            if t + seg > filmlen(fn) - 0.2: problems.append(('past end', i, fn, t))
            cl = [(j, a) for (j, f2, a, e) in used if f2 == fn and min(e, t + seg) - max(a, t) > 0.6]
            if cl: problems.append(('REUSE', i, fn, t, cl))
            used.append((i, fn, t, t + seg)); tot_film += seg
            if t0 < 180: first180.append((i, 'film'))
        else:
            tot_photo += seg
            if t0 < 180: first180.append((i, 'PHOTO'))
    lead, rest = items[0], items[1:]
    clean = lambda x: {k: v for k, v in x.items() if k not in ('_cap', '_params', 'code', 'tag')}
    keep = b['type'] in ('spot', 'quote') and 'foot' not in lead
    if not keep:
        for k in ('cap', 'orig', 'sub', 'tag', 'q', 'name', 'who', 'text'): b['params'].pop(k, None)
    else:
        b['params'].pop('q', None)
    if 'foot' in lead:
        b['type'] = 'foot'
        fp[str(i)] = {'src': lead['foot'][0], 't': lead['foot'][1], 'tag': lead.get('tag', '')}
    else:
        if not keep: b['type'] = 'photo'
        ovr[str(i)] = clean(lead)
        if lead.get('_cap') and not keep: c = lead['_cap']; b['params'].update({'cap': c[0], 'orig': c[1], 'sub': c[2]})
        if lead.get('_params'): b['params'].update(lead['_params'])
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
print('missing:', missing)
print(f'film share {tot_film / (tot_film + tot_photo):.0%}  film {tot_film:.0f}s photo {tot_photo:.0f}s')
print('first 3 min photos:', [x for x in first180 if x[1] == 'PHOTO'])
json.dump(used, open('/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/go_used.json', 'w'))

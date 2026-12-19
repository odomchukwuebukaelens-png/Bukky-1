"""Hand-picked, beat-by-beat visuals for "Why Canada Never Became Part Of the United States".
Real film first (NARA, DVIDS, Universal, Big Picture); photos for people/events with no film.
Every film range is used once (checked). Writes beats.json, footage_plan.json, photo_overrides.json, broll.json."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/canada_en')
GAP = float(os.environ.get('GAP', '1.6'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in ('media/photos/art.json',):
    J = json.load(open(f))
    for k, v in J.items():
        for c in (v if isinstance(v, list) else [v]):
            if isinstance(c, dict) and c.get('file'): META[c['file']] = c

SRC = {f[:-4]: f[:-4] for f in os.listdir('media/footage_src') if f.endswith('.mp4')}
CROP = {'lumber': 0.15}

def F(code, t, tag=None):
    if code not in SRC: return {'missing': 'FILM ' + code}
    return {'foot': [SRC[code] + '.mp4', t], 'code': code, **({'cropb': CROP[code]} if code in CROP else {}), **({'tag': tag} if tag else {})}

used_photo = set()
def P(*names, cap=None):
    for n in names:
        f = n if n.endswith('.jpg') else n + '.jpg'
        if f in used_photo or not os.path.exists('media/photos/' + f) or f not in META: continue
        used_photo.add(f)
        m = META[f]
        d = {'file': f, **{k: re.sub(r'<[^>]+>', '', str(m.get(k, ''))).split('\n')[0].strip() for k in ('title', 'page', 'license', 'artist')}}
        if cap: d['_cap'] = cap
        return d
    return {'missing': names[0]}


def Q(prefix, cap=None):
    """photo by filename prefix (art_<prefix>...)"""
    c = sorted(f for f in META if f.startswith('art_' + prefix) or f == prefix + '.jpg')
    if not c: return {'missing': prefix}
    return P(c[0], cap=cap)
plan = {
 # --- cold open: Oval Office, May 2025 (100% film for the first 3 minutes)
 0: [F('cov_a', 4, 'OVAL OFFICE · 6 MAY 2025'), F('cov_a', 22)],
 1: [F('cov_b', 18), F('cov_b', 27), F('cov_b', 83)],
 2: [F('phila25', 144, 'PHILADELPHIA · 1777'), F('phila25', 151)],
 # 3: title
 4: [F('detroit_ff', 290.5, 'DETROIT – WINDSOR'), F('detroit_ff', 165.5), F('detroit_ff', 339.4)],
 5: [F('transcan', 227.6), F('thousisl', 84.4)],
 6: [F('alaska59', 10), F('whitepass', 24), F('thousisl', 177)],
 7: [F('brcv', 79.2), F('brcv', 110.8), F('brcv', 300)],
 8: [F('cr12635', 0.1), F('minto01', 15.0, 'QUEBEC · 31 DECEMBER 1775'), F('cr18707', 0.1)],
 # --- 1775: Quebec
 9: [F('mtlfire01', 16, 'MONTREAL · 1775'), F('cr3730', 0.1), F('york01', 122.0)],
 10: [F('rockies', 90.0), F('rockies', 144), F('gorge00', 14)],
 11: [F('minto01', 30), F('minto01', 48), F('minto01', 40)],
 12: [F('cr16352', 0.1), F('minto01', 70),
      Q('The_Death_of_General_Montgomery', cap=('Richard Montgomery', 'killed at Quebec', '31 December 1775')),
      Q('Benedict_Arnold_1color', cap=('Benedict Arnold', 'American colonel', '1741–1801'))],
 13: [F('wheat', 59), F('wheat', 74), F('minto01', 100)],
 14: [Q('Joseph_Siffrein_Duplessis', cap=('Benjamin Franklin', 'envoy of Congress to Montreal', '1706–1790')), F('phila25', 119), F('minto01', 120)],
 15: [Q('Constitution_of_quebec_1775'), F('cr4781', 0.1), F('cr12875', 0.1)],
 # --- 1812
 16: [F('cinf99', 20, 'JUNE 1812'), Q('Official_Presidential_portrait_of_Thomas_Jefferson', cap=('Thomas Jefferson', 'former president of the United States', '1743–1826')), F('cinf99', 60)],
 17: [F('wheat', 209.5), F('thousisl', 70), Q('100th_Regiment_of_Foot')],
 18: [Q('Portrait_of_Sir_Isaac_Brock', cap=('Isaac Brock', 'British general', '1769–1812')), F('greatlakes', 366), Q('William_Hull_Portrait', cap=('William Hull', 'American general', '1753–1825'))],
 19: [Q('Tecumseh02', cap=('Tecumseh', 'Shawnee leader', '1768–1813')), F('greatlakes', 92.0)],
 20: [F('niagara_ff', 446, 'QUEENSTON · OCTOBER 1812'), Q('Battle_of_Queenston_Heights_Artist'), Q('Death_of_General_Brock'), F('gorge00', 40)],
 21: [Q('Mrs_James_Secord', cap=('Laura Secord', 'Upper Canada', '1775–1868')), F('thousisl', 200), F('rockies', 489.3)],
 22: [Q('Battle_of_York_jpg'), Q('Battle_of_York_II')],
 23: [Q('The_taking_of_the_city_of_Washington'), Q('James_Madison_jpg', cap=('James Madison', 'president of the United States', '1751–1836'))],
 24: [Q('The_Signing_of_the_Treaty_of_Ghent'), F('cr18800', 0.1), F('thousisl', 153)],
 # --- why Canadians fought: loyalists, Quebec
 25: [Q('Henry_Sandham_The_Coming_of_the_Loyalists'), P('loyal_cart'), F('phila25', 225)],
 26: [F('thousisl', 36), Q('A_black_wood_cutter_at_Shelburne')],
 27: [F('thousisl', 210.1), F('wheat', 244.5), F('transcan', 250)],
 28: [Q('Unknown_artist_The_Market_Place_Quebec'), F('cr16060', 0.1), F('cr13896', 0.1)],
 29: [F('cinf99', 97.0), Q('Canadian_militiamen_and_British_soldiers'), F('cinf99', 149.8)],
 # --- 1849: annexation manifesto, reciprocity
 30: [Q('Incendie_Parlement_Montreal'), F('mtlfire01', 30, 'MONTREAL · APRIL 1849'), Q('Parlement_Canada_Montr')],
 31: [Q('1846_Anti_Corn_Law_League_Meeting'), F('wheat', 268.5), F('lumber', 298.9)],
 32: [P('abbott', cap=('John Abbott', 'signed the Annexation Manifesto, 1849', 'later prime minister of Canada')), F('mtlfire01', 60), F('york01', 20)],
 33: [Q('Felice_Beato', cap=('Lord Elgin', 'governor general of Canada', '1811–1863')), Q('87_William_England')],
 34: [F('lumber', 350), F('greatlakes', 208.5), F('greatlakes', 192.6), F('wheat', 89.0)],
 # --- Civil War, Alabama claims, Fenians
 35: [Q('CSSAlabama'), Q('_douard_Manet_French'), Q('Durand_Brager')],
 36: [Q('Charles_Sumner_Brady', cap=('Charles Sumner', 'chairman, Senate Foreign Relations Committee', '1811–1874')), Q('1LT_John_McIntosh_Kell')],
 37: [P('fish', cap=('Hamilton Fish', 'US Secretary of State', '1808–1893')), Q('A_still_bigger_claimant')],
 38: [P('geneva'), F('armycamp', 103.5), F('thousisl', 141)],
 39: [F('niagara_ff', 127.7, 'NIAGARA RIVER · JUNE 1866'), Q('The_Battle_of_Ridgeway'), F('gorge00', 60)],
 40: [P('banks', cap=('Nathaniel Banks', 'US congressman', '1816–1894')), F('lumber', 402.3)],
 # --- Confederation, Alaska, the railway
 41: [Q('Fathers_of_Confederation_by_Robert_Harris'), Q('CharlottetownConference1864'), F('cr2000', 0.1)],
 42: [Q('John_A_Macdonald', cap=('John A. Macdonald', 'first prime minister of Canada', '1815–1891')), F('cr2400', 0.1)],
 43: [Q('Draft_for_Payment_for_the_Purchase_of_Alaska'), Q('William_H_Seward', cap=('William H. Seward', 'US Secretary of State', '1801–1872')), F('whitepass', 30)],
 44: [F('rockies', 464.1, 'BRITISH COLUMBIA'), F('rockies', 252), F('klrock', 50)],
 45: [F('transcan', 40.4), F('transcan', 60), F('rockies', 538.7)],
 46: [F('transcan', 73.6), F('whitepass', 16), F('whitepass', 40), F('whitepass', 52)],
 47: [Q('Donald_A_Smith_driving'), Q('Craigellachie_BC_Canada_The_Last_Spike_Denkmal_2022_2186'), F('rockies', 560)],
 48: [F('wheat', 407), F('greatlakes', 125.5), F('mtlfire01', 80)],
 # --- Klondike, the Alaska boundary, 1911
 49: [F('klwill', 15, 'SEATTLE · 1897'), F('seattle97', 15), F('klbag', 15), F('klqueen', 15)],
 50: [F('klrock', 8, 'THE KLONDIKE'), Q('Alaska_boundary_dispute'), F('klrock', 36)],
 51: [P('alverstone', cap=('Lord Alverstone', 'Lord Chief Justice of England', '1842–1915')), F('rockies', 336), F('rockies', 420)],
 52: [Q('The_Honourable_Sir_Wilfrid_Laurier', cap=('Wilfrid Laurier', 'prime minister of Canada', '1841–1919')), Q('Sir_Wilfrid_Laurier_Bain'), F('cr2560', 0.1)],
 53: [Q('William_Howard_Taft', cap=('William Howard Taft', 'president of the United States', '1857–1930')), F('greatlakes', 169.8), F('greatlakes', 246.1)],
 54: [Q('CLARK_CHAMP', cap=('Champ Clark', 'Speaker of the House of Representatives', '1850–1921')), F('alaska59', 42), F('alaska59', 50)],
 55: [F('can1918', 8.5), F('can1918', 57.0), Q('Prime_Minister_Borden', cap=('Robert Borden', 'leader of the opposition', '1854–1937'))],
 56: [F('can1918', 49.3, '21 SEPTEMBER 1911'), F('cr2680', 0.1), F('can1918', 40.0)],
 # --- war plans
 57: [F('armycamp', 199.9), F('armycamp', 256.4), F('armycamp', 300)],
 58: [F('greatlakes', 378.9), F('detroit_ff', 192), F('armycamp', 401.5)],
 59: [P('sbrown', cap=('James Sutherland Brown', 'Canadian Army staff officer', '1881–1951')), F('cinf99', 180), F('seattle97', 22.9)],
 60: [F('detroit_ff', 31.3), F('detroit_ff', 222.3)],
 61: [F('detroit_ff', 69.6), F('gorge00', 85), F('thousisl', 222.9)],
 # --- the Second World War
 62: [F('royal39', 28, 'CANADA · MAY 1939'), F('royal39', 50), Q('FDR_George_VI_June_11_1939')],
 63: [F('quebec44', 385), P('fdr44', cap=('Franklin D. Roosevelt', 'president of the United States', '1882–1945')), F('thousisl', 129)],
 64: [F('royal39', 250), Q('Prime_Minister_William_Lyon_Mackenzie_King_1941', cap=('William Lyon Mackenzie King', 'prime minister of Canada', '1874–1950')), F('royal39', 167.5), Q('William_Lyon_Mackenzie_King_with_two_dogs')],
 65: [Q('William_Lyon_Mackenzie_King_1942'), F('thousisl', 117), F('quebec44', 392.0)],
 66: [F('quebec43', 10, 'QUEBEC · AUGUST 1943'), F('quebec43', 151.9), F('quebec44', 403.0)],
 67: [F('alhwy', 436.1, 'ALASKA HIGHWAY · 1942'), F('alhwy', 705.0), F('alhwy', 585.0)],
 68: [F('alhwy', 758), F('alhwy', 996.8), F('armycamp', 476), F('alhwy', 446)],
 69: [F('arctic56', 41.5), Q('NORADBlast_Doors')],
 70: [F('seaway59', 150, 'ST. LAWRENCE SEAWAY · JUNE 1959'), F('seaway59', 167.5), F('seaway59', 240), F('seaway59', 286.0)],
 # --- the giant and the small neighbour
 71: [P('pearson', cap=('Lester B. Pearson', 'prime minister of Canada', '1897–1972')), F('khesanh', 833.5), F('khesanh', 1396.8), F('khesanh', 1459.0)],
 72: [F('khesanh', 1550), P('lbj', cap=('Lyndon B. Johnson', 'president of the United States', '1908–1973'))],
 73: [F('khesanh', 1410.05), F('niagara_ff', 340), F('thousisl', 104.0)],
 74: [F('expo67', 36.4, 'MONTREAL · 1967'), F('expo67', 48.5), F('transcan', 1131.3), Q('Elizabeth_II_and_Lester_B_Pearson_at_Expo_67')],
 75: [P('trudeau75', cap=('Pierre Elliott Trudeau', 'prime minister of Canada', '1919–2000')), F('pt_reagan83', 66), P('nixon_trudeau')],
 76: [P('nixon', cap=('Richard Nixon', 'president of the United States', '1913–1994')), F('cr2200', 0.1, 'OTTAWA · APRIL 1972'), F('transcan', 671)],
 77: [F('shamrock', 320, 'QUEBEC CITY · 17 MARCH 1985'), F('shamrock', 336), F('shamrock', 352), F('shamrock', 420)],
 78: [F('reagan88tor', 260), F('reagan88tor', 60), F('reagan88tor', 445.3), Q('President_Ronald_Reagan_in_The_Rose_Garden')],
 79: [Q('Ambassador_Bridge_2025a'), F('cr11000', 0.1)],
 # --- 2024-2025
 80: [Q('Prime_Minister_Trudeau_s_message_on_Christmas_2023', cap=('Justin Trudeau', 'prime minister of Canada', '2015–2025')), Q('Official_Presidential_Portrait_of_President_Donald_J_Trump', cap=('Donald Trump', 'president-elect of the United States', 'November 2024')), F('cov_b', 90)],
 81: [F('cov_a', 40), Q('Aerial_Tour_of_Gordie_Howe_Bridge'), F('cov_a', 50)],
 82: [F('reagan88tor', 125), F('reagan88tor', 171.5)],
 83: [Q('Mark_Carney_2025_03_17_cropped', cap=('Mark Carney', 'prime minister of Canada', 'elected April 2025')), F('cov_a', 60), F('cov_b', 32)],
 # --- the answer
 84: [F('cr964', 0.1), F('transcan', 1560)],
 85: [F('minto01', 90), F('cinf99', 120), F('wheat', 220.4), F('york01', 140)],
 86: [F('brcv', 90), F('brcv', 124.6), F('brcv', 279.0), Q('USS_Kearsage_vs_CSS_Alabama_by_Antonio_Jacobsen')],
 87: [F('transcan', 52), F('alhwy', 936), F('greatlakes', 140.1), F('alhwy', 2004.0)],
 88: [Q('Abraham_Lincoln_O_26', cap=('Abraham Lincoln', 'president of the United States', '1809–1865')), F('greatlakes', 446), F('niagara_ff', 196), F('cr11250', 0.1), F('armycamp', 30)],
 89: [F('cr5623', 0.1), F('transcan', 1525), F('thousisl', 45.6)],
 90: [F('cov_a', 70), F('cov_a', 85), Q('Peace_Arch_Canada_United_States_border')],
 91: [F('phila25', 135.5), Q('Articles_page1'), F('cr19033', 0.1), F('transcan', 720)],
 92: [F('cr1825', 0.1), F('transcan', 678)],

}

def adur(i):
    if not os.path.exists(f'audio/beats/beat_{i:03d}.mp3'):
        b = next(x for x in beats if x['id'] == i); return len(b['text'].split()) / 2.9 + GAP
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + GAP
fdur = {}
def filmlen(fn):
    if fn not in fdur and not os.path.exists('media/footage_src/' + fn): return 9999
    if fn not in fdur:
        try: fdur[fn] = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'media/footage_src/' + fn], stderr=subprocess.DEVNULL))
        except Exception: fdur[fn] = 9999
    return fdur[fn]

fp, ovr, br, used, missing, problems, nudged = {}, {}, {}, [], [], [], []
SD = '/nonexistent/'
SHOTS = {}
for fn in set(v + '.mp4' for v in SRC.values()):
    for nm in (fn[:-4], ''):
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
json.dump(used, open('/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/ca_used.json', 'w'))

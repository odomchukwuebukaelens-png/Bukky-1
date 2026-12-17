"""Hand-picked, beat-by-beat visuals for "Real Reason China Hasn't Invaded Taiwan".
Real film first (NARA, DVIDS, Universal, Big Picture); photos for people/events with no film.
Every film range is used once (checked). Writes beats.json, footage_plan.json, photo_overrides.json, broll.json."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/taiwan_war')
GAP = float(os.environ.get('GAP', '1.6'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in ('media/photos/art.json',):
    J = json.load(open(f))
    for k, v in J.items():
        for c in (v if isinstance(v, list) else [v]):
            if isinstance(c, dict) and c.get('file'): META[c['file']] = c

SRC = {c: c for c in '''armytaiwan assigntaiwan chiang60 chiang_km chiang_nike cq_drill dday dday_x dulles58 dv_chancel dv_finn21a dv_finn21b dv_finn24 dv_j16 dv_lcac1 dv_lcac2 dv_nimitz dv_pla1 dv_pla2 dv_pla3 dv_pla4 dv_pla5 dv_pla6 dv_pla7 dv_pla8 dv_unsafe dv_xian formosa61 fpatrol freechina59 gnt49 kinmen_def korea50 landing52 lkinmen58 mao natman52 newyear68 occ45 q7f1 q7f2 quemoy55 quemoy_alert quemoy_coast quemoy_drill reclaim redchina59 review49 spot60 taiwan_usia un50
 ckg_jfk tsai22 pelosi_land pelosi_tsai dpp24 moto1 t101 cks_guard cna_cmdo cna_resp cna_p3c cna_cm32 cna_km cna_ma tw2021 sun1 sun2 sun3 hk1 hk2 hk3 hk4 ua1 ua2 ua3 ua4 plan_col plan_col2 plan_fin plan_fin3 trump_bj1 trump_bj2 trump_bj3 xi_putin obama_xi takaichi'''.split()}
CROP = {}

def F(code, t, tag=None):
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

plan = {
 # --- cold open: November 2026 (100% film)
 0: [F('dv_xian', 9, 'NOVEMBER 2026'), F('dv_unsafe', 0), F('dv_xian', 31)],
 1: [F('dv_pla3', 2, 'EAST OF TAIWAN'), F('dv_pla4', 0), F('xi_putin', 5)],
 2: [F('taiwan_usia', 105, 'TAIWAN'), F('dv_xian', 40)],
 4: [F('dv_nimitz', 41, 'THE USUAL ANSWER'), F('dv_lcac2', 38), F('cq_drill', 123)],
 # --- 1949: the retreat and Guningtou
 5: [F('mao', 106, 'CHINA · 1949'), F('review49', 283)],
 6: [F('review49', 198, 'THE RETREAT'), F('review49', 254), F('occ45', 19)],
 7: [F('occ45', 30, 'TAIPEI'), F('occ45', 57), F('occ45', 150), F('assigntaiwan', 226)],
 8: [F('mao', 212, '1 OCTOBER 1949'), F('mao', 265), F('mao', 371)],
 9: [F('quemoy55', 138, 'KINMEN · OCTOBER 1949'), F('mao', 689), F('cq_drill', 130)],
 10: [F('gnt49', 11, 'GUNINGTOU'), F('dday', 343), F('cq_drill', 140)],
 11: [F('gnt49', 27, 'NO WAY BACK'), F('gnt49', 53), F('gnt49', 85)],
 12: [F('dday', 29, 'THE LESSON OF THE TIDE'), F('quemoy55', 367), F('fpatrol', 41), F('quemoy_coast', 20)],
 # --- 1950: Korea saves Taiwan
 13: [F('redchina59', 44, "MAO'S PLAN · 1950"), F('review49', 311), F('landing52', 121)],
 14: [F('korea50', 16, '25 JUNE 1950'), P('truman', cap=('Harry S. Truman', 'President of the United States', '1945–1953'))],
 15: [F('fpatrol', 120, 'THE SEVENTH FLEET'), F('fpatrol', 250), F('korea50', 203)],
 16: [F('korea50', 280, 'THE PRISONERS'), F('reclaim', 45)],
 17: [F('reclaim', 100, '23 JANUARY 1954'), F('reclaim', 177), F('reclaim', 221)],
 18: [F('dulles58', 20, 'AN AMERICAN ALLY'), F('chiang_nike', 30), F('armytaiwan', 795), F('spot60', 103)],
 # --- 1958: the shelling of Kinmen
 19: [F('quemoy55', 160, '23 AUGUST 1958'), F('lkinmen58', 52), F('q7f1', 332)],
 20: [P('lex58', cap=('USS Lexington', 'Taiwan Strait', '1958')), F('q7f2', 43), F('quemoy_alert', 20)],
 21: [F('spot60', 161, 'THE SIDEWINDER'), F('spot60', 175), P('f104_58', cap=('F-104 fighters', 'Taoyuan Air Base, Taiwan', 'September 1958'))],
 22: [F('q7f1', 400, 'ODD DAYS'), F('q7f2', 200), F('lkinmen58', 100)],
 23: [F('q7f2', 350, 'PAPER SHELLS'), P('km_shells', cap=('Chinese shells', 'Kinmen', ''))],
 24: [F('q7f2', 450, 'MAESTRO WU'), P('wu1', cap=('Maestro Wu', 'Kinmen', '')), P('wu3')],
 # 25: map m1
 26: [F('taiwan_usia', 150, 'THE MOAT'), F('fpatrol', 500), F('dv_finn24', 0)],
 27: [F('dday', 115, 'NORMANDY · 1944'), F('dday', 200), F('dday_x', 102), F('dday', 400)],
 # --- America changes sides
 28: [F('newyear68', 26, 'TAIPEI · 1968'), F('un50', 10), P('nixon_wall', cap=('Richard Nixon in China', '', 'February 1972'))],
 29: [F('un50', 50, 'THE UNITED NATIONS · 1971'), F('un50', 80)],
 30: [P('nixon_mao', cap=('Richard Nixon and Mao Zedong', 'Beijing', '21 February 1972')), F('redchina59', 20), F('mao', 380)],
 31: [P('carter_deng', cap=('Jimmy Carter and Deng Xiaoping', 'White House', 'January 1979')), P('deng', cap=('Deng Xiaoping', 'Leader of China', '1979')), F('assigntaiwan', 678)],
 32: [F('armytaiwan', 681, 'THE TAIWAN RELATIONS ACT'), F('armytaiwan', 454), F('armytaiwan', 1249)],
 33: [F('quemoy_coast', 60, '16 MAY 1979'), F('kinmen_def', 20), F('quemoy_coast', 120)],
 34: [P('linyifu', cap=('Justin Yifu Lin', 'Born Lin Cheng-yi, Taiwan', '')), F('kinmen_def', 100)],
 35: [F('taiwan_usia', 730, 'STRATEGIC AMBIGUITY'), F('taiwan_usia', 800), F('dv_finn24', 13)],
 36: [P('biden', cap=('Joe Biden', 'President of the United States', '2021–2025')), F('dv_chancel', 47), F('dv_nimitz', 100)],
 # --- democracy
 37: [F('newyear68', 40, 'MARTIAL LAW'), P('terror47', cap=('The 228 Incident', 'Taipei', 'February 1947'))],
 38: [P('ckg', cap=('Chiang Ching-kuo', 'President of Taiwan', '1978–1988')), F('ckg_jfk', 20), F('newyear68', 54)],
 39: [F('taiwan_usia', 900, 'GOING HOME'), F('taiwan_usia', 1000)],
 40: [P('lee_th', cap=('Lee Teng-hui', 'President of Taiwan', '1988–2000')), P('lee_cornell', cap=('Lee Teng-hui at Cornell', 'Ithaca, New York', 'June 1995'))],
 41: [F('dv_pla1', 1, '1995–96'), F('dv_finn24', 6)],
 42: [P('ind96', cap=('USS Independence', '', '1996')), P('nimind96', cap=('USS Nimitz', '', '1996'))],
 43: [F('dpp24', 0, '23 MARCH 1996'), F('dpp24', 10)],
 44: [P('foxconn_sz', cap=('Foxconn', 'Shenzhen, China', '')), P('gou', cap=('Terry Gou', 'Founder of Foxconn', '')), P('foxconn')],
 45: [F('moto1', 0, 'TIED TOGETHER'), F('taiwan_usia', 625)],
 # --- China builds a navy
 46: [F('dv_nimitz', 200, 'A LESSON FOR BEIJING'), F('dv_nimitz', 300)],
 47: [F('dv_xian', 23, 'THE BUILD-UP'), F('plan_fin', 10)],
 48: [P('fujian', cap=('Fujian', "China's third aircraft carrier", '')), P('fujian_ac')],
 49: [F('plan_fin3', 10, 'THE ANTI-SECESSION LAW · 2005'), F('dv_pla2', 0), F('dv_pla8', 2)],
 50: [P('t075', cap=('Type 075 assault ship', "People's Liberation Army Navy", '')), F('dv_lcac1', 29), F('dv_lcac2', 57), P('t075b')],
 51: [F('dv_lcac1', 143, 'FERRIES'), F('dv_lcac1', 257), F('plan_col', 5)],
 52: [F('xi_putin', 20, 'XI JINPING'), P('xi', cap=('Xi Jinping', 'Leader of China', 'since 2012')), F('obama_xi', 130), F('xi_putin', 40)],
 53: [F('sun1', 0, 'MARCH 2014'), P('sunflower', cap=('The Sunflower Movement', 'Taipei', 'March 2014')), P('occupy_ly'), F('sun2', 0)],
 54: [P('ma_xi', cap=('Ma Ying-jeou and Xi Jinping', 'Singapore', '7 November 2015')), P('ma', cap=('Ma Ying-jeou', 'President of Taiwan', '2008–2016')), F('obama_xi', 250)],
 55: [F('hk1', 0, 'HONG KONG · 2019'), F('hk2', 0), F('hk3', 0), F('hk4', 0)],
 56: [P('tsai16', cap=('Tsai Ing-wen', 'President of Taiwan', '2016–2024')), P('tsai_inaug'), F('moto1', 105)],
 # --- the silicon shield
 57: [F('t101', 0, 'THE SILICON SHIELD'), F('moto1', 15)],
 58: [P('mchang', cap=('Morris Chang', 'Founder of TSMC', '')), P('mchang51', cap=('Morris Chang', 'Texas Instruments', '')), P('mchang_medal')],
 59: [P('tsmc_rd', cap=('TSMC', 'Hsinchu, Taiwan', '')), F('t101', 15), F('moto1', 30)],
 60: [F('tw2021', 10, "THE WORLD'S CHIPS"), F('t101', 30)],
 61: [P('tsmc_fab15', cap=('TSMC Fab 15', 'Taichung, Taiwan', '')), F('tw2021', 30), F('moto1', 45)],
 62: [P('tsmc_az', cap=('TSMC Arizona', 'Phoenix, Arizona', '')), P('tsmc_jasm', cap=('TSMC Kumamoto', 'Japan', '')), P('kuma')],
 # --- Ukraine and the new pressure
 63: [F('ua1', 0, '24 FEBRUARY 2022'), P('putin', cap=('Vladimir Putin', 'President of Russia', ''))],
 64: [F('ua2', 0, 'UKRAINE'), F('ua3', 0), F('ua4', 0)],
 65: [F('ua1', 30, 'THE LESSON FROM UKRAINE'), F('dv_lcac2', 75), F('dv_lcac1', 229)],
 66: [F('pelosi_land', 215, 'AUGUST 2022'), F('pelosi_tsai', 182), F('pelosi_tsai', 240)],
 67: [F('dv_pla4', 18, 'THE DRILLS'), F('tsai22', 30), F('dv_pla7', 0)],
 68: [P('pine1', cap=('Taiwanese pineapples', '', 'February 2021')), P('pine3', cap=('Tsai Ing-wen with pineapple farmers', 'Kaohsiung', '28 February 2021')), P('pine2')],
 69: [P('matsu', cap=('Matsu Islands', 'Taiwan', '')), P('matsu_tunnel'), F('cna_km', 30)],
 70: [F('cna_km', 0, 'KINMEN · FEBRUARY 2024'), F('plan_col', 20), F('plan_col2', 0)],
 71: [P('lai_inaug', cap=('Lai Ching-te', 'President of Taiwan', 'since 2024')), P('lai'), F('dpp24', 20), F('dv_pla5', 0)],
 72: [F('dv_nimitz', 400, 'THE WAR GAME'), F('dv_chancel', 0), F('dv_lcac2', 85)],
 73: [F('dv_nimitz', 500, 'EVERYBODY LOSES'), F('dv_finn21b', 0), F('dv_finn21a', 0)],
 # --- the people across the water
 74: [F('cna_cmdo', 0, 'ONE YEAR'), F('cna_cm32', 0), F('cna_cmdo', 20)],
 75: [P('tsao', cap=('Robert Tsao', 'Founder of UMC', '')), P('tsao521')],
 76: [F('moto1', 60, 'CIVIL DEFENCE'), F('cna_resp', 0)],
 77: [F('cna_resp', 20, 'THE PORCUPINE'), F('cna_cm32', 20), P('f16tw', cap=('F-16', 'Republic of China Air Force', '')), F('cna_p3c', 0)],
 78: [F('ua2', 30, 'LEARNING FROM UKRAINE'), F('cna_cmdo', 40)],
 79: [P('ly_out', cap=('Legislative Yuan', 'Taipei', '')), P('sun_ntu'), F('t101', 50)],
 80: [F('dpp24', 30, 'A NEW GENERATION'), F('sun3', 0), F('tw2021', 110)],
 # --- Xi's army
 81: [F('xi_putin', 60, "XI'S ARMY"), F('dv_pla6', 0)],
 82: [P('pla_rf', cap=("PLA Rocket Force", 'DF-21 missiles', '')), F('dv_pla3', 8), F('dv_pla8', 9)],
 83: [P('hewd', cap=('He Weidong', 'Vice Chairman, Central Military Commission', 'expelled October 2025')), F('xi_putin', 90)],
 84: [P('zyx', cap=('Zhang Youxia', 'Vice Chairman, Central Military Commission', 'investigated January 2026')), P('zyx_putin')],
 85: [F('xi_putin', 120, 'TWO MEN LEFT'), F('obama_xi', 400)],
 86: [F('dv_lcac1', 0, 'WHO WOULD LEAD?'), F('dv_pla7', 13), F('dv_unsafe', 24)],
 87: [F('korea50', 156, 'NO ONE HAS FOUGHT'), F('korea50', 234)],
 88: [F('plan_fin', 40, 'ONLY CHILDREN'), F('plan_fin3', 40), F('plan_fin', 80)],
 89: [F('obama_xi', 500, 'THE GAMBLE'), F('xi_putin', 150), F('trump_bj1', 0)],
 # --- 2026
 90: [P('cheng26', cap=('Cheng Li-wun and Xi Jinping', 'Beijing', '10 April 2026')), P('cheng', cap=('Cheng Li-wun', 'Chair of the Kuomintang', '')), F('xi_putin', 200)],
 91: [P('ly_in', cap=('Legislative Yuan', 'Taipei', '')), F('t101', 150)],
 92: [F('trump_bj2', 0, 'BEIJING · MAY 2026'), F('trump_bj1', 20)],
 93: [F('trump_bj1', 50, 'A BARGAINING CHIP'), P('trump_xi26', cap=('Donald Trump and Xi Jinping', 'Beijing', 'May 2026')), F('trump_bj3', 0)],
 94: [F('trump_bj3', 30, '"AS LONG AS YOU\'RE PRESIDENT"'), P('trump_bj26')],
 95: [F('takaichi', 60, 'JAPAN'), P('takaichi', cap=('Sanae Takaichi', 'Prime Minister of Japan', 'since October 2025')), P('takaichi_xi'), F('takaichi', 300)],
 96: [F('dv_pla5', 7, 'NOVEMBER 2026'), F('dv_unsafe', 14)],
 97: [F('dpp24', 50, '28 NOVEMBER 2026'), F('dpp24', 70), F('t101', 70)],
 98: [F('plan_fin3', 80, 'A SIEGE, NOT A LANDING'), F('dv_chancel', 54), F('plan_col', 40)],
 99: [F('moto1', 75, 'THE SQUEEZE'), F('t101', 90)],
 100: [F('dv_nimitz', 550, 'BUT A SIEGE CAN FAIL TOO'), F('dv_chancel', 22), F('dv_lcac2', 94)],
 101: [F('plan_fin3', 120, "CHINA'S OWN WEAKNESS"), F('plan_fin', 120), F('plan_col2', 15)],
 # --- the answer
 102: [F('cq_drill', 72, 'WHY NOT?'), F('dv_pla4', 25)],
 103: [F('quemoy55', 450, 'REASON ONE: THE SEA'), F('fpatrol', 300), F('dday', 486)],
 104: [F('fpatrol', 200, 'REASON TWO: THE NEIGHBOUR'), F('dv_nimitz', 580), F('dv_chancel', 32)],
 105: [F('t101', 110, 'REASON THREE: THE PRICE'), F('moto1', 90), F('tw2021', 130)],
 106: [F('sun2', 30, 'REASON FOUR: THE PEOPLE'), F('dpp24', 90)],
 107: [F('xi_putin', 250, 'REASON FIVE: FEAR'), F('obama_xi', 650), F('dv_j16', 6)],
 108: [P('km_juguang', cap=('Kinmen', 'Taiwan', 'today')), P('wu2'), F('cna_km', 60)],
 109: [P('km_tunnel', cap=('Kinmen', 'Taiwan', '')), P('museum823', cap=('August 23 Artillery Battle Museum', 'Kinmen', '')), F('quemoy_coast', 150)],
 110: [F('cks_guard', 0, 'WAITING'), F('xi_putin', 300), F('t101', 130)],
 111: [F('taiwan_usia', 180, 'TAIWAN'), F('fpatrol', 450), F('taiwan_usia', 1500)],

}

def adur(i):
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
json.dump(used, open('/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/tw_used.json', 'w'))

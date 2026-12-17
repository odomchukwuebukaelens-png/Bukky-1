"""Hand-picked, beat-by-beat visuals for "Real Reason the United States Hasn't Invaded Iran".
Real film first (NARA, DVIDS, Universal, Big Picture); photos for people/events with no film.
Every film range is used once (checked). Writes beats.json, footage_plan.json, photo_overrides.json, broll.json."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/iran_war')
GAP = float(os.environ.get('GAP', '1.2'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in ('media/photos/art.json',):
    J = json.load(open(f))
    for k, v in J.items():
        for c in (v if isinstance(v, list) else [v]):
            if isinstance(c, dict) and c.get('file'): META[c['file']] = c

SRC = {c: c for c in '''assign_iran maag_iran pgc1581 pgc2076 pgc2622 teh2624 teh2643 tehran43 shah49 shahlbj persia40 iran59
 uno46 bush03 hostage hreport fdriran focusme me62 andimeshk navyhist reagan87 bush91 bush03a oif1 oif2 oif3 oif4 ds_flir ds_op
 ds_army wh_epic kab1 kab2 kab3 kab4 kab5 kab6 ef_8th ef_army ef_b2 ef_b52 ef_blockade ef_blockade2 ef_boarding ef_bulkeley
 ef_dhow ef_disable ef_ford ef_himars ef_kc135 ef_kharg ef_launch1 ef_launch2 ef_lincoln ef_lincoln_n ef_marines ef_milius
 ef_prec ef_sailors ef_ships ef_tankers ef_tlam ef_tlam2 ef_b1a ef_b1b ef_comp2 ef_comp3 ef_kylo ef_st1 ef_st2 ef_st3 ef_st13
 ef_5tank ef_st4 ef_st5 ef_st6 ef_dis2 ef_dis3 ef_dis4 ef_dis5 ef_seadrone ef_usaf ef_f18f ef_fordops ef_petersen ef_usafsup
 ef_mahan ef_hudner ef_maint ef_ciws ef_milius2 ef_linc3 ef_linc4 ef_dis6 ef_mine ef_kc2 ef_fighters ef_iv'''.split()}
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
 # --- cold open: 2026 (100% film)
 0: [F('ef_launch1', 13, 'OPERATION EPIC FURY · 28 FEBRUARY 2026'), F('ef_prec', 3)],
 1: [F('ef_tankers', 0, 'GULF OF OMAN · 2026'), F('ef_kylo', 8)],
 2: [F('ef_b52', 0, 'TEN MONTHS LATER'), F('ef_blockade', 3)],
 4: [F('oif1', 33, 'IRAQ'), F('ef_comp2', 23)],
 5: [F('maag_iran', 210, 'IRAN'), F('maag_iran', 600), F('pgc1581', 44)],
 # --- 1942: the Persian Corridor
 6: [F('fdriran', 60, 'IRAN · 1942'), F('teh2643', 159), F('pgc2622', 18)],
 7: [F('teh2624', 14, 'TEHRAN'), F('shah49', 15, 'MOHAMMAD REZA PAHLAVI · 1949'), F('shah49', 125)],
 8: [F('pgc1581', 86, 'THE PERSIAN CORRIDOR'), F('pgc1581', 387)],
 9: [F('teh2624', 485, 'THE TRANS-IRANIAN RAILWAY'), F('pgc2622', 377)],
 10: [F('fdriran', 72), F('pgc1581', 466)],
 11: [F('andimeshk', 169, 'ANDIMESHK TRUCK PLANT · IRAN'), F('pgc1581', 344)],
 12: [F('persia40', 205), F('persia40', 220)],
 13: [F('tehran43', 258, 'TEHRAN CONFERENCE · NOVEMBER 1943'), F('tehran43', 300)],
 14: [F('tehran43', 134, 'SOVIET EMBASSY · TEHRAN'), F('tehran43', 350), F('tehran43', 420)],
 15: [F('tehran43', 500), F('teh2643', 523), F('teh2624', 296)],
 16: [F('teh2643', 219), F('uno46', 1, 'UNITED NATIONS · 1946'), F('uno46', 56)],
 # 17: map m1
 18: [F('persia40', 250), F('maag_iran', 1370), F('maag_iran', 409)],
 # --- the Shah, oil and the coup
 19: [F('shah49', 180, 'THE SHAH AT WEST POINT · 1949'), F('maag_iran', 495), F('assign_iran', 1080)],
 20: [P('mosaddegh', cap=('Mohammad Mosaddegh', 'Prime Minister of Iran', '1951–1953')), F('maag_iran', 432)],
 21: [F('teh2624', 380), F('teh2624', 420), F('focusme', 85)],
 22: [F('teh2624', 60, 'TEHRAN'), F('teh2624', 100)],
 23: [F('maag_iran', 283), P('shah53', cap=('The Shah returns', '', 'August 1953')), F('maag_iran', 1470)],
 24: [F('teh2624', 330), F('persia40', 440)],
 25: [P('ford_shah75', cap=('President Gerald Ford and the Shah', 'White House', '1975')), F('maag_iran', 1016)],
 26: [F('iran59', 3, 'IRAN · 1959'), F('focusme', 1497), F('me62', 18)],
 27: [F('maag_iran', 625), P('dc_demo79')],
 # --- 1977-1981
 28: [P('carter_shah77', cap=('The Shah at the White House', 'tear gas drifts over the welcome', '15 November 1977')), P('shah77dep')],
 29: [P('carter_toast77', cap=("New Year's Eve in Tehran", 'Carter toasts the Shah', '31 December 1977')), F('iran59', 19)],
 30: [P('khomeini_jam', cap=('Ayatollah Ruhollah Khomeini', 'leader of the revolution', '1979')), F('hostage', 29, 'TEHRAN · 1979')],
 31: [P('shah77', cap=('Mohammad Reza Shah', 'in exile', '1979')), F('hostage', 48), F('hostage', 58)],
 32: [F('hostage', 67, 'US EMBASSY · TEHRAN · NOVEMBER 1979'), F('hostage', 77)],
 33: [P('rosen', cap=('Barry Rosen', 'US Embassy press attaché', 'held 444 days')), P('iran_hostage_protest80'), F('hostage', 39)],
 34: [P('dc_flag79'), F('hostage', 124)],
 35: [F('hostage', 134, 'PRESIDENT JIMMY CARTER'), F('hostage', 221, 'UN SECURITY COUNCIL'), F('hostage', 290)],
 36: [F('hostage', 86), F('hostage', 105), F('hostage', 481)],
 37: [P('beckwith', cap=('Col. Charlie Beckwith', 'founder of Delta Force', '')), P('rh53_deck'), P('rh53_elev')],
 38: [P('rh53_nimitz', cap=('RH-53D helicopters', 'leave USS Nimitz', '24 April 1980')), P('rh53_fly')],
 39: [P('rh53_six'), P('tabas2'), F('ds_army', 600)],
 40: [P('nimitz_brief'), P('desert1_wrecks', cap=('Desert One', 'the Iranian desert', '25 April 1980')), P('tabas')],
 41: [P('rh53b'), F('hostage', 155, 'PRESIDENT CARTER · 25 APRIL 1980')],
 42: [F('focusme', 1186), F('focusme', 848), F('focusme', 1073)],
 43: [F('hreport', 46, 'FREED HOSTAGE · 1981'), P('tickertape81', cap=('Welcome home', 'New York', 'January 1981')), P('royer81'), F('hreport', 449)],
 # --- Iran-Iraq war and the tanker war
 44: [P('saddam80', cap=('Saddam Hussein', 'President of Iraq', '1980')), F('navyhist', 746), F('focusme', 961)],
 45: [F('ds_op', 26), F('ds_op', 182), F('ds_op', 104)],
 46: [F('ds_op', 389), F('reagan87', 31), F('focusme', 1609)],
 47: [F('ds_army', 1454), F('ds_army', 1100)],
 48: [F('reagan87', 63, 'PRESIDENT RONALD REAGAN · 1987'), P('tanker_line', cap=('Reflagged Kuwaiti tankers', 'under US Navy escort', '1987')), F('navyhist', 611)],
 49: [F('navyhist', 511, 'USS SAMUEL B. ROBERTS · APRIL 1988'), P('sbr_hull'), P('sbr_sleep')],
 50: [P('sahand1', cap=('Iranian frigate Sahand', 'burning after US air attack', '18 April 1988')), P('sassan1'), P('pm_a6')],
 51: [P('vinc1', cap=('USS Vincennes', 'guided missile cruiser', '')), F('navyhist', 574), F('navyhist', 595)],
 52: [F('navyhist', 553), F('persia40', 615), F('persia40', 644)],
 53: [F('ds_flir', 269), F('ds_flir', 303), F('ds_flir', 337)],
 # --- 1991-2003
 54: [F('ds_army', 300, 'KUWAIT · 1991'), F('bush91', 72, 'PRESIDENT GEORGE H. W. BUSH')],
 55: [P('cheney89', cap=('Dick Cheney', 'Secretary of Defense', '1989–1993')), P('cheney_powell92'), P('gulfwarroom')],
 56: [P('sotu02', cap=('"An axis of evil"', 'State of the Union', '29 January 2002')), F('bush03', 300), F('bush03', 600)],
 57: [P('mc02_myers', cap=('Millennium Challenge 2002', 'US Third Fleet', 'summer 2002')), P('mc02_ships')],
 58: [P('vanriper', cap=('Lt. Gen. Paul Van Riper', 'US Marine Corps (ret.)', '')), P('mc02_cic'), F('navyhist', 774)],
 59: [F('navyhist', 718), F('navyhist', 857), F('navyhist', 545)],
 60: [F('bush03a', 30, 'MARCH 2003'), F('oif2', 31), F('oif1', 50)],
 61: [P('mission_acc', cap=('"Mission Accomplished"', 'USS Abraham Lincoln', '1 May 2003')), P('mission_banner')],
 62: [P('shinseki97', cap=('Gen. Eric Shinseki', 'Army Chief of Staff', '1999–2003')), F('oif4', 50), F('oif4', 100)],
 63: [F('oif3', 26, 'IRAQ'), F('oif1', 67)],
 64: [F('oif1', 100), F('oif4', 150), F('oif3', 63)],
 65: [P('ied_baghdad05'), P('ied_eod05'), F('oif1', 117)],
 66: [P('powell90', cap=('Colin Powell', '', '')), P('iraq_child03')],
 67: [F('oif3', 74), P('iraq_wave03')],
 68: [F('pgc2622', 86), F('maag_iran', 228)],
 # --- 2009-2025
 69: [F('focusme', 1525), F('focusme', 1540)],
 70: [P('kharg18', cap=('Kharg Island oil terminal', '', '2018')), F('focusme', 1580), F('me62', 36)],
 71: [P('jcpoa_vienna', cap=('The nuclear deal', 'Vienna', '14 July 2015')), P('obama_deal15')],
 72: [P('trump25', cap=('President Donald Trump', '', '')), F('maag_iran', 1180)],
 73: [P('prot09b', cap=('Tehran', 'election protests', 'June 2009')), P('prot09c')],
 74: [P('mahsa_square', cap=('"Woman, Life, Freedom"', 'in memory of Mahsa Amini', '2022')), P('mahsa_grave'), P('iran_solid22')],
 75: [F('ef_fighters', 2), F('ef_f18f', 4)],
 76: [P('trump20'), F('ef_linc4', 8), F('ef_fordops', 3)],
 77: [P('soleimani', cap=('Gen. Qasem Soleimani', 'commander, Quds Force', '1957–2020')), F('ef_st5', 8)],
 78: [P('sol_teh01', cap=("Soleimani's funeral", 'Tehran', 'January 2020')), P('sol_teh03'), P('sol_teh05')],
 79: [P('asad20', cap=('Al Asad Air Base', 'Iraq', 'January 2020')), P('asad20b')],
 80: [P('ps752_1', cap=('Flight PS752', 'near Tehran', '8 January 2020')), P('ps752_5'), P('soleimani_funeral')],
 81: [P('tehran25', cap=('Tehran', 'the twelve-day war', 'June 2025')), P('narmak25')],
 82: [P('sitroom25', cap=('The Situation Room', 'White House', 'June 2025')), F('ef_b2', 38)],
 83: [F('ef_comp3', 0), F('ef_st2', 13), F('ef_st13', 3)],
 84: [F('ef_ciws', 0), F('ef_hudner', 2), F('ef_kc135', 12)],
 # --- 2026
 85: [F('ef_ford', 0, 'THE BUILD-UP · 2026'), F('ef_lincoln_n', 9), F('ef_kc2', 14)],
 86: [F('ef_linc4', 0), F('ef_linc3', 8), F('ef_linc4', 15)],
 87: [F('ef_launch1', 28, '28 FEBRUARY 2026'), F('ef_tlam', 2)],
 88: [P('trump_bibi', cap=('Donald Trump and Benjamin Netanyahu', '', '')), F('ef_comp2', 7), F('ef_st1', 8)],
 89: [P('khamenei', cap=('Ali Khamenei', 'Supreme Leader', '1989–2026')), P('mojtaba', cap=('Mojtaba Khamenei', 'new Supreme Leader', 'March 2026'))],
 90: [P('enghelab26', cap=('Tehran', 'near Enghelab Square', '2026')), F('ef_st13', 13), F('ef_st6', 18)],
 # 91: map m2
 92: [F('ef_tankers', 12), F('ef_5tank', 34)],
 93: [F('ef_army', 3), F('ef_army', 19), F('ef_milius', 7)],
 94: [P('trump_rescue1'), F('ef_blockade2', 2)],
 95: [F('ef_marines', 14, '11TH MARINE EXPEDITIONARY UNIT'), F('ef_boarding', 4)],
 96: [P('kharg18b'), F('ef_kharg', 4, 'KHARG ISLAND · 2026')],
 97: [F('ef_kharg', 20), F('ef_kharg', 40), F('ef_boarding', 21)],
 98: [F('ef_bulkeley', 5), F('ef_ciws', 10), F('ef_hudner', 14)],
 99: [F('ef_fighters', 23), F('ef_kc135', 28), F('ef_usaf', 2)],
 100: [P('trump_rescue2', cap=('President Trump', 'on the rescue of the airmen', '6 April 2026')), F('ef_blockade', 17), F('ef_boarding', 11)],
 101: [F('ef_st4', 2), F('ef_milius2', 18), P('trump_rescue3')],
 102: [P('shinseki2', cap=('Eric Shinseki', '', '')), F('oif1', 126), F('oif4', 175)],
 103: [F('ef_b1a', 0), F('ef_b1b', 36), F('ef_usafsup', 10)],
 104: [F('ef_milius', 34), F('ef_mahan', 42), F('ef_linc3', 15)],
 105: [P('vance26', cap=('JD Vance', 'Vice President', '')), F('ef_kc2', 26)],
 106: [F('ef_blockade', 9, 'THE BLOCKADE · 13 APRIL 2026'), F('ef_blockade', 25)],
 107: [F('ef_dis4', 0), F('ef_dis2', 13), F('ef_disable', 0)],
 108: [F('ef_dis5', 10), F('ef_milius', 19), F('ef_blockade2', 12)],
 109: [F('ef_dhow', 15, 'JULY 2026'), F('ef_st3', 15)],
 110: [F('ef_himars', 0), F('ef_st6', 25)],
 111: [F('ef_lincoln', 39), P('gonzales', cap=('Pvt. Isabella Gonzales', 'US Army', 'aged 19')), P('dover_march26')],
 112: [P('minab26'), P('azadi26'), F('ef_st13', 20)],
 113: [F('ef_dis3', 10), F('ef_dhow', 5)],
 114: [F('ef_f18f', 15), F('ef_linc3', 0)],
 115: [P('capitol_bush'), F('ef_sailors', 0)],
 116: [F('ef_dis6', 0, 'DECEMBER 2026'), F('ef_mine', 0)],
 # --- the answer
 117: [F('ef_launch2', 4), F('ef_kharg', 48)],
 118: [F('persia40', 226), F('fdriran', 96), F('ef_seadrone', 0)],
 119: [P('sol_ahwaz'), F('ef_prec', 15)],
 120: [F('ef_tankers', 26), F('ef_kylo', 0), F('ef_dis5', 0)],
 121: [F('ef_b52', 20), F('ef_blockade', 33)],
 122: [P('rh53c'), F('oif2', 46), F('oif3', 84)],
 123: [F('kab1', 77, 'KABUL · AUGUST 2021'), F('kab1', 98), F('kab4', 81)],
 124: [F('ef_iv', 3), F('ef_lincoln_n', 14), F('kab5', 18)],
 125: [F('kab5', 50), F('oif4', 75), F('kab6', 251)],
 126: [F('pgc1581', 494, 'IRAN · 1943'), F('pgc2622', 395), F('teh2643', 170)],
 127: [F('teh2624', 200), P('rh53a'), F('ef_st1', 15), F('maag_iran', 1500)],
 128: [F('hreport', 680), F('hostage', 1394), F('persia40', 703), F('maag_iran', 1600)],
 129: [F('maag_iran', 610), F('pgc2622', 120), F('persia40', 469)],
 130: [F('persia40', 674), F('persia40', 586), F('pgc2076', 456)],
 131: [F('pgc2076', 494), F('ef_tankers', 35), F('ef_lincoln', 0), F('pgc1581', 600), F('ef_8th', 3)],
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
json.dump(used, open('/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/ir_used.json', 'w'))

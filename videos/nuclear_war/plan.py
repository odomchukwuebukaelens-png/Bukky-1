"""Hand-picked, beat-by-beat visuals for "Why No World Power Can Ever Use Its Nuclear Weapons Again".
Real film first (NARA, DVIDS, Universal, Big Picture); photos for people/events with no film.
Every film range is used once (checked). Writes beats.json, footage_plan.json, photo_overrides.json, broll.json."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/nuclear_war')
GAP = float(os.environ.get('GAP', '1.6'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in ('media/photos/art.json',):
    J = json.load(open(f))
    for k, v in J.items():
        for c in (v if isinstance(v, list) else [v]):
            if isinstance(c, dict) and c.get('file'): META[c['file']] = c

SRC = {f[:-4]: f[:-4] for f in os.listdir('media/footage_src') if f.endswith('.mp4')}
CROP = {'mac51': 0.22, 'ssbn_pa': 0.13}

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

plan = {
 # --- cold open: Moscow, December 2026 (100% film for the first 3 minutes)
 0: [F('putin22', 60, 'DECEMBER 2026'), F('mayday58', 413.3), F('putin22', 500)],
 1: [F('mm3', 34, 'THE ARSENAL'), F('mm3b', 45)],
 2: [F('ssbn_pa', 36), F('korea50', 300), F('khesanh', 576)],
 # 3: title
 # --- 1945: Trinity, Hiroshima, Nagasaki
 4: [F('ivy', 25, 'NEW MEXICO · 16 JULY 1945'), F('ivy', 147), F('ivy', 170)],
 5: [F('trinity', 3.4), F('ivy', 400), F('ivy', 440)],
 6: [F('hiro_life', 345, 'HIROSHIMA · 6 AUGUST 1945'), F('hiro_life', 518)],
 7: [F('hiro_life', 600), F('hiro_life', 640), F('hiro_dmg', 63)],
 8: [F('japsurr', 357, 'THE FLASH'), F('japsurr', 371), F('ivy', 392)],
 9: [F('hiro_dmg', 225), F('hiro_dmg', 50), F('hiro_dmg', 40)],
 10: [F('castle_cr', 915), F('hiro_dmg', 440), F('hiro_dmg', 465)],
 11: [F('hiro_dmg', 147), F('hiro_dmg', 210)],
 12: [F('hiro_body', 71), F('hiro_med', 12), F('hiro_life', 300)],
 13: [F('truman45', 25, 'WASHINGTON'), F('truman45', 90), F('truman45', 130)],
 14: [F('hiro_body', 119), F('hiro_dmg', 319), F('naga_dmg', 286)],
 15: [F('naga_dmg', 330, 'NAGASAKI · 9 AUGUST 1945'), F('naga_dmg', 41), P('naga_cloud', cap=('The cloud over Nagasaki', 'seen from a B-29', '9 August 1945'))],
 16: [F('naga_dmg', 80), F('medcare', 213), F('medcare', 300)],
 17: [F('y1945', 404, 'THE END OF THE WAR'), F('japsurr', 494), F('japsurr', 576)],
 18: [F('shadows', 84.3, 'THE CAMERA'), F('shadows', 660), F('hiro_med', 130)],
 19: [F('medcare', 374), F('hiro_body', 310), F('medcare', 588)],
 20: [F('medcare', 508), F('hiro_life', 260), F('medcare', 535)],
 21: [F('hiro_park', 60), P('cranes'), F('hiro_park', 70)],
 22: [P('hersey', cap=('John Hersey', 'American journalist', '1914–1993')), F('hiro_life', 950), F('hiro_park', 85)],
 # --- the arms race begins
 23: [F('jap_films', 255, 'THE NEW WEAPON'), F('jap_films', 400)],
 24: [F('mayday58', 500), F('mayday58', 150), F('crossroads', 140)],
 25: [F('korea50', 139, 'KOREA · 1950'), F('korea50', 306)],
 26: [F('mac51', 40), F('mac51', 65)],
 27: [F('korea50', 208, 'THE ALLY'), F('korea50', 20), F('korea50', 230)],
 28: [F('korea50', 152), F('korea50', 172), F('korea50', 245)],
 29: [F('mac51', 150, 'APRIL 1951'), F('mac51', 200), F('korea50', 265)],
 30: [F('ivy', 425, 'THE SUPERBOMB'), F('ivy', 490), F('ivy', 512)],
 31: [F('castle', 315, '1 MARCH 1954'), F('castle', 1100), F('castle_cr', 966)],
 32: [P('lucky_dragon', cap=('Lucky Dragon No. 5', 'Japanese fishing boat', '1954')), F('castle_cr', 767), F('castle_cr', 716)],
 33: [P('lucky_crew', cap=('The crew of the Lucky Dragon', 'Aikichi Kuboyama among them', '1954')), F('castle', 420), P('tuna')],
 34: [F('naga_dmg', 700, 'THE PETITION'), F('hiro_life', 1000), F('jap_films', 18)],
 35: [F('duck', 23, 'DUCK AND COVER'), F('duck', 300), F('duck', 420)],
 36: [F('shelters', 17), F('shelters', 190), F('shelters', 300)],
 37: [F('ike55', 37, 'EISENHOWER'), F('ikepc59', 100), F('ikepc59', 300)],
 38: [F('ikepc59', 460), F('ikepc59', 720), F('ike55', 55)],
 39: [F('megaton61', 4, 'THE TSAR BOMB'), P('tsar', cap=('Tsar Bomba', 'Soviet hydrogen bomb', '30 October 1961')), F('castle', 893)],
 40: [F('sputnik57', 8, 'THE ROCKETS'), P('sputnik'), F('sputnik57', 18)],
 41: [F('khr60', 160), F('khr60', 325), F('mayday58', 915)],
 # --- Cuba, 1962
 42: [F('un62b', 140, 'OCTOBER 1962'), F('un62b', 152), P('u2cuba')],
 43: [F('un62a', 15, 'KENNEDY'), F('un62a', 62), F('un62a', 120)],
 44: [F('un62b', 62), F('cuba62', 90), F('cuba62', 330)],
 45: [F('cuba62', 300), P('b59', cap=('Soviet submarine B-59', 'forced to surface', '27 October 1962')), F('un62b', 70)],
 46: [P('arkhipov', cap=('Vasily Arkhipov', 'Soviet naval officer', '1926–1998')), F('jap_films', 108), F('jap_films', 90)],
 47: [F('cuba62', 337, 'BLACK SATURDAY'), P('cuba_u2b')],
 48: [P('jfk_khr'), F('un62b', 20)],
 49: [P('rfk', cap=('Robert Kennedy', 'US Attorney General', '1925–1968')), F('un62a', 47), P('dobrynin_jfk', cap=('Anatoly Dobrynin', 'Soviet ambassador', 'with President Kennedy'))],
 50: [F('crisis_eases', 9, '28 OCTOBER 1962'), F('un62b', 265), F('cuba62', 96)],
 51: [F('testban63', 14, 'THE HOTLINE'), F('testban63', 30)],
 # --- the temptation that never went away
 52: [F('khesanh', 288, 'VIETNAM · 1968'), F('khesanh', 216), F('khesanh', 648)],
 53: [F('khesanh', 1514), F('khesanh', 1080)],
 54: [P('ussuri', cap=('Damansky Island', 'Soviet–Chinese border', 'March 1969')), F('mayday58', 560), F('mayday58', 278.8)],
 55: [F('khr60', 100), P('nixon_mao', cap=('Richard Nixon and Mao Zedong', 'Beijing', 'February 1972'))],
 56: [F('mayday58', 925, 'THE PEAK'), F('trident', 125), F('mayday58', 1000)],
 # --- 1983: Petrov, Able Archer, The Day After
 57: [P('petrov', cap=('Stanislav Petrov', 'Soviet air defence officer', '1939–2017')), F('nmcc_ok', 220), F('nmcc_ok', 400)],
 58: [F('mwc', 38, '26 SEPTEMBER 1983'), F('nmcc_ok', 260), F('mwc', 245)],
 59: [F('mwc', 260), F('nmcc_ok', 300), F('mwc', 165)],
 60: [F('nmcc_ok', 360), F('nmcc_ok', 0), F('nmcc_ok', 36)],
 61: [P('petrov_stone'), F('mayday58', 360), F('mayday58', 601.2)],
 62: [F('mwc', 300, 'ABLE ARCHER'), P('pershing2', cap=('Pershing II missile', 'deployed in West Germany', '1983')), F('lcc', 14)],
 63: [F('shelters', 330, 'THE DAY AFTER'), F('shelters', 340), F('shelters', 380)],
 64: [F('summit87', 47), F('colonnade87', 15)],
 65: [F('geneva85', 73, 'GENEVA · NOVEMBER 1985'), F('geneva85', 110), F('geneva85', 150)],
 66: [P('chernobyl_iaea'), P('chernobyl_view'), F('geneva85', 439)],
 67: [F('reyk86', 10, 'REYKJAVIK · OCTOBER 1986'), F('reyk86', 36), F('reyk86', 73)],
 68: [F('inf87', 1100, 'THE TREATY'), F('inf87', 1150), F('inf87', 1230)],
 69: [P('inf_insp'), P('ss20', cap=('Soviet SS-20 missile', 'eliminated under the INF Treaty', '1988–1991')), F('ssbn_ky', 4.5)],
 # --- after the Cold War
 70: [F('lcc', 60, 'UKRAINE · 1994'), P('trilateral94', cap=('Clinton, Yeltsin and Kravchuk', 'Moscow', 'January 1994')), F('lcc', 100)],
 71: [P('balakliia'), F('kherson_tv', 3)],
 72: [P('chagai', cap=('Chagai Hills', 'Pakistan', 'test site, May 1998')), F('mm3', 11)],
 73: [P('kargil_town', cap=('Ladakh', 'Indian Kashmir', 'near the Line of Control')), P('kargil_mem')],
 74: [P('kargil_sold'), F('colonnade87', 30), P('sharif', cap=('Nawaz Sharif', 'Prime Minister of Pakistan', '1999')), F('colonnade87', 100)],
 75: [P('baisaran', cap=('Baisaran meadow', 'Pahalgam, Indian Kashmir', 'attacked April 2025')), F('smoke2', 0), F('smoke2', 26)],
 76: [F('smoke1', 70), F('khr60', 210)],
 # --- Ukraine 2022
 77: [F('putin22', 300, '24 FEBRUARY 2022'), F('putin22', 700), F('putin22', 900)],
 78: [F('putin22', 1100), P('iskander_launch'), F('putin22', 1300)],
 79: [P('izium', cap=('Izium', 'retaken by Ukraine', 'September 2022')), P('izyum_tanks'), P('vysokopillia')],
 80: [P('burns', cap=('William Burns', 'Director of the CIA', '2021–2025')), F('mwc', 400)],
 81: [F('putin22', 1450, 'BEIJING'), P('sco22', cap=('Putin with Asian leaders', 'Samarkand summit', 'September 2022')), F('khr60', 250), F('putin22', 1550)],
 82: [F('kherson_tv', 10, 'KHERSON'), F('kherson_tv', 40), P('kherson_flag')],
 # --- the answer
 83: [P('iskander', cap=('Iskander launcher', 'can carry nuclear warheads', 'Russia')), F('putin22', 1620), F('kherson_tv', 50)],
 84: [F('hiro_dmg', 377, 'REASON ONE: NOTHING TO WIN'), F('hiro_dmg', 480), F('naga_dmg', 420)],
 85: [F('smoke1', 0), F('smoke1', 40), F('smoke3', 30)],
 86: [F('ssbn_pa', 85, 'REASON TWO: THE REPLY'), F('trident', 12), F('trident', 58)],
 87: [P('reagan_nf', cap=('The nuclear football', 'follows the president', 'Venice, 1987')), F('lcc', 35), F('lcc', 140)],
 88: [F('mm3b', 55), F('mm3', 45), F('trident', 80)],
 89: [F('mwc', 8), F('mwc', 95), F('mwc', 285)],
 90: [F('smoke3', 60, 'REASON THREE: THE SMOKE'), P('sagan', cap=('Carl Sagan', 'astronomer', '1934–1996')), P('pyrocb')],
 91: [F('wheat', 0), F('tractor', 0), F('tractor', 14)],
 92: [F('foodbank', 11), F('foodbank2', 46), F('foodbank', 125)],
 93: [P('xi_putin23', cap=('Xi Jinping and Vladimir Putin', 'Moscow', 'March 2023')), F('khr60', 290), F('putin22', 1200)],
 94: [F('khr60', 280), F('crisis_eases', 25), F('khr60', 15)],
 95: [F('hiro_park', 9, 'REASON FIVE: THE MEMORY'), F('hiro_park', 100), F('hiro_park', 190)],
 96: [P('thurlow17', cap=('Setsuko Thurlow', 'Nobel Peace Prize, Oslo', '10 December 2017')), F('hiro_park', 120), P('hibakusha'), F('lanterns', 30)],
 97: [P('tanaka', cap=('Terumi Tanaka', 'Nihon Hidankyo', 'Nobel Peace Prize 2024')), P('tanaka_nobel'), F('lanterns', 45)],
 98: [F('obama_hiro', 17, 'HIROSHIMA · MAY 2016'), F('obama_hiro', 30), F('obama_hiro', 66)],
 99: [F('hiro_survivor', 13.5), F('hiro_park', 45), F('obama_hiro', 88)],
 100: [F('lcc', 120), F('nmcc_ok', 190), F('lcc', 150)],
 # --- close
 101: [P('newstart10', cap=('New START', 'signed in Prague, 2010', 'expired 5 February 2026')), F('ssbn_ky', 10), F('mm3b', 62)],
 102: [F('mm3', 80, '85 SECONDS'), F('putin22', 1000), F('mwc', 345)],
 103: [F('lcc', 42), F('lcc', 85)],
 104: [F('lanterns', 105), F('hiro_park', 206)],
 105: [F('lanterns', 150, 'THE LIGHT'), F('lanterns', 180), F('lanterns', 215)],
 106: [F('lanterns', 240), F('lanterns', 270), F('lanterns', 335)],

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
json.dump(used, open('/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/nu_used.json', 'w'))

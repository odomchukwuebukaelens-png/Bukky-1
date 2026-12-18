"""Hand-picked, beat-by-beat visuals for "Real Reason North Korea Hasn't Invaded South Korea".
Real film first (NARA, DVIDS, Universal, Big Picture); photos for people/events with no film.
Every film range is used once (checked). Writes beats.json, footage_plan.json, photo_overrides.json, broll.json."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/nkorea_war')
GAP = float(os.environ.get('GAP', '1.6'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in ('media/photos/art.json',):
    J = json.load(open(f))
    for k, v in J.items():
        for c in (v if isinstance(v, list) else [v]):
            if isinstance(c, dict) and c.get('file'): META[c['file']] = c

SRC = {f[:-4]: f[:-4] for f in os.listdir('media/footage_src') if f.endswith('.mp4')}
CROP = {'barrett25': 0.25, 'dmz_mission': 0.15, 'korea69': 0.2, 'unha3': 0.13, 'yoon_voa': 0.13}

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
 # --- cold open: the DMZ mines, September 2026 (100% film)
 0: [F('dmz_mission', 17, '21 SEPTEMBER 2026'), F('cjfe', 5), F('nightmare', 6)],
 1: [F('cjfe', 14, 'THE MINES'), F('cjfe', 55), F('dmz_mission', 40)],
 2: [F('kisquare', 0, 'PYONGYANG · FEBRUARY 2026'), F('dprk_veh', 2), F('kisquare', 10), F('parade_nk', 12)],
 4: [F('korea_war2', 25, 'THE FIRST TIME'), F('seoul_ret', 29), F('nkcombat', 52)],
 # --- 1945–1950: the division and the invasion
 5: [F('nkcombat', 104, 'KIM IL SUNG'), F('sn48', 580), F('seoul45', 60)],
 6: [F('occ45k', 30, 'AUGUST 1945'), F('occ45k', 300), F('seoul45', 120)],
 7: [F('yalta', 197, 'MOSCOW · 1950'), F('nkcombat', 130), F('nkcombat', 160)],
 8: [F('nkcombat', 234, '25 JUNE 1950'), F('nkcombat', 26), F('nkcombat', 338)],
 9: [F('macarthur', 321, 'SEOUL · 28 JUNE 1950'), F('macarthur', 430), F('seoul_ret', 120)],
 10: [F('tfsmith', 39, 'THE WORLD ARRIVES'), F('inchon', 60), F('korea_war2', 100)],
 11: [F('tfsmith', 120, 'OSAN · 5 JULY 1950'), F('korea_war2', 330), F('seoul_ret', 250)],
 12: [F('naktong', 20, 'THE PUSAN PERIMETER'), F('naktong', 120), F('naktong', 255)],
 13: [F('inchon', 305, 'INCHON · 15 SEPTEMBER 1950'), F('inchon_b', 40), F('seoul50', 30)],
 14: [F('naktong', 330, 'TO THE YALU'), F('korea_war2', 160), F('dandong', 30)],
 15: [F('dandong', 150, 'OCTOBER 1950'), F('chosin', 40), F('hungstory', 570)],
 16: [F('chosin2', 175, 'THE CHOSIN RESERVOIR'), F('hungstory', 100), F('chosin', 200)],
 17: [F('hungnam1', 272, 'HUNGNAM · DECEMBER 1950'), F('chosin2', 405), P('meredith', cap=('SS Meredith Victory', 'Hungnam', 'December 1950'))],
 18: [P('meredith_ref'), F('hungnam1', 490), P('hungnam_ref'), P('moon', cap=('Moon Jae-in', 'President of South Korea', '2017–2022'))],
 19: [F('rok51', 27, 'THE STALEMATE'), F('macarthur', 480), F('korea_war2', 289)],
 20: [F('armistice64', 6, '27 JULY 1953'), P('kis_sign', cap=('Kim Il Sung', 'signs the armistice', '1953')), F('mac_pmj', 20)],
 21: [P('kis50', cap=('Kim Il Sung', 'Leader of North Korea', '1948–1994')), F('nkcombat', 494), F('chosin2', 320)],
 # --- the fortress and the DMZ
 22: [F('pymetro', 15, 'THE FORTRESS STATE'), F('df_school', 1), F('kisquare', 30), P('statues')],
 23: [F('korea69', 120, 'THE DMZ'), P('dmz_goseong'), F('cjfe', 80)],
 24: [P('kijong', cap=('Kijong-dong', 'North Korea', 'seen from the South')), P('kijong_flag'), F('nk_soldier', 68), P('kijong5')],
 25: [F('jsa_media', 12, 'PANMUNJOM'), F('nk_soldier', 25), F('nk_soldier', 10)],
 # 26: map m1
 # --- the second try: 1968–1978
 27: [F('pmj68', 65, 'THE SECOND TRY'), F('korea69', 38), F('pmj68', 262)],
 28: [P('park', cap=('Park Chung-hee', 'President of South Korea', '1963–1979')), F('pmj68', 165, '21 JANUARY 1968'), P('bhr')],
 29: [F('korea69', 156, 'THE WOODCUTTERS'), F('korea69', 96)],
 30: [P('jahamun', cap=('Jahamun checkpoint', 'Seoul', '800 metres from the Blue House')), F('korea69', 180)],
 31: [P('ksj', cap=('Kim Shin-jo', 'the only commando taken alive', '1968')), P('ksj_arms')],
 32: [P('pueblo_cap', cap=('USS Pueblo', 'seized off North Korea', '23 January 1968')), P('pueblo_pyo'), F('pueblo', 253)],
 33: [F('axe_mem', 15, '18 AUGUST 1976'), P('axe76'), P('axe_axe')],
 34: [P('axe_tree', cap=('Operation Paul Bunyan', 'Panmunjom', '21 August 1976')), F('rokaf_show', 40), P('axe_tree2')],
 35: [F('barrett25', 7, 'A LESSON IN NERVE'), F('reagan_dmz', 1071), F('nk_soldier', 85)],
 36: [F('dmz_mission', 26, 'THE TUNNELS'), P('tunnel4e'), F('korea69', 134)],
 37: [P('tunnel4'), F('cjfe', 64), F('jsa_media', 66)],
 # --- 1975–1988: terror, and the South pulls ahead
 38: [P('saigon75', cap=('Saigon', 'South Vietnam', 'April 1975')), P('fw_refugees'), P('tank843')],
 39: [P('nixon_mao', cap=('Mao Zedong', 'Beijing', '1970s')), P('kis_port'), F('korea69', 145)],
 40: [P('chun', cap=('Chun Doo-hwan', 'President of South Korea', '1980–1988')), P('dmz_sentry')],
 41: [P('khh', cap=('Kim Hyon-hui', 'North Korean agent', 'arrested 1987')), P('kal707'), P('kal_plane')],
 42: [P('oly_torch', cap=('Seoul Olympics', '', '1988')), P('oly_fire')],
 43: [F('maersk', 10, 'THE MIRACLE'), F('seoul_broll', 230), F('maersk', 80)],
 44: [P('night_iss', cap=('The Korean peninsula at night', 'seen from space', '2024')), P('night24')],
 # --- 1991–1994: collapse, famine, the bomb
 45: [F('pystreet1', 0, '1991'), F('pyheli5', 2), F('pydrive', 5)],
 46: [P('kji', cap=('Kim Jong Il', 'Leader of North Korea', '1994–2011')), F('pyheli1', 2)],
 47: [P('cows', cap=('Food aid for North Korea', '', '1990s')), F('pydrive', 15), F('pystreet2', 0)],
 48: [F('df_pyst', 1, 'THE MARKETS'), F('pymetro', 120), F('pyheli1', 8)],
 49: [P('yongbyon', cap=('Yongbyon nuclear reactor', 'North Korea', '')), P('yongbyon2'), F('unha3', 0)],
 50: [F('pmj68', 400, 'A SEA OF FIRE'), F('seoul63', 10), F('ktrans18', 405)],
 51: [F('parade_nk', 0, 'THE GUNS'), F('par13c', 0), F('cjfe', 33), F('dprk_veh', 25)],
 52: [P('carter', cap=('Jimmy Carter', 'flew to Pyongyang', 'June 1994')), F('usfk_sim', 25), F('humph_aerial', 2)],
 53: [F('seoul_broll', 150, 'HOSTAGES'), F('ktrans18', 250), F('ktrans18', 285)],
 # --- 2000–2017: sunshine and storms
 54: [P('kdj', cap=('Kim Dae-jung', 'President of South Korea', '1998–2003')), P('june15'), F('df_pyst', 8)],
 55: [F('chosin2', 450, 'THE FAMILIES'), F('warmuseum', 52), F('chosin2', 530)],
 56: [P('kaesong_fm', cap=('Kaesong Industrial Region', 'North Korea', '2004–2016')), P('kaesong_c'), P('summit_sq')],
 57: [F('df_kaesong', 0, '16 JUNE 2020'), F('pystreet1', 8), F('pyheli5', 22)],
 58: [F('unha3', 168, '9 OCTOBER 2006'), F('df_kids', 3), F('pyheli5', 8)],
 59: [P('cheonan_ship', cap=('ROKS Cheonan', 'raised from the sea', 'April 2010')), P('cheonan_torp'), F('rokaf_show', 300)],
 60: [P('yp_fire', cap=('Yeonpyeong Island', 'under North Korean fire', '23 November 2010')), P('yp_dmg'), P('yp_k9')],
 61: [F('vostochny', 14, 'THE YOUNG LEADER'), P('tk19b'), F('vostochny', 42)],
 62: [F('cjfe', 22, 'AUGUST 2015'), F('jsa2000', 20), F('barrett25', 14)],
 63: [F('jsa_media', 30, '13 NOVEMBER 2017'), F('df_dmz', 2), F('nk_soldier', 40)],
 64: [F('e3b', 10, 'THE SURGEON'), F('e3b', 30), F('e3b', 48)],
 65: [F('nk_soldier', 77, 'A HUNGRY ARMY'), F('df_dmz', 12), P('parade25')],
 66: [P('defect_map', cap=('North Korean defectors', 'the routes out', '')), F('dandong', 230), F('ktrans18', 330)],
 67: [F('show17', 2, 'FIRE AND FURY · 2017'), F('rokaf_show', 120), F('mlrs', 13)],
 # --- 2018–2019: hope
 68: [F('summit18v', 80, '27 APRIL 2018'), F('summit18v', 107), P('summit18c'), F('summit18v', 200)],
 69: [F('tk_sg', 30, 'SINGAPORE · JUNE 2018'), F('tk_hanoi', 10), F('tk_dmz', 4)],
 # --- 2023–2026: two hostile states
 70: [P('kju_putin23', cap=('Kim Jong Un', 'Leader of North Korea', 'since 2011')), F('kisquare', 40), F('pyheli1', 16)],
 71: [F('seoul_broll', 255, 'THE SHELTERS'), F('ktrans18', 300), F('seoul63', 30)],
 72: [P('arch', cap=('Arch of Reunification', 'Pyongyang', 'demolished January 2024')), P('arch09'), P('arch2')],
 73: [F('dmz_mission', 51, '15 OCTOBER 2024'), F('cjfe', 40), F('nightmare', 18)],
 74: [F('seoul63', 0, 'THE BALLOONS'), F('jsa_media', 90), F('nk_soldier', 50)],
 75: [P('yoon', cap=('Yoon Suk Yeol', 'President of South Korea', '2022–2025')), P('ml_troops'), P('ml_soldiers')],
 76: [F('vostochny', 8, 'A NEW FRIEND'), P('putin24a', cap=('Vladimir Putin and Kim Jong Un', 'Pyongyang', '19 June 2024')), F('vostochny', 60), P('putin24c')],
 77: [P('shoigu'), F('vostochny', 100), P('kju_putin24')],
 78: [P('pow1', cap=('North Korean prisoner', 'captured in Kursk', 'January 2025')), F('vostochny', 140), P('pow2')],
 79: [F('parade_nk', 6, 'THE HEIR'), P('kju_china25'), F('par13c', 6)],
 80: [P('lee', cap=('Lee Jae-myung', 'President of South Korea', 'since June 2025')), P('lee_inaug'), F('seoul_broll', 51)],
 81: [F('vostochny', 83, 'THE NINTH CONGRESS'), F('kisquare', 20)],
 82: [F('jsa2000', 40, 'OCTOBER 2026'), P('kyj', cap=('Kim Yo Jong', "Kim Jong Un's sister", '')), F('jsa_media', 52)],
 83: [F('tk_dmz', 16, 'WAITING FOR A CALL'), P('lee_trump'), F('tk_hanoi', 40)],
 # --- the five reasons
 84: [F('armistice64', 30, 'WHY NOT?'), F('korea69', 170)],
 85: [F('humph_aerial', 20, 'REASON ONE: THE TRIPWIRE'), F('airassault', 150), F('apache', 20), F('humph_aerial', 30, 'CAMP HUMPHREYS'), F('humph_gate', 2), F('humph_aerial', 37)],
 86: [F('dandong', 96, 'REASON TWO: CHINA'), F('dandong', 200), F('dandong', 280)],
 87: [F('rok_armor', 10, 'REASON THREE: THE SOUTH'), F('k9', 22), F('adex', 110), F('maersk', 115), F('rok_armor', 27, 'MADE IN KOREA'), F('k9', 32), F('k9', 43)],
 88: [F('rok_live', 15, 'THE ODDS'), F('ktrans18', 495), F('rok_armor', 60)],
 89: [P('kju_putin19'), F('vostochny', 180, 'REASON FOUR: SURVIVAL')],
 90: [F('unha3', 44, 'A SHIELD, NOT A SWORD'), F('vostochny', 165), F('pyheli5', 15), F('pyheli1', 24)],
 91: [F('df_school', 6, 'REASON FIVE: THE PEOPLE'), F('df_kids', 20), F('pymetro', 60), F('pymetro', 100)],
 92: [F('korea69', 108, 'WHAT THEY WOULD SEE'), F('seoul_broll', 330), P('coex')],
 # --- ending
 93: [F('jsa_media', 85, 'PANMUNJOM TODAY'), F('barrett25', 21), F('nk_soldier', 2)],
 94: [F('chosin2', 500, 'THE BILL'), F('hungstory', 350), F('rok51', 470)],
 95: [P('ksj_check'), F('seoul_broll', 360), F('jsa_media', 40), F('cjfe', 86)],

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
json.dump(used, open('/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/nk_used.json', 'w'))

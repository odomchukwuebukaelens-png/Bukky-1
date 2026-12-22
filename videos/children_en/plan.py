"""Hand-picked, beat-by-beat visuals for "What Happened to the Jewish Children After the Holocaust".
Real film first (NARA, DVIDS, Universal, Big Picture); photos for people/events with no film.
Every film range is used once (checked). Writes beats.json, footage_plan.json, photo_overrides.json, broll.json."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/children_en')
GAP = float(os.environ.get('GAP', '1.6'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in [p for p in ('media/photos/art.json', 'media/photos/kr.json', 'media/photos/dv.json', 'media/photos/nara.json') if os.path.exists(p)]:
    J = json.load(open(f))
    for k, v in J.items():
        for c in (v if isinstance(v, list) else [v]):
            if isinstance(c, dict) and c.get('file'): META[c['file']] = c

SRC = {f[:-4]: f[:-4] for f in os.listdir('media/footage_src') if f.endswith('.mp4')}
CROP = {}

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
PHOTO = json.load(open('photo_keys.json')) if os.path.exists('photo_keys.json') else {}
def PH(key, cap=None):
    if key not in PHOTO: return {'missing': 'PHOTO ' + key}
    return P(PHOTO[key], cap=cap)

# verified content pools (source, start, end) from contact sheets; each range is one camera take.
# The allocator rotates through the takes of a pool so consecutive shots differ.
POOLS = {
 # Buchenwald, April 1945 (Signal Corps 111-ADC-4135): prisoners, many of them young, after liberation
 'buch': [('buch4135', 13, 78), ('buch4135', 89, 130), ('buch4135', 137, 190), ('buch4135', 201, 250), ('buch4135', 257, 310),
          ('buch4135', 321, 362), ('buch4135', 373, 422), ('buch4135', 429, 462), ('buch4135', 509, 586), ('buch4135', 593, 666)],
 'buch_memorial': [('buch4135', 473, 494)],
 # Orphans of Buchenwald, June 1945 (111-ADC-4812)
 'orph_crowd': [('orph45', 9, 38), ('orph45', 39, 70), ('orph45', 205, 236), ('orph45', 237, 268)],
 'orph_truck': [('orph45', 72, 79.5)],
 'orph_train': [('orph45', 81, 120), ('orph45', 121, 150), ('orph45', 151, 183)],
 # freed Jewish prisoners beside a train, April 1945 (111-ADC-9721)
 'freed_train': [('freedjews45', 9, 47), ('freedjews45', 60, 112), ('freedjews45', 189, 207)],
 # first Jewish service at Dachau, May 1945 (111-ADC-4613)
 'service_crowd': [('dachausvc45', 28, 128)],
 'chaplain': [('dachausvc45', 149, 200), ('dachausvc45', 201, 256)],
 # UNRRA camp at Wetzlar, 1945 (111-ADC-4811)
 'unrra_kids': [('unrra45', 73, 90), ('unrra45', 129, 156), ('unrra45', 157, 176), ('unrra45', 185, 216), ('unrra45', 221, 233)],
 'unrra_staff': [('unrra45', 93, 116)],
 'unrra_kitchen': [('unrra45', 289, 337)],
 'unrra_class': [('unrra45', 377, 391)],
 'unrra_kidcrowd': [('unrra45', 425, 444)],
 'unrra_bunks': [('unrra45', 400, 421)],
 'unrra_beds': [('unrra45', 449, 477)],
 # Jewish displaced persons on the move, 1946 (111-ADC-9924)
 'dp_food': [('dpstory46', 21, 66), ('dpstory46', 67, 121)],
 'dp_station': [('dpstory46', 125, 176)],
 'dp_trek': [('dpstory46', 201, 255)],
 'dp_young': [('dpstory46', 257, 305)],
 'dp_train': [('dpstory46', 325, 358)],
 'dp_faces': [('dpstory46', 361, 419)],
 'dp_walk': [('dpstory46', 425, 477)],
 # Seeds of Destiny (US War Department, 1946): only the non-graphic ranges
 'seeds_ruins': [('seeds46', 40, 47), ('seeds46', 80, 104)],
 'seeds_orphanage': [('seeds46', 105, 124), ('seeds46', 140, 160), ('seeds46', 180, 200)],
 'seeds_boy': [('seeds46', 216, 223)],
 'seeds_kids': [('seeds46', 584, 591)],
 'seeds_aid': [('seeds46', 808, 841)],
 'seeds_register': [('seeds46', 843, 858)],
 'seeds_workshop': [('seeds46', 860, 881)],
 'seeds_eat': [('seeds46', 913, 921), ('seeds46', 1007, 1021)],
 'seeds_smile': [('seeds46', 1080, 1112)],
 # children in a home, Heidelberg 1948 (111-ADC-7203)
 'home_stairs': [('dpkids48', 20, 44)],
 'home_meal': [('dpkids48', 56, 76)],
 'home_read': [('dpkids48', 84, 112), ('dpkids48', 120, 132)],
 'home_piano': [('dpkids48', 136, 156)],
 'home_cards': [('dpkids48', 160, 198), ('dpkids48', 199, 236)],
 'home_house': [('dpkids48', 240, 300)],
 'home_pool': [('dpkids48', 376, 440)],
 'home_garden': [('dpkids48', 444, 484)],
 'home_girls': [('dpkids48', 488, 500)],
 # refugee children, 1945 (111-ADC-3289)
 'ref_kids': [('refkids45', 213, 262), ('refkids45', 263, 291)],
 'ref_soup': [('refkids45', 305, 331)],
 # children's party in a DP camp (CS-4646): table scenes only, no Santa, no tree
 'party_girls': [('dpparty45', 157, 186), ('dpparty45', 187, 239), ('dpparty45', 240, 270), ('dpparty45', 271, 297)],
 'party_soldier': [('dpparty45', 301, 362)],
 'party_band': [('dpparty45', 401, 433)],
 'party_out': [('dpparty45', 569, 600), ('dpparty45', 633, 696)],
 # Prague, May 1945 (111-ADC-4514)
 'prague': [('benes4514', 13, 62), ('benes4514', 63, 110), ('benes4514', 161, 230), ('benes4514', 233, 330)],
 # RAF heavy bombers (United News 1942 / 1943)
 'raf_crew': [('raf_ARC-38919', 441, 454.5)],
 'raf_dusk': [('raf_ARC-38919', 456, 467.5)],
 'raf_takeoff': [('raf_ARC-38919', 477, 491)],
 'raf_formation': [('raf_ARC-38919', 363, 386)],
 'raf_night': [('raf_ARC-38952', 33, 57)],
 # Palestine, June 1946 (Universal / ARC-31482) and Israel 1957
 'haifa_ship': [('ARC-31482', 309, 331)],
 'pal_crowd': [('ARC-31482', 336, 349)],
 'israel_crowd': [('telaviv57', 12, 31)],
}
exec(open('plan_pools_eng.py').read()) if os.path.exists('plan_pools_eng.py') else None
def X(pool, tag=None): return {'pool': pool, **({'tag': tag} if tag else {})}

_beats = {b['id']: b for b in json.load(open('beats_orig.json'))}
def _dur(i):
    f = f'audio/beats/beat_{i:03d}.mp3'
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f])) + GAP

def S(i, *items):
    """items: pool names (str), (pool, tag) tuples or photo dicts. Cycled to about one shot every 5.6 s."""
    n = max(1, round(_dur(i) / 5.6))
    its = [X(x) if isinstance(x, str) else (X(*x) if isinstance(x, tuple) else x) for x in items]
    if len(its) >= n: return its
    out = list(its)
    k = 0
    while len(out) < n:
        x = its[k % len(its)]
        if 'pool' in x: out.append({'pool': x['pool']})
        k += 1
    return out

B = 'BUCHENWALD · APRIL 1945'
plan = {
 0: S(0, 'raf_dusk', 'raf_takeoff'),
 1: S(1, 'raf_crew', 'orph_truck'),
 2: S(2, 'orph_crowd', 'seeds_boy'),
 3: S(3, 'seeds_orphanage', 'orph_crowd', 'unrra_kidcrowd'),
 4: S(4, 'seeds_ruins', 'freed_train', 'seeds_kids', 'unrra_kids'),
 5: S(5, 'orph_train', 'haifa_ship', 'raf_formation'),
 6: S(6, ('buch', B), 'buch', 'buch'),
 7: S(7, 'buch', 'buch'),
 8: S(8, 'orph_crowd', 'buch', 'orph_crowd', 'buch'),
 9: S(9, 'buch', 'orph_crowd', 'buch'),
 10: S(10, 'freed_train', 'freed_train', 'freed_train'),
 11: S(11, 'buch', 'buch_memorial'),
 12: S(12, 'buch', 'buch'),
 13: S(13, 'buch', 'orph_crowd'),
 14: S(14, 'buch', 'buch'),
 15: S(15, ('chaplain', 'DACHAU · MAY 1945'), 'service_crowd'),
 16: S(16, 'chaplain', 'service_crowd'),
 17: S(17, PH('buchenwald_boys', cap=('Child survivors of Buchenwald', 'photographed by the US Army', '1945')), 'orph_crowd'),
 18: S(18, 'seeds_ruins', 'unrra_kids', 'orph_crowd', 'buch'),
 19: S(19, 'orph_crowd', 'seeds_orphanage', 'buch'),
 20: S(20, 'orph_crowd', 'unrra_kids', 'buch'),
 21: S(21, 'unrra_staff', 'seeds_aid'),
 22: S(22, 'dp_food', 'unrra_beds'),
 23: S(23, 'dp_trek', 'dp_station'),
 24: S(24, ('orph_train', 'BUCHENWALD · JUNE 1945'), 'orph_train', 'orph_train'),
 25: S(25, 'orph_train', 'orph_crowd'),
 26: S(26, 'dp_train', 'orph_crowd'),
 27: S(27, 'unrra_beds', 'home_house'),
 28: S(28, 'orph_crowd', 'dp_young'),
 29: S(29, 'unrra_kitchen', 'dp_food', 'unrra_kitchen'),
 30: S(30, 'dp_faces', 'buch'),
 31: S(31, PH('wiesel_bunks', cap=('Buchenwald, 16 April 1945', 'Elie Wiesel, 16, is among the prisoners in the bunks', 'US Army photograph')), 'dp_faces', 'orph_crowd'),
 32: S(32, 'seeds_aid', 'dp_young'),
 33: S(33, 'dp_trek', 'dp_station', 'dp_young'),
 34: S(34, 'dp_train', 'haifa_ship'),
 35: S(35, 'haifa_ship', PH('haifa', cap=('Haifa and its harbour', 'seen from Mount Carmel', 'Library of Congress')), 'pal_crowd'),
 36: S(36, 'seeds_orphanage', 'home_house'),
 37: S(37, 'home_read', 'home_read'),
 38: S(38, 'seeds_workshop', 'unrra_class', 'dp_station'),
 39: S(39, 'eng_london', 'eng_london'),
 40: S(40, 'eng_london', 'eng_kids', 'eng_street', 'eng_kids', 'eng_village'),
 41: S(41, 'seeds_aid', 'eng_street', 'eng_london'),
 42: S(42, 'eng_london', 'eng_village', 'eng_london', 'eng_country'),
 43: S(43, 'seeds_aid', 'ref_kids'),
 44: S(44, 'seeds_orphanage', 'buch', 'dp_walk'),
 45: S(45, 'freed_train', 'buch'),
 46: S(46, PH('theresienstadt_kids', cap=('Children released from Theresienstadt', 'after reaching Switzerland', 'February 1945')), 'unrra_kids'),
 47: S(47, 'dp_young', 'unrra_kids'),
 48: S(48, 'dp_faces', 'freed_train'),
 49: S(49, 'orph_crowd', 'buch', 'dp_young'),
 50: S(50, 'dp_faces', 'orph_crowd'),
 51: S(51, 'buch', 'orph_crowd', 'dp_young'),
 52: S(52, 'unrra_staff', 'ref_kids', 'unrra_kids'),
 53: S(53, 'orph_train', ('prague', 'PRAGUE · 1945')),
 54: S(54, 'unrra_staff', 'unrra_kids'),
 55: S(55, 'raf_formation', 'raf_night'),
 56: S(56, 'raf_night', 'raf_crew', 'raf_formation'),
 57: S(57, 'raf_night', 'raf_takeoff'),
 58: S(58, 'dp_young', 'dp_train', 'dp_faces'),
 59: S(59, 'seeds_aid', 'party_soldier', 'unrra_kids'),
 60: S(60, 'raf_night', 'eng_country', 'eng_village'),
 61: S(61, 'eng_lake', 'eng_country', 'eng_lake'),
 62: S(62, 'home_house', 'party_girls', 'home_garden'),
 63: S(63, 'party_girls', PH('bread', cap=('Bread for young survivors', 'Bindermichl camp, Linz, Austria', 'after the war')), 'seeds_eat'),
 64: S(64, 'home_stairs', 'unrra_kitchen'),
 65: S(65, 'home_cards', 'home_garden'),
 66: S(66, PH('dp_class', cap=('A class for young survivors', 'Schauenstein camp, Germany', 'after the war')), 'unrra_class', 'home_read'),
 67: S(67, 'home_pool', 'olymp_row', 'eng_bike'),
 68: S(68, 'party_band', 'home_girls', 'home_piano'),
 69: S(69, 'dp_walk', 'home_garden'),
 70: S(70, 'seeds_register', 'dp_walk'),
 71: S(71, 'home_cards', 'party_girls'),
 72: S(72, 'party_girls'),
 73: S(73, 'eng_country', 'home_house', 'eng_village'),
 74: S(74, 'home_house', 'home_stairs', 'dp_trek', 'home_cards'),
 75: S(75, 'ref_kids', 'unrra_kids', 'dp_food'),
 76: S(76, 'dp_food', 'unrra_kidcrowd', 'ref_kids'),
 77: S(77, 'home_house'),
 78: S(78, 'seeds_orphanage', 'unrra_bunks'),
 79: S(79, 'prague', 'ref_kids', 'party_out'),
 80: S(80, 'party_girls', 'party_girls'),
 81: S(81, 'home_garden', 'party_girls', 'home_house'),
 82: S(82, 'party_girls', 'home_garden', 'party_soldier'),
 83: S(83, 'party_soldier', 'party_girls'),
 84: S(84, 'home_cards', 'party_out'),
 85: S(85, 'seeds_workshop', 'dp_station', 'eng_street'),
 86: S(86, 'dp_station', 'party_out'),
 87: S(87, 'israel_crowd', 'dp_trek'),
 88: S(88, 'lift'),
 89: S(89, 'lift', 'olymp_stadium', 'lift'),
 90: S(90, 'lift', 'olymp_stadium', 'olymp_row'),
 91: S(91, 'olymp_stadium', 'olymp_stadium'),
 92: S(92, 'olymp_stadium', 'olymp_stadium'),
 93: S(93, 'israel_crowd', 'service_crowd', 'chaplain'),
 94: S(94, 'service_crowd', 'chaplain'),
 95: S(95, 'buch', 'buch'),
 96: S(96, 'buch_memorial', 'buch', 'unrra_kids'),
 97: S(97, 'seeds_smile', 'dp_walk', 'dp_station'),
 98: S(98, 'dp_walk', 'seeds_smile'),
 99: S(99, 'eng_kids', 'home_house', 'eng_country'),
 100: S(100, 'eng_london', 'eng_street', 'eng_kids'),
 101: S(101, 'dp_walk', 'home_cards', 'party_out'),
 102: S(102, 'home_meal', 'party_band', 'home_girls'),
 103: S(103, 'home_stairs', 'home_pool'),
 104: S(104, 'home_piano', 'eng_kids'),
 105: S(105, 'olymp_stadium', 'eng_street'),
 106: S(106, 'party_band', 'home_meal', 'seeds_smile'),
 107: S(107, 'party_out', 'eng_lake', 'seeds_smile'),
 108: S(108, 'orph_train', 'dp_train', 'raf_night'),
 109: S(109, 'home_meal', 'home_pool'),
 110: S(110, 'party_out', 'home_pool'),
 111: S(111, 'party_girls', 'home_garden'),
 112: S(112, 'seeds_orphanage', 'ref_kids', 'ref_soup'),
 113: S(113, 'orph_crowd'),
}

# --- allocate pool pieces, rotating through the takes of each pool ---
_cur = {k: [list(r) for r in v] for k, v in POOLS.items()}
POOL_SHORT = []
for i in sorted(plan):
    items = plan[i]; seg = _dur(i) / max(1, len(items))
    for k, x in enumerate(items):
        if 'pool' not in x: continue
        if x['pool'] not in _cur: POOL_SHORT.append((i, x['pool'], 'NO POOL')); items[k] = {'missing': 'POOL ' + x['pool']}; continue
        rs = _cur[x['pool']]; got = None
        for j, r in enumerate(rs):
            if r[2] - r[1] >= seg + 0.2:
                got = (r[0], round(r[1], 2)); r[1] += seg + 0.35
                rs.append(rs.pop(j)); break
        if not got: POOL_SHORT.append((i, x['pool'], round(seg, 1))); items[k] = {'missing': 'POOL ' + x['pool']}; continue
        items[k] = F(got[0], got[1], x.get('tag'))
print('POOL SHORT:', POOL_SHORT)
print('POOL LEFT:', {k: round(sum(r[2] - r[1] for r in v), 1) for k, v in _cur.items()})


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
                cands = sorted({round(e + 0.1, 2) for (j, f2, a, e) in used if f2 == fn} | {round(a - seg - 0.1, 2) for (j, f2, a, e) in used if f2 == fn})
                cands = [c for c in cands if abs(c - t) <= 7 and c >= 0 and not clash(c) and c + seg <= filmlen(fn) - 0.2]
                if cands:
                    nt = min(cands, key=lambda c: abs(c - t)); nudged.append((i, fn, t, nt)); t = nt; x['foot'][1] = t
                else:
                    problems.append(('REUSE', i, fn, t, 'with', clash(t)))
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
json.dump(used, open('/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/ch_used.json', 'w'))

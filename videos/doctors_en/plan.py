"""Beat-by-beat visuals for "Stalin's Last 51 Days" (the Doctors' Plot).
Desk-world style. Typographic cards carry names, dates and quotes (Commons photos were unavailable: rate-limited).
Film: NARA / Universal newsreels of Moscow 1945-1959 (illustrative, never tagged with a date) and a 1946 Prelinger
medical film for anonymous doctors and hospitals (never shown while a named doctor is introduced).
Rule: a named person is only shown in a photograph of that person."""
import json, os, re, subprocess
os.chdir('/home/user/Bukky-1/videos/doctors_en')
GAP = float(os.environ.get('GAP', '0.9'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in sorted(os.listdir('media/photos')):
    if f.endswith('.json'):
        for k, v in json.load(open('media/photos/' + f)).items():
            if isinstance(v, dict) and v.get('file') and os.path.exists('media/photos/' + v['file']):
                META[v['file']] = v
SRC = {f[:-4] for f in os.listdir('media/footage_src') if f.endswith('.mp4') and os.path.exists('media/footage_src/' + f)}

def _ph(f, cap=None):
    m = META[f]
    d = {'file': f, **{k: re.sub(r'<[^>]+>', '', str(m.get(k, ''))).split('\n')[0].strip() for k in ('title', 'page', 'license', 'artist')}}
    if cap: d['_cap'] = cap
    return d
def R(name, cap=None):
    f = name if name.endswith('.jpg') else name + '.jpg'
    return _ph(f, cap) if f in META else {'missing': name}
C = {'card': 1}          # a typographic card (text from cards.json)
MAP = lambda v: {'map': v}

def cut(src, ranges, step=6.0):
    out = []
    for a, b in ranges:
        t = a
        while t + step <= b + 0.01:
            out.append((src, round(t, 1), round(t + step, 1))); t += step
    return out
POOLS = {
 # Moscow 1958 (NARA 111-LC-41530): neutral crowds, faces, towers, rain, streets (no parade weapons, no portraits)
 'faces': cut('mayday58', [(84, 96), (128, 140), (300, 324), (480, 600), (1088, 1100)]) + [('tito56', 33, 35.5)],
 'crowd_street': cut('mayday58', [(646, 720)]) + [('tito56', 45, 52.5), ('nixussr59', 21, 27)],
 'kremlin': cut('mayday58', [(96, 104), (412, 420), (460, 476), (1080, 1088)], 5.5) + [('mayday58', 1052, 1057)],
 'rs_rain': cut('mayday58', [(324, 330), (348, 372), (956, 968)]),
 'cars': cut('mayday58', [(630, 640), (720, 750)], 5.0) + [('tito56', 36, 41.5)],
 'officers': [('mayday58', 188, 193)],
 'station': [('tito56', 3, 8.5), ('tito56', 27, 30)],
 # Moscow, May 1945 (United News via NARA)
 'stalin_trib': [('maymoscow45', 71.8, 80.5)],
 'stalin_walk': [('maymoscow45', 64.2, 69.5)],
 'spasskaya': [('maymoscow45', 80.2, 82.9)],
 'rs_1945': [('maymoscow45', 92.8, 103.5), ('maymoscow45', 108.5, 119.5), ('maymoscow45', 136.5, 147.5)],
 # Khrushchev, 1959 (Universal)
 'khrushchev': [('nixussr59', 42, 48), ('nixussr59', 48, 54)],
 # Tel Aviv, 1957 (Universal)
 'telaviv': [('telaviv57', 12, 18), ('telaviv57', 20, 26)],
 # "The Pharmacist" (1946, Prelinger): anonymous doctors, laboratories, nurses
 'coats': cut('pharm46', [(54, 90), (297, 321), (351, 369), (468, 474), (511, 517), (536, 546)]),
 'chemist': cut('pharm46', [(120, 135), (289, 297)]),
 'nurses': [('pharm46', 462, 468), ('pharm46', 558, 563)],
 'group': [('pharm46', 387, 393)],
 'typewriter': [('pharm46', 155.5, 161)],
 'writing': [('pharm46', 339, 345), ('pharm46', 342, 348)],
 'bottles': [('pharm46', 48, 53), ('pharm46', 198, 204)],
 'prague': [('prague45', 33, 38.5)],
}
POOLS = {k: [t for t in v if t[0] in SRC] for k, v in POOLS.items()}
from collections import Counter
usage = Counter(); last = [None]
def take(pool):
    lst = POOLS.get(pool) or []
    if not lst: return None
    cand = sorted(lst, key=lambda t: (usage[t], lst.index(t)))
    for t in cand:
        if t != last[0]:
            usage[t] += 1; last[0] = t
            return {'foot': [t[0] + '.mp4', t[1]], 'len': t[2] - t[1]}
    return None

def _dur(i):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + GAP

def S(i, *items):
    n = max(1, round(_dur(i) / 5.6))
    out = [x for x in items if not (isinstance(x, dict) and 'missing' in x)]
    pools = [x for x in out if isinstance(x, str)]
    k = 0
    while len(out) < n and pools:
        out.append(pools[k % len(pools)]); k += 1
    return out

plan = {
 0: S(0, 'rs_rain', 'crowd_street'),
 1: S(1, C, 'faces'),
 2: S(2, C, 'nurses'),
 3: S(3, C, 'faces'),
 4: S(4, C),
 5: S(5, 'group'),
 6: S(6, C), 7: S(7, C), 8: S(8, C, 'coats'), 9: S(9, C, 'coats'),
 10: S(10, C, 'chemist', R('cm_mikhoels38')),
 11: S(11, 'stalin_trib', R('cm_stalin_potsdam45')),
 12: S(12, 'crowd_street', 'faces'),
 13: S(13, 'rs_rain', 'kremlin', 'crowd_street'),
 14: S(14, C),
 15: S(15, C, 'faces'),
 16: S(16, C),
 17: S(17, C, 'kremlin'),
 18: S(18, C),
 19: S(19, C, 'rs_1945'),
 20: S(20, 'officers', 'faces'),
 21: S(21, C), 22: S(22, C, 'kremlin'),
 23: S(23, R('cm_mikhoels38')),
 24: S(24, MAP('minsk_moscow'), R('cm_mikhoels43_c')),
 25: S(25, 'faces', 'crowd_street'),
 26: S(26, C, 'bottles'),
 27: S(27, C),
 28: S(28, 'nurses', 'chemist', 'coats'),
 29: S(29, 'crowd_street'),
 30: S(30, C),
 31: S(31, 'typewriter', 'writing'),
 32: S(32, C),
 33: S(33, MAP('valdai_1948')),
 34: S(34, C),
 35: S(35, C, 'coats'),
 36: S(36, 'group'),
 37: S(37, C, 'writing'),
 38: S(38, C),
 39: S(39, C, 'kremlin'),
 40: S(40, C),
 41: S(41, C),
 42: S(42, 'crowd_street', 'faces'),
 43: S(43, C, 'kremlin'),
 44: S(44, C),
 45: S(45, C, 'coats', 'kremlin'),
 46: S(46, C, 'rs_rain', 'kremlin'),
 47: S(47, C, 'kremlin'),
 48: S(48, C),
 49: S(49, C, 'rs_rain'),
 50: S(50, C),
 51: S(51, C, 'typewriter'),
 52: S(52, C, 'kremlin'),
 53: S(53, C, 'kremlin'),
 54: S(54, C, 'kremlin', 'rs_rain'),
 55: S(55, C, 'kremlin', 'cars'),
 56: S(56, C, R('cm_stalin_potsdam45'), 'stalin_walk'),
 57: S(57, C, 'stalin_walk', 'kremlin'),
 58: S(58, C, 'officers'),
 59: S(59, C, R('cm_polina36'), 'kremlin'),
 60: S(60, C),
 61: S(61, C, 'writing'),
 62: S(62, C, 'coats', 'chemist'),
 63: S(63, C, 'coats'),
 64: S(64, C),
 65: S(65, C),
 66: S(66, C, 'stalin_trib', 'kremlin', 'rs_rain'),
 67: S(67, C, 'kremlin', 'cars', 'rs_rain'),
 68: S(68, C, 'kremlin', 'rs_rain'),
 69: S(69, C, R('cm_einstein_feffer_mikhoels43'), R('cm_markish49', cap=('Peretz Markish', 'prison photograph', '1949')), R('cm_feffer_c')),
 70: S(70, C),
 71: S(71, 'crowd_street'),
 72: S(72, C, 'kremlin'),
 73: S(73, C, 'nurses'),
 74: S(74, 'chemist', 'coats'),
 75: S(75, 'faces', 'rs_rain'),
 76: S(76, MAP('prague_moscow'), 'prague'),
 77: S(77, C, 'faces'),
 78: S(78, C), 79: S(79, C, 'kremlin'), 80: S(80, C),
 81: S(81, C, 'prague', 'kremlin'),
 82: S(82, 'kremlin', 'stalin_trib'),
 83: S(83, C, 'kremlin'),
 84: S(84, C, R('cm_stalin_potsdam45')),
 85: S(85, C),
 86: S(86, C, 'faces', 'nurses'),
 87: S(87, C, 'station', 'crowd_street', 'faces'),
 88: S(88, MAP('moscow_birobidzhan')),
 89: S(89, C, 'crowd_street', 'faces'),
 90: S(90, C),
 91: S(91, C, 'rs_rain', 'kremlin'),
 92: S(92, C, 'coats', 'bottles'),
 93: S(93, 'typewriter'),
 94: S(94, C, 'writing'),
 95: S(95, C, 'kremlin'),
 96: S(96, R('cm_ehrenburg46')),
 97: S(97, C, 'rs_rain'),
 98: S(98, C),
 99: S(99, C, 'telaviv'),
 100: S(100, MAP('telaviv_1953')),
 101: S(101, C),
 102: S(102, C),
 103: S(103, C, 'station', 'kremlin', 'faces'),
 104: S(104, C, 'writing'),
 105: S(105, C, 'kremlin', 'rs_rain'),
 106: S(106, C, 'faces', 'crowd_street'),
 107: S(107, C),
 108: S(108, C),
 109: S(109, C, 'kremlin', 'rs_rain'),
 110: S(110, C, R('cm_beria'), 'kremlin'),
 111: S(111, C, 'cars'),
 112: S(112, C),
 113: S(113, C),
 114: S(114, C, 'kremlin'),
 115: S(115, C, 'kremlin'),
 116: S(116, C),
 117: S(117, C, R('cm_beria'), 'cars'),
 118: S(118, C, R('cm_beria')),
 119: S(119, C, 'nurses', 'coats'),
 120: S(120, C, 'coats', 'kremlin', 'rs_rain'),
 121: S(121, C),
 122: S(122, C, 'nurses', 'bottles'),
 123: S(123, C, R('cm_stalin_svetlana35')),
 124: S(124, R('cm_beria')),
 125: S(125, C, 'spasskaya', 'rs_rain'),
 126: S(126, C, 'rs_rain', 'faces'),
 127: S(127, C, 'spasskaya', 'rs_rain', 'kremlin'),
 128: S(128, C, 'faces'),
 129: S(129, C),
 130: S(130, C, R('cm_beria'), 'kremlin'),
 131: S(131, C, 'crowd_street'),
 132: S(132, C, 'typewriter'),
 133: S(133, C, 'faces', 'crowd_street'),
 134: S(134, C, 'typewriter', 'kremlin'),
 135: S(135, C),
 136: S(136, C, 'nurses', 'coats'),
 137: S(137, C, 'kremlin'),
 138: S(138, C, R('cm_beria'), 'kremlin'),
 139: S(139, C, 'coats'),
 140: S(140, C),
 141: S(141, C, 'khrushchev'),
 142: S(142, C),
 143: S(143, C, R('cm_stalin_potsdam45'), 'kremlin'),
 144: S(144, C, 'faces', 'crowd_street'),
 145: S(145, C, 'kremlin', 'rs_rain'),
}

# ---------- write beats.json / footage_plan.json / photo_overrides.json / broll.json ----------
fp, ovr, br, problems = {}, {}, {}, []
tot = {'film': 0.0, 'photo': 0.0, 'card': 0.0, 'map': 0.0}
for b in beats:
    i = b['id']; D = _dur(i)
    raw = plan.get(i, [])
    items = []
    for x in raw:
        if isinstance(x, str):
            t = take(x)
            if t: items.append(t)
        else:
            items.append(x)
    if not items: problems.append(('NO VISUALS', i)); items = [C]
    pools_i = [x for x in raw if isinstance(x, str)]
    for _ in range(4):   # add shots until every film take covers its slot
        seg = D / len(items)
        if not any('foot' in x and x['len'] < seg - 0.3 for x in items) or not pools_i: break
        t = take(pools_i[len(items) % len(pools_i)])
        if t: items.append(t)
    seg = D / len(items)
    if seg > 9.6 or seg < 1.8: problems.append(('seg', i, round(seg, 1), len(items)))
    for x in items:
        if 'foot' in x:
            tot['film'] += seg
            if x['len'] < seg - 0.3 and len(items) > 1: problems.append(('short take', i, x['foot'], round(x['len'], 1), round(seg, 1)))
        elif 'file' in x: tot['photo'] += seg
        elif 'map' in x: tot['map'] += seg
        else: tot['card'] += seg
    lead, rest = items[0], items[1:]
    clean = lambda x: {k: v for k, v in x.items() if k not in ('_cap', 'len')}
    keep_spot = b['type'] == 'spot' and 'file' in lead
    for k in ('cap', 'orig', 'sub', 'tag', 'q', 'text', 'who'): b['params'].pop(k, None)
    if not keep_spot: b['params'].pop('name', None)
    if 'map' in lead:
        b['type'] = 'map'; b['params'] = {'v': lead['map']}
    elif 'foot' in lead:
        b['type'] = 'foot'; fp[str(i)] = {'src': lead['foot'][0], 't': lead['foot'][1], 'tag': ''}
    elif 'file' in lead:
        if not keep_spot: b['type'] = 'photo'
        ovr[str(i)] = clean(lead)
        if lead.get('_cap'): c = lead['_cap']; b['params'].update({'cap': c[0], 'orig': c[1], 'sub': c[2]})
    else:
        b['type'] = 'card'; b['params'] = {}
    if rest:
        e = clean(rest[0])
        if len(rest) > 1: e['more'] = [clean(x) for x in rest[1:]]
        if 'foot' in e or 'file' in e: br[str(i)] = e
json.dump(beats, open('beats.json', 'w'), ensure_ascii=False, indent=1)
json.dump(fp, open('footage_plan.json', 'w'), ensure_ascii=False, indent=1)
json.dump(ovr, open('photo_overrides.json', 'w'), ensure_ascii=False, indent=1)
json.dump(br, open('broll.json', 'w'), ensure_ascii=False, indent=1)
T = sum(tot.values())
print('problems:'); [print(' ', p) for p in problems]
print({k: f'{v:.0f}s {v / T:.0%}' for k, v in tot.items()})

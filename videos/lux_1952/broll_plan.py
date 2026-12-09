import json, os, math, subprocess
os.chdir('/home/user/Bukky-1/videos/lux_1952')
GAP = float(os.environ.get('GAP', '1.0'))
beats = json.load(open('beats.json'))
fp = json.load(open('footage_plan.json'))
ov = json.load(open('photo_overrides.json')) if os.path.exists('photo_overrides.json') else {}
LOC = json.load(open('media/photos/loc_meta.json'))
def Fo(src, *ts): return [{"foot": [src + ('' if '.' in src else '.mp4'), t]} for t in ts]
def R(src, a, b, step=8): return Fo(src, *range(a, b, step))
def P(*names):   # Library of Congress photos (no known restrictions)
    out = []
    for n in names:
        m = LOC[n]
        f = n + '.jpg'
        if os.path.exists('media/photos/' + f):
            out.append({"file": f, "title": m['title'][:150], "page": m['page'], "license": m['license'], "artist": m['artist']})
    return out
taken = [(v['src'], v['t']) for v in fp.values()] + [(v['src'], v['t2']) for v in fp.values() if 't2' in v]
def free(x):
    s, t = x['foot']
    return all(not (s == a and b - 6 <= t <= b + 16) for a, b in taken)
def mix2(foot, photo):   # two footage shots per photo: footage first
    out, i, j = [], 0, 0
    while i < len(foot) or j < len(photo):
        out += foot[i:i + 2]; i += 2
        if j < len(photo): out.append(photo[j]); j += 1
    return out
C95, PAL, DP, PB, BC, PW, RU, WU, WB, MK, GO = ('carmel095.webm', 'palest46', 'dp45', 'petersberg49', 'bonncab49', 'postwar47', 'ruhr48', 'wurzburg46', 'westerbork44', 'merkers45', 'goering46')
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}
pools = [
 # cold open (Jerusalem riot, Jan 1952) + titles: the Herut protest against reparations (March 1952), refugees
 (0, 9, mix2(R(C95, 84, 102, 6) + R(MK, 40, 200, 14) + R(WB, 64, 300, 24) + R(DP, 56, 120, 16) + R(PW, 96, 200, 26), [])),
 # Act 1: refugee state 1948-1951
 (10, 22, mix2(R(DP, 120, 198, 13) + R(C95, 132, 184, 9) + R(C95, 192, 238, 9) + R(PW, 408, 500, 15),
               P('loc_haifa_kingsway'))),
 # Act 2: Adenauer, Bonn, West German recovery
 (23, 42, mix2(R(PB, 16, 100, 12) + R(BC, 8, 64, 12) + Fo(BC, 72, 84, 112, 124, 136, 148, 208, 216, 236, 244, 268, 280) + R(PB, 232, 280, 12) + R(PB, 312, 330, 8)
               + R(RU, 24, 100, 12) + R(RU, 156, 260, 13) + R(WU, 12, 125, 14) + R(WU, 132, 280, 16) + R(PW, 216, 290, 14) + Fo(PW, 540, 552, 564, 636, 648, 660), [])),
 # Act 3: the bargaining (Israel debate, Wassenaar, Luxembourg)
 (43, 65, mix2(R(C95, 102, 126, 6) + R(C95, 12, 77, 9) + R(PB, 168, 222, 9) + Fo(BC, 16, 24, 40, 48, 56) + R(RU, 276, 340, 12) + R(WU, 288, 500, 18) + R(C95, 420, 519, 12), [])),
 # Act 4 + answer + epilogue: goods, ships, industry, survivors
 (66, 98, mix2(R(RU, 120, 140, 8) + R(C95, 246, 340, 9) + R(WB, 310, 700, 26) + R(GO, 55, 140, 15) + R(GO, 465, 595, 18) + R(DP, 56, 198, 11) + R(C95, 348, 418, 10) + R(C95, 432, 519, 9) + R(PW, 12, 96, 9) + R(WU, 300, 500, 14),
               P('loc_bengurion_eisenhower_1960', 'loc_adenauer_eisenhower_1959'))),
]
BAD = set()
for a, b in ((PW + '.mp4', (300, 396, 504, 528, 624, 600, 612, 300, 312, 324, 336, 348, 360, 372, 384)),
             (RU + '.mp4', (108, 112, 144, 148, 264, 268, 348)), (BC + '.mp4', (0, 96, 100, 104, 108, 224, 228, 256, 260)),
             (PB + '.mp4', (0, 336))):
    BAD |= {(a, x) for x in b}
def bad(x):
    s, t = x['foot']
    if (s, t) in BAD: return True
    if s == C95 and any(a <= t <= b for a, b in ((0, 11), (78, 83), (126, 131), (186, 191), (240, 245), (342, 347))): return True
    if s == PW + '.mp4' and (t >= 590 or 296 <= t <= 400): return True
    return False
pools = [(a, z, [x for x in p if not ('foot' in x and bad(x)) and (('file' in x and x['file'] not in OVR) or ('foot' in x and free(x)))]) for a, z, p in pools]
def dur(i): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/wav/beat_{i:03d}.wav'])) + GAP
use = {}
USED = []
def pick(pool, avoid):
    for x in pool:
        k = json.dumps(x, sort_keys=True)
        if x.get('file') and x['file'] in avoid: continue
        if 'foot' in x and tuple(x['foot']) in avoid: continue
        if use.get(k, 0) > 0: continue
        if 'foot' in x and any(s == x['foot'][0] and abs(tt - x['foot'][1]) < 7 for s, tt in USED): continue
        if 'foot' in x: USED.append(tuple(x['foot']))
        use[k] = 1
        return dict(x)
br = {}
for b in beats:
    i = b['id']
    if b['type'] == 'mapanim': continue
    a, z, pool = next(p for p in pools if p[0] <= i <= p[1])
    d = dur(i); n = math.ceil(d / 5.6)
    entry, own = {}, set()
    if n < 2: continue
    if str(i) not in fp:
        entry = pick(pool, own) or {}
        if 'foot' in entry: own.add(tuple(entry['foot']))
    more = []
    for _ in range(min(n - 2, 5)):
        e = pick(pool, own)
        if not e: break
        more.append(e)
    if more: entry['more'] = more
    if entry: br[str(i)] = entry
short = []
for b in beats:
    i = b['id']
    if b['type'] == 'mapanim': continue
    n = math.ceil(dur(i) / 5.6); v = br.get(str(i), {})
    have = 1 + ('foot' in v or 'file' in v) + len(v.get('more', [])) + (str(i) in fp)
    if have < n: short.append((i, n - have))
print('short', short)
json.dump(br, open('broll.json', 'w'), ensure_ascii=False, indent=1)
print('entries', len(br), 'foot items', sum(json.dumps(v).count('"foot"') for v in br.values()), 'photo items', sum(json.dumps(v).count('"file"') for v in br.values()))
for a, z, p in pools:
    need = sum(('foot' in v or 'file' in v) + len(v.get('more', [])) for k, v in br.items() if a <= int(k) <= z)
    print(a, z, 'pool', len(p), 'used slots', need)

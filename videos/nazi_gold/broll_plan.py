import json, os, math, subprocess
os.chdir('/home/user/Bukky-1/videos/nazi_gold')
GAP = float(os.environ.get('GAP', '1.0'))
beats = json.load(open('beats.json'))
fp = json.load(open('footage_plan.json'))
ov = json.load(open('photo_overrides.json')) if os.path.exists('photo_overrides.json') else {}
LOC = {}
for k, v in json.load(open('media/photos_loc/loc.json')).items():
    for x in v: LOC[x['file'][:-4]] = x
def Fo(src, *ts): return [{"foot": [src if '.' in src else src + '.mp4', t]} for t in ts]
def R(src, a, b, step=8): return Fo(src, *range(a, b, step))
def P(*names):
    out = []
    for n in names:
        m = LOC.get(n)
        if m and os.path.exists('media/photos/' + n + '.jpg'):
            out.append({"file": n + '.jpg', "title": m['title'][:150], "page": m['page'], "license": m['license'], "artist": m['artist']})
    return out
taken = [(v['src'], v['t']) for v in fp.values()] + [(v['src'], v['t2']) for v in fp.values() if 't2' in v]
def free(x):
    s, t = x['foot']
    return all(not (s == a and b - 6 <= t <= b + 14) for a, b in taken)
def mix2(foot, photo):
    out, i, j = [], 0, 0
    while i < len(foot) or j < len(photo):
        out += foot[i:i + 2]; i += 2
        if j < len(photo): out.append(photo[j]); j += 1
    return out
NP, DC, NS, UB, MK, LT, PY, VD, NU, GO, DM = 'naziplan45', 'divide43', 'nazistrike43', 'uboat45', 'merkers45', 'loot45', 'pyres45', 'verdict46', 'nuremb45', 'goering46', 'deathmills45'
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}
pools = [
 (0, 8, mix2(Fo(UB, 296) + R(LT, 104, 128, 6) + R(UB, 270, 292, 4) + R(MK, 206, 222, 4) + R(PY, 8, 56, 6) + R(LT, 128, 212, 8) + R(UB, 96, 136, 8), P('loc_berchtesgaden_0', 'loc_eisenhower_2', 'loc_patton_2'))),
 (9, 21, mix2(R(NP, 360, 840, 24) + R(NP, 3000, 3300, 30) + R(NP, 4080, 4500, 30) + R(NP, 4800, 5000, 30) + R(DC, 90, 240, 25) + R(DC, 360, 540, 30) + R(NS, 1310, 1440, 24),
              P('loc_schacht_0', 'loc_schacht_1', 'loc_vienna_0', 'loc_vienna_2', 'loc_prague_0', 'loc_berlin_1', 'loc_amsterdam_0', 'loc_amsterdam_2', 'loc_brussels_0'))),
 (22, 36, mix2(R(DC, 900, 1000, 20) + R(DC, 1080, 1140, 20) + R(DC, 1860, 1780 + 360, 30) + R(DC, 2280, 2550, 30) + R(DC, 3060, 3330, 30) + R(NP, 5640, 6240, 40),
              P('loc_brussels_1', 'loc_algiers_0', 'loc_algiers_1', 'loc_marseille_0', 'loc_marseille_1', 'loc_rome_0', 'loc_rome_2', 'loc_budapest_0'))),
 (37, 45, mix2(R(NP, 3360, 3600, 30) + R(NP, 5640, 6240, 30) + R(NP, 6840, 7000, 40) + R(DC, 1320, 1480, 30),
              P('loc_bern_0', 'loc_bern_2', 'loc_basel_0', 'loc_lisbon_0', 'loc_lisbon_1'))),
 (46, 74, mix2(R(UB, 96, 222, 8) + R(MK, 40, 130, 8) + R(MK, 136, 176, 10) + R(MK, 238, 260, 6) + R(MK, 336, 470, 10) + R(LT, 16, 212, 8) + R(PY, 8, 118, 8) + R(UB, 304, 358, 8),
              P('loc_eisenhower_0', 'loc_patton_0', 'loc_patton_1', 'loc_bradley_0', 'loc_berlin_0', 'loc_berlin_2', 'loc_berchtesgaden_1', 'loc_berchtesgaden_2'))),
 (75, 107, mix2(R(VD, 6, 126, 6) + R(VD, 162, 270, 6) + R(NU, 8, 76, 6) + R(GO, 55, 140, 12) + R(GO, 465, 595, 14) + R(PY, 128, 184, 8) + R(DM, 1110, 1200, 12) + R(UB, 270, 292, 4) + R(PY, 60, 118, 7) + R(MK, 340, 466, 9) + R(DC, 3060, 3330, 15) + R(NP, 7060, 7600, 30),
              P('loc_rome_1', 'loc_budapest_1', 'loc_bern_1', 'loc_lisbon_2', 'loc_basel_1'))),
]
def bad(x):
    s, t = x['foot']
    if s == 'verdict46.mp4' and (128 <= t <= 160 or 188 <= t <= 198 or t >= 272): return True
    if s == 'divide43.mp4' and 1780 <= t <= 1840: return True
    if s == 'naziplan45.mp4' and (850 <= t <= 920 or 7010 <= t <= 7040): return True
    if s == 'merkers45.mp4' and t >= 466: return True
    return False
pools = [(a, z, [x for x in p if not ('foot' in x and bad(x)) and (('file' in x and x['file'] not in OVR) or ('foot' in x and free(x)))]) for a, z, p in pools]
def dur(i): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/wav/beat_{i:03d}.wav'])) + GAP
use, USED = {}, []
def pick(pool, avoid):
    for x in pool:
        k = json.dumps(x, sort_keys=True)
        if x.get('file') and x['file'] in avoid: continue
        if use.get(k, 0) > 0: continue
        if 'foot' in x and any(s == x['foot'][0] and abs(tt - x['foot'][1]) < 6 for s, tt in USED): continue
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

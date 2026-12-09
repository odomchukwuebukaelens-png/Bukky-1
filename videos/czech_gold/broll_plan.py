import json, os, math, subprocess
os.chdir('/home/user/Bukky-1/videos/czech_gold')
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
NP, DC, NS, UB, MK, LT, WW, CR, LN, W39, CZ, BN, C51, PR = 'naziplan45', 'divide43', 'nazistrike43', 'uboat45', 'merkers45', 'loot45', 'worldwar42', 'crisis38', 'london39', 'war39', 'czechs45', 'benes45', 'czech51', 'prelude42'
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}
pools = [
 (0, 6, mix2(R(LN, 8, 28, 4) + R(UB, 270, 292, 4) + R(MK, 206, 222, 4) + R(LN, 52, 64, 4) + R(LT, 104, 128, 6) + R(CR, 12, 46, 6) + R(PR, 450, 530, 8),
             P('loc_prague_0', 'loc_basel_0'))),
 (7, 25, mix2(R(WW, 870, 900, 8) + R(CR, 126, 186, 6) + R(NS, 1290, 1350, 8) + R(NS, 915, 1010, 10) + R(NS, 1065, 1140, 12) + R(WW, 776, 786, 6) + R(WW, 836, 852, 6) + R(CR, 48, 72, 6),
              P('loc_prague_1', 'loc_prague_2', 'loc_schacht_0', 'loc_schacht_1', 'loc_basel_1', 'loc_vienna_0', 'loc_berlin_1'))),
 (26, 48, mix2(R(LN, 32, 48, 4) + R(W39, 120, 160, 6) + R(CR, 12, 44, 6) + R(MK, 206, 240, 5) + R(UB, 228, 268, 6) + R(LT, 130, 212, 8) + R(CR, 56, 76, 5) + R(W39, 210, 240, 6) + R(PR, 2480, 2540, 7) + R(W39, 160, 208, 6) + R(NP, 3250, 3315, 13) + R(PR, 1220, 1245, 6) + R(PR, 1320, 1345, 6),
              P('loc_bern_0', 'loc_bern_1', 'loc_brussels_0', 'loc_amsterdam_0', 'loc_amsterdam_1', 'loc_berlin_0', 'loc_basel_2'))),
 (49, 67, mix2(R(W39, 20, 116, 8) + R(DC, 84, 200, 14) + R(W39, 170, 290, 10) + R(MK, 60, 180, 10) + R(BN, 14, 140, 14) + R(BN, 224, 350, 14) + R(CZ, 8, 44, 6) + R(CZ, 72, 104, 6) + R(C51, 340, 400, 10),
              P('loc_bern_2', 'loc_brussels_1', 'loc_amsterdam_2', 'loc_berlin_2'))),
 (68, 92, mix2(R(C51, 400, 512, 8) + R(C51, 260, 330, 10) + R(BN, 364, 560, 14) + R(UB, 270, 296, 4) + R(MK, 336, 460, 10) + R(LT, 16, 100, 8) + R(C51, 10, 250, 20) + R(BN, 140, 220, 14),
              P('loc_vienna_1', 'loc_vienna_2', 'loc_brussels_2'))),
]
def bad(x):
    s, t = x['foot']



    if s == 'merkers45.mp4' and t >= 466: return True
    if s == 'czechs45.mp4' and 46 <= t <= 66: return True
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

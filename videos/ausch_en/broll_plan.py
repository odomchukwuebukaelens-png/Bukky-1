import json, os, math, subprocess, re
os.chdir('/home/user/Bukky-1/videos/ausch_en')
GAP = float(os.environ.get('GAP', '1.0'))
beats = json.load(open('beats.json'))
fp = json.load(open('footage_plan.json'))
ov = json.load(open('photo_overrides.json')) if os.path.exists('photo_overrides.json') else {}
LOC = {}
def Fo(src, *ts): return [{"foot": [src if '.' in src else src + '.mp4', t]} for t in ts]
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
SJ = json.load(open('media/photos/search.json'))
META = {c['file']: c for k, v in SJ.items() if k != '__full__' for c in v if isinstance(c, dict) and c.get('file')}
def C(*files):   # vetted Wikimedia Commons photos
    return [{"file": f, **{k: re.sub(r'<[^>]+>', '', str(META[f].get(k, ''))).split(chr(10))[0].replace('Unknown authorUnknown author', 'Unknown author').replace('commons: ', '').strip() for k in ('title', 'page', 'license', 'artist')}}
            for f in files if f in META and os.path.exists('media/photos/' + f)]
def mix1(foot, photo):   # alternate footage and photos while photos last
    out, i, j = [], 0, 0
    while i < len(foot) or j < len(photo):
        out += foot[i:i + 1]; i += 1
        if j < len(photo): out.append(photo[j]); j += 1
    return out
def mix2(foot, photo):   # two footage shots per photo: footage first
    out, i, j = [], 0, 0
    while i < len(foot) or j < len(photo):
        out += foot[i:i + 2]; i += 2
        if j < len(photo): out.append(photo[j]); j += 1
    return out
PL, VI, A6, A7, WB, DP, NS, NP, GO, DM = ('afs_ploesti44.mpeg', 'afs_victory45.mpeg', 'ausch_ex8556', 'ausch_ex8557', 'westerbork44', 'dp45', 'nazistrike43', 'naziplan45', 'goering46', 'deathmills45')
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}
A6ok = R(A6, 48, 96, 8) + R(A6, 136, 176, 8) + R(A6, 184, 324, 8) + R(A6, 352, 420, 8) + R(A6, 432, 476, 8)
A7ok = Fo(A7, 8, 14, 20, 40) + R(A7, 152, 192, 8) + R(A7, 216, 370, 8) + Fo(A7, 392, 472, 480) + R(A7, 488, 530, 8) + R(A7, 600, 650, 8)
AIR = R(PL, 60, 110, 8) + R(PL, 192, 300, 6) + R(PL, 312, 380, 6) + R(PL, 384, 530, 7) + R(PL, 576, 720, 7) + R(PL, 732, 760, 7) + R(PL, 816, 828, 6)
AIR2 = R(VI, 204, 244, 6) + Fo(VI, 336, 348) + R(VI, 504, 556, 6) + R(VI, 612, 750, 7) + Fo(VI, 804, 816, 828)
pools = [
 (0, 9, mix1(AIR[:14] + AIR2[:6] + R(PL, 600, 720, 9), C('B_17_Flying_Fortress_formation_1944_1.jpg', 'Auschwitz_Birkenau_ramp_1944_1.jpg', 'Consolidated_B_24_Liberator_Fifteenth_Air_Force_2.jpg', 'Auschwitz_II_Birkenau_gate_0.jpg'))),
 (10, 31, mix1(A6ok[:40] + A7ok[:22] + R(PL, 144, 184, 8) + R(WB, 64, 700, 24), C('Arbeit_macht_frei_Auschwitz_0.jpg', 'Auschwitz_Album_1944_2.jpg', 'Auschwitz_II_Birkenau_gate_2.jpg', 'Budapest_1944_0.jpg', 'Auschwitz_Album_1944_0.jpg', 'Budapest_1944_2.jpg', 'Adolf_Eichmann_1942_2.jpg', 'Auschwitz_II_Birkenau_gate_1.jpg'))),
 (32, 62, mix1(R(WB, 94, 700, 20) + R(NP, 760, 1260, 20) + R(NS, 1310, 1440, 24) + A6ok[40:] + R(DP, 56, 198, 12) + R(GO, 55, 140, 15), C('Jan_Karski_0.jpg', 'Jan_Karski_1.jpg', 'Henry_Morgenthau_Jr__0.jpg', 'Alfred_Wetzler_0.jpg', 'Alfred_Wetzler_1.jpg', 'Alfred_Wetzler_2.jpg', 'Franklin_D_Roosevelt_1944_2.jpg', 'Anthony_Eden_1944_2.jpg', 'Henry_Morgenthau_Jr__1.jpg', 'Anthony_Eden_1944_1.jpg'))),
 (63, 92, mix1(AIR[14:] + AIR2[6:] + R(GO, 465, 595, 18), C('Carl_Spaatz_2.jpg', 'Consolidated_B_24_Liberator_Fifteenth_Air_Force_0.jpg', 'Foggia_airfield_1944_2.jpg', 'B_17_bombing_raid_1944_2.jpg', 'B_24_Liberator_1944_0.jpg', 'Carl_Spaatz_0.jpg', 'Foggia_airfield_1944_0.jpg', 'Auschwitz_aerial_photograph_1944_0.jpg', 'B_24_Liberator_1944_2.jpg', 'Auschwitz_aerial_photograph_1944_1.jpg', 'Dino_Brugioni_1.jpg', 'B_17_Flying_Fortress_formation_1944_2.jpg', 'B_17_bombing_raid_1944_1.jpg'))),
 (93, 121, mix1(A7ok[22:] + R(A6, 504, 566, 6) + R(DP, 100, 198, 10) + R(GO, 465, 595, 14) + R(WB, 70, 700, 22) + R(NP, 4440, 4600, 20) + AIR[-8:], C('Budapest_1944_1.jpg', 'Auschwitz_crematorium_ruins_2.jpg', 'Auschwitz_liberation_1945_children_0.jpg', 'Auschwitz_liberation_1945_children_1.jpg', 'Henry_Morgenthau_Jr__2.jpg', 'Auschwitz_crematorium_ruins_0.jpg', 'Auschwitz_Memorial_1.jpg', 'Arbeit_macht_frei_Auschwitz_1.jpg'))),
]
BAD = {('naziplan45.mp4', 856), ('naziplan45.mp4', 4460), ('nazistrike43.mp4', 1775), ('nazistrike43.mp4', 1805)}
def bad(x):
    s, t = x['foot']
    if (s, t) in BAD: return True
    if s == 'ausch_ex8557.mp4' and (44 <= t <= 140 or 372 <= t <= 390): return True
    if s == 'ausch_ex8556.mp4' and (326 <= t <= 348 or 420 <= t <= 430 or 478 <= t <= 500): return True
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

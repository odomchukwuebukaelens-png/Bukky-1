import json, os, math, subprocess
os.chdir('/home/user/Bukky-1/videos/hunger_plan')
beats = json.load(open('beats.json'))
fp = json.load(open('footage_plan.json'))
ov = json.load(open('photo_overrides.json')) if os.path.exists('photo_overrides.json') else {}

def Fo(src, *ts):
    out = [{"foot": [src + ('' if '.' in src else '.mp4'), t]} for t in ts]
    cb = {'dws569': 0.22, 'dws577': 0.22, 'dws585': 0.33, 'dws600': 0.2, 'darre1933': 0.15}.get(src)
    if cb:
        for x in out: x['cropb'] = cb
    return out

AS = json.load(open('media/photos/art_search.json'))
META = {c['file']: c for v in AS.values() for c in v if c.get('file')}
def Fi(*prefixes):
    out = []
    for p in prefixes:
        f = next(k for k in META if k.startswith('art_' + p))
        out.append({"file": f, **{k: META[f][k] for k in ('title', 'page', 'license', 'artist') if k in META[f]}})
    return out


# clips already used as main footage (±14 s) are excluded from the b-roll pools
taken = [(v['src'], v['t']) for v in fp.values()] + [(v['src'], v['t2']) for v in fp.values() if 't2' in v]
def free(x):
    s, t = x['foot']
    return all(not (s == a and b - 6 <= t <= b + 16) for a, b in taken)

def photos_for(a, z):
    out = []
    for k, v in ov.items():
        n = int(k.rstrip('b'))
        if a <= n <= z and v.get('file') and v.get('pool', True): out.append({"file": v['file'], **{k2: v[k2] for k2 in ('title', 'page', 'license', 'artist') if k2 in v}})
    return out


R, A, B7, C9, D5, E25, F30, G38, H00 = 'russia43', 'dws564', 'dws567.avi', 'dws569', 'dws585', 'dws625.avi', 'dws630', 'dws638', 'dws600'
N, SE, GO, DA, X = 'sentencing1946', 'strike_east41', 'goering1946', 'darre1933', 'dws577'
pools = [
 (0, 6, Fo(A, 830, 960, 1010, 1300, 1050) + Fo(R, 1632, 1644) + Fo(R, 576, 1584) + Fo(SE, 280, 300) + Fo(D5, 1326)),
 (7, 12, Fo(R, 360, 372, 1176) + Fo(A, 1340) + Fo(A, 601, 619) + Fi('Reisebrotmarke', 'Brest_litovsk_feb_9_1918b', 'Steckr')),
 (13, 22, Fo(D5, 66, 90) + Fo(DA, 64, 76, 84, 88, 92) + Fo(R, 792, 1236) + Fo(R, 528, 540, 1020, 780, 804, 816, 828, 1260, 1272) + Fi('Bundesarchiv_Bild_183_H1215', 'Adolf_Hitler_Molotov', 'Bundesarchiv_Bild_183_H27337')),
 (23, 32, Fo(R, 1596, 1608, 1548, 1620) + Fo(A, 668, 768) + Fo(C9, 120, 168) + Fo(D5, 540) + Fo(A, 610, 624, 752) + Fo(C9, 70, 96, 150) + Fo(D5, 510, 528) + Fi('Bundesarchiv_Bild_146_1974_079_57', 'Bundesarchiv_Bild_101I_212_0214')),
 (33, 42, Fo(A, 1212, 1248) + Fo(B7, 884, 900, 1410, 1480) + Fo(C9, 1346, 1370, 1392) + Fo(X, 1566, 1590, 1666)
  + Fo(D5, 1466, 1490) + Fo(E25, 630, 648, 684, 792) + Fo(SE, 316, 322, 462) + Fi('Bundesarchiv_Bild_101I_006_2212', 'Bundesarchiv_Bild_146_1979_113_04', 'Bundesarchiv_Bild_146_1990_009_27')),
 (43, 55, Fo(X, 1146, 1160, 1200) + Fo(R, 3036, 3048, 3180, 3348) + Fo(R, 1752, 1800, 1824, 3096, 3192, 3204, 3240, 3290, 3312, 3324, 3444, 3500, 3612) + Fo(D5, 1586, 1598)
  + Fi('Bundesarchiv_Bild_183_B12190', 'Anti_aircraft_Leningrad')),
 (56, 65, Fo(B7, 650, 680, 1240) + Fo(E25, 1038) + Fo(X, 942, 960) + Fo(R, 2796) + Fo(X, 938, 954) + Fo(D5, 704, 712, 1320) + Fo(E25, 756, 762, 1034) + Fo(R, 540, 2760, 2808)),
 (66, 72, Fo(H00, 336, 374, 402, 408, 414) + Fo(D5, 1392, 1410) + Fo(A, 1080) + Fo(D5, 1380, 1400) + Fo(A, 1104) + Fi('Bundesarchiv_Bild_183_B19887', 'Bundesarchiv_Bild_183_H26334', 'Bundesarchiv_Bild_146_2007_0074', 'Arbeitsbuch')),
 (73, 83, Fo(H00, 20) + Fo(G38, 318) + Fo(R, 2040, 2052) + Fo(D5, 60) + Fo(G38, 534) + Fo(R, 2004, 1860, 1872, 1884) + Fo(E25, 750) + Fo(D5, 72, 96) + Fo(C9, 108, 132) + Fo(G38, 314, 322, 530, 540) + Fo(D5, 60, 84, 708) + Fo(E25, 740, 768) + Fo(R, 1968, 1980, 1992, 2604)),
 (84, 89, Fo(R, 4056, 4092, 4152, 4164, 4296, 4440) + Fo(G38, 384, 462, 498) + Fo(F30, 858, 878, 888) + Fo(SE, 442, 450, 455)
  + Fi('62_armata', '_76_2_3_1942')),
 (90, 97, Fo(N, 8, 60, 200, 300, 340, 400, 440) + Fo(GO, 60, 84, 120, 132) + Fi('Hermann_Goering_Nuremberg', 'Erich_Koch_podczas', 'A_N_Trainin')),
 (98, 107, Fo(B7, 1468, 1476, 1460) + Fo(R, 3180, 2592, 3204) + Fo(X, 1650) + Fo(E25, 798) + Fo(SE, 460) + Fo(D5, 1512) + Fi('Bundesarchiv_Bild_101I_006_2212', 'Bundesarchiv_Bild_146_1979_113_04') + Fo(D5, 1500, 1508) + Fo(SE, 465) + Fo(X, 1214, 1206) + Fo(R, 2772, 2820, 3300, 3336)
  + Fi('1000000th_Beetle', 'Bundesarchiv_B_145_Bild_F041449')),
 (108, 116, Fo(R, 2604, 3312, 1812, 1836, 1848, 3336, 2016, 2616, 3276, 4536, 4548) + Fo(E25, 1032, 654) + Fo(X, 1218) + Fo(A, 1150) + Fi('Kiev_Kreschatik', 'Brest_litovsk_feb_9_1918a') + Fo(B7, 684, 690) + Fo(E25, 744) + Fo(A, 1240) + Fo(X, 1212)),
]
pools = [(a, z, [x for x in p if 'file' in x or free(x)]) for a, z, p in pools]

# second half of portrait beats: matching newsreel footage of the same person / place
PHOTO_FOOT = {93: Fo(N, 420), 13: Fo(D5, 500)}
def dur(i): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + 0.32
use = {}
for v in PHOTO_FOOT.values(): use[json.dumps(v[0], sort_keys=True)] = 1
def pick(pool, avoid):
    for x in sorted(pool, key=lambda x: use.get(json.dumps(x, sort_keys=True), 0)):
        k = json.dumps(x, sort_keys=True)
        if x.get('file') and x['file'] in avoid: continue
        if 'foot' in x and tuple(x['foot']) in avoid: continue
        use[k] = use.get(k, 0) + 1
        return dict(x)
br = {}
for b in beats:
    i = b['id']
    if b['type'] == 'mapanim': continue
    a, z, pool = next(p for p in pools if p[0] <= i <= p[1])
    pool = pool + photos_for(a, z)
    d = dur(i); n = math.ceil(d / 5.6)
    entry, own = {}, set()
    if str(i) in fp: own.add((fp[str(i)]['src'], fp[str(i)]['t']))
    if i in PHOTO_FOOT and not ov.get(str(i), {}).get('skip'):
        entry = dict(PHOTO_FOOT[i][0]); own.add(tuple(entry['foot']))
    elif b['type'] == 'photo' and not ov.get(str(i), {}).get('skip'):
        entry = {"q": b['params']['q']}
    if n < 2:
        if entry: br[str(i)] = entry
        continue
    if not entry and str(i) not in fp:
        entry = pick(pool, own)
        if 'foot' in entry: own.add(tuple(entry['foot']))
    more = []
    for _ in range(min(n - 2, 5)):
        e = pick(pool, own)
        if not e: break
        if 'foot' in e: own.add(tuple(e['foot']))
        if e.get('file'): own.add(e['file'])
        more.append(e)
    if more: entry['more'] = more
    br[str(i)] = entry
json.dump(br, open('broll.json', 'w'), ensure_ascii=False, indent=1)
reps = {k: v for k, v in use.items() if v > 1}
print('entries', len(br), 'foot items', sum(json.dumps(v).count('"foot"') for v in br.values()), 'repeats', len(reps))
if os.environ.get('DBG'):
    import collections
    for a, z, p in pools:
        need = 0
        for k, v in br.items():
            if a <= int(k) <= z: need += ('foot' in v or 'file' in v) + len(v.get('more', []))
        print(a, z, 'pool', len(p), 'used slots', need)

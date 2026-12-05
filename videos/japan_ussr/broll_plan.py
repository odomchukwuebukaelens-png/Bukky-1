import json, os, math, subprocess
os.chdir('/home/user/Bukky-1/videos/japan_ussr')
beats = json.load(open('beats.json'))
fp = json.load(open('footage_plan.json'))
ov = json.load(open('photo_overrides.json')) if os.path.exists('photo_overrides.json') else {}

def Fo(src, *ts):
    out = [{"foot": [src + ('' if '.' in src else '.mp4'), t]} for t in ts]
    if src in ('manch_soldiers', 'pearl1733', 'jp_pearl'):
        for x in out: x['cropb'] = 0.2
    return out

# clips already used as main footage (±14 s) are excluded from the b-roll pools
taken = [(v['src'], v['t']) for v in fp.values()]
def free(x):
    s, t = x['foot']
    return all(not (s == a and b - 6 <= t <= b + 16) for a, b in taken)

def photos_for(a, z):
    out = []
    for k, v in ov.items():
        n = int(k.rstrip('b'))
        if a <= n <= z and v.get('file') and v.get('pool', True): out.append({"file": v['file'], **{k2: v[k2] for k2 in ('title', 'page', 'license', 'artist') if k2 in v}})
    return out

R, K, O, S, B = 'russia43', 'kye_japan', 'ourenemy', 'siberia1918', 'bignews41'
MK, MR, SU, Y = 'manchukuo', 'manch_rule', 'surrender.ogv', 'yalta3249'
pools = [
 (0, 8, Fo(R, 1980, 2020, 2060, 2250, 2300) + Fo(K, 64, 72) + Fo(B, 342, 360, 378) + Fo('prelude', 1128, 1200)),
 (9, 16, Fo('portsmouth1905', 72, 96, 140, 402, 450, 500) + Fo(K, 744) + Fo(S, 30, 72, 90, 180, 354, 438)),
 (17, 28, Fo(R, 2340, 2360, 2400, 2410) + Fo('prelude', 112, 120, 136, 144) + Fo(K, 1392, 1456, 1496, 1520)),
 (29, 42, Fo(O, 1112, 1160, 1190) + Fo('manch_soldiers', 90, 192, 320, 560) + Fo(S, 24, 396, 408) + Fo(B, 48, 192, 204) + Fo(K, 392, 400)),
 (43, 58, Fo(K, 80, 88, 144, 840, 848, 856) + Fo(O, 120, 128, 152, 192) + Fo(R, 2010, 2030, 2060, 2400, 2500, 2510, 2590)),
 (59, 81, Fo(R, 1020, 490) + Fo(K, 1144, 1160, 1168, 1288) + Fo(O, 256, 264, 280, 304, 320, 336, 344) + Fo(B, 192, 204, 432, 444) + Fo('jpnews10134', 510, 520)),
 (82, 89, Fo(B, 162, 216, 222, 264) + Fo('prelude', 680, 728, 736) + Fo(K, 840)),
 (90, 110, Fo(MK, 80, 96, 112, 128, 144, 160, 180, 486, 510, 584, 616, 648, 664) + Fo(MR, 160, 170, 1480, 1560, 1980, 2120, 2130)
  + Fo(O, 672, 688, 704, 728, 744) + Fo('jp_pearl', 50, 60, 444, 510, 534) + Fo('pearl1733', 60, 90, 120, 372, 396)
  + Fo('midway', 552, 600, 616) + Fo(R, 4020, 4060, 4100, 4220, 4460, 4480, 4640, 4680)),
 (111, 118, Fo(S, 24, 30, 390, 396) + Fo(B, 258, 264) + Fo('midway', 590) + Fo('china44', 486, 492) + Fo(R, 4040)),
 (119, 124, Fo(Y, 120, 130, 220, 230, 250, 260, 270, 330, 340, 350, 360) + Fo(SU, 72)),
 (125, 131, Fo(Y, 216, 226, 236) + Fo(SU, 90, 114, 126, 132, 138, 144)),
 (132, 142, Fo(SU, 360, 366, 372, 384, 462) + Fo(MR, 90, 1500, 1520) + Fo('manch_30s', 590, 600, 630, 648) + Fo(MK, 440, 460, 480, 500)),
 (143, 146, Fo(S, 510, 530, 540, 550, 560, 570, 450)),
 (147, 152, Fo(R, 2420, 2500) + Fo(K, 1736, 1744, 1752) + Fo(SU, 462) + Fo('jp_pearl', 520) + Fo(Y, 280) + Fo(MK, 620)),
]
pools = [(a, z, [x for x in p if free(x)]) for a, z, p in pools]

# second half of portrait beats: matching newsreel footage of the same person / place
PHOTO_FOOT = {35: Fo('manch_soldiers', 100), 73: Fo('bignews41', 30)}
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

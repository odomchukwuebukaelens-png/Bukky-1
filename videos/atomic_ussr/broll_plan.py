import json, os, math, subprocess
os.chdir('/home/user/Bukky-1/videos/atomic_ussr')
beats = json.load(open('beats.json'))
fp = json.load(open('footage_plan.json'))
ov = json.load(open('photo_overrides.json')) if os.path.exists('photo_overrides.json') else {}

def Fo(src, *ts):
    out = [{"foot": [src + ('' if '.' in src else '.mp4'), t]} for t in ts]
    if src == 'attlee1950':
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

V, V7, M, SD, S8 = 'vittles10314', 'vittles7199', 'mayday1950.mpeg', 'sandstone', 'sandstone8440'
pools = [
 (0, 9, Fo(V, 36, 48, 54, 72, 84, 96, 126) + Fo('berlin_siege', 12, 24) + Fo('airlift_inc', 20) + Fo('crossroads_nr', 255, 300) + Fo('un1945', 30, 45) + Fo('b29raid1950', 52, 60) + Fo(SD, 1498)),
 (10, 21, Fo('wif161', 40, 64, 88, 112, 136, 184, 216) + Fo('berlin46974', 36, 76) + Fo(V, 180, 192) + Fo('berlin_siege', 80, 88) + Fo('airlift_inc', 16)),
 (22, 31, Fo('un1945', 85, 95, 110, 120, 150, 165, 185, 205) + Fo('hanford', 16, 40, 60, 156, 180, 244, 256, 300, 330) + Fo('trinity', 40) + Fo('parade1945', 21) + Fo('naga3243', 60, 78) + Fo(SD, 120)),
 (32, 36, Fo('clay_speaks', 4, 22, 34) + Fo(V, 150, 156) + Fo('ourcities', 200) + Fo('berlin_siege', 76)),
 (37, 51, Fo(SD, 434, 490, 520, 548, 672, 868, 890, 952, 1036, 1106, 1400) + Fo(S8, 84, 100, 112, 128, 180, 212, 300, 308, 324) + Fo('crossroads_nr', 230, 270) + Fo('newsmag1950', 744, 808) + Fo(M, 18, 126, 192) + Fo('atomspeace', 54, 66)),
 (52, 58, Fo(V, 204, 210, 216, 246, 252, 258) + Fo(V7, 12, 30, 48, 426, 450, 474) + Fo('memoriam', 136)),
 (59, 70, Fo('parade1945', 159) + Fo(M, 24, 36, 48, 246, 264, 330) + Fo(V, 486) + Fo(SD, 1400) + Fo('b29raid1950', 16, 216, 244)),
 (71, 75, Fo('pentagon8374', 12, 28, 48, 92, 112, 232, 244, 272, 284) + Fo('ourcities', 184)),
 (76, 83, Fo('marshall_gb', 42, 54, 102, 258, 282, 324, 342, 354, 492, 546) + Fo('noordam1948', 60, 72, 84, 108)),
 (84, 92, Fo('truman1949', 160, 300) + Fo('un1945', 250) + Fo('b29raid1950', 108, 124) + Fo('pentagon8374', 304, 320, 336, 512) + Fo(S8, 280, 288, 324) + Fo('b29raid1950', 52, 64, 92, 248) + Fo(S8, 300) + Fo('parade1945', 159)),
 (93, 105, Fo(V, 204, 246, 324, 360, 384, 426, 450, 462, 522, 528, 552) + Fo(V7, 492, 510, 528, 546, 570, 590) + Fo('memoriam', 148, 152, 188, 192)),
 (106, 118, Fo('review1949.mpeg', 374, 408, 412) + Fo(M, 30, 60, 100, 160, 192, 210, 234, 300, 324, 342) + Fo('newsmag1950', 760, 776) + Fo('atomspeace', 228, 264) + Fo('newsmag1950', 820, 836) + Fo('atomspeace', 192, 204, 216)),
 (119, 130, Fo('warpeace1950', 150, 162, 174, 186, 258, 300, 312, 324, 336) + Fo('korea_cb105', 120, 140, 160, 320, 520, 780, 790) + Fo('inchon8251', 72, 140, 172, 240, 292) + Fo('attlee1950', 120, 128, 164)),
 (131, 141, Fo('ivy', 660, 670, 1280, 1300, 1320, 1440) + Fo('newsmag1950', 840) + Fo('duckcover', 96, 136, 200, 376, 390, 448, 512) + Fo('ourcities', 240) + Fo('atomspeace', 198, 210, 360, 372) + Fo('ike1953', 420, 440, 540, 580) + Fo('warpeace1950', 342, 354)),
 (142, 149, Fo('atomspeace', 180, 246, 252, 258) + Fo(S8, 320) + Fo('hanford', 200, 220)),
 (150, 154, Fo(V, 552, 558) + Fo('crossroads_nr', 372) + Fo('b29raid1950', 248) + Fo('ivy', 1100) + Fo('duckcover', 400) + Fo('trinity', 46) + Fo('un1945', 260) + Fo('marshall_gb', 642, 654) + Fo(V7, 600) + Fo('naga3243', 40) + Fo('crossroads_nr', 260)),
]
pools = [(a, z, [x for x in p if free(x)]) for a, z, p in pools]

# second half of portrait beats: matching newsreel footage of the same person / place
PHOTO_FOOT = {33: Fo('clay_speaks', 16), 38: Fo('hanford', 88), 45: Fo('crossroads_nr', 215), 47: Fo(M, 144),
              48: Fo('un1945', 90), 49: Fo('un1945', 15), 53: Fo(V, 210), 74: Fo('pentagon8374', 220), 78: Fo('pentagon8374', 288),
              85: Fo('truman1949', 400), 90: Fo('un1945', 282), 97: Fo(V, 360), 100: Fo(V, 294), 110: Fo(M, 54),
              128: Fo('attlee1950', 124), 129: Fo('inchon8251', 264), 135: Fo('atomspeace', 108), 121: Fo('b29raid1950', 56), 122: Fo('b29raid1950', 20)}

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

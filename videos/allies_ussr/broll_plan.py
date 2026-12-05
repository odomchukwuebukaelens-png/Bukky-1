import json, re, os, math, subprocess
os.chdir('/home/user/Bukky-1/videos/allies_ussr')
beats = json.load(open('beats.json'))
fp = json.load(open('footage_plan.json'))
ov = json.load(open('photo_overrides.json')) if os.path.exists('photo_overrides.json') else {}
art = json.load(open('media/photos/art_search.json')) if os.path.exists('media/photos/art_search.json') else {}
qof = {b['id']: b['params'].get('q') for b in beats}

def photos_for(a, z):
    out = []
    for k, v in ov.items():
        n = int(k.rstrip('b'))
        if a <= n <= z and v.get('file'): out.append(dict(v))
    return out

def Fo(src, *ts): return [{"foot": [src, t]} for t in ts]
NW, NS, Y1, Y2, PO, SB, MN = 'nazis_war_russia1941.mp4', 'nazis_strike.mp4', 'yalta1.mp4', 'yalta2.mp4', 'potsdam.mp4', 'siberia1918.mp4', 'mannerheim1940.mp4'
IR1, IR3, CV, LR, KF, CR = 'inside_russia1.mp4', 'inside_russia3.mp4', 'convoy1942.mp4', 'llrail.mp4', 'korea_f86.mp4', 'crossroads3.mp4'
SIB = Fo(SB, 92, 182, 212, 422, 602, 632, 692, 872, 1142, 1352, 1502, 1652, 1742, 1802, 1922, 2042, 2432, 2462, 2702, 2762, 3032, 3092, 3452, 3482, 3692, 4082, 4112, 4292, 4352, 4412, 4562, 4592, 4922)
WINTER = Fo(MN, 425, 455, 485, 515, 545, 755, 785, 905, 935, 1085, 1115, 1235, 1415, 1565, 1925, 1955, 2225, 2255, 2285, 2525, 2555, 3455, 3485, 3515)
YALTA = Fo(Y1, 18, 28, 48, 58, 124, 146, 160, 168, 188, 200, 210, 222, 236, 248, 266, 282, 300, 340, 356, 392) + Fo(Y2, 10, 60, 100, 140, 186, 232, 258, 290, 330, 346)
POTS = Fo(PO, 20, 30, 50, 66, 80, 140, 176, 194, 210, 276, 284, 304, 376, 448)
pools = [
 (0, 12, Fo(NW, 8, 12, 18, 26, 58, 62, 66) + Fo(NS, 1745, 1765, 1782, 1802, 1822, 1902, 2122, 2182, 2402, 2422) + Fo(Y1, 192, 264) + Fo(PO, 48, 88) + Fo(CV, 24, 42) + Fo('berlin_siege1948.mp4', 34, 44, 50)),
 (13, 21, Fo(NS, 1302, 1338, 1382, 1562, 1582, 1662, 1742, 1802, 1862, 1882, 2122, 2202, 2222)),
 (22, 26, SIB[:6] + WINTER[:5] + POTS[:5]),
 (27, 39, SIB),
 (40, 51, SIB[16:] + Fo(IR3, 252, 264, 276)),
 (52, 66, Fo(IR3, 340, 352, 364, 388, 412, 430, 446, 458, 470, 660, 686, 698, 712, 722) + Fo(IR1, 156, 168, 192, 420) + Fo('inside_russia2.mp4', 24, 36, 48, 100)),
 (67, 72, Fo(IR1, 482, 494)),
 (73, 79, Fo('envoy1933.mp4', 12, 18, 28, 40, 50, 58, 64, 70, 78, 84, 90) + Fo('recog1933.mp4', 10, 20, 44, 56, 70, 76)),
 (80, 99, WINTER + Fo(NW, 96, 101, 106) + Fo(IR1, 360, 405, 412, 422) + Fo('divide3.mp4', 170, 205, 650, 770)),
 (100, 104, Fo('BattleOfRussiaI.mp4', 1280, 1290, 1300, 1330) + Fo(NW, 10, 60, 66)),
 (105, 116, Fo(CV, 8, 20, 26, 32, 38, 44, 50) + Fo(LR, 432, 440, 452, 462, 472, 662, 672, 682) + Fo('lendlease_bill1941.mp4', 20, 30, 40)),
 (117, 124, YALTA),
 (125, 133, POTS + Fo(Y1, 192, 270)),
 (134, 140, POTS[6:] + Fo(CV, 26, 44)),
 (141, 146, Fo(PO, 48, 56, 64, 72, 80, 88, 150, 176, 200, 216) + Fo(Y1, 200, 296)),
 (147, 150, Fo(CR, 18, 28, 40, 52, 140, 160, 412, 428, 488, 500, 520, 644, 650)),
 (151, 158, Fo(KF, 82, 104, 112, 140, 170, 182, 200, 244, 282, 296, 360, 372, 462, 472, 482, 512, 532, 542, 552)),
 (159, 164, Fo(SB, 92, 2462, 4562) + Fo(MN, 935, 2285) + Fo(NS, 1745, 2402) + Fo(Y1, 264, 192) + Fo(KF, 462, 482) + Fo(CR, 650) + Fo(CV, 24)),
]
def dur(i): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + 0.32
use = {}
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
    pool = next(p for a, z, p in pools if a <= i <= z) + photos_for(*next((a, z) for a, z, p in pools if a <= i <= z))
    d = dur(i); n = math.ceil(d / 5.6)
    entry = {}
    own = set()
    if str(i) in fp: own.add((fp[str(i)]['src'], fp[str(i)]['t']))
    if b['type'] == 'photo' and not ov.get(str(i), {}).get('skip'):
        entry = {"q": b['params']['q']}
    elif str(i) not in fp:
        # say / title / doc / ledger / unmatched foot: main b-roll is footage when beat is long enough to split
        pass
    if n < 2:
        if entry: br[str(i)] = entry
        continue
    if not entry and str(i) not in fp:
        entry = pick(pool, own)
        if 'foot' in entry: own.add(tuple(entry['foot']))
    more = []
    for _ in range(min(n - 2, 5)):
        e = pick(pool, own)
        if 'foot' in e: own.add(tuple(e['foot']))
        if e.get('file'): own.add(e['file'])
        more.append(e)
    if more: entry['more'] = more
    br[str(i)] = entry
json.dump(br, open('broll.json', 'w'), ensure_ascii=False, indent=1)
print('entries', len(br), 'foot items', sum(json.dumps(v).count('"foot"') for v in br.values()))

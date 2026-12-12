import json, os, math, subprocess, re
os.chdir('/home/user/Bukky-1/videos/ford_en')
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
SJ = json.load(open('media/photos/search.json')) if os.path.exists('media/photos/search.json') else {}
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

def Fc(src, cb, *ts): return [{"foot": [src if '.' in src else src + '.mp4', t], "cropb": cb} for t in ts]
def Rc(src, a, b, step, cb): return Fc(src, cb, *range(a, b, step))
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}

def G(*prefixes):
    return C(*[f'{p}_{i}.jpg' for p in prefixes for i in range(3) if f'{p}_{i}.jpg' not in REJ])
REJ = set(json.load(open('photo_reject.json'))) if os.path.exists('photo_reject.json') else set()
MI = lambda a, b, s=8: Rc('mirror', a, b, s, 0.08)
FS = lambda a, b, s=8: Rc('fordstock', a, b, s, 0.08)
F20 = lambda a, b, s=8: Rc('ford2040', a, b, s, 0.1)
SEL = lambda a, b, s=10: R('fordselc', a, b, s)
YJ, NP, NS, PR = 'yourjob45', 'naziplan45', 'nazistrike43', 'prelude42'
M1 = MI(20, 150) ; M2 = MI(180, 480) ; M3 = MI(500, 1000, 9) ; M4 = MI(1100, 1600, 10) ; M5 = MI(1600, 2060, 10)
FAIR = FS(8, 90) ; MIL = FS(104, 220, 9) ; QUAD = FS(304, 456) ; FS4 = FS(480, 592)
PLANE = F20(8, 56) ; DRAFT = F20(56, 72) ; FACT = F20(88, 120) ; ROUGE = F20(128, 200) ; ASM = F20(208, 264) ; GAR = F20(272, 336) ; MODA = F20(368, 432)
T1 = SEL(120, 440) ; T2 = SEL(440, 720) ; PEOP = SEL(800, 1000) + SEL(1040, 1320) ; AIR = SEL(1380, 1700) ; RUR = SEL(1760, 1920) + SEL(2040, 2340)
WIL = R('willow43', 16, 672, 10)
BOR = R('bor1', 1290, 1590, 8)
KAI = R(YJ, 180, 240, 8) ; WEI = R(YJ, 480, 534, 8) ; BEER = R(YJ, 672, 702, 8) ; RALLY = R(YJ, 540, 600, 10)
NPE = R(NP, 336, 372, 8) + R(NP, 420, 452, 8) + R(NP, 468, 572, 9) + R(NP, 588, 670, 9)
NP33 = R(NP, 790, 850, 8) + R(NP, 910, 1030, 9) + R(NP, 1050, 1120, 10) + R(NP, 1160, 1280, 12)
B27 = Rc('berlin27a', 140, 300, 10, 0.18) + Rc('berlin27a', 500, 800, 10, 0.18)
B27B = Rc('berlin27b', 20, 360, 10, 0.18)
NS33 = Fo(NS, 920, 935, 995, 1100, 1145, 1190, 1220, 1235)
PRE = R(PR, 1144, 1250, 12)
pools = [
 (0, 8, mix1(NS33[:4] + NPE[:4] + FAIR[:4] + T1[:4], G('Henry_Ford_1919', 'Beer_Hall_Putsch_1923', 'The_International_Jew_Dearborn'))),
 (9, 21, mix1(QUAD + M1 + ASM + FACT + T1[4:] + M2[:14] + DRAFT, G('Ford_Model_T_1910s', 'Highland_Park_Ford_Plant_assembly_line_1913', 'Ford_five_dollar_day', 'Edsel_Ford', 'Peace_Ship_Oscar_II_Ford_1915', 'Chicago_Tribune_1919', 'Thomas_Edison_Henry_Ford'))),
 (22, 38, mix1(PEOP + T2 + M2[14:] + M3[:20] + B27[:10], G('Dearborn_Independent', 'Ernest_Liebold', 'Protocols_of_the_Elders_of_Zion', 'Der_internationale_Jude_Ford', 'Ford_dealership_1920s', 'Dearborn_Michigan_1920s', 'Louis_Marshall_American_Jewish_Committee'))),
 (39, 46, mix1(NPE[4:] + KAI + WEI + BEER + B27[10:] + PRE[:4], G('Baldur_von_Schirach_Nuremberg_trial'))),
 (47, 53, mix1(MODA + RUR[:20] + M3[20:] + AIR[:8], G('Aaron_Sapiro'))),
 (54, 61, mix1(NP33 + RALLY + B27B[:10] + ROUGE + PRE[4:], G('Ford_Werke_K_ln', 'Konrad_Adenauer_1930', 'Ford_River_Rouge_Complex_1930s'))),
 (62, 66, mix1(M4[:20] + FAIR[4:] + AIR[8:20], G('Order_of_the_German_Eagle', 'James_D_Mooney', 'Henry_Ford_1946'))),
 (67, 79, mix1(WIL + PLANE + BOR + MIL[:6], G('Willow_Run_bomber_plant', 'Charles_Lindbergh_America_First', 'Ford_V3000', 'Ostarbeiter'))),
 (80, 89, mix1(FS4 + M5[:20] + MIL[6:] + B27B[10:], [])),
 (90, 100, mix1(GAR + M4[20:] + M5[20:] + RUR[20:] + AIR[20:], [])),
]
def bad(x):
    return False
pools = [(a, z, [x for x in p if not ('foot' in x and bad(x)) and (('file' in x and x['file'] not in OVR) or ('foot' in x and free(x)))]) for a, z, p in pools]
def dur(i): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', (f'audio/wav/beat_{i:03d}.wav' if os.path.exists(f'audio/wav/beat_{i:03d}.wav') else f'audio/beats/beat_{i:03d}.mp3')])) + GAP
use = {}
USED = []
def pick(pool, avoid):
    for x in pool:
        k = json.dumps(x, sort_keys=True)
        if x.get('file') and x['file'] in avoid: continue
        if 'foot' in x and tuple(x['foot']) in avoid: continue
        if use.get(k, 0) > 0: continue
        if 'foot' in x and any(s == x['foot'][0] and abs(tt - x['foot'][1]) < 5 for s, tt in USED): continue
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

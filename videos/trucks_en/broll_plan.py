import json, os, math, subprocess, re
os.chdir('/home/user/Bukky-1/videos/trucks_en')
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
HU = lambda a, b, s=8: Rc('hungary30', a, b, s, 0.1)
BU = lambda a, b, s=8: Rc('budapest30', a, b, s, 0.08)
HRUR = HU(120, 150) + HU(180, 240) + HU(260, 360) + HU(400, 480)
HPEO = HU(520, 640) + HU(680, 696) + HU(720, 744, 6) + HU(820, 870)
BUD1 = BU(10, 160) ; BUD2 = BU(160, 300)
A6, A7, WB, DM, PL = 'ausch_ex8556', 'ausch_ex8557', 'westerbork44', 'deathmills45', 'afs_ploesti44.mpeg'
A6ok = R(A6, 48, 96, 8) + R(A6, 136, 176, 8) + R(A6, 184, 324, 8) + R(A6, 352, 420, 8) + R(A6, 432, 476, 8)
A7ok = Fo(A7, 8, 14, 20, 40) + R(A7, 152, 192, 8) + R(A7, 216, 370, 8) + Fo(A7, 392, 472, 480) + R(A7, 488, 530, 8) + R(A7, 600, 650, 8)
TRAIN = R(WB, 64, 700, 16)
AIR = R(PL, 60, 110, 8) + R(PL, 192, 300, 7) + R(PL, 312, 380, 7) + R(PL, 384, 530, 8)
TUR = R('turkey_breaks44', 42, 112, 7)
IST = R('mideast40', 528, 580, 8)
EGY = R('mideast40', 32, 150, 9) + R('mideast40', 176, 240, 9)
JER = R('mideast40', 272, 300, 8) + R('mideast40', 384, 520, 9)
CAI = R('cairo43', 360, 412, 6) + R('cairo43', 420, 534, 8)
NSM = Fo('nazistrike43', 920, 935, 995, 1190, 1220, 1235)
DIV = R('divide43', 2050, 2290, 10)
SURV = R(DM, 100, 160, 8)
DP = R('dp45', 56, 198, 10)
EAST = R('bor1', 1290, 1590, 9)
ENNS = R('enns45', 17, 130, 9) + R('enns45', 408, 600, 9)
SAL = R('salzburg45', 12, 264, 10)
LOOT = R('loot45', 20, 76, 8) + R('loot45', 108, 230, 9)
EICH = R('eich61', 8, 100, 8) + R('1961-04-13_Eichmann_trial', 12, 100, 9)
PW = R('postwar47', 84, 174, 14) + R('postwar47', 200, 336, 14) + R('postwar47', 340, 476, 14) + R('postwar47', 558, 806, 14)
pools = [
 (0, 8, mix1(BUD1[:6] + HPEO[:4] + TRAIN[:4] + A6ok[:4], G('Joel_Brand', 'Sv_bhegy_Budapest', 'Adolf_Eichmann_1942', 'Hungarian_Jews_ghetto_1944'))),
 (9, 22, mix1(HRUR + HPEO[4:] + BUD1[6:] + NSM + DIV[:6], G('Mikl_s_Horthy', 'Budapest_1944_yellow_star', 'Hungarian_Jews_ghetto_1944', 'Kamianets_Podilskyi_massacre', 'Edmund_Veesenmayer', 'Dieter_Wisliceny', 'Rudolf_Kasztner'))),
 (23, 31, mix1(BUD2 + TUR + IST + CAI[:4], G('Heinrich_Himmler_1944', 'Istanbul_1940s', 'Joel_Brand'))),
 (32, 36, mix1(TRAIN[4:] + A6ok[4:] + A7ok[:14], G('Auschwitz_Album_Hungarian_Jews', 'Birkenau_ramp_1944'))),
 (37, 48, mix1(EGY + CAI[4:] + AIR + A7ok[14:], G('Moshe_Sharett', 'Lord_Moyne', 'Winston_Churchill_1944', 'Anthony_Eden_1944', 'Rudolf_Vrba', 'Alfred_Wetzler'))),
 (49, 66, mix1(HPEO + BUD2[8:] + SURV + DP + SAL[:10], G('Kurt_Becher_SS', 'Weiss_Manfr_d_works_Csepel', 'Kasztner_train', 'Bergen_Belsen_1945', 'Saly_Mayer', 'Rudolf_Kasztner'))),
 (67, 73, mix1(EAST + BUD1[10:] + DIV[6:], G('Arrow_Cross_Budapest_1944', 'Ferenc_Sz_lasi', 'Raoul_Wallenberg', 'Carl_Lutz', 'Glass_House_Budapest_Vad_sz', 'Shoes_on_the_Danube_Bank', 'Ott_Komoly', 'Siege_of_Budapest_1945'))),
 (74, 81, mix1(ENNS + LOOT + SAL[10:], G('Hungarian_Gold_Train', 'Heinrich_Himmler_1944'))),
 (82, 91, mix1(JER + EICH + PW[:10], G('Benjamin_Halevi_judge', 'Adolf_Eichmann_trial_1961'))),
 (92, 99, mix1(TRAIN[30:] + HPEO[10:] + PW[10:] + JER[8:] + DP[6:], [])),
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

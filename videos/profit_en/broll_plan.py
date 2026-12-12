import json, os, math, subprocess, re
os.chdir('/home/user/Bukky-1/videos/profit_en')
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
A6, A7, PL = 'ausch_ex8556', 'ausch_ex8557', 'afs_ploesti44.mpeg'
A6ok = R(A6, 48, 96, 8) + R(A6, 136, 176, 8) + R(A6, 184, 324, 8) + R(A6, 352, 420, 8) + R(A6, 432, 476, 8)
A7ok = Fo(A7, 8, 14, 20, 40) + R(A7, 152, 192, 8) + R(A7, 216, 370, 8) + Fo(A7, 392, 472, 480) + R(A7, 488, 530, 8) + R(A7, 600, 650, 8)
AIR = R(PL, 60, 110, 8) + R(PL, 192, 300, 7) + R(PL, 312, 380, 7) + R(PL, 384, 530, 8)
NP = 'naziplan45'
NPE = R(NP, 336, 372, 8) + R(NP, 420, 452, 8) + R(NP, 468, 572, 9) + R(NP, 588, 670, 9)
NP33 = R(NP, 790, 850, 8) + R(NP, 910, 1030, 9) + R(NP, 1050, 1120, 10) + R(NP, 1160, 1280, 12)
NSM = Fo('nazistrike43', 920, 935, 995, 1190, 1220, 1235)
RU = R('ruhr48', 24, 100, 10) + R('ruhr48', 120, 140, 8) + R('ruhr48', 156, 260, 10) + R('ruhr48', 276, 340, 10)
TRAIN = R('westerbork44', 64, 700, 16)
SURV = R('deathmills45', 100, 160, 8)
DP = R('dp45', 56, 198, 10)
DIV = R('divide43', 2050, 2290, 10) + R('divide43', 2890, 3330, 12)
LOOT = R('loot45', 20, 76, 8) + R('loot45', 108, 230, 9)
GOE = R('goering46', 28, 154, 9) + R('goering46', 465, 595, 12)
NUR = R('nuremb45', 8, 76, 7)
KT = R('krupptrial47', 48, 148, 8) + R('krupptrial47', 160, 220, 8)
FL = R('flick47', 60, 330, 9) + R('flick47', 336, 405, 8)
PO = R('pohltrial47', 36, 220, 9) + R('pohltrial47', 228, 490, 10)
PW = R('postwar47', 84, 174, 12) + R('postwar47', 200, 336, 12) + R('postwar47', 340, 476, 12) + R('postwar47', 558, 806, 12)
pools = [
 (0, 9, mix1(A6ok[:6] + TRAIN[:4] + A7ok[:4] + RU[:4], G('IG_Farben_Buna_Werke_Monowitz', 'Monowitz_concentration_camp', 'Auschwitz_aerial_reconnaissance_1944', 'Zyklon_B_cans_Auschwitz_museum', 'Topf_und_S_hne_crematorium_oven'))),
 (10, 20, mix1(NP33 + NPE + NSM + RU[4:12], G('IG_Farben_building_Frankfurt', 'Carl_Krauch', 'Hermann_G_ring_Four_Year_Plan', 'Fritz_ter_Meer', 'Standard_Oil_New_Jersey', 'BASF_Ludwigshafen', 'Bayer_Leverkusen', 'IG_Farben_Buna_Werke_Monowitz'))),
 (21, 31, mix1(A6ok[6:20] + A7ok[4:14] + AIR, G('Monowitz_concentration_camp', 'Primo_Levi', 'Elie_Wiesel_Buchenwald_1945', 'Auschwitz_aerial_reconnaissance_1944'))),
 (32, 39, mix1(A7ok[14:] + DIV[:12] + LOOT[:8], G('Siemens_Bobrek', 'Krupp_Essen_1945_ruins', 'Oswald_Pohl', 'Kanada_warehouse_Auschwitz', 'Auschwitz_museum_hair', 'Reichsbank_Berlin'))),
 (40, 51, mix1(A6ok[20:] + SURV + DIV[12:24] + NUR, G('Zyklon_B_cans_Auschwitz_museum', 'Bruno_Tesch', 'Kurt_Gerstein', 'Auschwitz_Birkenau_crematorium_ruins'))),
 (52, 58, mix1(SURV[4:] + TRAIN[4:12] + DP[:6], G('Topf_und_S_hne_crematorium_oven', 'Erinnerungsort_Topf_und_S_hne', 'Auschwitz_Birkenau_crematorium_ruins'))),
 (59, 67, mix1(NUR + GOE + KT + PO[:12], G('IG_Farben_trial_Nuremberg', 'Otto_Ambros', 'Alfried_Krupp_1948', 'Oswald_Pohl'))),
 (68, 77, mix1(PW[:20] + FL + PO[12:] + RU[12:], G('Landsberg_prison', 'John_J_McCloy', 'Alfried_Krupp_1948', 'Friedrich_Flick', 'Fritz_ter_Meer', 'BASF_Ludwigshafen', 'Bayer_Leverkusen', 'IG_Farben_building_Frankfurt'))),
 (78, 88, mix1(PW[20:] + DP[6:] + KT[10:] + TRAIN[12:], G('Norbert_Wollheim', 'Memorial_to_the_Murdered_Jews_of_Europe', 'Erinnerungsort_Topf_und_S_hne', 'IG_Farben_building_Frankfurt'))),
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

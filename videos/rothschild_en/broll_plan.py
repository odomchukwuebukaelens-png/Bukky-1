import json, os, math, subprocess, re
os.chdir('/home/user/Bukky-1/videos/rothschild_en')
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
AU = lambda a, b, s=8: Rc('austria38', a, b, s, 0.2)
AN = lambda a, b, s=8: Rc('anschluss38', a, b, s, 0.1)
PA = lambda a, b, s=8: Rc('paris40', a, b, s, 0.1)
VSTREET = AU(75, 125, 8) + AU(150, 170, 8)
VCROWD = AU(15, 66, 8) + AU(180, 250, 8) + AU(276, 330, 8)
VCROWD2 = AU(435, 530, 8) + AU(540, 675, 9)
ANS1 = AN(39, 130) + AN(130, 220)
ANS2 = AN(221, 326) + AN(364, 470)
NSA = Fo('nazistrike43', 1085, 1100, 1115, 1130, 1145)
NPR = Fo('nazistrike43', 920, 935, 995, 1190, 1220, 1235)
PRG39 = R('nazistrike43', 1288, 1350, 6) + Fo('nazistrike43', 1360, 1368, 1376, 1384, 1392) + R('nazistrike43', 1416, 1450, 7)
SUD = R('sudeten38', 60, 216, 9) + R('sudeten38', 300, 540, 10)
CRI = R('crisis38', 12, 48, 6) + R('crisis38', 72, 116, 6)
IND = R('czech51', 264, 312, 8) + R('czech51', 432, 480, 8)
CZPOST = R('czech51', 336, 372, 8) + R('czech51', 384, 396, 6) + R('czech51', 480, 516, 8)
KIN = Rc('kinder38', 12, 80, 7, 0.2) + Rc('kinder38', 96, 152, 7, 0.2) + Rc('kinder38', 156, 270, 8, 0.2)
EICH = R('eich61', 8, 100, 8)
FR1 = R('divide43', 2050, 2290, 10) + R('divide43', 2410, 2560, 10)
FR2 = R('divide43', 2890, 2950, 10) + R('divide43', 3070, 3170, 10) + R('divide43', 3220, 3330, 10)
PAR1 = PA(18, 150, 9)
PAR2 = PA(162, 260, 9) + PA(306, 372, 9)
LOOT = R('loot45', 20, 76, 8) + R('loot45', 108, 230, 9)
GOE = R('goering46', 28, 154, 9)
LON = R('london39', 9, 75, 6)
ENG = R('crisis38', 72, 116, 6)
ENNS = R('enns45', 17, 130, 9) + R('enns45', 408, 600, 9)
SAL45 = R('salzburg45', 216, 270, 9)
A50 = R('austria50', 11, 330, 10) + R('austria50', 341, 470, 10)
PW = R('postwar47', 84, 174, 14) + R('postwar47', 200, 336, 14) + R('postwar47', 340, 476, 14) + R('postwar47', 558, 806, 14)
pools = [
 (0, 8, mix1(VCROWD[:8] + ANS2[:6] + NSA, G('Louis_Nathaniel_de_Rothschild', 'Hotel_Metropole_Wien_Gestapo', 'Anschluss_sterreich_1938_Wien', 'Heldenplatz_1938'))),
 (9, 18, mix1(VSTREET + CRI[:4], G('Mayer_Amschel_Rothschild', 'Nathan_Mayer_Rothschild', 'Salomon_Mayer_von_Rothschild', 'Creditanstalt_Wien', 'Palais_Albert_Rothschild_Wien', 'Die_Rothschilds_1940_film'))),
 (19, 31, mix1(VCROWD[8:] + ANS1 + NSA[3:] + NPR[:3], G('Wien_1938_Juden_Reibpartie', 'Anschluss_sterreich_1938_Wien', 'Heldenplatz_1938', 'Hotel_Metropole_Wien_Gestapo', 'Neue_Burg_Wien'))),
 (32, 39, mix1(IND + PRG39 + SUD[:10] + CRI[4:], G('V_tkovice_ironworks', 'Reichswerke_Hermann_G_ring'))),
 (40, 48, mix1(VCROWD2 + ANS2[6:] + KIN + EICH[:4] + NPR[3:], G('Adolf_Eichmann_1942', 'Palais_Albert_Rothschild_Wien', 'Kristallnacht_Wien_1938_synagogue'))),
 (49, 55, mix1(FR1 + FR2[:10] + PAR1, G('German_troops_Paris_1940_Arc_de_Triomphe', '_douard_de_Rothschild', 'Guy_de_Rothschild', 'Ch_teau_de_Ferri_res'))),
 (56, 68, mix1(PAR2 + LOOT[:10] + GOE + FR2[10:], G('Jeu_de_Paume_1940s', 'Rose_Valland', 'Hermann_G_ring_1940_portrait', 'Ch_teau_Lafite_Rothschild', 'Ch_teau_Mouton_Rothschild', 'Philippe_de_Rothschild', 'F_hrermuseum_Linz_model'))),
 (69, 72, mix1(LON + ENG + KIN[20:], G('Waddesdon_Manor', 'Lionel_de_Rothschild', 'Die_Rothschilds_1940_film'))),
 (73, 81, mix1(LOOT[10:] + ENNS[:16] + SAL45 + CZPOST + IND[6:], G('Altaussee_salt_mine_1945', 'Monuments_Men_1945', 'Neuschwanstein_1945_art', 'F_hrermuseum_Linz_model'))),
 (82, 93, mix1(A50 + ENNS[16:] + EICH[4:] + PW, G('Morzinplatz_Mahnmal', 'Leopold_Figl', 'Adolf_Eichmann_trial_1961'))),
 (94, 101, mix1(VCROWD2[10:] + PAR2[8:] + A50[20:] + PW[10:], G('Johannes_Vermeer_The_Astronomer_Louvre'))),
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

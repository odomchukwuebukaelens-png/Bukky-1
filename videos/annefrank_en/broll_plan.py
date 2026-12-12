import json, os, math, subprocess, re
os.chdir('/home/user/Bukky-1/videos/annefrank_en')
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
HO = lambda a, b, s=8: Rc('holland40', a, b, s, 0.1)
INV = HO(20, 88) + HO(100, 168) + HO(172, 270) + HO(280, 316)
OAM = R('oudams20', 20, 28, 6) + R('oudams20', 50, 68, 6) + R('oudams20', 98, 118, 6) + R('oudams20', 128, 158, 6) + Fo('oudams20', 170)
NP = 'naziplan45'
NPE = R(NP, 336, 372, 8) + R(NP, 420, 452, 8) + R(NP, 468, 572, 9) + R(NP, 588, 670, 9)
NP33 = R(NP, 790, 850, 8) + R(NP, 910, 1030, 9) + R(NP, 1050, 1120, 10) + R(NP, 1160, 1280, 12)
NSM = Fo('nazistrike43', 920, 935, 995, 1190, 1220, 1235)
PRE = R('prelude42', 1144, 1250, 12)
DEP = Fo('deport42.webm', 2, 9, 16)
TRAIN = R('westerbork44', 64, 700, 16)
SURV = R('deathmills45', 100, 160, 8)
DP = R('dp45', 56, 198, 10)
DIV = R('divide43', 2050, 2290, 10) + R('divide43', 2890, 3330, 12)
PW = R('postwar47', 84, 174, 12) + R('postwar47', 200, 336, 12) + R('postwar47', 340, 476, 12) + R('postwar47', 558, 806, 12)
pools = [
 (0, 9, mix1(OAM[:4] + INV[:4] + TRAIN[:4] + DEP[:1] + NPE[:4] + DIV[:3], G('Prinsengracht_263', 'Anne_Frank', 'Secret_Annex_bookcase', 'Westerbork_1942', 'Anne_Frank_House_Amsterdam'))),
 (10, 18, mix1(NP33 + NSM + INV[4:] + OAM[4:8] + PRE, G('Frankfurt_am_Main_1920s', 'Otto_Frank', 'Edith_Frank', 'Margot_Frank', 'Opekta', 'Merwedeplein_Amsterdam', 'Montessori_school_Amsterdam_Niersstraat', 'Rotterdam_bombing_1940', 'German_troops_Amsterdam_1940', 'Jodenster_yellow_star_Netherlands'))),
 (19, 29, mix1(NPE + DIV[:12] + OAM[8:12], G('Lippmann_Rosenthal_Sarphatistraat', 'Amsterdam_Jewish_quarter_1941', 'Razzia_Amsterdam_1941', 'Amsterdam_Centraal_1940s', 'Amsterdam_canal_1930s'))),
 (30, 38, mix1(OAM[12:] + DIV[12:20] + PRE[6:], G('Anne_Frank_House_Amsterdam', 'Westerkerk_Amsterdam', 'Miep_Gies', 'Bep_Voskuijl', 'Victor_Kugler', 'Johannes_Kleiman', 'Jan_Gies', 'Anne_Frank_diary'))),
 (39, 51, mix1(TRAIN[4:24] + DEP[1:] + DIV[20:], G('Joodsche_Raad_Amsterdam', 'Hollandsche_Schouwburg', 'Westerbork_transit_camp', 'Westerbork_1942', 'Ans_van_Dijk'))),
 (52, 60, mix1(OAM + INV[10:20] + PRE[3:], G('Johannes_Kleiman', 'Victor_Kugler', 'Otto_Frank', 'Prinsengracht_263', 'Karl_Silberbauer', 'Miep_Gies', 'Secret_Annex_bookcase'))),
 (61, 72, mix1(TRAIN[24:] + SURV + DP, G('Westerbork_transit_camp', 'Auschwitz_Birkenau_ramp', 'Bergen_Belsen_1945', 'Anne_Frank_grave_Bergen_Belsen', 'Amsterdam_liberation_1945'))),
 (73, 87, mix1(PW[:24] + DP[8:] + R('postwar47', 90, 470, 12), G('Otto_Frank', 'Ans_van_Dijk', 'Joodsche_Raad_Amsterdam', 'Simon_Wiesenthal', 'Willem_van_Maaren', 'Ans_van_Dijk', 'Karl_Silberbauer', 'Ad_van_Liempt'))),
 (88, 100, mix1(PW[24:] + OAM[6:] + DP[14:] + R('postwar47', 563, 806, 12), G('Merwedeplein_Amsterdam', 'Westerkerk_Amsterdam', 'Opekta', 'Het_Achterhuis_first_edition', 'Anne_Frank_diary', 'Anne_Frank_Fonds_Basel', 'Anne_Frank_statue_Westerkerk', 'Anne_Frank_House_Amsterdam'))),
 (101, 111, mix1(DIV[24:] + TRAIN[30:] + PW[30:] + INV[20:], G('Lippmann_Rosenthal_Sarphatistraat', 'Amsterdam_Centraal_1940s', 'Anne_Frank_statue_Westerkerk'))),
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

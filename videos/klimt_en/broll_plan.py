import json, os, math, subprocess, re
os.chdir('/home/user/Bukky-1/videos/klimt_en')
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
DN = lambda a, b, s=7: Rc('danube30', a, b, s, 0.1)
VIE = DN(236, 270) + DN(288, 300, 6) + DN(320, 345) + DN(400, 430)
BEL = DN(350, 398, 6)
DANUBE = DN(448, 630, 9) + DN(672, 735, 9) + DN(752, 798, 9) + DN(816, 860, 9)
VSTREET = AU(75, 125, 8) + AU(150, 170, 8)
VCROWD = AU(15, 66, 8) + AU(180, 250, 8) + AU(276, 330, 8)
VCROWD2 = AU(435, 530, 8) + AU(540, 675, 9)
ANS = AN(39, 98) + AN(130, 220) + AN(221, 326) + AN(364, 470)
LOOT = R('loot45', 20, 76, 8) + R('loot45', 108, 230, 9)
ENNS = R('enns45', 17, 130, 9) + R('enns45', 408, 600, 9)
SAL = R('salzburg45', 12, 264, 10)
A50 = R('austria50', 11, 330, 10) + R('austria50', 341, 470, 10)
GOE = R('goering46', 28, 154, 9)
PW = R('postwar47', 84, 174, 12) + R('postwar47', 200, 336, 12) + R('postwar47', 340, 476, 12) + R('postwar47', 558, 806, 12)
pools = [
 (0, 9, mix1(BEL[:3] + VIE[:3], G('Gustav_Klimt_Portrait_of_Adele_Bloch_Bauer_I', 'Neue_Galerie_New_York', 'Ronald_Lauder', 'Adele_Bloch_Bauer_photograph', 'Upper_Belvedere_Vienna', 'Gustav_Klimt'))),
 (10, 18, mix1(VIE[3:] + DANUBE[:8], G('Ringstrasse_Vienna_1900', 'Ferdinand_Bloch_Bauer', 'Gustav_Klimt', 'Vienna_Secession_building', 'Beethoven_Frieze_Klimt', 'Klimt_Jurisprudence', 'Klimt_The_Kiss', 'Emilie_Fl_ge', 'Kunsthistorisches_Museum_Vienna', 'Arnold_Schoenberg'))),
 (19, 28, mix1(BEL[3:] + DANUBE[8:16], G('Gustav_Klimt_Portrait_of_Adele_Bloch_Bauer_I', 'Adele_Bloch_Bauer_photograph', 'Portrait_of_Adele_Bloch_Bauer_II', 'Klimt_Apple_Tree', 'Klimt_Birch_Forest', 'Klimt_Houses_at_Unterach', 'Upper_Belvedere_Vienna'))),
 (29, 46, mix1(VCROWD + ANS + VSTREET + VCROWD2 + LOOT[:6] + GOE, G('Heldenplatz_1938', 'Vienna_1938_Jews_forced_to_scrub', 'Ferdinand_Bloch_Bauer', 'Maria_Altmann', 'Schloss_Immendorf', 'Upper_Belvedere_Vienna', 'Belvedere_Vienna_Klimt_room'))),
 (47, 61, mix1(A50 + LOOT[6:] + ENNS + SAL + PW[:10], G('Upper_Belvedere_Vienna', 'Belvedere_Vienna_Klimt_room', 'Maria_Altmann', 'Hubertus_Czernin', 'E_Randol_Schoenberg', 'Arnold_Schoenberg', 'Klimt_The_Kiss'))),
 (62, 68, mix1(PW[10:] + A50[20:], G('Supreme_Court_of_the_United_States_building', 'E_Randol_Schoenberg', 'Maria_Altmann', 'Gustav_Klimt_Portrait_of_Adele_Bloch_Bauer_I'))),
 (69, 87, mix1(VIE + BEL + DANUBE[16:] + A50[30:], G('Neue_Galerie_New_York', 'Ronald_Lauder', 'Christie_s_Rockefeller_Center', 'Portrait_of_Adele_Bloch_Bauer_II', 'Klimt_Birch_Forest', 'Klimt_Apple_Tree', 'Klimt_Houses_at_Unterach', 'Portrait_of_Wally_Schiele', 'Gurlitt_Cornelius', 'Maria_Altmann', 'Belvedere_Vienna_Klimt_room'))),
 (88, 93, mix1(VCROWD2[8:] + BEL + VIE, G('Gustav_Klimt_Portrait_of_Adele_Bloch_Bauer_I', 'Adele_Bloch_Bauer_photograph', 'Neue_Galerie_New_York'))),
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

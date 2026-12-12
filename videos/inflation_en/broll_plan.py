import json, os, math, subprocess, re
os.chdir('/home/user/Bukky-1/videos/inflation_en')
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
SJ = json.load(open('media/photos/search.json'))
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
YJ, NP, NS, SM, VR, PR = 'yourjob45', 'naziplan45', 'nazistrike43', 'somme16', 'versailles19', 'prelude42'
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}
KAI = R(YJ, 180, 240, 8)
POST18 = R(YJ, 324, 358, 8)
WEI = R(YJ, 480, 534, 8)
BEER = R(YJ, 672, 702, 8)
RALLY = R(YJ, 540, 600, 10)
SOM = R(SM, 1500, 1660, 12) + R(SM, 1700, 1830, 12) + R(SM, 1864, 2330, 14) + R(SM, 2370, 2520, 14) + R(SM, 2610, 2990, 14)
VER = R(VR, 8, 270, 10) + R(VR, 380, 456, 10)
NPE = R(NP, 336, 372, 8) + Fo(NP, 384, 392) + R(NP, 420, 452, 8) + R(NP, 468, 572, 9) + R(NP, 588, 670, 9)
NP33 = R(NP, 790, 850, 8) + Fo(NP, 862, 872) + R(NP, 910, 1030, 9) + R(NP, 1050, 1120, 10) + R(NP, 1160, 1280, 12)
B27 = Rc('berlin27a', 140, 300, 10, 0.18) + Rc('berlin27a', 500, 800, 10, 0.18) + Rc('berlin27a', 800, 1060, 10, 0.18) + Rc('berlin27a', 1080, 1430, 12, 0.18)
B27B = Rc('berlin27b', 20, 360, 10, 0.18) + Rc('berlin27b', 380, 660, 12, 0.18) + Rc('berlin27b', 700, 1000, 12, 0.18) + Rc('berlin27b', 1040, 1350, 12, 0.18) + Rc('berlin27b', 1380, 1440, 12, 0.18)
NS33 = Fo(NS, 1100, 1190, 1220, 1230, 1240, 1250)
PRE = R(PR, 1144, 1250, 12)
pools = [
 (0, 8, mix1(B27[:8] + NPE[:6] + B27B[:6] + B27[-12:] + B27B[-14:], C('German_inflation_1923_banknotes_2.jpg', '100_trillion_mark_banknote_1924_0.jpg', 'Inflation_1923_children_money_1.jpg', 'Beer_Hall_Putsch_1923_0.jpg', 'War_bond_poster_Germany_1917_0.jpg'))),
 (9, 23, mix1(KAI + SOM + POST18, C('Berlin_1914_mobilization_crowd_0.jpg', 'Kaiser_Wilhelm_II_1914_1.jpg', 'Kriegsanleihe_poster_1.jpg', 'Berlin_1914_mobilization_crowd_1.jpg', 'Karl_Helfferich_0.jpg', 'War_bond_poster_Germany_1917_1.jpg', 'Erich_Ludendorff_1.jpg', 'Erich_Ludendorff_0.jpg', 'Erich_Ludendorff_2.jpg', 'German_soldiers_1918_return_0.jpg', 'German_soldiers_1918_return_2.jpg', 'Stab_in_the_back_cartoon_0.jpg', 'Stab_in_the_back_cartoon_1.jpg'))),
 (24, 47, mix1(NPE[6:] + VER + BEER[:2] + WEI + B27B[6:30] + SOM[-10:], C('Hofbr_uhaus_Munich_1920_0.jpg', 'Gottfried_Feder_0.jpg', 'Gottfried_Feder_1.jpg', 'Reichstag_1932_0.jpg', 'Matthias_Erzberger_2.jpg', 'Organisation_Consul_0.jpg', 'Walther_Rathenau_1.jpg', 'Walther_Rathenau_funeral_1922_0.jpg', 'Walther_Rathenau_2.jpg', 'Walther_Rathenau_funeral_1922_1.jpg', 'Walther_Rathenau_1921_1.jpg'))),
 (48, 72, mix1(B27[8:] + B27B[30:80] + POST18[3:], C('Ruhr_occupation_1923_French_soldiers_0.jpg', 'Krupp_Essen_1923_1.jpg', 'Krupp_Essen_1923_0.jpg', 'Ruhr_occupation_1923_French_soldiers_1.jpg', 'Albert_Leo_Schlageter_2.jpg', 'Krupp_Essen_1923_2.jpg', 'Reichsbank_Berlin_1923_0.jpg', 'Rudolf_Havenstein_1.jpg', 'German_inflation_1923_banknotes_0.jpg', 'Hyperinflation_woman_stove_banknotes_0.jpg', 'Notgeld_1923_0.jpg', 'Inflation_1923_children_money_0.jpg', 'Notgeld_1923_1.jpg', 'Hyperinflation_woman_stove_banknotes_1.jpg', 'Notgeld_1923_2.jpg', 'Inflation_1923_children_money_2.jpg', 'Hugo_Stinnes_0.jpg', 'Scheunenviertel_Berlin_0.jpg', 'Scheunenviertel_Berlin_1.jpg'))),
 (73, 83, mix1(BEER[2:] + NPE[30:] + RALLY + PRE[:5] + B27B[80:95], C('B_rgerbr_ukeller_Munich_2.jpg', 'B_rgerbr_ukeller_Munich_0.jpg', 'Adolf_Hitler_1923_0.jpg', 'Odeonsplatz_Munich_1923_0.jpg', 'Rentenmark_1923_0.jpg', 'Adolf_Hitler_1923_1.jpg', 'Rentenmark_1923_1.jpg', 'Festung_Landsberg_1.jpg', 'Mein_Kampf_first_edition_0.jpg'))),
 (84, 97, mix1(B27B[95:] + NP33 + NS33 + PRE[5:], C('Dawes_Plan_1924_1.jpg', 'Charles_G_Dawes_0.jpg', 'Dawes_Plan_1924_0.jpg', 'Dawes_Plan_1924_2.jpg', 'Wall_Street_crash_1929_0.jpg', 'Wall_Street_crash_1929_1.jpg', 'Nazi_election_poster_1932_2.jpg', 'Nazi_election_poster_1932_0.jpg', 'Nazi_election_poster_1932_1.jpg', 'Boycott_Jewish_shops_1933_2.jpg', 'Charles_G_Dawes_2.jpg'))),
]
BAD = set()
def bad(x):
    s, t = x['foot']
    if s == 'naziplan45.mp4' and (896 <= t <= 906 or 1036 <= t <= 1046 or 1126 <= t <= 1156): return True
    if s == 'somme16.mp4' and (1664 <= t <= 1696 or 1832 <= t <= 1860 or 2336 <= t <= 2366 or 2528 <= t <= 2606): return True
    if s == 'berlin27b.mp4' and 1350 <= t <= 1376: return True
    return False
pools = [(a, z, [x for x in p if not ('foot' in x and bad(x)) and (('file' in x and x['file'] not in OVR) or ('foot' in x and free(x)))]) for a, z, p in pools]
def dur(i): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/wav/beat_{i:03d}.wav'])) + GAP
use = {}
USED = []
def pick(pool, avoid):
    for x in pool:
        k = json.dumps(x, sort_keys=True)
        if x.get('file') and x['file'] in avoid: continue
        if 'foot' in x and tuple(x['foot']) in avoid: continue
        if use.get(k, 0) > 0: continue
        if 'foot' in x and any(s == x['foot'][0] and abs(tt - x['foot'][1]) < 7 for s, tt in USED): continue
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

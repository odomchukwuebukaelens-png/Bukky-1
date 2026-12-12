import json, os, math, subprocess, re
os.chdir('/home/user/Bukky-1/videos/schindler_en')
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
A6, A7, WB, DP, NS, NP, DM = ('ausch_ex8556', 'ausch_ex8557', 'westerbork44', 'dp45', 'nazistrike43', 'naziplan45', 'deathmills45')
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}
A6ok = R(A6, 48, 96, 8) + R(A6, 136, 176, 8) + R(A6, 184, 324, 8) + R(A6, 352, 420, 8) + R(A6, 432, 476, 8)
A7ok = Fo(A7, 8, 14, 20, 40) + R(A7, 152, 192, 8) + R(A7, 248, 370, 8) + Fo(A7, 392, 472, 480) + R(A7, 488, 530, 8) + R(A7, 600, 650, 8)
SUD = Rc('sudeten38', 304, 560, 9, 0.08) + Rc('sudeten38', 576, 800, 9, 0.08)
KR = Rc('krakow3641', 16, 76, 7, 0.2)
POL = R(NS, 1654, 1680, 8) + R(NS, 1694, 1722, 8) + R(NS, 1742, 1776, 8) + R(NS, 1854, 1906, 8)
GG = R('dw538', 144, 200, 7)
IND = R('dw538', 456, 504, 8) + R('dw531', 154, 198, 7) + R('dw531', 506, 560, 8)
CZ = Fo('czechs45', 8, 16, 80, 88, 96, 104)
RU = R('russia2', 1940, 2050, 10) + R('russia2', 2120, 2200, 10) + Fo('russia2', 2272, 2286)
PW = R('postwar47', 12, 290, 12) + R('postwar47', 408, 500, 12)
WBT = R(WB, 266, 540, 14)
WBW = R(WB, 554, 720, 14)
WBE = R(WB, 90, 170, 14)
DPok = R(DP, 56, 128, 9) + R(DP, 152, 198, 9)
PA = R('pampas', 16, 110, 12) + R('pampas', 144, 176, 12) + R('pampas', 192, 560, 14) + R('pampas', 672, 960, 14)
pools = [
 (0, 9, mix1(IND[:6] + WBW[8:] + A7ok[:8] + CZ[:3] + R('dw531', 160, 198, 9) + R('dw531', 510, 560, 9), C('Brnenec_factory_0.jpg', 'Oskar_Schindler_s_Enamel_Factory_Krakow_1.jpg'))),
 (10, 17, mix1(SUD, C('Konrad_Henlein_1938_1.jpg', 'Munich_Agreement_1938_1.jpg', 'Konrad_Henlein_1938_2.jpg', 'Munich_Agreement_1938_0.jpg', 'Sudetenland_1938_Hitler_0.jpg'))),
 (18, 25, mix1(POL + GG + KR[:5], C('Krakow_1939_German_occupation_0.jpg', 'Wawel_castle_1940_German_0.jpg', 'Hans_Frank_1.jpg', 'Krakow_1939_German_occupation_1.jpg', 'Hans_Frank_2.jpg'))),
 (26, 43, mix1(IND[6:12] + WBW[:8] + KR[5:] + WBE + GG[6:] + WBT[:10] + POL[-4:] + R(WB, 186, 252, 14) + Fo('deport42.webm', 14) + R('dw538', 150, 200, 9) + R(WB, 170, 186, 8), C('Oskar_Schindler_s_Enamel_Factory_Krakow_2.jpg', 'Schindler_factory_museum_Krakow_1.jpg', 'Schindler_factory_museum_Krakow_2.jpg', 'Krakow_Lipowa_street_0.jpg', 'Krakow_ghetto_1941_1.jpg', 'Krakow_ghetto_wall_0.jpg', 'Krakow_ghetto_1942_1.jpg', 'Krakow_Podgorze_Ghetto_Heroes_Square_1.jpg', 'Leopold_Pfefferberg_2.jpg', 'Krakow_ghetto_1942_2.jpg', 'Krakow_ghetto_1941_2.jpg', 'Krakow_Podgorze_Ghetto_Heroes_Square_0.jpg'))),
 (44, 57, mix1(WBT[10:] + A6ok[:20] + RU[:12] + A7ok[8:14], C('Amon_G_th_0.jpg', 'Amon_Goeth_villa_Plaszow_0.jpg', 'Plaszow_camp_1944_1.jpg', 'Amon_Goeth_villa_Plaszow_1.jpg', 'Plaszow_concentration_camp_2.jpg', 'Plaszow_concentration_camp_0.jpg', 'Mietek_Pemper_2.jpg'))),
 (58, 83, mix1(WBE + A6ok[20:] + A7ok[14:] + IND[12:] + RU[12:] + CZ[3:], C('Brnenec_factory_1.jpg', 'Schindler_s_list_document_1.jpg', 'Gross_Rosen_concentration_camp_0.jpg', 'Josef_Leipold_2.jpg', 'Gross_Rosen_concentration_camp_1.jpg', 'Auschwitz_Birkenau_women_1944_0.jpg', 'Gross_Rosen_concentration_camp_2.jpg', 'Auschwitz_Birkenau_women_1944_2.jpg', 'Auschwitz_Birkenau_women_1944_1.jpg', 'Brnenec_factory_2.jpg'))),
 (84, 100, mix1(PW + DPok[:6] + PA[:14] + Fo('eich61', 10, 30, 50), C('Joint_Distribution_Committee_1.jpg', 'Joint_Distribution_Committee_0.jpg', 'Regensburg_1945_1.jpg', 'Buenos_Aires_1950s_0.jpg', 'Buenos_Aires_1950s_1.jpg', 'Yad_Vashem_Avenue_of_the_Righteous_2.jpg', 'Svitavy_Schindler_house_1.jpg', 'Mount_Zion_Jerusalem_Catholic_cemetery_0.jpg', 'Oskar_Schindler_grave_Mount_Zion_0.jpg', 'Mount_Zion_Jerusalem_Catholic_cemetery_2.jpg'))),
 (101, 115, mix1(PA[14:] + DPok[6:] + PW[20:] + IND[:6], C('Thomas_Keneally_0.jpg', 'Leopold_Pfefferberg_0.jpg', 'Steven_Spielberg_1.jpg', 'Schindler_s_list_document_2.jpg', 'Emilie_Schindler_0.jpg', 'Emilie_Schindler_2.jpg', 'Oskar_Schindler_grave_Mount_Zion_1.jpg', 'Mount_Zion_Jerusalem_Catholic_cemetery_1.jpg', 'Oskar_Schindler_2.jpg'))),
]
BAD = {('naziplan45.mp4', 856), ('naziplan45.mp4', 4460), ('nazistrike43.mp4', 1775), ('nazistrike43.mp4', 1805)}
def bad(x):
    s, t = x['foot']
    if (s, t) in BAD: return True
    if s == 'ausch_ex8557.mp4' and (44 <= t <= 140 or 372 <= t <= 390): return True
    if s == 'ausch_ex8556.mp4' and (326 <= t <= 348 or 420 <= t <= 430 or 478 <= t <= 500): return True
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

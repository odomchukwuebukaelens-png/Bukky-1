import json, os, math, subprocess, re
os.chdir('/home/user/Bukky-1/videos/winton_en')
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
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}
KIN = Rc('kinder38', 12, 80, 6, 0.2) + Rc('kinder38', 84, 92, 6, 0.2) + Rc('kinder38', 96, 152, 6, 0.2) + Rc('kinder38', 156, 270, 6, 0.2) + Rc('kinder38', 270, 432, 6, 0.2)
K1, K2 = KIN[:14], KIN[14:]
CR = R('crisis38', 12, 48, 6)
ENG = R('crisis38', 72, 116, 6)
CZS = R('crisis38', 168, 186, 6)
WW = R('worldwar42', 758, 770, 6) + Fo('worldwar42', 776) + R('worldwar42', 788, 812, 6) + R('worldwar42', 818, 854, 6)
WW2 = R('worldwar42', 872, 896, 6) + R('worldwar42', 902, 914, 6) + R('worldwar42', 920, 944, 6)
LON = R('london39', 9, 75, 6)
POL = R('war39', 32, 64, 6) + R('war39', 72, 120, 7)
EV = R('war39', 136, 270, 7)
ANS = R('sudeten38', 60, 216, 9)
SUD = R('sudeten38', 300, 540, 9)
BOH = R('sudeten38', 624, 696, 6)
NSL = R('nazistrike43', 1288, 1350, 6) + Fo('nazistrike43', 1360, 1368, 1376, 1384, 1392) + R('nazistrike43', 1416, 1450, 7)
PRG = Fo('benes45', 160, 360, 370, 380, 440, 520)
WBT = R('westerbork44', 266, 540, 14)
PW = R('postwar47', 84, 174, 9) + R('postwar47', 200, 336, 9) + R('postwar47', 340, 476, 9) + R('postwar47', 558, 806, 9)
pools = [
 (0, 8, mix1(K1[:6] + ENG[:2] + LON[:4] + EV[14:17] + K2[38:46], C('Kindertransport_children_arrival_1939_0.jpg', 'Nicholas_Winton_1.jpg', 'Kindertransport_Liverpool_Street_memorial_2.jpg', 'Nicholas_Winton_2.jpg', 'Kindertransport_children_arrival_1939_2.jpg', 'Harwich_1938_1.jpg'))),
 (9, 22, mix1(CR + WW + SUD[:14] + ANS[:8] + NSL[:6] + K1[6:], C('Chamberlain_Heston_1938_paper_0.jpg', 'Munich_Agreement_1938_0.jpg', 'Chamberlain_Heston_1938_paper_1.jpg', 'Munich_Agreement_1938_1.jpg', 'Sudeten_German_refugees_1938_0.jpg', 'Evian_Conference_1938_0.jpg', 'Sudeten_German_refugees_1938_1.jpg', 'Munich_Agreement_1938_2.jpg', 'Kristallnacht_synagogue_0.jpg', 'Kristallnacht_synagogue_1.jpg', 'Kristallnacht_synagogue_2.jpg', 'Harwich_1938_2.jpg'))),
 (23, 33, mix1(LON[4:9] + CZS + PRG[:3] + ENG[:4] + SUD[14:26] + ANS[8:14], C('Hampstead_2.jpg', 'London_Stock_Exchange_1930s_0.jpg', 'Hampstead_0.jpg', 'Wenceslas_Square_1939_0.jpg', 'Prague_1939_Jews_0.jpg', 'Kindertransport_Liverpool_Street_memorial_0.jpg', 'Maidenhead_0.jpg', 'Wenceslas_Square_1939_1.jpg', 'Prague_1939_Jews_1.jpg', 'Prague_1939_Jews_2.jpg', 'Czechoslovak_refugees_1938_1.jpg', 'Czechoslovak_refugees_1938_2.jpg'))),
 (34, 47, mix1(ENG[4:] + SUD[26:] + BOH + WW2[:6] + NSL[6:] + PRG[3:], C('Bank_of_England_1930s_0.jpg', 'Hitler_Prague_Castle_1939_1.jpg', 'Prague_March_1939_German_troops_1.jpg', 'Prague_March_1939_German_troops_2.jpg', 'Hitler_Prague_Castle_1939_2.jpg', 'Wenceslas_Square_1939_2.jpg', 'London_Stock_Exchange_1930s_1.jpg'))),
 (48, 53, mix1(WW2[6:] + LON[9:] + ANS[14:] + CR[-2:], C('Bank_of_England_1930s_2.jpg', 'Bank_for_International_Settlements_Basel_0.jpg', 'London_Stock_Exchange_1930s_2.jpg', 'Bank_for_International_Settlements_Basel_2.jpg', 'Bank_for_International_Settlements_Basel_1.jpg', 'Montagu_Norman_1.jpg', 'Montagu_Norman_2.jpg'))),
 (54, 68, mix1(K2[:30] + EV[:8] + WBT[:8], C('Praha_hlavn_n_dra__0.jpg', 'Hook_of_Holland_ferry_1930s_1.jpg', 'Hugo_Marom_0.jpg', 'Vera_Gissing_0.jpg', 'Vera_Gissing_1.jpg', 'Joe_Schlesinger_0x.jpg', 'Theresienstadt_ghetto_0.jpg', 'Theresienstadt_ghetto_1.jpg', 'Pinkas_Synagogue_names_0.jpg', 'Pinkas_Synagogue_names_1.jpg', 'Theresienstadt_ghetto_2.jpg', 'Praha_hlavn_n_dra__1.jpg'))),
 (69, 78, mix1(POL + EV[8:14] + WBT[8:12] + K2[30:38], C('Pinkas_Synagogue_names_2.jpg', 'Kindertransport_0.jpg'))),
 (79, 99, mix1(PW + K2[46:] + WBT[12:] + EV[17:], C('Maidenhead_1.jpg', 'Esther_Rantzen_1.jpg', 'Nicholas_Winton_0.jpg', 'Nicholas_Winton_2007_0.jpg', 'Nicholas_Winton_2007_1.jpg', 'Alf_Dubs_1.jpg', 'Nicholas_Winton_statue_Maidenhead_0.jpg', 'Order_of_the_White_Lion_2.jpg', 'Winton_Train_2009_0.jpg', 'Winton_Train_2009_1.jpg', 'Nicholas_Winton_statue_Maidenhead_1.jpg', 'Kindertransport_1.jpg', 'Nicholas_Winton_statue_Prague_station_1.jpg', 'Nicholas_Winton_statue_Prague_station_2.jpg', 'Winton_Train_2009_2.jpg', 'Kindertransport_Liverpool_Street_memorial_1.jpg', 'Nicholas_Winton_2007_2.jpg', 'Esther_Rantzen_2.jpg'))),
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

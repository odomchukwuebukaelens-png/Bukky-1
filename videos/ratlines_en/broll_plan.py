import json, os, math, subprocess, re
os.chdir('/home/user/Bukky-1/videos/ratlines_en')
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
DEF = R('gov.archives.arc.36087.mp4', 80, 125, 9) + R('gov.archives.arc.36087.mp4', 160, 215, 9) + R('gov.archives.arc.36087.mp4', 270, 400, 10) + R('gov.archives.arc.36087.mp4', 420, 1000, 12)
DP = R('dp45', 56, 198, 10)
ENNS = R('enns45', 17, 130, 9) + R('enns45', 408, 600, 9)
SAL = R('salzburg45', 12, 264, 10)
AUS50 = R('austria50', 11, 470, 12)
NUR = R('nuremb45', 8, 76, 7)
GOE = R('goering46', 28, 154, 9)
PW = R('postwar47', 84, 174, 12) + R('postwar47', 200, 336, 12) + R('postwar47', 340, 476, 12) + R('postwar47', 558, 806, 12)
PI = lambda a, b, s=8: Rc('pius54', a, b, s, 0.12)
VAT = PI(24, 262) + PI(300, 470, 9)
SV = lambda a, b, s=8: Rc('savista41', a, b, s, 0.12)
ANDES = SV(12, 130, 9) ; BA41 = SV(132, 232, 8) + SV(288, 330, 8)
PAM = lambda a, b, s=9: R('argentinapeopleofthepampas', a, b, s)
PAMPA = PAM(24, 110) + PAM(288, 340) + PAM(456, 552) ; BA = PAM(696, 860, 8) + PAM(864, 940)
PER = R('ARC-31482', 120, 180, 6)
BAST = Fo('un-un-v36-r30', 14, 22, 30)
UB = R('1945-05-17_U-Boat_Menace_Ended', 40, 270, 10)
EICH = R('eich61', 34, 104, 6)
pools = [
 (0, 9, mix1(BA[:6] + BAST + EICH[:3] + DEF[:3], G('Eichmann_house_Garibaldi_Street', 'Adolf_Eichmann_1942', 'Eichmann_Red_Cross_passport_Ricardo_Klement', 'Isser_Harel'))),
 (10, 19, mix1(DEF[3:30] + NUR + DP[:8] + SAL[:6] + ENNS[:6], G('Dieter_Wisliceny', 'L_neburg_Heath', 'Brenner_Pass', 'Adolf_Eichmann_1942'))),
 (20, 36, mix1(DP[8:] + VAT + SAL[6:] + AUS50 + ENNS[6:], G('Eichmann_Red_Cross_passport_Ricardo_Klement', 'Santa_Maria_dell_Anima', 'Pope_Pius_XII', 'Franz_Stangl', 'San_Girolamo_dei_Croati', 'Krunoslav_Draganovi', 'Ante_Paveli', 'Wernher_von_Braun', 'Port_of_Genoa_1950'))),
 (37, 56, mix1(PER + BA41 + PAMPA + BA[6:] + ANDES + UB[:6], G('Kurt_Tank', 'Pulqui_II', 'Isla_Huemul', 'Eichmann_Red_Cross_passport_Ricardo_Klement', 'Bariloche_Centro_C_vico', 'Erich_Priebke', 'Walter_Rauff', 'Gustav_Wagner_Sobibor', 'Franz_Stangl', 'Klaus_Barbie'))),
 (57, 67, mix1(BA[12:] + PW[:14] + DEF[30:40], G('Isser_Harel', 'Rafi_Eitan', 'Peter_Malkin', 'Eichmann_house_Garibaldi_Street', 'El_Al_Bristol_Britannia', 'David_Ben_Gurion_1960'))),
 (68, 80, mix1(EICH[3:] + PW[14:] + GOE + DEF[40:], G('Eichmann_trial_glass_booth', 'Gideon_Hausner', 'Hannah_Arendt', 'Ramla_prison', 'Herberts_Cukurs', 'Beate_Klarsfeld', 'Maison_d_Izieu', 'Simon_Wiesenthal', 'Erich_Priebke', 'Franz_Stangl'))),
 (81, 86, mix1(VAT[20:] + PAMPA[10:] + DEF[50:] + UB[6:], G('Pope_Pius_XII', 'Juan_Per_n', 'Eichmann_trial_glass_booth'))),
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

import json, os, math, subprocess
os.chdir('/home/user/Bukky-1/videos/swiss_en')
GAP = float(os.environ.get('GAP', '0.9'))
beats = json.load(open('beats.json'))
fp = json.load(open('footage_plan.json'))
ov = json.load(open('photo_overrides.json')) if os.path.exists('photo_overrides.json') else {}
AS = json.load(open('media/photos/art_search.json'))
SJ = json.load(open('media/photos/search.json'))
def Fo(src, *ts): return [{"foot": [src + ('' if '.' in src else '.mp4'), t]} for t in ts]
def R(src, a, b, step=8): return Fo(src, *range(a, b, step))
def Fq(*qs):
    out = []
    for q in qs:
        for c in AS.get(q, []):
            if isinstance(c, dict) and c.get('file') and os.path.exists(f"media/photos/{c['file']}"):
                out.append({"file": c['file'], **{k: c[k].strip() for k in ('title', 'page', 'license', 'artist') if k in c}})
    return out
taken = [(v['src'], v['t']) for v in fp.values()] + [(v['src'], v['t2']) for v in fp.values() if 't2' in v]
def free(x):
    s, t = x['foot']
    return all(not (s == a and b - 6 <= t <= b + 16) for a, b in taken)
def mix2(foot, photo):   # two footage shots per photo: footage first
    out, i, j = [], 0, 0
    while i < len(foot) or j < len(photo):
        out += foot[i:i + 2]; i += 2
        if j < len(photo): out.append(photo[j]); j += 1
    return out
NP, NS, D, WB, WA, PE, WC, MK, GO, DP, DM = ('naziplan45', 'nazistrike43', 'dac43b', 'westerbork44', 'wathen36', 'peace58', 'wac45',
                                            'merkers45', 'goering46', 'dp45', 'deathmills45')
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}
OVR |= {next((c['file'] for c in AS.get(b['params']['q'], []) if isinstance(c, dict) and c.get('file') and os.path.exists('media/photos/' + c['file'])), None) for b in beats if b['type'] == 'photo' and str(b['id']) not in ov}
PH = [k for k in AS if k.startswith('s ')]
WL = {'art_Swiss_Schutzpass_29_April_1944_jpg.jpg', 'art_Carl_Lutz_letter_of_protection_jpg.jpg', 'art_Emil_Puhl_DPLA_d8e6aa21103c624978288df3115ed0bd_jpg.jpg',
      'art_Bundesarchiv_Bild_183_H29131_Reichsbank_Sitzung_der_Transfer.jpg', 'art_Walther_Funk_portrait_jpg.jpg', 'art_Guisan_Visp_1942_D2_8916_jpg.jpg',
      'art_Guisan_in_Liestal_D2_7531_jpg.jpg', 'art_Guisan_Soldatenweihnacht_1944_jpg.jpg', 'art_Eduard_von_Steiger_Portrait_dans_l_annuaire_des_Autorit_s_f_.jpg',
      'art_Edgar_M_Bronfman_1989_jpg.jpg', 'art_Paul_A_Volcker_cropped_jpg.jpg', 'art_Gedenktafel_f_r_Paul_Gr_ninger_Au_SG_jpg.jpg',
      'art_Alfonse_D_Amato_news_conference_RIT_NandE_Vol18Num4_1986_Oct.jpg', 'art_Fotoportrait_Carl_Lutz_ca_1913_1920_jpg.jpg'}
def S(*names): return [x for x in Fq(*['s ' + n for n in names]) if x['file'] in WL]
def B(*qs): return [{"file": v[0]['file'], **{k: v[0].get(k, '') for k in ('title', 'page', 'license', 'artist')}} for q in qs for v in [SJ.get(q, [])] if v and isinstance(v[0], dict) and v[0].get('file') and os.path.exists('media/photos/' + v[0]['file'])]
FREE = json.load(open('/home/user/Bukky-1/videos/swiss_en/broll_photos.json'))
META = {}
for d in (AS, SJ):
    for v in d.values():
        for c in v:
            if isinstance(c, dict) and c.get('file') and c['file'] not in META: META[c['file']] = c
def P(*idx): return [{"file": FREE[i], **{k: str(META.get(FREE[i], {}).get(k, '')).strip() for k in ('title', 'page', 'license', 'artist')}} for i in idx]
def mix1(foot, photo):   # alternate footage and photos while photos last
    out, i, j = [], 0, 0
    while i < len(foot) or j < len(photo):
        out += foot[i:i + 1]; i += 1
        if j < len(photo): out.append(photo[j]); j += 1
    return out
pools = [
 # cold open (Zurich 1997) + titles: Swiss streets, banks' city, gold
 (0, 9, mix1(Fo(WC, 104, 112, 120, 128, 216, 228) + Fo(PE, 312, 318, 324) + Fo(MK, 212, 220) + Fo(WA, 1002, 1008) + Fo(PE, 276, 288) + Fo(WC, 136, 148, 232, 244, 96) + Fo(PE, 168, 186, 198, 216, 228) + Fo(WA, 948, 960, 990),
             S('Christoph Meili', 'Paradeplatz Zürich', 'Union Bank of Switzerland Bahnhofstrasse', 'Credit Suisse Paradeplatz') + P(25, 26, 11, 28))),
 # Act 1: 1930s Switzerland and Germany
 (10, 25, mix1(Fo(WA, 726, 756, 762, 818, 830, 846, 864, 876, 906, 924, 930, 942, 972, 984) + R(NP, 760, 1260, 24) + R(NP, 4440, 4600, 20)
               + Fo(NS, 1310, 1334, 1382, 1430),
               S('Paul Grüninger') + P(3, 24, 7, 68, 19, 58, 69, 83, 32, 75, 54, 11))),
 # Act 2: war, gold, borders
 (26, 49, mix1(R(D, 630, 930, 20) + R(D, 1170, 1300, 25) + Fo(D, 1390, 1460) + R(NS, 1655, 1900, 30) + R(NP, 5130, 5260, 25) + R(NP, 5725, 5810, 20)
               + Fo(PE, 96, 102, 330) + Fo(WA, 594, 612, 636, 660) + R(WB, 64, 700, 60),
               S('Henri Guisan', 'Réduit Swiss army 1940', 'Swiss National Bank Bern', 'Reichsbank gold', 'Walther Funk', 'Emil Puhl',
                 'Eduard von Steiger', 'Swiss border refugees 1942', 'Carl Lutz', 'Glass House Budapest', 'Gotthard railway', 'Wolfram mine Portugal') + S('Carl Lutz') + B('Swiss army 1939 mobilization') + P(62, 64, 53, 33, 61, 87, 38, 22, 39, 86, 57, 85, 40, 0, 55, 9))),
 # Act 3: 1945-1962
 (50, 68, mix1(R(MK, 40, 200, 16) + R(GO, 55, 140, 15) + R(GO, 465, 595, 20) + R(DP, 56, 198, 14) + R(WC, 40, 76, 12) + R(WC, 88, 160, 12)
               + R(WC, 416, 470, 18),
               S('Walther Funk', 'Emil Puhl') + B('Nuremberg trial 1946') + P(5, 6, 91, 88, 30, 23, 3))),
 # Act 4 + epilogue: 1989-2002
 (69, 99, mix1(R(PE, 276, 600, 14) + R(PE, 600, 920, 20) + R(WC, 240, 420, 14) + R(DP, 100, 198, 16) + R(PE, 108, 256, 12) + Fo(WA, 750, 770, 868, 880, 918, 954, 996) + R(WC, 12, 92, 10) + R(WB, 94, 700, 30),
               S('Alfonse D\'Amato', 'Paul Volcker', 'Edgar Bronfman', 'Kaspar Villiger', 'Jean-Pascal Delamuraz', 'Stuart Eizenstat',
                 'Bergier Commission', 'Christoph Meili', 'Paradeplatz Zürich', 'Federal Palace of Switzerland', 'Swiss National Bank Bern', 'Brooklyn federal courthouse') + P(21, 47, 72, 34, 66, 14, 84, 48, 13, 35, 15, 77, 49, 67, 36, 41, 50, 56, 18, 78, 29, 16, 27, 79, 31))),
]
BAD = {('wac45.mp4', x) for x in (272, 274, 276, 278, 282, 338, 340, 342, 406, 408, 410, 412, 472, 474, 476, 80, 82, 84, 76, 78)} | {('naziplan45.mp4', 856), ('naziplan45.mp4', 4460), ('nazistrike43.mp4', 1775), ('nazistrike43.mp4', 1805)}
pools = [(a, z, [x for x in p if not ('foot' in x and tuple(x['foot']) in BAD) and (('file' in x and x['file'] not in OVR) or ('foot' in x and free(x)))]) for a, z, p in pools]
def dur(i): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + GAP
use = {}
USED = []
UF = set()
def pick(pool, avoid):
    for x in pool:
        k = json.dumps(x, sort_keys=True)
        if x.get('file') and (x['file'] in avoid or x['file'] in UF): continue
        if 'foot' in x and tuple(x['foot']) in avoid: continue
        if use.get(k, 0) > 0: continue
        if 'foot' in x and any(s == x['foot'][0] and abs(tt - x['foot'][1]) < 7 for s, tt in USED): continue
        if 'foot' in x: USED.append(tuple(x['foot']))
        if x.get('file'): UF.add(x['file'])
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

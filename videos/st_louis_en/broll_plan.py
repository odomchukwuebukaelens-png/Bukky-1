import json, os, math, subprocess
os.chdir('/home/user/Bukky-1/videos/st_louis_en')
GAP = 1.25
beats = json.load(open('beats.json'))
fp = json.load(open('footage_plan.json'))
ov = json.load(open('photo_overrides.json')) if os.path.exists('photo_overrides.json') else {}
AS = json.load(open('media/photos/art_search.json'))
def Fo(src, *ts): return [{"foot": [src + ('' if '.' in src else '.mp4'), t]} for t in ts]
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
NP, NS, W, E, F, K, D, WB, H, C = 'naziplan45', 'nazistrike43', 'wca45', 'eaw39', 'fdr39', 'kq39b', 'dac43b', 'westerbork44', 'ham38', 'hav39'
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}
OVR |= {next((c['file'] for c in AS.get(b['params']['q'], []) if isinstance(c, dict) and c.get('file') and os.path.exists('media/photos/' + c['file'])), None) for b in beats if b['type'] == 'photo' and str(b['id']) not in ov}
pools = [
 # cold open, June 1939: America, Roosevelt, the passengers' telegram
 (0, 8, mix2(Fo(W, 1420) + Fo(H, 384) + Fo(C, 150, 210, 240, 345, 405, 435) + Fo(C, 432, 512) + Fo(NP, 5110, 5222) + Fo(E, 442, 498, 540) + Fo(F, 72, 114, 154) + Fo(K, 137, 167, 202) + Fo(W, 1022, 1082),
             Fq('MS St. Louis Havana harbor 1939', 'x Miami', 'x Cuba–United States relations'))),
 # Act 1: Germany Nov 1938 - May 1939
 (9, 22, mix2(Fo(NP, 4572, 4594, 4602, 4652, 4662, 4676, 4702, 4772, 4792, 4802, 4812, 4832, 4842, 4862, 4872, 4892, 4902, 4922, 4932, 4952, 4962,
                 5052, 5132, 5142, 5152, 5172, 5182, 5202, 5222, 5232, 5242) + Fo(NS, 1310, 1322, 1334, 1382, 1430, 1442) + Fo(H, 24, 32, 48, 56, 80, 88, 96, 104),
              Fq('Kristallnacht 1938 Jewish shop destroyed', 'American consulate Stuttgart queue 1938 Jews visa', 'x Reich Flight Tax', 'x Jewish emigration',
                 'MS St. Louis ship Hamburg HAPAG', 'x Port of Hamburg', 'x Évian Conference', 'x Fulgencio Batista'))),
 # Act 2: Havana, May-June 1939 (few films exist: mostly photos)
 (23, 46, mix2(Fo('kq39', 96) + Fo(C, 450, 465) + Fo(W, 1000, 1030, 1060, 1120, 1240, 1480, 2110) + Fo('dac43a', 360) + Fo(H, 360, 200, 224, 232, 264, 272, 280, 304, 400, 128, 144, 152, 160, 168, 176, 184, 192, 208, 216, 240, 248, 256, 288, 296, 312, 336, 352, 368) + Fo(C, 448, 504, 456, 464, 480, 488, 520, 460, 484, 492, 516, 524) + Fo(NP, 5252) + Fo(NS, 1490, 1502, 1514),
               Fq('Federico Laredo Bru president Cuba', 'Havana harbor 1939', 'x Havana', 'Havana 1939 newspaper antisemitic rally', 'x Fulgencio Batista',
                  'MS St. Louis Havana harbor 1939', 'Josef Joseph St. Louis passenger committee', 'Lawrence Berenson JDC lawyer', 'x SS Orduña (1913)',
                  'x Cuba–United States relations', 'Gustav Schröder captain St. Louis'))),
 # Act 3: Washington, quotas, public opinion
 (47, 68, mix2(Fo('kq39', 10, 30, 50, 70, 90) + Fo(C, 45, 90, 105, 120, 135, 585, 600, 675, 720, 735) + Fo(W, 1090, 1390, 1630, 1780, 2050, 2080, 1960) + Fo(W, 1102, 1242, 1262, 1342, 1362, 1602, 1782, 1942, 2042, 2062) + Fo(F, 24, 128, 178)
               + Fo(K, 142, 172, 212, 222, 247) + Fo(C, 440, 528, 536, 552) + Fo(W, 2002) + Fo(K, 27, 32, 152, 157, 182, 192),
               Fq('x Immigration Act of 1924', 'x Wagner–Rogers Bill', 'x Great Depression in the United States', 'x Ellis Island', 'x United States Department of State',
                  'x Cordell Hull', 'Kindertransport children arrive London 1938', 'Henry Morgenthau Jr.', 'Sosua Dominican Republic Jewish refugees', 'x Rafael Trujillo',
                  'William Lyon Mackenzie King 1939', 'x Nazi propaganda', 'x Miami', 'US Coast Guard cutter 1939'))),
 # Act 4: back to Europe, war, occupation, camps
 (69, 86, mix2(Fo('dac43a', 200, 240, 440, 480, 560, 600, 640, 720) + Fo(NS, 1655, 1712, 1745, 1890) + Fo('dac43a', 920, 1080, 1120, 1240, 1360, 1520, 1560, 1600, 1640) + Fo(W, 1840, 1870, 1900, 1990) + Fo(WB, 2460, 2520, 2580, 2700, 2880) + Fo(E, 22, 32, 52, 82, 92, 102, 112, 122, 132, 172, 182, 192, 252, 262) + Fo(D, 102, 127, 427, 452, 477, 502, 577, 627, 652)
               + Fo(NP, 5722, 5782, 5802) + Fo(WB, 64, 184, 364, 424, 484, 6604, 6664),
               Fq('Morris Troper JDC', 'St. Louis passengers Antwerp June 1939', 'x Port of Antwerp', 'x Battle of Belgium', 'x Isle of Man internment camps',
                  'Gurs internment camp France', 'x Drancy internment camp', 'x Camp de Rivesaltes', 'Westerbork transit camp', 'x Theresienstadt Ghetto',
                  'x Auschwitz concentration camp', 'Breckinridge Long', 'War Refugee Board 1944'))),
 # answer + epilogue
 (87, 97, mix2(Fo(C, 165, 195, 225, 255, 270, 360) + Fo(W, 1600) + Fo(F, 36, 60, 166, 190) + Fo(W, 2052, 2082) + Fo(H, 120, 272, 0, 40, 64) + Fo(WB, 244, 604, 664) + Fo(WB, 544, 6724) + Fo(K, 252, 262) + Fo(E, 456, 512),
               Fq('Gustav Schröder', 'MS St. Louis ship postwar Hamburg', 'x Ellis Island', 'x Miami'))),
]
pools.insert(-1, (87, 90, [x for a, _, p in pools if a < 87 for x in p]))
pools = [(a, z, [x for x in p if ('file' in x and x['file'] not in OVR) or ('foot' in x and free(x))]) for a, z, p in pools]
def dur(i): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + GAP
use = {}
def pick(pool, avoid):
    for x in pool:
        k = json.dumps(x, sort_keys=True)
        if x.get('file') and x['file'] in avoid: continue
        if 'foot' in x and tuple(x['foot']) in avoid: continue
        if use.get(k, 0) > 0: continue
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

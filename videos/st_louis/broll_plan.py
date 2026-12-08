import json, os, math, subprocess
os.chdir('/home/user/Bukky-1/videos/st_louis')
GAP = float(os.environ.get('GAP', '0.9'))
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
NP, NS, W, E, F, K, D, WB = 'naziplan45', 'nazistrike43', 'wca45', 'eaw39', 'fdr39', 'kq39b', 'dac43b', 'westerbork44'
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}
OVR |= {AS[b['params']['q']][0]['file'] for b in beats if b['type'] == 'photo' and str(b['id']) not in ov and AS.get(b['params']['q'])}
pools = [
 # cold open, June 1939: America, Roosevelt, the passengers' telegram
 (0, 8, mix2(Fo(E, 442, 456, 470, 484, 498, 512, 526, 540) + Fo(F, 72, 86, 100, 114, 140, 154) + Fo(W, 1442, 1746),
             Fq('MS St. Louis Havana harbor 1939', 'x Miami', 'x Cuba–United States relations'))),
 # Act 1: Germany Nov 1938 - May 1939
 (9, 22, mix2(Fo(NP, 4572, 4582, 4594, 4602, 4652, 4662, 4676, 4702, 4772, 4792, 4802, 4812, 4832, 4842, 4862, 4872, 4892, 4902, 4922, 4932, 4952, 4962,
                 5052, 5132, 5142, 5152, 5172, 5182, 5192, 5202, 5222, 5232, 5242) + Fo(NS, 1310, 1322, 1334, 1382, 1394, 1418, 1430, 1442),
              Fq('Kristallnacht 1938 Jewish shop destroyed', 'American consulate Stuttgart queue 1938 Jews visa', 'x Reich Flight Tax', 'x Jewish emigration',
                 'MS St. Louis ship Hamburg HAPAG', 'x Port of Hamburg', 'x Évian Conference', 'x Fulgencio Batista'))),
 # Act 2: Havana, May-June 1939 (few films exist: mostly photos)
 (23, 46, mix2(Fo(NP, 5252, 5262, 5272) + Fo(NS, 1490, 1502, 1514),
               Fq('Federico Laredo Bru president Cuba', 'Havana harbor 1939', 'x Havana', 'Havana 1939 newspaper antisemitic rally', 'x Fulgencio Batista',
                  'MS St. Louis Havana harbor 1939', 'Josef Joseph St. Louis passenger committee', 'Lawrence Berenson JDC lawyer', 'x SS Orduña (1913)',
                  'x Cuba–United States relations', 'Gustav Schröder captain St. Louis'))),
 # Act 3: Washington, quotas, public opinion
 (47, 68, mix2(Fo(W, 1022, 1082, 1102, 1242, 1262, 1342, 1362, 1422, 1602, 1782, 1942, 2042, 2062, 2082) + Fo(F, 24, 36, 48, 128, 166, 178, 186)
               + Fo(E, 122, 132) + Fo(K, 137, 142, 167, 172, 202, 212, 222, 247),
               Fq('x Immigration Act of 1924', 'x Wagner–Rogers Bill', 'x Great Depression in the United States', 'x Ellis Island', 'x United States Department of State',
                  'x Cordell Hull', 'Kindertransport children arrive London 1938', 'Henry Morgenthau Jr.', 'Sosua Dominican Republic Jewish refugees', 'x Rafael Trujillo',
                  'William Lyon Mackenzie King 1939', 'x Nazi propaganda', 'x Miami', 'US Coast Guard cutter 1939'))),
 # Act 4: back to Europe, war, occupation, camps
 (69, 86, mix2(Fo(E, 22, 32, 42, 52, 82, 92, 102, 112, 172, 182, 192, 252, 262, 272) + Fo(D, 102, 127, 152, 402, 427, 452, 477, 502, 577, 627, 652)
               + Fo(NP, 5722, 5742, 5762, 5782, 5802) + Fo(WB, 64, 124, 184, 364, 424, 484, 6604, 6664),
               Fq('Morris Troper JDC', 'St. Louis passengers Antwerp June 1939', 'x Port of Antwerp', 'x Battle of Belgium', 'x Isle of Man internment camps',
                  'Gurs internment camp France', 'x Drancy internment camp', 'x Camp de Rivesaltes', 'Westerbork transit camp', 'x Theresienstadt Ghetto',
                  'x Auschwitz concentration camp', 'Breckinridge Long', 'War Refugee Board 1944'))),
 # answer + epilogue
 (87, 97, mix2(Fo(F, 60, 120, 190) + Fo(W, 1752, 2052) + Fo(WB, 544, 6724, 6784) + Fo(K, 252, 262),
               Fq('Gustav Schröder', 'MS St. Louis ship postwar Hamburg', 'x Ellis Island', 'x Miami'))),
]
pools.insert(-1, (87, 90, [x for a, _, p in pools if a < 87 for x in p]))
pools = [(a, z, [x for x in p if ('file' in x and x['file'] not in OVR) or ('foot' in x and free(x))]) for a, z, p in pools]
def dur(i): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/wav/beat_{i:03d}.wav'])) + GAP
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

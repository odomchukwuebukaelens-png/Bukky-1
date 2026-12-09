import json, os, math, subprocess
os.chdir('/home/user/Bukky-1/videos/gold_train')
GAP = float(os.environ.get('GAP', '1.0'))
beats = json.load(open('beats.json'))
fp = json.load(open('footage_plan.json'))
ov = json.load(open('photo_overrides.json')) if os.path.exists('photo_overrides.json') else {}
LOC = {}
for k, x in json.load(open('media/photos/commons_meta.json')).items():
    if 'file' in x: LOC[x['file'][:-4]] = dict(x, title='File:' + x['title'])
def Fo(src, *ts): return [{"foot": [src if '.' in src else src + '.mp4', t]} for t in ts]
def R(src, a, b, step=8): return Fo(src, *range(a, b, step))
def P(*names):
    out = []
    for n in names:
        m = LOC.get(n)
        if m and os.path.exists('media/photos/' + n + '.jpg'):
            out.append({"file": n + '.jpg', "title": m['title'][:150], "page": m['page'], "license": m['license'], "artist": m['artist']})
    return out
taken = [(v['src'], v['t']) for v in fp.values()] + [(v['src'], v['t2']) for v in fp.values() if 't2' in v]
def free(x):
    s, t = x['foot']
    return all(not (s == a and b - 6 <= t <= b + 14) for a, b in taken)
def mix2(foot, photo):
    out, i, j = [], 0, 0
    while i < len(foot) or j < len(photo):
        out += foot[i:i + 2]; i += 2
        if j < len(photo): out.append(photo[j]); j += 1
    return out
EN, SP, SB, AU, LT, MK, UB, A8, PR, NP, RV, MA, MO = 'enns45', 'salzpw45', 'salzburg45', 'austria50', 'loot45', 'merkers45', 'uboat45', 'ausch8556', 'prelude42', 'naziplan45', 'review49', 'marshall47', 'monty46'
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}
pools = [
 (0, 7, mix2(R(EN, 16, 112, 8) + R(LT, 104, 130, 5) + R(MK, 214, 242, 6) + R(AU, 416, 428, 6) + R(LT, 84, 102, 6) + R(EN, 0, 16, 8),
             P('c_auschalbum', 'c_werfen'))),
 (8, 21, mix2(R(PR, 450, 530, 8) + R(NP, 3250, 3315, 13) + R(A8, 512, 540, 7) + R(PR, 1236, 1250, 7) + R(PR, 1320, 1345, 6) + R(A8, 48, 120, 12) + R(A8, 228, 300, 12),
              P('c_budapest44', 'c_ghetto'))),
 (22, 34, mix2(R(AU, 340, 380, 8) + R(EN, 360, 410, 8) + R(EN, 120, 200, 10) + R(AU, 416, 428, 6) + R(LT, 64, 74, 5) + R(EN, 434, 600, 12) + R(SB, 212, 272, 12) + R(LT, 136, 200, 10),
              P('c_zirc', 'c_brennberg'))),
 (35, 50, mix2(R(SP, 180, 300, 10) + R(SB, 8, 200, 12) + R(MK, 246, 266, 7) + R(LT, 84, 102, 6) + R(UB, 228, 296, 8) + R(AU, 16, 120, 12) + R(SP, 304, 420, 12) + R(SP, 432, 540, 12),
              P('c_salzburgres'))),
 (51, 66, mix2(R(RV, 140, 186, 6) + R(MA, 5, 22, 6) + R(AU, 120, 330, 15) + R(RV, 340, 352, 6) + R(MO, 150, 200, 10) + R(EN, 200, 352, 14) + R(SB, 380, 490, 14) + R(RV, 30, 90, 12) + R(EN, 674, 720, 12),
              P())),
 (67, 88, mix2(R(RV, 20, 30, 5) + R(RV, 85, 100, 7) + R(AU, 136, 330, 16) + R(SB, 100, 200, 15) + R(EN, 280, 352, 12) + R(PR, 2480, 2540, 10) + R(SP, 552, 628, 12) + R(SP, 648, 670, 10) + R(A8, 300, 420, 12) + R(RV, 120, 136, 8) + R(A8, 432, 552, 12) + R(SB, 404, 480, 12) + R(LT, 16, 60, 8),
              P('c_bronfman', 'c_eizenstat'))),
]
def bad(x):
    s, t = x['foot']



    if s == 'merkers45.mp4' and t >= 460: return True
    return False
pools = [(a, z, [x for x in p if not ('foot' in x and bad(x)) and (('file' in x and x['file'] not in OVR) or ('foot' in x and free(x)))]) for a, z, p in pools]
def dur(i): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/wav/beat_{i:03d}.wav'])) + GAP
use, USED = {}, []
def pick(pool, avoid):
    for x in pool:
        k = json.dumps(x, sort_keys=True)
        if x.get('file') and x['file'] in avoid: continue
        if use.get(k, 0) > 0: continue
        if 'foot' in x and any(s == x['foot'][0] and abs(tt - x['foot'][1]) < 6 for s, tt in USED): continue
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
# Manual patch applied to engine timeline after build:
# scene at 107.5 s (clip 005d loot45 @90 s, showed "Hermann Goering's Art Collection" title card)
# replaced with merkers45 @218 s (GI inspecting recovered valuables).

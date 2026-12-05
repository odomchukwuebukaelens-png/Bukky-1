import json, os, math, subprocess
os.chdir('/home/user/Bukky-1/videos/turkey_chrome')
beats = json.load(open('beats.json'))
fp = json.load(open('footage_plan.json'))
ov = json.load(open('photo_overrides.json')) if os.path.exists('photo_overrides.json') else {}

def Fo(src, *ts):
    return [{"foot": [src + ('' if '.' in src else '.mp4'), t]} for t in ts]

AS = json.load(open('media/photos/art_search.json'))
META = {c['file']: c for v in AS.values() for c in v if c.get('file')}
def Fi(*prefixes):
    out = []
    for p in prefixes:
        f = next((k for k in META if k.startswith('art_' + p)), None)
        if f and os.path.exists(f'media/photos/{f}'):
            out.append({"file": f, **{k: META[f][k] for k in ('title', 'page', 'license', 'artist') if k in META[f]}})
    return out

# clips already used as main footage (around t / t2) are excluded from the b-roll pools
taken = [(v['src'], v['t']) for v in fp.values()] + [(v['src'], v['t2']) for v in fp.values() if 't2' in v]
def free(x):
    s, t = x['foot']
    return all(not (s == a + '.mp4' and b - 6 <= t <= b + 16) for a, b in taken)

T49, T52, BR, AD, TW, CA = 'turkey1949', 'turkey1952', 'turkey_breaks44', 'adana43', 'turkey_war45', 'cairo43'
D51, D50, D70, D85, D02, D14, BK, R, A = 'dw651', 'dw550', 'dw670', 'dw685', 'dw702', 'dw714', 'balkan41', 'russia43', 'dws564'
pools = [
 (0, 6, Fo(D51, 425, 60, 150, 250) + Fo(D02, 344, 352) + Fo(D14, 624) + Fo(D51, 330) + Fo(T49, 254, 262, 1134) + Fo(TW, 500, 520) + Fo(D14, 600, 616) + Fi('MG08_on_the_minaret', 'Chromium_crystals')),
 (7, 18, Fo(T52, 150, 162, 174, 184) + Fo(T49, 552, 270, 282) + Fo(D50, 402, 486, 504) + Fo(BK, 24, 222, 240) + Fo(R, 576, 1584, 1596, 1608) + Fo(T52, 144) + Fo(D50, 560) + Fo(A, 1050)
  + Fi('Inonu_Ismet', 'Chromite_201529', 'Bundesarchiv_Bild_101I_638_4221', 'Mehmet_kr_Saraco', 'Ataturk1930s', 'Ataturk_20_September', 'G_C_18_March_1915', '1923_10_06_Milli_Ordu', 'Averof_painting', 'Chromium_crystals')),
 (19, 26, Fo(BR, 66, 72, 102) + Fo(T49, 624, 642, 760, 776, 790, 606, 630) + Fo(D51, 432) + Fi('Bundesarchiv_Bild_183_1988_0113', 'German_Turkish_Treaty', 'Deutsches_Reichsgesetzblatt', 'Bundesarchiv_Bild_102_15348')),
 (27, 33, Fo(R, 1632, 1644, 3036, 3048, 3180, 3348, 4056) + Fo(AD, 24, 48, 72, 96, 120, 168) + Fo(A, 960, 1010, 1300) + Fo(D14, 744, 760, 800)
  + Fi('Czo_gi_niemieckie', 'Bundesarchiv_Bild_101I_031_2417', 'Operation_Barbarossa_collage', '1939_German_Diplomatic')),
 (34, 41, Fo(T52, 834, 846) + Fo(T49, 864, 828, 840) + Fo(T52, 960, 966) + Fo(BK, 260, 300, 330, 360) + Fo(D85, 400, 416) + Fo(D02, 560, 600, 608) + Fo(D14, 680)),
 (42, 52, Fo(D70, 870, 884, 900) + Fo(D50, 520, 548, 648) + Fo(D14, 632, 584, 528) + Fo(T49, 254) + Fo(D02, 912, 936, 872, 880) + Fo(D14, 576, 592)
  + Fi('Erkilet_and_Erden', 'Fw_190A_3_JG_2', 'Hawker_Hurricane', 'STRUMA_memorial', 'STRUMA_monument', 'Bundesarchiv_Bild_183_H26258', 'C_001234Hurricane')),
 (53, 60, Fo(AD, 432, 500, 520, 540, 556, 510, 530, 548) + Fo(TW, 492, 510, 530, 550, 570) + Fo(BK, 280) + Fo(D14, 608) + Fi('Operation_Tidal_Wave', 'Aerial_photograph_of_Ploie', 'Churchill_portrait_NYP')),
 (61, 73, Fo(D51, 120, 200, 300) + Fo(CA, 354, 366, 420, 440, 470, 500, 525) + Fo(T49, 750, 798, 810, 822) + Fo(T52, 320, 330) + Fo(D02, 896, 776, 784, 808) + Fo(D70, 920) + Fo(D51, 40, 80, 160, 230, 280)
  + Fi('Elyesa_Bazna', 'Adolf_burger', 'Bundesarchiv_Bild_146II_277', 'Bundesarchiv_Bild_183_2007_0705', 'Prisoners_in_the_concentration_camp_at_Sachsen', 'Roosevelt_In_n_and_Churchill', 'Teheran_conference_1943', 'Allied_leaders_at_the_1943')),
 (74, 83, Fo(TW, 480, 580, 600) + Fo(BR, 520, 540, 560) + Fo(D14, 840, 864, 904) + Fo(D02, 704, 720, 736) + Fo(D14, 792, 816, 824, 848, 872, 880) + Fo(BR, 530, 550, 570) + Fo(T49, 660, 984, 990) + Fi('Turkse_minister_van_Buitenlandse')),
 (84, 91, Fo(T49, 680, 760, 780, 648, 756, 852, 888, 906, 1110, 1116, 678, 690, 1014, 1020) + Fo(CA, 450, 490) + Fi('Vergisiauctions', 'Soviet_territorial_claims', 'Bundesarchiv_Bild_183_29645', 'Bundesarchiv_Bild_183_33241')),
 (92, 99, Fo(T49, 212, 250, 266, 280, 1086, 1104, 1128) + Fo(T52, 972, 978, 954) + Fo(T49, 1092, 1098, 1122) + Fo(D51, 432) + Fi('2007_0919_Bosporus')),
]
pools = [(a, z, [x for x in p if 'file' in x or free(x)]) for a, z, p in pools]

def dur(i): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + 0.32
use = {}
def pick(pool, avoid):
    for x in sorted(pool, key=lambda x: use.get(json.dumps(x, sort_keys=True), 0)):
        k = json.dumps(x, sort_keys=True)
        if x.get('file') and x['file'] in avoid: continue
        if 'foot' in x and tuple(x['foot']) in avoid: continue
        use[k] = use.get(k, 0) + 1
        return dict(x)
br = {}
for b in beats:
    i = b['id']
    if b['type'] == 'mapanim': continue
    a, z, pool = next(p for p in pools if p[0] <= i <= p[1])
    d = dur(i); n = math.ceil(d / 5.6)
    entry, own = {}, set()
    if str(i) in fp: own.add((fp[str(i)]['src'], fp[str(i)]['t']))
    if n < 2:
        if entry: br[str(i)] = entry
        continue
    if not entry and str(i) not in fp:
        entry = pick(pool, own)
        if 'foot' in entry: own.add(tuple(entry['foot']))
    more = []
    for _ in range(min(n - 2, 5)):
        e = pick(pool, own)
        if not e: break
        if 'foot' in e: own.add(tuple(e['foot']))
        if e.get('file'): own.add(e['file'])
        more.append(e)
    if more: entry['more'] = more
    br[str(i)] = entry
json.dump(br, open('broll.json', 'w'), ensure_ascii=False, indent=1)
reps = {k: v for k, v in use.items() if v > 1}
print('entries', len(br), 'foot items', sum(json.dumps(v).count('"foot"') for v in br.values()), 'repeats', len(reps))
for a, z, p in pools:
    need = sum(('foot' in v or 'file' in v) + len(v.get('more', [])) for k, v in br.items() if a <= int(k) <= z)
    print(a, z, 'pool', len(p), 'used slots', need)

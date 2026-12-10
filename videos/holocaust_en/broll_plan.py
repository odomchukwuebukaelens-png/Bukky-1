import json, os, math, subprocess
os.chdir('/home/user/Bukky-1/videos/holocaust_en')
beats = json.load(open('beats.json'))
fp = json.load(open('footage_plan.json'))
ov = json.load(open('photo_overrides.json')) if os.path.exists('photo_overrides.json') else {}

def Fo(src, *ts):
    return [{"foot": [src + ('' if '.' in src else '.mp4'), t]} for t in ts]

AS = json.load(open('media/photos/art_search.json'))
META = {c['file']: c for v in AS.values() for c in v if isinstance(c, dict) and c.get('file')}
def Fi(*prefixes):
    out = []
    for p in prefixes:
        f = next((k for k in META if k.startswith('art_' + p)), None)
        if f and os.path.exists(f'media/photos/{f}'):
            out.append({"file": f, **{k: META[f][k].strip() for k in ('title', 'page', 'license', 'artist') if k in META[f]}})
        else:
            print('no photo', p)
    return out

taken = [(v['src'], v['t']) for v in fp.values()] + [(v['src'], v['t2']) for v in fp.values() if 't2' in v]
def free(x):
    s, t = x['foot']
    return all(not (s in (a, a + '.mp4') and b - 6 <= t <= b + 16) for a, b in taken)

def mix(*ls):
    out = []
    for k in range(max(len(l) for l in ls)):
        out += [l[k] for l in ls if k < len(l)]
    return out

NP = 'naziplan45'
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}
OVR |= {AS[b['params']['q']][0]['file'] for b in beats if b['type'] == 'photo' and str(b['id']) not in ov and AS.get(b['params']['q'])}
pools = [
 # cold open, November 1938: 1938 newsreel + pogrom photos
 (0, 10, mix(Fo(NP, 4615, 4625, 4640, 4650, 4660, 4675, 4685, 4700, 4592, 4602, 4900, 4912, 4925, 4940, 4952, 3400, 3430, 3448, 3462),
             Fi('Bundesarchiv_Bild_146_1970_061_65', 'Bundesarchiv_Bild_146_1970_083_44', 'Bundesarchiv_Bild_146_1979_046_19',
                'Berlin_Charlottenburg_Synagoge', 'Deutsches_Reichsgesetzblatt', 'Hermann_Goering_Nuremberg', 'Bundesarchiv_Bild_146_1979_046_22'))),
 # 1933-1937: boycott, laws, emigration
 (11, 27, mix(Fo(NP, 760, 766, 822, 834, 844, 848, 880, 886, 904, 916, 928, 940, 952, 1018, 1026, 1034, 1044, 1052, 1082, 1092, 1122, 1160, 1172, 1200, 1225, 1250,
                 1362, 1380, 1392, 1482, 1495, 1565, 1580, 3345, 3352, 3305, 3842, 3860, 3880, 3920, 4125, 4140, 4245, 4290, 4330),
              Fi('Bundesarchiv_Bild_102_14468', 'Bundesarchiv_Bild_102_14469', 'Boycot_of_Jewish_shops', 'Reichstagsbrand',
                 '1939_issued_Identity', 'Paltreu1', 'Einsteinhaus_Caputh_jpg', 'Einsteinhaus_Caputh_2015_01', '17_maerz_1938'))),
 # 1938: Anschluss, registration, Evian, pogrom, levy
 (28, 41, mix(Fo(NP, 4440, 4450, 4465, 4570, 4580, 4598, 4720, 4735, 4745, 4895, 4930, 4960, 4975, 4990, 5045) + Fo('nazistrike43', 994, 1002, 1058, 1086, 1090, 1122, 1126, 940, 1008, 1076, 1132, 1136, 916),
              Fi('Bundesarchiv_Bild_146_1988_078_07', 'Bundesarchiv_Bild_146_1972_033_39', 'Bundesarchiv_Bild_146_1979_046_20',
                 'Bundesarchiv_Bild_146_1979_046_21', 'CharlottenburgFasanenstra', 'Berlin_Neue_Synagoge_Innenansicht',
                 'British_Jews_protest', 'Bundesarchiv_Bild_183_1987_0928', 'Anschluss_Heldenplatz1', 'Jewish_refugees_in_Sos'))),
 # war begins
 (42, 42, Fo(NP, 5130, 5165, 5200, 5245, 5725, 5765, 5805) + Fo('nazistrike43', 1655, 1712, 1745, 1890)),
 # 1939-1942: ghettos, Netherlands, decree, auctions, Aktion M, Salonika, Reichsbahn, Theresienstadt
 (43, 60, mix(Fi('Bundesarchiv_Bild_101I_133_0719', 'Bundesarchiv_Bild_101I_134_0791', '1940_getto', 'Aerial_photograph_of_the_destroyed_Warsaw',
                 'Bundesarchiv_Bild_121_1976_Arthur', 'Demonstratie_Mussert', 'Amsterdam_Lippman', 'Bundesarchiv_Bild_146_1969_067_10',
                 'Affiche_18_10_1940', 'Bundesarchiv_Bild_183_B10919', 'Westerbork_camp', 'Hut_AnneFrank', 'Biala_Podlaska',
                 'Lubelszczyna_marzec_1942', 'Deportation_to_Treblinka', 'Umschlagplatz_loading', 'Hans_Biebow_trial', 'Chaim_Rumkowski',
                 'Hamburg_Hafen_LABW_Staatsarchiv_Freiburg_W_134_Nr_016731', 'Hamburg_Hafen_LABW_Staatsarchiv_Freiburg_W_134_Nr_016718', 'Hamburg_Hafen_Hochbahnhof', 'Hamburg_Hafen_Blick',
                 'Bundesarchiv_Bild_101I_168_0894_22A', 'Bundesarchiv_Bild_101I_168_0895_02A', 'Bundesarchiv_Bild_101I_168_0895_03A', 'Bundesarchiv_Bild_101I_168_0895_05A',
                 'Bundesarchiv_Bild_101I_168_0895_06A', 'Bundesarchiv_Bild_101I_168_0895_10A', 'Bundesarchiv_Bild_101I_168_0895_15A', 'Bundesarchiv_Bild_101I_168_0895_16A'),
              Fo('nazistrike43', 2190, 2196, 2402, 2408, 2432, 2438, 2135, 2105, 1830, 1865) + Fo('westerbork44', 2460, 2520, 2580, 2700, 2880, 604, 1324, 1384, 2404, 1504, 1864, 664, 724, 784, 1264, 904, 964))),
 (61, 66, Fo('westerbork44', 64, 124, 184, 304, 364, 424, 484, 544, 6604, 6664, 6724, 6784, 245, 845)),
 # 1942-1945: Aktion Reinhard, Kanada, Reichsbank, Melmer, Monowitz
 (67, 82, mix(Fo('merkers45', 207, 213, 219, 225, 231, 237) + Fo('deathmills45', 520, 616, 640, 458, 464, 470, 476, 482, 488, 496, 504, 512, 104, 381, 122, 142, 884, 904, 924, 1042, 944, 1004, 1184, 1164, 1204),
              Fi('Bundesarchiv_Bild_183_S41858', 'Sobibor_extermination', 'DistriktLublinLager', 'Auschwitz_Birkenau_Complex',
                 'Birkenau_Extermination_Camp', 'Auschwitz_II_Birkenau_Death_Camp_Railway', 'Bundesarchiv_Bild_183_N0827',
                 'Buchenwald_Property', 'Schachtanlage_Merkers', 'AUSCHWITZ_III'))),
 # answer + epilogue
 (83, 95, mix(Fi('Defendants_in_the_dock', 'Emblem_of_the_International', 'A_N_Trainin', 'Israel_Railways_Esslingen',
             'Neue_Synagoge_Berlin_Mitte', 'Albert_Gleizes', 'Hermann_Goering_Nuremberg_2'),
             Fo('merkers45', 42, 50, 58, 66, 98, 106, 113, 120, 368, 378, 392, 408, 424) + Fo('deathmills45', 1125, 1145, 1165, 1185, 1205))),
]
pools.insert(-1, (83, 86, [x for a, _, p in pools if a < 83 for x in p]))
pools = [(a, z, [x for x in p if ('file' in x and x['file'] not in OVR) or ('foot' in x and free(x))]) for a, z, p in pools]

def dur(i): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + 0.8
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
    n = math.ceil(dur(i) / 5.6); v = br.get(str(i), {})
    have = 1 + ('foot' in v or 'file' in v) + len(v.get('more', [])) + (str(i) in fp)
    if have < n: short.append((i, n - have))
print('short', short)
json.dump(br, open('broll.json', 'w'), ensure_ascii=False, indent=1)
print('entries', len(br), 'foot items', sum(json.dumps(v).count('"foot"') for v in br.values()))
for a, z, p in pools:
    need = sum(('foot' in v or 'file' in v) + len(v.get('more', [])) for k, v in br.items() if a <= int(k) <= z)
    print(a, z, 'pool', len(p), 'used slots', need)

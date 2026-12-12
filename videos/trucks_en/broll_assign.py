"""Explicit beat-by-beat b-roll for Trucks: every shot chosen to match its narration.
Where no matching archive film or photo exists, fewer (longer) shots are used rather than unrelated footage."""
import json, math, subprocess, os, re
os.chdir('/home/user/Bukky-1/videos/trucks_en')
GAP = float(os.environ.get('GAP', '1.2'))
beats = json.load(open('beats.json'))
fp = json.load(open('footage_plan.json'))
ov = json.load(open('photo_overrides.json'))
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}
SJ = json.load(open('media/photos/search.json'))
META = {c['file']: c for k, v in SJ.items() if k != '__full__' for c in v if isinstance(c, dict) and c.get('file')}
# photos fetched in the second round that were checked by eye and match their subject
APPROVED = set(json.load(open('photo_approved2.json'))) if os.path.exists('photo_approved2.json') else set()

def _p(n):
    f = n + '.jpg'
    return {"file": f, **{k: re.sub(r'<[^>]+>', '', str(META[f].get(k, ''))).split(chr(10))[0].replace('commons: ', '').strip() for k in ('title', 'page', 'license', 'artist')}}
def P(*names):
    out = []
    for n in names:
        f = n + '.jpg'
        assert f in META and os.path.exists('media/photos/' + f), f
        out.append(_p(n))
    return out
def Q(*names):  # second-round photos: used only if approved
    return [_p(n) for n in names if n + '.jpg' in APPROVED and n + '.jpg' in META and os.path.exists('media/photos/' + n + '.jpg')]
def F(s, ts, cb=None):
    fn = s if '.' in s else s + '.mp4'
    return [dict({"foot": [fn, t]}, **({"cropb": cb} if cb else {})) for t in ts]
HU = lambda *t: F('hungary30', t, 0.2)      # Hungary 1920s (PF timecode -> crop): maps 16-88, Parliament 752, churches 768-784, Danube 728/792, industry 688-720
BU = lambda *t: F('budapest30', t, 0.2)     # Budapest 1920s (PF timecode -> crop): Parliament 42/78-90, Danube 60/150/174-186, promenade 228, Buda hills 294-306
WB = lambda *t: F('westerbork44', t)        # deportation trains (Breslauer film): boarding 272-400, wagons 416-512
A6 = lambda *t: F('ausch_ex8556', t)        # Auschwitz (Soviet film 1945): camp views 96-128, crematoria plans 136-152
BOR = lambda *t: F('bor1', t)               # Battle of Russia: tanks 1210, Red Army 1230, German column in Russia 1460, Soviet troops 1590-1600
TU = lambda *t: F('turkey_breaks44', t)     # United News 1944: Istanbul 40, Churchill 88, France 1944 472-560
ME = lambda *t: F('mideast40', t, 0.2)      # travelogue (PF timecode -> crop): Istanbul mosques 536-568
CA = lambda *t: F('cairo43', t)             # Cairo/Tehran conferences 1943: pyramids 352, Big Three 448/536, Stalin 520
PL = lambda *t: F('afs_ploesti44.mpeg', t)  # US bombers 1944: B-24s 220-300, bombing 640-700
NS = lambda *t: F('nazistrike43', t)        # maps with Hungary 1080/1184
EICH = lambda *t: F('eich61', t)            # Eichmann trial, Jerusalem 1961
LOOT = lambda *t: F('loot45', t)            # valuables recovered by US troops, 1945
ENNS = lambda *t: F('enns45', t)            # US troops in Austria, May 1945
SAL = lambda *t: F('salzburg45', t)         # Salzburg 1945

plan = {
 0: BU(180, 150) + P('Dieter_Wisliceny_2'),
 10: HU(88),
 11: HU(752) + NS(1080),
 13: BU(42, 228) + HU(776),
 14: P('Kamianets_Podilskyi_massacre_0', 'Kamianets_Podilskyi_massacre_1'),
 15: Q('Edmund_Veesenmayer_1', 'D_me_Szt_jay_0', 'D_me_Szt_jay_1'),
 16: P('Budapest_1944_yellow_star_1'),
 18: P('Hungarian_Jews_ghetto_1944_1'),
 20: P('Rudolf_Kasztner_0', 'Joel_Brand_1'),
 21: P('Dieter_Wisliceny_0'),
 22: P('Dieter_Wisliceny_1'),
 24: EICH(20, 40),
 27: P('Heinrich_Himmler_1944_0', 'Heinrich_Himmler_1944_2'),
 28: CA(448),
 30: TU(40) + ME(536),
 31: ME(560),
 32: WB(400, 480),
 33: HU(80) + WB(416) + Q('Hungarian_deportation_1944_Kom_rom_0'),
 34: P('Auschwitz_Album_Hungarian_Jews_1') + A6(96, 112) + Q('Auschwitz_Album_1944_2'),
 35: P('Auschwitz_Album_Hungarian_Jews_0', 'Hungarian_Jews_ghetto_1944_2') + Q('Auschwitz_Album_1944_1'),
 37: P('Moshe_Sharett_0') + Q('Aleppo_railway_station_0'),
 38: P('Moshe_Sharett_1') + CA(352),
 39: P('Anthony_Eden_1944_1', 'Winston_Churchill_1944_0'),
 40: Q('Ira_Hirschmann_0'),
 41: CA(520) + BOR(1590),
 42: P('Lord_Moyne_0', 'Lord_Moyne_2'),
 44: P('Winston_Churchill_1944_2', 'Anthony_Eden_1944_2') + TU(88),
 45: P('Alfred_Wetzler_0', 'Alfred_Wetzler_1', 'Alfred_Wetzler_2') + A6(136),
 46: PL(220, 250, 660),
 47: PL(670, 290),
 50: P('Rudolf_Kasztner_1'),
 52: P('Weiss_Manfr_d_works_Csepel_2', 'Weiss_Manfr_d_works_Csepel_0') + HU(688),
 53: P('Heinrich_Himmler_1944_1') + HU(704),
 55: P('Kasztner_train_0'),
 56: Q('Joel_Teitelbaum_0', 'Kolozsv_r_1944_0'),
 57: Q('Kolozsv_r_1944_1', 'Kolozsv_r_1944_2'),
 61: Q('Bergen_Belsen_1944_Hungarian_camp_0'),
 62: Q('Bergen_Belsen_1944_Hungarian_camp_1', 'Bergen_Belsen_1944_Hungarian_camp_2'),
 63: Q('St_Margrethen_bridge_0', 'St_Margrethen_bridge_1'),
 67: P('Siege_of_Budapest_1945_2', 'Ferenc_Sz_lasi_0', 'Ferenc_Sz_lasi_1') + Q('Arrow_Cross_Budapest_1944_0', 'Arrow_Cross_Budapest_1944_1', 'Ferenc_Sz_lasi_Arrow_Cross_1944_2'),
 68: Q('Wehrmacht_Budapest_March_1944_0'),
 69: P('Raoul_Wallenberg_1', 'Carl_Lutz_2') + Q('Schutzpass_Wallenberg_0', 'Schutzpass_Wallenberg_1'),
 70: P('Ott_Komoly_0'),
 71: P('Carl_Lutz_1', 'Budapest_1944_yellow_star_0', 'Glass_House_Budapest_Vad_sz_1'),
 72: P('Shoes_on_the_Danube_Bank_0', 'Shoes_on_the_Danube_Bank_1', 'Shoes_on_the_Danube_Bank_2'),
 73: P('Siege_of_Budapest_1945_0', 'Siege_of_Budapest_1945_1') + Q('Danube_Budapest_1944_bridge_1'),
 75: LOOT(110) + Q('Werfen_gold_train_1945_0', 'Werfen_gold_train_1945_1'),
 76: ENNS(40) + SAL(230),
 78: Q('Jean_Marie_Musy_0', 'Theresienstadt_Switzerland_February_1945_0', 'Theresienstadt_Switzerland_February_1945_1'),
 79: Q('Norbert_Masur_0', 'Norbert_Masur_1'),
 83: Q('Malchiel_Gruenwald_0'),
 84: Q('Malchiel_Gruenwald_1', 'Kasztner_trial_1954_Jerusalem_0', 'Kasztner_trial_1954_Jerusalem_1'),
 85: P('Rudolf_Kasztner_2'),
 86: Q('Benjamin_Halevi_0', 'Benjamin_Halevi_1'),
 89: Q('Advocate_for_the_Dead_Joel_Brand_0'),
 90: EICH(60, 80),
 94: EICH(96),
 95: TU(480, 528) + CA(536),
 99: WB(496),
}
# same picture as another file, or unrelated / wrong subject
DUP = {'Birkenau_ramp_1944_0.jpg', 'Birkenau_ramp_1944_1.jpg', 'Birkenau_ramp_1944_2.jpg', 'Kasztner_train_1.jpg', 'Kasztner_train_2.jpg',
       'Glass_House_Budapest_Vad_sz_2.jpg', 'Raoul_Wallenberg_2.jpg', 'Kamianets_Podilskyi_massacre_2.jpg', 'Ott_Komoly_1.jpg', 'Kasztner_trial_1954_Jerusalem_0.jpg', 'Auschwitz_Album_1944_0.jpg', 'Auschwitz_Album_Hungarian_Jews_2.jpg'}
taken = [(v['src'], v['t']) for v in fp.values()] + [(v['src'], v['t2']) for v in fp.values() if 't2' in v]
def dur(i):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + GAP
used_files, used_foot = set(), []
def ok(x):
    if 'file' in x: return x['file'] not in used_files and x['file'] not in DUP and x['file'] not in OVR
    s, t = x['foot']
    if any(s == a and b - 6 <= t <= b + 14 for a, b in taken): return False
    return all(not (s == a and abs(t - b) < 7) for a, b in used_foot)
br, short, skipped = {}, [], []
for b in beats:
    i = b['id']
    if b['type'] not in ('say', 'photo', 'foot'): continue
    n = math.ceil(dur(i) / 5.6)
    infp = str(i) in fp
    need = min(n - 1 - infp, 6)
    if n < 2 or need <= 0: continue
    got = []
    for x in plan.get(i, []):
        if len(got) >= need: break
        if not ok(x): skipped.append((i, x.get('file') or tuple(x['foot']))); continue
        got.append(dict(x))
        if 'file' in x: used_files.add(x['file'])
        else: used_foot.append(tuple(x['foot']))
    if len(got) < need: short.append((i, need - len(got)))
    if got:
        if infp:            # the footage-plan clip supplies part b; everything here goes after it
            br[str(i)] = {"more": got}
        else:
            e = got[0]
            if len(got) > 1: e['more'] = got[1:]
            br[str(i)] = e
json.dump(br, open('broll.json', 'w'), ensure_ascii=False, indent=1)
print('short', short)
print('skipped', skipped)
print('entries', len(br), 'foot', sum(json.dumps(v).count('"foot"') for v in br.values()), 'photo', sum(json.dumps(v).count('"file"') for v in br.values()))

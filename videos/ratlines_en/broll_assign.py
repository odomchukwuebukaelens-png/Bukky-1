"""Explicit beat-by-beat b-roll for Ratlines: every shot chosen to match its narration.
Where no matching archive film or photo exists, fewer (longer) shots are used rather than unrelated footage."""
import json, math, subprocess, os, re
os.chdir('/home/user/Bukky-1/videos/ratlines_en')
GAP = float(os.environ.get('GAP', '1.9'))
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
ARG = lambda *t: F('argentinapeopleofthepampas', t)   # Argentina c.1950: pampas 20-100, factories 680/690/920/930, BA aerial 700, streets 760/770, cafe 780, Plaza de Mayo 820
G36 = lambda *t: F('gov.archives.arc.36087.mp4', t)      # "A Defeated People" 1946: ruins 288-312, refugees on trains 528-564, camp behind wire 840/852, registering men 864/876
G39 = lambda *t: F('gov.archives.arc.39060.mp4', t)      # 1945 newsreel: Red Cross flag 581
ARC = lambda *t: F('ARC-31482', t)                   # US rocket demonstration 24-108; Peron inauguration parade 168-180
ENN = lambda *t: F('enns45', t)                      # Austria/Germany May 1945: US convoys 48, US-Soviet officers 144/304-352, German soldiers & US jeeps 432/448
NU = lambda *t: F('nuremb45', t)                     # IMT Nuremberg courtroom 6-72
DP = lambda *t: F('dp45', t)                         # displaced persons in Germany: families walking 48, crowds 84, faces 30/114
PIUS = lambda *t: F('pius54', t, 0.2)                # Vatican aerial 24, St Peter's 36, Pius XII 48
SAV = lambda *t: F('savista41', t, 0.2)              # South America: Andes 12, 114
E61 = lambda *t: F('eich61', t)                      # Eichmann trial 1961: Eichmann standing 48-68, headphones 82, 92-100
UN = lambda *t: F('un-un-v36-r30', t)                # Buenos Aires streets 12-28

plan = {
 0: ARG(690),
 2: P('Adolf_Eichmann_1942_1'),
 6: SAV(12, 114),
 10: G36(288, 528, 840, 548) + ENN(48),
 11: ENN(432, 448) + G36(864),
 12: NU(6, 20, 40, 60),
 13: P('L_neburg_Heath_2', 'L_neburg_Heath_0'),
 14: G36(852, 876, 300),
 17: P('Brenner_Pass_0', 'Brenner_Pass_2'),
 21: DP(48, 84),
 23: P('Eichmann_Red_Cross_passport_Ricardo_Klement_0'),
 24: PIUS(24, 36),
 25: P('Santa_Maria_dell_Anima_0', 'Santa_Maria_dell_Anima_2', 'Alois_Hudal_0'),
 27: P('Franz_Stangl_0'),
 29: P('San_Girolamo_dei_Croati_2', 'San_Girolamo_dei_Croati_0'),
 30: P('Ante_Paveli__0', 'Ante_Paveli__1', 'Ante_Paveli__2'),
 31: P('San_Girolamo_dei_Croati_1'),
 32: ENN(144, 320),
 33: P('Maison_d_Izieu_0', 'Maison_d_Izieu_1'),
 35: ARC(20, 29, 62) + P('Wernher_von_Braun_1'),
 38: P('Juan_Per_n_0', 'Juan_Per_n_2') + ARG(920),
 39: ARC(168),
 41: P('Pulqui_II_0', 'Pulqui_II_1', 'Pulqui_II_2'),
 42: P('Isla_Huemul_1', 'Isla_Huemul_0', 'Isla_Huemul_2'),
 45: P('Josef_Mengele_0'),
 48: ARG(700),
 49: ARG(20, 60),
 50: ARG(780, 820),
 51: ARG(680),
 54: P('Bariloche_Centro_C_vico_1', 'Erich_Priebke_0', 'Bariloche_Centro_C_vico_2'),
 55: P('Walter_Rauff_0', 'Klaus_Barbie_1'),
 60: P('Isser_Harel_0', 'Isser_Harel_1'),
 62: P('Rafi_Eitan_1', 'Peter_Malkin_0', 'Rafi_Eitan_0'),
 64: P('El_Al_Bristol_Britannia_2', 'El_Al_Bristol_Britannia_1', 'El_Al_Bristol_Britannia_0'),
 65: P('David_Ben_Gurion_1960_0', 'Peter_Malkin_1'),
 69: E61(48, 82),
 70: E61(60, 100) + P('Gideon_Hausner_0'),
 71: E61(68) + P('Hannah_Arendt_1', 'Hannah_Arendt_2'),
 72: P('Eichmann_trial_glass_booth_0', 'Ramla_prison_0'),
 74: P('Josef_Mengele_2'),
 75: P('Herberts_Cukurs_0', 'Herberts_Cukurs_2'),
 76: P('Franz_Stangl_1'),
 77: P('Beate_Klarsfeld_2', 'Klaus_Barbie_2', 'Beate_Klarsfeld_0'),
 78: P('Simon_Wiesenthal_0', 'Simon_Wiesenthal_2', 'Simon_Wiesenthal_1'),
 79: P('Pope_Pius_XII_0', 'Pope_Pius_XII_1') + PIUS(48),
 84: ENN(336, 352),
 85: DP(114, 30),
}
# same picture as another file, or unrelated / wrong subject
DUP = {'Dieter_Wisliceny_0.jpg', 'Dieter_Wisliceny_1.jpg', 'Dieter_Wisliceny_2.jpg', 'Eichmann_trial_glass_booth_2.jpg', 'Krunoslav_Draganovi__0.jpg',
       'Port_of_Genoa_1950_0.jpg', 'Fritz_Bauer_1.jpg', 'Fritz_Bauer_2.jpg', 'Wernher_von_Braun_0.jpg', 'Wernher_von_Braun_2.jpg', 'Bariloche_Centro_C_vico_0.jpg',
       'Brenner_Pass_1.jpg', 'L_neburg_Heath_1.jpg', 'Ramla_prison_1.jpg', 'Ramla_prison_2.jpg', 'Santa_Maria_dell_Anima_1.jpg', 'Pope_Pius_XII_2.jpg',
       'Herberts_Cukurs_1.jpg', 'Peter_Malkin_2.jpg', 'Isser_Harel_2.jpg', 'Franz_Stangl_2.jpg', 'Walter_Rauff_1.jpg', 'Hannah_Arendt_0.jpg', 'Rafi_Eitan_2.jpg'}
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

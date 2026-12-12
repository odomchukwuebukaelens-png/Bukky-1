"""Explicit beat-by-beat b-roll for Profit: every shot chosen to match its narration.
Where no matching archive film or photo exists, fewer (longer) shots are used rather than unrelated footage."""
import json, math, subprocess, os, re
os.chdir('/home/user/Bukky-1/videos/profit_en')
GAP = float(os.environ.get('GAP', '1.6'))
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
A6 = lambda *t: F('ausch_ex8556', t)       # Soviet film, Auschwitz Jan 1945: Buna plant 96-108, blueprints 132-150/180, gate 192, fences 204-228
A7 = lambda *t: F('ausch_ex8557', t)       # Soviet film: Zyklon tin 80, gas door 72, hair bales 208-216, shoes/belongings 248-370
DM = lambda *t: F('deathmills45', t)       # Death Mills 1945: Zyklon tin 420, oven 434, Landsberg sign 756
NU = lambda *t: F('nuremb45', t)           # IMT courtroom 6-72; IG Farben control office sign 78-82; war plant razed 98-122
FL = lambda *t: F('flick47', t)            # Flick trial courtroom
VIC = lambda *t: F('afs_victory45.mpeg', t)  # US heavy bombers, bombs falling
WB = lambda *t: F('westerbork44', t)       # deportation trains to Auschwitz (Westerbork, 1944)
NS = lambda *t: F('nazistrike43', t)       # German rearmament
RU = lambda *t: F('ruhr48', t)             # Ruhr harbour 1948; US officials Draper & Wedemeyer, Heidelberg 1948
LOOT = lambda *t: F('loot45', t)           # 1945: recovered looted valuables

plan = {
 0: A6(96, 108) + P('IG_Farben_Buna_Werke_Monowitz_1'),
 1: P('IG_Farben_building_Frankfurt_2'),
 2: P('IG_Farben_Buna_Werke_Monowitz_0') + A6(306),
 10: P('IG_Farben_building_Frankfurt_1'),
 11: NS(650, 832),
 12: P('Carl_Krauch_0', 'Carl_Krauch_1'),
 13: P('Standard_Oil_New_Jersey_0'),
 15: P('Auschwitz_aerial_reconnaissance_1944_0'),
 16: A6(192),
 19: A6(48),
 22: A6(210, 222) + P('Monowitz_concentration_camp_0'),
 24: WB(350, 420),
 25: A6(318) + A7(488),
 26: A6(164) + A7(152),
 27: P('Primo_Levi_0', 'Primo_Levi_2'),
 28: P('Elie_Wiesel_Buchenwald_1945_1'),
 31: VIC(216, 243) + P('Auschwitz_aerial_reconnaissance_1944_2'),
 35: P('Oswald_Pohl_0', 'Oswald_Pohl_2'),
 36: P('Kanada_warehouse_Auschwitz_0', 'Kanada_warehouse_Auschwitz_2') + A7(256, 320, 360),
 37: A7(208, 216),
 38: P('Reichsbank_Berlin_1'),
 39: LOOT(110),
 41: DM(420),
 43: P('Auschwitz_Birkenau_crematorium_ruins_0'),
 44: P('Bruno_Tesch_0'),
 45: A7(72),
 46: P('Zyklon_B_cans_Auschwitz_museum_2', 'Zyklon_B_cans_Auschwitz_museum_0'),
 47: P('Kurt_Gerstein_0'),
 48: P('Bruno_Tesch_1', 'Bruno_Tesch_2'),
 53: P('Erinnerungsort_Topf_und_S_hne_0'),
 54: A6(138, 150) + P('Topf_und_S_hne_crematorium_oven_1'),
 55: P('Auschwitz_Birkenau_crematorium_ruins_2'),
 56: DM(434),
 58: P('Erinnerungsort_Topf_und_S_hne_1', 'Erinnerungsort_Topf_und_S_hne_2'),
 61: NU(6, 40) + FL(15),
 62: P('IG_Farben_trial_Nuremberg_0', 'IG_Farben_trial_Nuremberg_2'),
 63: P('Fritz_ter_Meer_2'),
 64: P('Fritz_ter_Meer_1'),
 66: P('Alfried_Krupp_1948_0'),
 67: P('Oswald_Pohl_1'),
 68: RU(413, 427, 224),
 69: P('Landsberg_prison_2', 'Landsberg_prison_0'),
 70: P('John_J_McCloy_0'),
 71: P('Landsberg_prison_1'),
 72: P('Fritz_ter_Meer_0', 'Bayer_Leverkusen_0'),
 73: P('Friedrich_Flick_0', 'Friedrich_Flick_1', 'Friedrich_Flick_2'),
 74: NU(80, 110) + P('Bayer_Leverkusen_1'),
 77: P('IG_Farben_building_Frankfurt_0'),
 78: P('Norbert_Wollheim_0'),
 79: P('Monowitz_concentration_camp_2'),
 82: P('Memorial_to_the_Murdered_Jews_of_Europe_0', 'Memorial_to_the_Murdered_Jews_of_Europe_2'),
 85: RU(21, 266),
 87: P('Monowitz_concentration_camp_1'),
 88: A6(540),
}
# same picture as another file, or unrelated / wrong subject
DUP = {'Otto_Ambros_2.jpg', 'Otto_Ambros_1.jpg', 'Elie_Wiesel_Buchenwald_1945_0.jpg', 'Reichsbank_Berlin_0.jpg', 'Reichsbank_Berlin_2.jpg',
       'Alfried_Krupp_1948_1.jpg', 'Alfried_Krupp_1948_2.jpg', 'Bayer_Leverkusen_2.jpg', 'Standard_Oil_New_Jersey_1.jpg', 'Standard_Oil_New_Jersey_2.jpg',
       'Carl_Krauch_2.jpg', 'Auschwitz_museum_hair_0.jpg', 'Kurt_Gerstein_1.jpg', 'Kurt_Gerstein_2.jpg', 'Primo_Levi_1.jpg', 'IG_Farben_trial_Nuremberg_1.jpg',
       'Kanada_warehouse_Auschwitz_1.jpg', 'Auschwitz_Birkenau_crematorium_ruins_1.jpg', 'Memorial_to_the_Murdered_Jews_of_Europe_1.jpg'}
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

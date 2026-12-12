"""Explicit beat-by-beat b-roll for Rothschild: every shot chosen to match its narration.
Where no matching archive film or photo exists, fewer (longer) shots are used rather than unrelated footage."""
import json, math, subprocess, os, re
os.chdir('/home/user/Bukky-1/videos/rothschild_en')
GAP = float(os.environ.get('GAP', '1.4'))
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
AUS = lambda *t: F('austria38', t, 0.2)     # Vienna, March 1938 (timecode at bottom -> crop)
ANS = lambda *t: F('anschluss38', t, 0.2)   # Anschluss newsreel (PeriscopeFilm watermark -> crop)
PAR = lambda *t: F('paris40', t, 0.2)       # Germans in Paris, June 1940 (PF watermark -> crop)
SUD = lambda *t: F('sudeten38', t, 0.2)     # 1938-39 newsreel: newspapers 576-612, Prague March 1939 624-696
NS = lambda *t: F('nazistrike43', t)        # Prague March 1939 crowds 1382/1394, Hitler in Prague Castle 1448
NP = lambda *t: F('naziplan45', t)          # Germany 1933: SA 798-830, boycott 966-1030, Hitler 1118-1126
DIV = lambda *t: F('divide43', t)           # fall of France 1940: Ardennes map 2256, tanks 2292, Vichy 3048-3060, newspaper 3144
CZ = lambda *t: F('czech51', t)             # postwar Czechoslovakia: factories 256-310, "national property" 400, works 424-472
LOOT = lambda *t: F('loot45', t)            # Goering's collection recovered 1945 (100-130)
ENNS = lambda *t: F('enns45', t)            # Berchtesgadener Hof 456-464
EICH = lambda *t: F('eich61', t)            # Eichmann trial, Jerusalem 1961
KIN = lambda *t: F('kinder38', t, 0.2)      # Kindertransport arrivals in Britain, 1938-39

plan = {
 0: AUS(8) + ANS(100) + AUS(136),
 1: P('Palais_Albert_Rothschild_Wien_1'),
 3: NP(1118),
 6: Q('Hitler_Linz_model_0') + P('Altaussee_salt_mine_1945_2'),
 10: Q('Frankfurt_Judengasse_1', 'Frankfurt_Judengasse_0') + P('Mayer_Amschel_Rothschild_0'),
 11: P('Mayer_Amschel_Rothschild_2', 'Nathan_Mayer_Rothschild_1', 'Salomon_Mayer_von_Rothschild_2'),
 12: P('Nathan_Mayer_Rothschild_0'),
 13: Q('Battle_of_Waterloo_0', 'Battle_of_Waterloo_1'),
 14: P('Salomon_Mayer_von_Rothschild_0') + Q('Kaiser_Ferdinands_Nordbahn_0', 'Kaiser_Ferdinands_Nordbahn_1') + P('V_tkovice_ironworks_0'),
 15: P('Lionel_de_Rothschild_0'),
 16: NP(798, 966) + Q('Joseph_Goebbels_0'),
 17: P('Creditanstalt_Wien_0', 'Creditanstalt_Wien_1'),
 18: Q('Ostrava_Vitkovice_1930s_0', 'Ostrava_Vitkovice_1930s_1'),
 20: ANS(128, 224),
 21: Q('Vienna_1938_Jews_scrub_0', 'Vienna_1938_Jews_scrub_1'),
 26: Q('Hotel_Metropole_Vienna_0', 'Hotel_Metropole_Vienna_1', 'Hotel_Metropole_Vienna_2'),
 28: Q('Eug_ne_de_Rothschild_0', 'Alphonse_de_Rothschild_Vienna_0'),
 31: P('Neue_Burg_Wien_0') + Q('Hitler_Linz_model_1'),
 33: CZ(256, 428, 446) + Q('Ostrava_Vitkovice_1930s_2'),
 34: SUD(36),
 36: SUD(624, 640) + NS(1448),
 39: Q('Jamaica_1955_0', 'Jamaica_1955_1'),
 41: P('Palais_Albert_Rothschild_Wien_0'),
 42: Q('Central_Office_for_Jewish_Emigration_Vienna_0', 'Central_Office_for_Jewish_Emigration_Vienna_1'),
 43: Q('Central_Office_for_Jewish_Emigration_Vienna_2'),
 45: Q('Leopoldst_dter_Tempel_0', 'Leopoldst_dter_Tempel_1', 'Leopoldst_dter_Tempel_2'),
 46: KIN(40, 56),
 47: Q('American_Jewish_Joint_Distribution_Committee_0', 'American_Jewish_Joint_Distribution_Committee_1'),
 49: P('Waddesdon_Manor_1'),
 50: DIV(2256, 2292),
 51: P('_douard_de_Rothschild_2', 'Guy_de_Rothschild_0'),
 52: DIV(3048, 3060, 3144),
 54: PAR(216) + P('German_troops_Paris_1940_Arc_de_Triomphe_0'),
 55: P('Ch_teau_de_Ferri_res_1'),
 57: Q('_douard_de_Rothschild_0'),
 58: Q('Alfred_Rosenberg_0', 'Alfred_Rosenberg_1'),
 60: Q('Jeu_de_Paume_Paris_1') + P('G_ring_Jeu_de_Paume_1940_0'),
 61: P('Rose_Valland_0') + Q('Jeu_de_Paume_Paris_2'),
 62: P('Rose_Valland_2', 'Monuments_Men_1945_2'),
 63: Q('Hermann_G_ring_2', 'Carinhall_0', 'Carinhall_1'),
 64: Q('Hitler_Linz_model_2'),
 66: P('Ch_teau_Lafite_Rothschild_0', 'Ch_teau_Lafite_Rothschild_1', 'Ch_teau_Mouton_Rothschild_0'),
 67: P('Philippe_de_Rothschild_1', 'Philippe_de_Rothschild_0'),
 68: Q('Ravensbr_ck_0', 'Ravensbr_ck_1', 'Ravensbr_ck_2'),
 69: KIN(8, 16) + Q('Lionel_Nathan_de_Rothschild_1882_0'),
 70: P('Waddesdon_Manor_0') + KIN(72),
 72: Q('Joseph_Goebbels_1', 'Joseph_Goebbels_2'),
 74: P('Altaussee_salt_mine_1945_0', 'Altaussee_salt_mine_1945_1'),
 75: P('Monuments_Men_1945_0', 'Monuments_Men_1945_1'),
 77: LOOT(126) + ENNS(458),
 78: P('Johannes_Vermeer_The_Astronomer_Louvre_1'),
 80: Q('Vermont_farm_1950s_0', 'Hilde_Auersperg_0', 'Jamaica_1955_2'),
 81: CZ(400, 412, 436),
 82: Q('Wien_1945_Zerst_rung_0', 'Wien_1945_Zerst_rung_1', 'Wien_1945_Zerst_rung_2'),
 83: Q('Christie_s_London_0'),
 84: ANS(272, 300) + AUS(190),
 87: P('Morzinplatz_Mahnmal_0', 'Morzinplatz_Mahnmal_2', 'Leopold_Figl_1'),
 88: EICH(10, 30, 60) + P('Adolf_Eichmann_trial_1961_0'),
 89: Q('Egon_Schiele_Portrait_of_Wally_0'),
 91: Q('Christie_s_London_1'),
 93: Q('Fran_ois_Mitterrand_1981_0', 'Fran_ois_Mitterrand_1981_1'),
}
# same picture as another file, or a modern/unrelated image
DUP = {'Adolf_Eichmann_1942_0.jpg', 'Adolf_Eichmann_1942_1.jpg', 'Johannes_Vermeer_The_Astronomer_Louvre_2.jpg',
       'Palais_Albert_Rothschild_Wien_2.jpg', 'Hotel_Metropole_Wien_Gestapo_0.jpg', 'Morzinplatz_Mahnmal_1.jpg',
       'Neuschwanstein_1945_art_0.jpg'}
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

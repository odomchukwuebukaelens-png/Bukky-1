"""Explicit beat-by-beat b-roll for Klimt: every shot chosen to match its narration.
Where no matching archive film or photo exists, fewer (longer) shots are used rather than unrelated footage."""
import json, math, subprocess, os, re
os.chdir('/home/user/Bukky-1/videos/klimt_en')
GAP = float(os.environ.get('GAP', '1.7'))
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
DA = lambda *t: F('danube30', t, 0.2)       # Vienna c.1930 (PF timecode -> crop): St Stephen's 240, streets 248-264, Rathaus 280, Burgtheater 288, Staatsoper 312, Schoenbrunn 368
LOOT = lambda *t: F('loot45', t)            # 1945: Allies seize German loot, Goering's art collection
SAL = lambda *t: F('salzburg45', t)         # Salzburg 1945: bomb-damaged streets
A50 = lambda *t: F('austria50', t)          # Salzburg c.1950: post-war Austrian street life

plan = {
 0: P('Neue_Galerie_New_York_2', 'Ronald_Lauder_0') + Q('Fifth_Avenue_New_York_86th_Street_0'),
 1: P('Upper_Belvedere_Vienna_0', 'Upper_Belvedere_Vienna_2') + DA(248),
 2: P('Adele_Bloch_Bauer_photograph_1') + AUS(232),
 3: P('Supreme_Court_of_the_United_States_building_0'),
 10: DA(240, 368, 280) + P('Ringstrasse_Vienna_1900_1') + Q('Sigmund_Freud_1900_0', 'Sigmund_Freud_1900_2', 'Gustav_Mahler_1907_2'),
 11: P('Ringstrasse_Vienna_1900_0', 'Ringstrasse_Vienna_1900_2') + Q('Palais_Bloch_Bauer_Elisabethstrasse_0', 'Palais_Bloch_Bauer_Elisabethstrasse_1'),
 13: P('Emilie_Fl_ge_2') + DA(288),
 14: P('Vienna_Secession_building_0', 'Vienna_Secession_building_1', 'Vienna_Secession_building_2'),
 15: Q('University_of_Vienna_main_building_0') + P('Klimt_Jurisprudence_1', 'Klimt_Jurisprudence_0') + Q('Klimt_Philosophy_painting_0', 'Klimt_Medicine_Hygieia_0'),
 16: P('Klimt_The_Kiss_0', 'Klimt_The_Kiss_1'),
 17: P('Emilie_Fl_ge_1') + Q('Gustav_Mahler_1907_0'),
 18: Q('Klimt_Adele_Bloch_Bauer_drawing_0', 'Klimt_Adele_Bloch_Bauer_drawing_1', 'Klimt_Adele_Bloch_Bauer_drawing_2'),
 20: Q('Ravenna_San_Vitale_mosaic_Theodora_0', 'Ravenna_San_Vitale_mosaic_Theodora_2', 'Basilica_San_Vitale_Ravenna_0', 'Basilica_San_Vitale_Ravenna_2') + P('Beethoven_Frieze_Klimt_0'),
 21: P('Gustav_Klimt_Portrait_of_Adele_Bloch_Bauer_I_1'),
 22: P('Adele_Bloch_Bauer_photograph_2'),
 23: P('Portrait_of_Adele_Bloch_Bauer_II_0', 'Klimt_Birch_Forest_0', 'Klimt_Houses_at_Unterach_0'),
 24: P('Ferdinand_Bloch_Bauer_2'),
 26: P('Upper_Belvedere_Vienna_1'),
 29: ANS(72, 160, 216) + AUS(240),
 30: AUS(288) + P('Vienna_1938_Jews_forced_to_scrub_0'),
 31: P('Maria_Altmann_1') + AUS(184),
 32: AUS(72, 88),
 36: Q('Vienna_1938_Aryanisation_Jewish_shop_0', 'Vienna_1938_Aryanisation_Jewish_shop_1'),
 37: LOOT(80, 100) + Q('Palais_Bloch_Bauer_Elisabethstrasse_2'),
 38: LOOT(110) + Q('Emmy_G_ring_0', 'Emmy_G_ring_1') + LOOT(195),
 39: P('Schloss_Immendorf_0', 'Schloss_Immendorf_1', 'Schloss_Immendorf_2'),
 41: Q('Belvedere_Vienna_1940s_0', 'Belvedere_Vienna_1940s_1'),
 44: Q('Panensk_B_e_any_castle_0', 'Panensk_B_e_any_castle_1', 'Reinhard_Heydrich_0'),
 46: Q('Zurich_1945_0', 'Zurich_1945_1'),
 48: SAL(216, 240) + A50(104),
 52: Q('Belvedere_Vienna_1940s_2'),
 53: P('Maria_Altmann_0'),
 54: P('Portrait_of_Wally_Schiele_0'),
 59: P('E_Randol_Schoenberg_0', 'Arnold_Schoenberg_0'),
 64: P('Supreme_Court_of_the_United_States_building_1', 'Maria_Altmann_2'),
 65: P('Supreme_Court_of_the_United_States_building_2'),
 73: Q('Los_Angeles_County_Museum_of_Art_0', 'Los_Angeles_County_Museum_of_Art_1'),
 74: P('Ronald_Lauder_1') + Q('Ronald_Lauder_Neue_Galerie_Adele_0'),
 75: P('Ronald_Lauder_2'),
 76: P('Christie_s_Rockefeller_Center_0'),
 78: Q('Oprah_Winfrey_0'),
 80: Q('Helen_Mirren_2015_0'),
 83: Q('Washington_Conference_Principles_on_Nazi_Confiscat_0'),
 84: Q('Leopold_Museum_Vienna_0', 'Leopold_Museum_Vienna_1'),
 85: Q('Hildebrand_Gurlitt_0', 'Hildebrand_Gurlitt_1', 'Munich_Schwabing_apartment_Gurlitt_0'),
 86: LOOT(89, 120),
 89: ANS(264, 296) + AUS(280),
}
# same picture as another file, or unrelated / wrong subject
DUP = {'Adele_Bloch_Bauer_photograph_0.jpg', 'Gustav_Klimt_Portrait_of_Adele_Bloch_Bauer_I_2.jpg', 'Belvedere_Vienna_Klimt_room_0.jpg',
       'E_Randol_Schoenberg_1.jpg', 'Gustav_Klimt_0.jpg', 'Klimt_Birch_Forest_1.jpg', 'Klimt_Houses_at_Unterach_1.jpg',
       'Portrait_of_Adele_Bloch_Bauer_II_1.jpg', 'Portrait_of_Adele_Bloch_Bauer_II_2.jpg', 'Portrait_of_Wally_Schiele_1.jpg',
       'Portrait_of_Wally_Schiele_2.jpg', 'Klimt_The_Kiss_2.jpg', 'Gurlitt_Cornelius_0.jpg', 'Gurlitt_Cornelius_1.jpg', 'Gurlitt_Cornelius_2.jpg',
       'Ferdinand_Bloch_Bauer_0.jpg', 'Christie_s_Rockefeller_Center_2.jpg'}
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

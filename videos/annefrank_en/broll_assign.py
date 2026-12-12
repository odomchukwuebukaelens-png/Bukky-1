"""Explicit beat-by-beat b-roll for Anne Frank: every shot chosen to match its narration.
Where no matching archive film or photo exists, fewer (longer) shots are used rather than unrelated footage."""
import json, math, subprocess, os, re
os.chdir('/home/user/Bukky-1/videos/annefrank_en')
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
OUD = lambda *t: F('oudams20', t)            # Amsterdam canals and alleys (Orion-Revue, 1920s); shots 48-59 60-69 94-107 108-117 122-131 132-141 144-153 162-171, cards between
A40 = lambda *t: F('ams40', t)               # German troops enter Amsterdam, May 1940
HOL = lambda *t: F('holland40', t, 0.2)      # invasion of Holland 1940 (PeriscopeFilm watermark -> crop)
NP = lambda *t: F('naziplan45', t)           # Germany 1933
WB = lambda *t: F('westerbork44', t)         # Westerbork camp film, 1944
DM = lambda *t: F('deathmills45', t)         # liberated camps, 1945

plan = {
 0: OUD(122) + P('Prinsengracht_263_2', 'Opekta_2'),
 1: A40(38, 182),
 2: P('Prinsengracht_263_1') + OUD(60),
 3: P('Anne_Frank_0', 'Anne_Frank_diary_0', 'Anne_Frank_House_Amsterdam_0'),
 6: [],
 8: WB(200, 230) + P('Westerbork_1942_2'),
 10: Q('Frankfurt_am_Main_1920s_0', 'Frankfurt_am_Main_1920s_1', 'Frankfurt_am_Main_1920s_2'),
 11: NP(862, 998) + P('Edith_Frank_0'),
 12: OUD(132) + P('Opekta_1', 'Merwedeplein_Amsterdam_0'),
 13: P('Anne_Frank_1940_school_photo_2', 'Margot_Frank_1'),
 14: OUD(144, 95),
 15: P('Rotterdam_bombing_1940_0'),
 16: A40(68, 104) + P('Margot_Frank_0'),
 17: P('Victor_Kugler_2'),
 18: P('Jodenster_yellow_star_Netherlands_0') + Q('distributiebon_1944_0'),
 20: P('Lippmann_Rosenthal_Sarphatistraat_0') + Q('Lippmann_Rosenthal_bank_0', 'Lippmann_Rosenthal_bank_1', 'Lippmann_Rosenthal_bank_2'),
 22: Q('Beurs_van_Berlage_0') + WB(216),
 23: OUD(108) + Q('Puls_verhuizing_Amsterdam_1943_2'),
 24: P('Otto_Frank_0'),
 25: HOL(240, 250),
 26: P('Nathan_Straus_Jr__1'),
 29: OUD(48),
 31: P('Margot_Frank_2', 'Merwedeplein_Amsterdam_1'),
 32: P('Anne_Frank_House_Amsterdam_1'),
 34: P('Secret_Annex_bookcase_0', 'Secret_Annex_bookcase_1'),
 35: P('Miep_Gies_1', 'Johannes_Kleiman_0', 'Bep_Voskuijl_0'),
 37: Q('Peter_van_Pels_0') + P('Westerkerk_Amsterdam_0', 'Westerkerk_Amsterdam_1'),
 38: Q('Anne_Frank_diary_translations_0') + P('Anne_Frank_diary_1', 'Anne_Frank_diary_2'),
 40: WB(30, 40, 48),
 41: P('Joodsche_Raad_Amsterdam_2', 'Hollandsche_Schouwburg_0', 'Hollandsche_Schouwburg_2'),
 42: WB(192, 240, 336),
 43: P('Westerbork_transit_camp_0'),
 44: A40(194, 206),
 46: OUD(162),
 47: P('Ad_van_Liempt_0', 'Razzia_Amsterdam_1941_1'),
 48: P('Razzia_Amsterdam_1941_2'),
 50: P('Razzia_Amsterdam_1941_0') + A40(160),
 51: WB(400, 472, 504) + Q('Westerbork_memorial_2'),
 53: P('Prinsengracht_263_0'),
 54: Q('Karl_Silberbauer_0'),
 55: P('Miep_Gies_0'),
 57: Q('Karl_Silberbauer_1'),
 59: P('Westerbork_1942_0')[:0],
 60: Q('Abraham_Puls_Amsterdam_1', 'Abraham_Puls_Amsterdam_0'),
 62: WB(56) + Q('Westerbork_punishment_barracks_0', 'Westerbork_punishment_barracks_1') + WB(968),
 63: P('Westerbork_1942_1') + WB(456, 520),
 64: P('Auschwitz_Birkenau_ramp_0', 'Auschwitz_Birkenau_ramp_2'),
 65: P('Edith_Frank_1', 'Auschwitz_Birkenau_ramp_1'),
 66: DM(960, 888) + P('Anne_Frank_grave_Bergen_Belsen_0'),
 67: P('Bergen_Belsen_1945_1') + DM(612) + Q('Bergen_Belsen_memorial_1'),
 68: DM(624) + Q('Hermann_van_Pels_1', 'Mauthausen_1945_0', 'Fritz_Pfeffer_1', 'Neuengamme_concentration_camp_2'),
 69: Q('Amersfoort_concentration_camp_0', 'Amersfoort_concentration_camp_1', 'Amersfoort_concentration_camp_2'),
 70: Q('repatriering_1945_Amsterdam_0') + P('Jan_Gies_2'),
 74: Q('Otto_Frank_1960s_0'),
 77: Q('Linz_Landestheater_1') + P('Simon_Wiesenthal_2'),
 78: Q('Simon_Wiesenthal_office_Vienna_0'),
 79: Q('Otto_Frank_1960s_1'),
 82: P('Ans_van_Dijk_0'),
 87: P('Anne_Frank_statue_Westerkerk_0'),
 90: Q('Het_Achterhuis_first_edition_1947_0', 'Het_Achterhuis_first_edition_1947_1'),
 92: Q('Diary_of_Anne_Frank_1959_film_Millie_Perkins_0', 'Diary_of_Anne_Frank_1959_film_Millie_Perkins_1', 'Anne_Frank_tree_Prinsengracht_1'),
 93: Q('Fritzi_Frank_Otto_Frank_0', 'Basel_1950s_0'),
 95: Q('Anne_Frank_Fonds_Basel_0', 'Basel_1950s_1'),
 96: Q('Anne_Frank_Huis_1957_0', 'Anne_Frank_Huis_1960_2'),
 103: Q('Beurs_van_Berlage_1'),
 104: WB(480) + Q('Salo_Muller_0', 'Westerbork_memorial_1'),
 108: WB(424, 536),
 109: Q('Miep_Gies_Jan_Gies_0'),
 110: Q('Het_Achterhuis_first_edition_1947_2') + P('Anne_Frank_statue_Westerkerk_1', 'Anne_Frank_statue_Westerkerk_2'),
 111: Q('Anne_Frank_Fonds_1') + P('Anne_Frank_grave_Bergen_Belsen_1', 'Anne_Frank_grave_Bergen_Belsen_2'),
 33: Q('Fritz_Pfeffer_0'),
 81: Q('NIOD_Herengracht_Amsterdam_1', 'NIOD_Herengracht_Amsterdam_0'),
 85: Q('Arnold_van_den_Bergh_notaris_0', 'Arnold_van_den_Bergh_notaris_1'),
 36: Q('distributiebon_1944_1'),
 71: Q('Anne_Frank_Achterhuis_kamer_1'),
 72: Q('Miep_Gies_Jan_Gies_1'),
 102: Q('repatriering_1945_Amsterdam_1', 'repatriering_1945_Amsterdam_2'),
 98: P('Otto_Frank_1'),
}
# same picture as another file, or a crowd snapshot rather than a subject photo
DUP = {'Anne_Frank_1940_school_photo_0.jpg', 'Montessori_school_Amsterdam_Niersstraat_0.jpg', 'Anne_Frank_2.jpg',
       'Simon_Wiesenthal_1.jpg', 'Nathan_Straus_Jr__2.jpg', 'Edith_Frank_2.jpg', 'Merwedeplein_Amsterdam_2.jpg',
       'Westerkerk_Amsterdam_2.jpg', 'Lippmann_Rosenthal_bank_0.jpg'}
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

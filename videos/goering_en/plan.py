"""Hand-picked, beat-by-beat visuals for "What Göring Told the Nuremberg Psychologist About the Jews".
Real film first (NARA, DVIDS, Universal, Big Picture); photos for people/events with no film.
Every film range is used once (checked). Writes beats.json, footage_plan.json, photo_overrides.json, broll.json."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/goering_en')
GAP = float(os.environ.get('GAP', '1.6'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in [p for p in ('media/photos/art.json', 'media/photos/kr.json', 'media/photos/dv.json', 'media/photos/nara.json') if os.path.exists(p)]:
    J = json.load(open(f))
    for k, v in J.items():
        for c in (v if isinstance(v, list) else [v]):
            if isinstance(c, dict) and c.get('file'): META[c['file']] = c

SRC = {f[:-4]: f[:-4] for f in os.listdir('media/footage_src') if f.endswith('.mp4')}
CROP = {}

def F(code, t, tag=None):
    if code not in SRC: return {'missing': 'FILM ' + code}
    return {'foot': [SRC[code] + '.mp4', t], 'code': code, **({'cropb': CROP[code]} if code in CROP else {}), **({'tag': tag} if tag else {})}

used_photo = set()
def P(*names, cap=None):
    for n in names:
        f = n if n.endswith('.jpg') else n + '.jpg'
        if f in used_photo or not os.path.exists('media/photos/' + f) or f not in META: continue
        used_photo.add(f)
        m = META[f]
        d = {'file': f, **{k: re.sub(r'<[^>]+>', '', str(m.get(k, ''))).split('\n')[0].strip() for k in ('title', 'page', 'license', 'artist')}}
        if cap: d['_cap'] = cap
        return d
    return {'missing': names[0]}


def Q(prefix, cap=None):
    """photo by filename prefix (art_<prefix>...)"""
    c = sorted(f for f in META if f.startswith('art_' + prefix) or f == prefix + '.jpg')
    if not c: return {'missing': prefix}
    return P(c[0], cap=cap)
PHOTO = json.load(open('photo_keys.json')) if os.path.exists('photo_keys.json') else {}
def PH(key, cap=None):
    if key not in PHOTO: return {'missing': 'PHOTO ' + key}
    return P(PHOTO[key], cap=cap)
NP = 'naziplan45'
# verified content pools (source, start, end) from contact sheets; allocator hands out non-overlapping pieces in order
POOLS = {
 'prison_night': [('R8', 601.2, 618)],
 'prison_ext': [('R8', 619, 639)],
 'statue': [('R8', 639.2, 643.7)],
  'mp_cu': [('A5913', 82, 88), ('A5913', 392, 412)],
 'pj_gate': [('A5913', 110, 122)],
 'pj_ext': [('A5913', 130, 290), ('verdict46', 6, 19)],
 'pj_people': [('A5913', 300, 318), ('A5913', 320, 326), ('A5913', 344, 380)],
 'g_np35': [('naziplan45', 3324.5, 3339.5)],
 'g_rally34': [('naziplan45', 3111, 3121)],
 'g_seated34': [('naziplan45', 2205, 2212)],
 'reichstag35': [('naziplan45', 3394, 3470)],
 'boycott33': [('naziplan45', 964, 1031), ('R6', 6, 40)],
 'industry': [('naziplan45', 3346, 3362), ('R2', 284, 295), ('naziplan45', 3742, 3760)],
 'rally_fields': [('naziplan45', 1324, 1347), ('naziplan45', 1444, 1460), ('naziplan45', 2650, 2681), ('naziplan45', 4072, 4090), ('naziplan45', 4132, 4162)],
 'crowd_faces': [('naziplan45', 4186, 4203)],
 'meeting33': [('R2', 154.5, 162)],
 'sa33': [('R2', 88, 126)],
 'kristall_fire': [('R6', 118, 131)],
 'kristall_street': [('R6', 60, 79), ('R6', 96, 108)],
 'docs': [('R6', 330, 346), ('R1', 422, 428), ('A5562', 4, 30)],
 'valuables': [('R6', 238, 258)],
 'children_camp': [('R6', 184, 199)],
 'clothes': [('R6', 200, 208)],
 'capture_car': [('loot45', 150, 176)],
 'capture_garden': [('loot45', 179, 201)],
 'capture_walk': [('loot45', 205, 215)],
 'alps_road': [('loot45', 82, 87.8)],
 'loot_art': [('loot45', 90, 127)],
 'generals': [('loot45', 130, 150)],
 'pow_camp': [('salzpw45', 160, 300)],
 'plane': [('salzpw45', 570, 580)],
 'war39': [('R3', 442, 500), ('R3', 510, 530), ('R4', 26, 40)],
 'g_dock_cu': [('A5591', 251, 271), ('A5591', 279, 283.5)],
 'g_dock_sun': [('A5844b', 54, 91), ('verdict46', 217, 230), ('A10005', 1.2, 78), ('A5871', 106, 126)],
 'g_laugh': [('nuremb45', 38, 46), ('nuremb45', 64, 71)],
 'g_r2cu': [('R2', 243, 251)],
 'interpreters': [('nuremb45', 17, 37)],
 'witness_g': [('goering46', 38, 44), ('goering46', 98, 112)],
 'witness_g7': [('R7', 83, 101)],
 'court_g46': [('goering46', 30, 37), ('goering46', 47, 97)],
 'dock_exit': [('goering46', 130, 140)],
 'screen': [('A5626', 6, 36), ('A5562', 56, 124), ('R5', 10, 42), ('R5', 86, 94), ('A5626', 76, 96)],
 'dark_court': [('A5626', 536, 636)],
 'dock_guards': [('R1', 280, 311), ('A5562', 32, 53), ('A5626', 272, 292), ('R7', 140, 160), ('R7', 184, 190), ('R7', 212, 218)],
 'defendants_cu': [('R1', 328, 378)],
 'jackson': [('A5916', 92, 178), ('R2', 190, 198)],
 'lectern': [('R1', 434, 446), ('A5562', 128, 180), ('A5562', 208, 240)],
 'judgment': [('A10005', 288, 366), ('verdict46', 110, 115), ('verdict46', 160, 176)],
 'sentencing': [('verdict46', 40, 68)],
 'dock_judgment': [('A10005', 368, 462), ('A10005', 515, 586)],
 'witness_box': [('A5870', 46, 110)],
 'dock_side': [('A5870', 112, 200)],
 'court_misc': [('R1', 196, 276), ('R2', 200, 222), ('R2', 536, 570), ('R6', 364, 440), ('R8', 8, 26), ('R8', 132, 160), ('A6006a', 170, 222)],
 'defendants_r8': [('R8', 106, 122), ('R8', 162, 174), ('R8', 40, 49)],
 'eich': [('eich61', 9, 20), ('eich61', 28, 66), ('eich61', 80, 87)],
 'auschwitz': [('ausch_ex8556', 41.5, 48), ('ausch_ex8556', 112, 120)],
 'russia41': [('BattleOfRussiaI', 1285.5, 1300), ('BattleOfRussiaI', 1378, 1390)],
 'rubble45': [('R1', 28, 56), ('R1', 100, 112)],
 'child_face': [('R1', 94, 99.5)],
 'nbg_rally': [('naziplan45', 2116, 2137), ('naziplan45', 1906, 1915)],
 'vienna38': [('R3', 48, 90)],
 'dock_front': [('A5848', 176, 204), ('A5848', 260, 296)],
 'early_party': [('naziplan45', 322.4, 341), ('naziplan45', 356.5, 371), ('naziplan45', 377, 392)],
}
def X(pool, tag=None): return {'pool': pool, **({'tag': tag} if tag else {})}

plan = {
 0: [X('prison_night', 'NUREMBERG · 15 OCTOBER 1946'), X('prison_night'), X('mp_cu')],
 1: [X('prison_ext'), X('prison_ext'), X('pj_gate')],
 2: [X('prison_ext'), PH('goering_portrait', cap=('Hermann Göring', 'Reichsmarschall, second man of the Nazi state', '1893–1946')), X('g_dock_cu')],
 3: [X('pj_ext'), X('g_np35'), X('reichstag35')],
 4: [X('g_dock_cu'), X('g_r2cu'), X('interpreters')],
 5: [X('g_dock_cu'), X('g_laugh'), X('interpreters')],
 6: [X('dock_front'), X('g_dock_sun')],
 7: [X('docs'), X('capture_car')],
 8: [X('alps_road', 'AUSTRIA · 9 MAY 1945'), X('pow_camp'), X('pow_camp')],
 9: [X('pow_camp'), X('pow_camp'), X('pow_camp')],
 10: [X('capture_car'), X('capture_car')],
 11: [X('capture_garden'), X('capture_garden'), X('capture_garden')],
 12: [X('capture_walk'), X('plane')],
 13: [PH('ashcan_group', cap=('Prisoners of "Ashcan"', 'Palace Hotel, Mondorf-les-Bains, Luxembourg', '1945')), X('pow_camp'), X('generals')],
 14: [X('generals'), X('generals'), X('pow_camp')],
 15: [PH('ashcan_2', cap=('Hermann Göring', 'after his surrender', 'May 1945')), X('pow_camp'), X('pow_camp')],
 16: [X('mp_cu'), X('pow_camp'), X('docs')],
 17: [X('early_party'), X('early_party'), X('early_party')],
 18: [X('g_dock_sun'), X('g_dock_sun'), X('dock_front')],
 19: [X('g_dock_sun'), X('court_g46'), X('g_dock_sun')],
 20: [X('pj_ext'), X('court_misc')],
 21: [X('court_misc'), X('lectern'), X('lectern')],
 22: [X('defendants_cu'), X('defendants_cu'), X('defendants_cu')],
 23: [X('nbg_rally', 'NUREMBERG · AUGUST 1945'), X('rubble45'), X('pj_ext')],
 24: [X('pj_ext'), PH('prison_cells', cap=('A defendant in his cell', 'Wilhelm Frick, Nuremberg prison', 'November 1945')), X('pj_gate')],
 25: [X('dock_judgment'), X('dock_front'), X('court_misc')],
 26: [X('pj_ext'), X('interpreters'), X('court_misc')],
 27: [X('mp_cu'), X('dock_guards'), X('court_misc')],
 28: [X('court_misc'), X('docs'), X('court_misc')],
 29: [X('g_dock_sun', 'NUREMBERG · 15 NOVEMBER 1945'), X('g_dock_sun')],
 30: [X('g_laugh'), X('dock_front')],
 31: [X('g_dock_sun'), X('dock_front'), X('g_dock_sun')],
 32: [X('g_dock_sun'), X('g_dock_sun'), X('defendants_cu')],
 33: [PH('cadet', cap=('Hermann Göring', 'as a young cadet', '')), X('nbg_rally')],
 34: [PH('cadet2'), X('g_rally34')],
 35: [X('vienna38'), X('pow_camp'), X('vienna38')],
 36: [X('reichstag35'), X('early_party'), X('court_g46')],
 37: [X('g_np35'), X('reichstag35'), X('early_party')],
 38: [X('vienna38'), X('kristall_street'), X('vienna38')],
 39: [PH('skoda', cap=('Škoda Works, Pilsen', 'where Albert Göring later worked as a manager', 'photographed c. 1921')), X('vienna38'), X('vienna38')],
 40: [X('war39'), X('war39'), X('industry')],
 41: [X('g_dock_sun'), X('dock_front'), X('dock_front')],
 42: [X('sa33', 'BERLIN · 1933'), X('sa33'), X('sa33')],
 43: [X('reichstag35', 'NUREMBERG · SEPTEMBER 1935'), X('reichstag35'), X('reichstag35')],
 44: [X('industry'), X('industry'), X('industry')],
 45: [X('boycott33'), X('boycott33'), X('boycott33'), X('boycott33')],
 46: [X('kristall_fire', 'GERMANY · 9–10 NOVEMBER 1938'), X('kristall_fire'), X('kristall_street')],
 47: [X('kristall_street'), X('kristall_street'), X('meeting33', 'BERLIN · 12 NOVEMBER 1938')],
 48: [X('docs'), X('docs'), X('docs')],
 49: [X('g_seated34'), X('reichstag35'), X('sa33')],
 50: [X('boycott33'), X('boycott33'), X('boycott33')],
 51: [PH('heydrich', cap=('Reinhard Heydrich', 'head of the Security Police and SD', '1904–1942')), X('dock_front'), X('court_misc')],
 52: [X('boycott33'), X('court_misc')],
 53: [X('valuables'), X('valuables'), X('boycott33')],
 54: [X('kristall_street'), X('boycott33'), X('boycott33')],
 55: [X('reichstag35'), X('reichstag35'), X('boycott33')],
 56: [X('docs'), X('valuables'), X('boycott33'), X('industry')],
 57: [PH('jeu_de_paume', cap=('Jeu de Paume, Paris', 'where the Nazi task force stored seized art', '1940–1944')), X('loot_art')],
 58: [X('loot_art'), X('loot_art'), X('loot_art')],
 59: [X('loot_art'), X('boycott33'), X('children_camp'), X('sa33')],
 60: [X('russia41', '31 JULY 1941'), PH('letter', cap=("Göring's order to Heydrich", 'the "final solution" letter', '31 July 1941')), X('russia41')],
 61: [PH('heydrich_2'), X('lectern'), X('court_misc')],
 62: [X('children_camp'), X('children_camp'), X('clothes')],
 63: [X('dock_front'), X('court_misc')],
 64: [X('dock_guards', 'NUREMBERG · 20 NOVEMBER 1945'), X('dock_guards'), X('dock_guards')],
 65: [X('g_dock_sun'), X('dock_guards'), X('g_dock_sun')],
 66: [X('dock_exit'), X('defendants_r8'), X('defendants_r8')],
 67: [X('dark_court', '29 NOVEMBER 1945'), X('dark_court')],
 68: [X('dark_court'), X('screen'), X('screen')],
 69: [PH('prison_cells_2', cap=('Baldur von Schirach in his cell', 'Nuremberg prison', '26 November 1945')), X('pj_ext'), X('court_misc')],
 70: [PH('goering_dock', cap=('Göring in the dock', 'Nuremberg', '1945–1946')), X('dock_front'), X('dock_guards')],
 71: [X('screen'), X('screen')],
 72: [X('witness_g', 'MARCH 1946'), X('witness_g'), X('court_g46')],
 73: [X('jackson'), X('jackson'), X('jackson')],
 74: [X('lectern'), X('jackson'), X('witness_g')],
 75: [X('witness_g7'), X('witness_g7')],
 76: [X('lectern'), PH('stalag', cap=('Stalag Luft III', 'prison camp for Allied airmen, Sagan (model)', '')), X('lectern')],
 77: [PH('hungary_ramp', cap=('Hungarian Jews arriving at Auschwitz-Birkenau', 'from the Auschwitz Album', 'May 1944')), PH('hungary_2'), X('lectern')],
 78: [X('g_dock_sun'), X('defendants_r8'), X('dock_guards')],
 79: [PH('hoss', cap=('Rudolf Höss', 'commandant of Auschwitz', '1944')), X('witness_box')],
 80: [X('auschwitz'), X('auschwitz'), X('witness_box')],
 81: [X('dock_judgment'), X('dock_side'), X('dock_side')],
 82: [X('g_dock_sun'), X('court_misc')],
 83: [X('witness_box'), X('dock_side')],
 84: [X('pj_ext'), X('g_dock_sun')],
 85: [X('g_dock_sun'), X('g_dock_sun')],
 86: [X('reichstag35'), X('reichstag35'), X('boycott33')],
 87: [X('war39'), X('war39'), X('war39')],
 88: [X('rally_fields'), X('rally_fields'), X('rally_fields')],
 89: [X('rally_fields'), X('rally_fields'), X('crowd_faces')],
 90: [X('nbg_rally'), X('rally_fields'), X('rally_fields')],
 91: [X('dock_side'), X('dock_side'), X('defendants_cu')],
 92: [X('court_misc'), X('dock_guards')],
 93: [X('g_dock_sun'), X('dock_front')],
 94: [X('g_dock_sun'), X('g_dock_sun')],
 95: [X('defendants_r8'), X('defendants_r8')],
 96: [X('defendants_cu'), X('g_dock_sun'), X('dock_side')],
 97: [PH('children', cap=('Women and children on arrival', 'Auschwitz-Birkenau', 'May 1944')), X('child_face'), X('dock_side')],
 98: [X('judgment', '30 SEPTEMBER – 1 OCTOBER 1946'), X('judgment')],
 99: [X('judgment'), X('judgment'), X('judgment')],
 100: [X('sentencing', '1 OCTOBER 1946'), X('sentencing')],
 101: [X('sentencing'), X('court_misc')],
 102: [X('dock_judgment'), X('dock_judgment'), X('g_dock_sun')],
 103: [X('dock_judgment'), X('dock_judgment'), X('court_misc')],
 104: [X('pj_ext', '15–16 OCTOBER 1946'), X('dock_guards'), X('pj_ext')],
 105: [X('pj_ext'), X('defendants_r8'), X('pj_ext')],
 106: [X('court_misc'), X('dock_guards'), X('mp_cu')],
 107: [X('dock_guards'), X('dock_guards'), X('pj_ext')],
 108: [X('pj_ext'), X('dock_judgment'), X('court_misc'), X('pj_ext')],
 109: [X('pj_ext'), X('crowd_faces'), X('defendants_cu')],
 110: [X('crowd_faces'), X('rally_fields'), X('rally_fields')],
 111: [X('dock_judgment'), X('dock_judgment'), X('court_misc')],
 112: [X('defendants_cu'), X('dock_side'), X('dock_side')],
 113: [X('dark_court'), X('dark_court')],
 114: [X('dock_judgment'), X('dock_judgment')],
 115: [X('eich', 'JERUSALEM · 1961'), X('eich'), X('eich')],
 116: [X('court_misc'), X('court_misc')],
 117: [X('court_g46'), X('dock_judgment'), X('court_g46')],
 118: [X('dock_side'), X('dock_side'), X('dock_guards')],
 119: [X('vienna38'), X('boycott33'), X('reichstag35')],
 120: [X('loot_art'), X('boycott33'), X('rally_fields'), X('industry'), X('sa33')],
 121: [X('rally_fields'), X('reichstag35'), X('rally_fields')],
 122: [X('dock_judgment'), X('dock_judgment')],
 123: [X('statue'), X('pj_ext'), X('rubble45'), X('rubble45'), X('nbg_rally')],
 124: [X('eich'), X('rubble45'), X('rubble45')],
}

# --- allocate pool pieces (beat durations known from VO) ---
_beats = {b['id']: b for b in json.load(open('beats_orig.json'))}
def _dur(i):
    f = f'audio/beats/beat_{i:03d}.mp3'
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f])) + GAP
_cur = {k: [list(r) for r in v] for k, v in POOLS.items()}
POOL_SHORT = []
for i in sorted(plan):
    items = plan[i]; seg = _dur(i) / max(1, len(items))
    for k, x in enumerate(items):
        if 'pool' not in x: continue
        rs = _cur[x['pool']]; got = None
        for r in rs:
            if r[2] - r[1] >= seg + 0.2: got = (r[0], round(r[1], 2)); r[1] += seg + 0.35; break
        if not got: POOL_SHORT.append((i, x['pool'], round(seg, 1))); items[k] = {'missing': 'POOL ' + x['pool']}; continue
        items[k] = F(got[0], got[1], x.get('tag'))
print('POOL SHORT:', POOL_SHORT)
print('POOL LEFT:', {k: round(sum(r[2] - r[1] for r in v), 1) for k, v in _cur.items()})


def adur(i):
    if not os.path.exists(f'audio/beats/beat_{i:03d}.mp3'):
        b = next(x for x in beats if x['id'] == i); return len(b['text'].split()) / 2.9 + GAP
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + GAP
fdur = {}
def filmlen(fn):
    if fn not in fdur and not os.path.exists('media/footage_src/' + fn): return 9999
    if fn not in fdur:
        try: fdur[fn] = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'media/footage_src/' + fn], stderr=subprocess.DEVNULL))
        except Exception: fdur[fn] = 9999
    return fdur[fn]

fp, ovr, br, used, missing, problems, nudged = {}, {}, {}, [], [], [], []
SD = '/nonexistent/'
SHOTS = {}
for fn in set(v + '.mp4' for v in SRC.values()):
    for nm in (fn[:-4], ''):
        if nm and os.path.exists(SD + nm + '.json'): SHOTS[fn] = json.load(open(SD + nm + '.json')); break
tot_film = tot_photo = 0.0
first180 = []
t0 = 0.0
for b in beats:
    i = b['id']; D = adur(i)
    if b['type'] in ('mapanim', 'title'):
        if t0 < 180: first180.append((i, b['type']))
        t0 += D; continue
    items = [x for x in plan.get(i, []) if 'missing' not in x]
    missing += [(i, x['missing']) for x in plan.get(i, []) if 'missing' in x]
    if not items: problems.append(('NO VISUALS', i)); t0 += D; continue
    seg = D / len(items)
    if seg < 3.0 or seg > 9.5: problems.append(('seg', i, round(seg, 1), len(items)))
    for x in items:
        if 'foot' in x:
            fn, t = x['foot']
            if t + seg > filmlen(fn) - 0.2: problems.append(('past end', i, fn, t))
            clash = lambda tt: [(j, a) for (j, f2, a, e) in used if f2 == fn and min(e, tt + seg) - max(a, tt) > 0.6]
            if clash(t):
                cands = sorted({round(e + 0.1, 2) for (j, f2, a, e) in used if f2 == fn} | {round(a - seg - 0.1, 2) for (j, f2, a, e) in used if f2 == fn})
                cands = [c for c in cands if abs(c - t) <= 7 and c >= 0 and not clash(c) and c + seg <= filmlen(fn) - 0.2]
                if cands:
                    nt = min(cands, key=lambda c: abs(c - t)); nudged.append((i, fn, t, nt)); t = nt; x['foot'][1] = t
                else:
                    problems.append(('REUSE', i, fn, t, 'with', clash(t)))
            used.append((i, fn, t, t + seg)); tot_film += seg
            if t0 < 180: first180.append((i, 'film'))
        else:
            tot_photo += seg
            if t0 < 180: first180.append((i, 'PHOTO'))
    lead, rest = items[0], items[1:]
    clean = lambda x: {k: v for k, v in x.items() if k not in ('_cap', 'code', 'tag')}
    for k in ('cap', 'orig', 'sub', 'tag', 'q'): b['params'].pop(k, None)
    if 'foot' in lead:
        b['type'] = 'foot'
        fp[str(i)] = {'src': lead['foot'][0], 't': lead['foot'][1], 'tag': lead.get('tag', '')}
        if lead.get('cropb'): fp[str(i)]['cropb'] = lead['cropb']
    else:
        b['type'] = 'photo'; ovr[str(i)] = clean(lead)
        if lead.get('_cap'): c = lead['_cap']; b['params'].update({'cap': c[0], 'orig': c[1], 'sub': c[2]})
    if rest:
        e = clean(rest[0])
        if len(rest) > 1: e['more'] = [clean(x) for x in rest[1:]]
        br[str(i)] = e
    t0 += D

json.dump(beats, open('beats.json', 'w'), ensure_ascii=False, indent=1)
json.dump(fp, open('footage_plan.json', 'w'), ensure_ascii=False, indent=1)
json.dump(ovr, open('photo_overrides.json', 'w'), ensure_ascii=False, indent=1)
json.dump(br, open('broll.json', 'w'), ensure_ascii=False, indent=1)
print('problems:'); [print(' ', p) for p in problems]
print('nudged:', nudged)
print('missing photos:', missing)
print(f'film share {tot_film / (tot_film + tot_photo):.0%}  film {tot_film:.0f}s photo {tot_photo:.0f}s')
print('first 3 min:', [x for x in first180 if x[1] == 'PHOTO'])
json.dump(used, open('/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/gr_used.json', 'w'))

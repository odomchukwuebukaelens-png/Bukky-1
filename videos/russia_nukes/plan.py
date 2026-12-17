"""Hand-picked, beat-by-beat visuals for "Why Hasn't Russia Nuked Ukraine?".
Real film first; photos only for people/events with no film. Every film range is used once (checked).
Writes beats.json, footage_plan.json, photo_overrides.json, broll.json; prints a report."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/russia_nukes')
GAP = float(os.environ.get('GAP', '1.3'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in ('media/photos/art.json',):
    J = json.load(open(f))
    for k, v in J.items():
        for c in (v if isinstance(v, list) else [v]):
            if isinstance(c, dict) and c.get('file'): META[c['file']] = c

SRC = dict(MB='kr_mobil22', F24='kr_feb24', F27='kr_feb27', XI='kr_xi23', BU='kr_burev25', KU='kr_kursk24', AL='kr_alaska25',
           OR='kr_oreshnik24', SC='kr_seccouncil24', CR='kr_crimea14', SO='kr_sco22', AN='kr_annex22', SH='kr_scholz22',
           P22='kr_parade22', P23='kr_parade23', LU='kr_lukash23', SP='kr_spief23',
           CY='ia_clinton_yeltsin94', CO='ia_clinton_ostankino94', JF='ia_jfk', CU='ia_cuba', KS='ia_khesanh', MA='ia_macarthur',
           H75='ia_hiro75', H80='ia_hiro80', XR='ia_crossroads', MM='ia_mm3', T50='ia_truman50', T51='ia_truman51',
           TU='dv_tu95', B52='dv_b52', BC='dv_b52crew', FO='dv_ford', HI1='dv_himars1', HI2='dv_himars2', M1='dv_m109',
           PO='dv_poland', UD='dv_udcg24', UB='dv_udcg_broll', AB='dv_abrams', AB2='dv_abrams2',
           IZ='voa_izium', KP='voa_kherson_prov', KV='voa_kherson_village', K1='voa_kursk1', BD='voa_budapest', BI='biden22')
CROP = {c: 0.19 for c in ('IZ', 'KP', 'KV', 'K1', 'BD')}
def F(code, t, tag=None):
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

plan = {
 # --- cold open
 0: [F('MB', 805, 'MOSCOW · 21 SEPTEMBER 2022'), F('MB', 300), F('MB', 835)],
 1: [F('BI', 30, 'WASHINGTON · 2022'), F('P22', 3330), F('IZ', 125)],
 3: [F('IZ', 3), F('TU', 10), F('UB', 10), F('MB', 100), F('P23', 1400), F('P23', 2689)],
 # --- the gun Ukraine once had
 4: [F('P22', 3350), F('P23', 2663.5), F('KP', 0, 'UKRAINE'), F('XR', 5)],
 6: [F('CY', 13, 'MOSCOW · JANUARY 1994'), F('CY', 60), F('CY', 200), F('CY', 252)],
 7: [F('CY', 172), F('CO', 600), F('BD', 27.5), F('BD', 33)],
 8: [F('BD', 128), F('TU', 40), F('KP', 13)],
 9: [P('perv_16'), P('perv_9'), P('perv_7'), P('perv_3')],
 # --- the note is tested
 10: [F('CR', 103, 'MOSCOW · 18 MARCH 2014'), F('CR', 165), F('F24', 153), F('IZ', 31)],
 11: [F('F24', 300, 'MOSCOW · 24 FEBRUARY 2022'), F('F24', 900), F('F27', 2.5, 'THE KREMLIN · 27 FEBRUARY 2022'), F('F27', 15)],
 12: [F('UB', 18), F('UD', 8), F('F27', 25), F('F27', 35)],
 13: [F('CY', 221), F('CY', 240), F('BD', 108), F('KV', 46)],
 14: [F('UD', 21), F('BI', 120), F('BI', 200), F('HI1', 10)],
 # --- the taboo
 15: [F('H75', 11, 'HIROSHIMA · 1945'), F('H80', 18), F('H75', 129), F('H80', 110)],
 16: [P('thurlow', cap=('Setsuko Thurlow', 'Hiroshima survivor', '13 years old in 1945')), F('H75', 228), F('H80', 181), F('H75', 396)],
 17: [F('H80', 261), F('H75', 460), F('H80', 395), F('H75', 642)],
 18: [F('MA', 23, 'KOREA · 1951'), F('MA', 85), F('T51', 37), F('MA', 154)],
 19: [F('JF', 100, 'WASHINGTON · 22 OCTOBER 1962'), F('CU', 3), F('CU', 50), F('JF', 400)],
 20: [F('CU', 64), P('b59'), P('arkhipov', cap=('Vasili Arkhipov', 'second-in-command, B-59', 'October 1962')), F('CU', 56)],
 21: [P('petrov', cap=('Stanislav Petrov', 'duty officer, Serpukhov-15', 'September 1983')), F('MM', 6), F('MM', 20), F('MM', 35)],
 22: [F('KS', 1118, 'KHE SANH · 1968'), F('KS', 973), F('KS', 1557), F('KS', 1336)],
 23: [F('P23', 2704.4), F('H75', 525), F('P22', 3395), F('PO', 53)],
 24: [F('P23', 2596.9), F('H80', 894), F('M1', 0)],
 25: [F('PO', 0), F('KP', 26), F('PO', 38), F('M1', 26)],
 26: [F('K1', 0), F('KV', 69), F('KV', 23), F('H80', 600)],
 27: [F('CR', 124), F('CR', 206), F('KV', 88), F('KV', 106)],
 # --- autumn 2022
 28: [F('IZ', 41, 'IZIUM · SEPTEMBER 2022'), F('IZ', 97), F('KP', 78), F('P23', 1380)],
 29: [F('MB', 400), F('MB', 600), F('P22', 2016), F('P22', 2376)],
 31: [F('AN', 756, 'THE KREMLIN · 30 SEPTEMBER 2022'), F('AN', 216), F('AN', 2430)],
 32: [P('znpp22_8'), P('znpp22_9'), P('znpp22_10'), P('znpp22_4')],
 33: [P('znpp22_1'), P('znpp22_5'), P('znpp22_3'), P('znpp22_6')],
 34: [F('UB', 27), F('FO', 12), F('TU', 65), F('UB', 36)],
 35: [F('P22', 861), F('SC', 67), F('FO', 30), F('KV', 120)],
 36: [P('burns', cap=('William Burns', 'director of the CIA', 'Ankara, 14 November 2022')), F('SC', 134), F('UD', 28), F('UB', 0)],
 37: [F('SO', 392.9, 'SAMARKAND · 16 SEPTEMBER 2022'), F('SO', 12), F('SO', 36), F('XI', 6), F('XI', 41)],
 38: [F('KP', 54, 'KHERSON · NOVEMBER 2022'), P('kherson22_6'), P('kherson22_8'), P('kherson22_1')],
 # --- the gun stays on the table
 39: [F('HI1', 29), F('HI2', 17), F('AB', 0), F('FO', 62), F('M1', 49)],
 40: [F('SH', 1020, 'MOSCOW · FEBRUARY 2022'), F('SH', 420), F('SH', 2040), F('SH', 1680)],
 41: [F('AB', 31), F('AB2', 21), F('AB', 62), F('AB2', 33)],
 42: [F('AN', 648), F('SC', 23), F('SC', 156), F('MB', 700)],
 43: [F('LU', 24, 'MOSCOW · APRIL 2023'), F('LU', 144), F('P23', 717.5), F('LU', 504)],
 44: [F('SP', 381, 'ST PETERSBURG · JUNE 2023'), F('SP', 521), F('SP', 160), F('SP', 440)],
 45: [F('PO', 14), F('AB2', 0), F('KU', 65), F('KU', 83)],
 46: [P('kursknpp_6'), P('kursknpp_5'), P('kursknpp_1'), P('kursknpp_2')],
 47: [F('KU', 0, 'MOSCOW · AUGUST 2024'), F('KU', 10), F('KU', 37), F('KU', 56)],
 48: [F('SC', 45, 'THE KREMLIN · SEPTEMBER 2024'), F('SC', 90), F('HI1', 49), F('HI1', 58)],
 49: [F('OR', 0, 'MOSCOW · 21 NOVEMBER 2024'), F('OR', 85), F('OR', 212), F('OR', 338)],
 50: [F('TU', 0), F('TU', 20), F('TU', 30), F('BC', 50)],
 51: [F('TU', 72), F('KP', 110), F('SC', 201), F('P23', 2712.2)],
 52: [F('BU', 72, 'OCTOBER 2025'), F('BU', 160), F('BU', 280), F('AL', 545)],
 53: [F('AL', 0), F('AL', 92), F('MM', 45), F('B52', 49)],
 54: [F('HI2', 43), F('IZ', 50), F('M1', 100), F('OR', 254)],
 # --- why not
 55: [F('PO', 45), F('PO', 27), F('KV', 28), F('M1', 61)],
 56: [F('XI', 103), F('XI', 240), F('SO', 180), F('SO', 132)],
 57: [P('petraeus', cap=('David Petraeus', 'retired US general', 'former CIA director')), F('FO', 72), F('FO', 95), F('FO', 111), F('FO', 123)],
 58: [F('CR', 21), F('CR', 42), F('KV', 34), F('KV', 74)],
 59: [F('MB', 200), F('P23', 2677.2), F('P22', 3360), F('MB', 500)],
 60: [F('UD', 36), F('HI1', 78), F('AB', 24), F('M1', 80)],
 61: [F('MB', 650), F('IZ', 102), F('AN', 2484), F('M1', 93), F('KV', 130)],
 62: [F('BU', 400), F('P23', 1556.8), F('BC', 9), F('BC', 36), F('KV', 0)],
 # --- the bill
 63: [F('KP', 61), F('KV', 136), F('PO', 32)],
 64: [F('CY', 290), P('silodestr'), F('UD', 51), F('SH', 2520)],
 65: [P('perv_6'), P('perv_2'), P('perv_10'), P('perv_12')],
 66: [P('witkoff_13'), P('witkoff_3'), P('witkoff_4'), P('witkoff_2')],
 67: [F('P23', 2686.8), F('MB', 750), F('P22', 3337), F('MB', 845)],
 68: [F('H75', 727), F('H80', 795), F('KV', 141.5), F('IZ', 133)],
}
def adur(i):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + GAP
fdur = {}
def filmlen(fn):
    if fn not in fdur and not os.path.exists('media/footage_src/' + fn): return 9999
    if fn not in fdur:
        fdur[fn] = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'media/footage_src/' + fn]))
    return fdur[fn]

fp, ovr, br, used, missing, problems, nudged = {}, {}, {}, [], [], [], []
SD = '/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/rulog/'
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
                sh = next((s for s in SHOTS.get(fn, []) if s[0] - 0.5 <= t < s[1]), None)
                cands = []
                if sh:
                    ends = sorted({e for (j, f2, a, e) in used if f2 == fn and sh[0] - 1 <= e <= sh[1]} | {sh[0]})
                    cands = [c for c in ends if c + seg <= sh[1] + 1.0 and not clash(c)]
                if cands:
                    nt = min(cands, key=lambda c: abs(c - t)); nudged.append((i, fn, t, round(nt, 1))); t = round(nt, 2); x['foot'][1] = t
                else:
                    problems.append(('REUSE', i, fn, t, 'with', clash(t), 'shot', sh))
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
json.dump(used, open('/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/ru_used.json', 'w'))

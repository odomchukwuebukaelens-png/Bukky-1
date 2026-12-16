"""Hand-picked, beat-by-beat visuals for "Why Germany Never Invaded the Netherlands".
Real film first; photos only for people/events with no film. Every film range is used once (checked).
Writes beats.json, footage_plan.json, photo_overrides.json, broll.json; prints a report."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/netherlands')
GAP = float(os.environ.get('GAP', '1.3'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in ('media/photos/loc.json', 'media/photos/art.json', 'media/photos/reuse.json'):
    if not os.path.exists(f): continue
    J = json.load(open(f))
    for k, v in J.items():
        for c in (v if isinstance(v, list) else [v]):
            if isinstance(c, dict) and c.get('file'): META[c['file']] = c

SRC = dict(L1='lvf1', L4='lvf4', L5='lvf5', VL='vluchtelingen18', V69='v69_17', AM19='amerongen19', AM23='amerongen23',
           WD='wedding22', K75='kaiser75', LP='legerparade20', CT='court22', A40='amsterdam40', DM='demob40', WK='waakt39',
           BR='belgref', K41='kaiser41', BN='battles14', HB='hindenburg', UB='uboat', WN='wwinews', AR='argonne', DF='dayfight',
           RP='ramparts', C253='cbs253', C595='cbs595', C378='cbs378', S1='sieg1', S2='sieg2', FD='fightdutch', GW='greatwar56',
           GF='gerwarfilm', KS='kaas23', ST='stemmen22', GR='groente21', KO='kolen23', ON='onafh13', AH='adamhaven22',
           TR='troelstra25', RH='rdamhaven25', LB='limburgia18', ZU='zuivel23', KD='koningin22', SN='snijders32', HZ='huzaren39')
CROP = {'BN': 0.25, 'RP': 0.19, 'HB': 0.19, 'UB': 0.19, 'WN': 0.19, 'AR': 0.19, 'DF': 0.19, 'S1': 0.19, 'S2': 0.19, 'FD': 0.19, 'GW': 0.19}
def F(code, t, tag=None):
    return {'foot': [SRC[code] + '.mp4', t], 'code': code, **({'cropb': CROP[code]} if code in CROP else {}), **({'tag': tag} if tag else {})}

def slug(title): return re.sub(r'[^A-Za-z0-9]+', '_', title)[:40]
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
 # --- cold open: Eijsden, November 1918
 0: [F('VL', 0.4, 'DUTCH BORDER · NOVEMBER 1918'), F('AM23', 68), F('VL', 256.3), F('RP', 655.8), F('C595', 150)],
 1: [F('GW', 457, 'BELGIUM · AUGUST 1914'), F('BN', 459), F('L1', 16, 'THE NETHERLANDS · 1914–1918')],
 3: [F('GF', 637.5), F('L5', 0.3), F('GF', 140), F('AM19', 416)],
 4: [F('L1', 2), F('BN', 618), F('BN', 720), F('GF', 96)],
 # --- the plan
 5: [F('GF', 191, 'BERLIN · 1914'), F('GW', 200), F('GF', 226), F('GW', 104)],
 6: [F('GW', 537.9), F('GF', 1039), F('GF', 1100), F('GF', 610)],
 8: [F('GW', 154), F('GF', 74), F('GW', 243)],
 9: [F('GW', 381), P('w_Helmuth_von_Moltke_the_Younger', cap=('Helmuth von Moltke', 'chief of the German General Staff', '1906–1914')), F('RH', 3), F('AH', 230)],
 10: [F('L5', 7), F('DF', 26), F('GF', 487)],
 11: [F('GW', 525.5, 'BELGIUM · AUGUST 1914'), F('GF', 415), F('GF', 1118)],
 12: [F('GW', 546.2), P('w_Erich_Ludendorff', cap=('Erich Ludendorff', 'staff officer', 'Liège, August 1914')), F('BN', 1243), F('GF', 1048), F('BN', 1258.3)],
 13: [F('DF', 234, 'FRANCE · SEPTEMBER 1914'), F('GF', 856), F('DF', 301), F('DF', 394), F('DF', 737)],
 # --- the Netherlands
 14: [F('HZ', 15.8), P('w_Wilhelmina_of_the_Netherlands', cap=('Queen Wilhelmina', 'on the throne since 1890', '33 years old in 1914')), F('ON', 13, 'THE HAGUE · 1913'), F('L4', 84), F('L1', 447)],
 15: [F('LP', 76, 'THE PEACE PALACE · THE HAGUE'), F('LP', 86.3), F('FD', 130.3), F('GW', 434)],
 16: [F('L5', 104, 'DUTCH ARMY · 1914–1918'), F('L5', 120), F('L1', 176), F('L4', 216)],
 17: [F('SN', 121, 'GENERAL C. J. SNIJDERS · 1932'), F('L4', 2), F('L4', 42), F('L4', 194)],
 18: [F('L5', 320), F('L5', 377), F('L5', 399), F('L1', 534)],
 19: [F('GF', 313, 'GERMANY · AUGUST 1914'), F('RP', 472.5), F('GF', 656), F('GF', 172)],
 20: [F('VL', 7), F('GF', 694), F('VL', 16)],
 21: [F('BN', 640, 'BELGIUM · 1914'), F('GW', 577), F('BN', 677), F('BN', 749)],
 23: [F('BN', 1394, 'ANTWERP · OCTOBER 1914'), F('BN', 1602), F('GW', 627), F('AH', 40)],
 24: [F('BN', 1634, 'ANTWERP · OCTOBER 1914'), F('BN', 1664), F('GW', 744), F('GW', 764)],
 25: [F('BR', 320), F('BR', 345), F('BR', 372), F('BR', 429)],
 26: [F('BN', 2000, 'ROOSENDAAL · 1914'), F('VL', 297), F('VL', 62), F('BR', 405)],
 27: [F('BR', 339), F('AM23', 130), F('BR', 412), F('BR', 363)],
 28: [F('BN', 1507, 'BRITISH TROOPS · BELGIUM 1914'), F('BN', 1545), F('L1', 277), F('L1', 313)],
 29: [F('GW', 386), F('WN', 18), F('RH', 46), F('KO', 150)],
 30: [F('GF', 1243, 'OCCUPIED BELGIUM'), P('w_Edith_Cavell', cap=('Edith Cavell', 'British nurse in Brussels', 'shot 12 October 1915')), F('VL', 283), F('GF', 1255), F('BN', 1316)],
 # --- the windpipe
 31: [F('RH', 207, 'ROTTERDAM'), F('RH', 243), F('KO', 3), F('KO', 26), F('KO', 43)],
 32: [F('KS', 6, 'ALKMAAR CHEESE MARKET'), F('KS', 26), F('ZU', 231), F('KS', 66), F('KS', 116)],
 33: [F('C253', 174.3), F('GF', 278), F('C595', 125), F('ZU', 286)],
 34: [F('AM19', 300), F('AH', 150), F('GR', 72), F('VL', 85)],
 35: [F('KO', 76), F('KO', 284), F('KO', 380), F('KO', 449), F('KO', 344)],
 36: [P('w_Wire_of_Death', cap=('The Wire of Death', 'Belgian–Dutch border', '1915–1918')), F('BN', 824), F('VL', 30)],
 37: [F('VL', 266), F('VL', 45), F('VL', 274), F('VL', 289)],
 38: [P('w_SS_Tubantia', cap=('The Tubantia', 'Dutch liner', 'torpedoed 16 March 1916')), F('LB', 60), F('UB', 410), F('UB', 424)],
 39: [F('UB', 235, 'NORTH SEA · 1917'), F('UB', 247), F('UB', 269), F('UB', 535)],
 40: [F('V69', 13, 'IJMUIDEN · JANUARY 1917'), F('V69', 31), F('V69', 49), F('V69', 61)],
 41: [F('GF', 1376), F('BN', 1716), F('AR', 318.5), F('L1', 370)],
 42: [F('L1', 382), F('L1', 416), F('L1', 480), F('L1', 489)],
 43: [F('L1', 196), F('L1', 216), F('L5', 210), F('L5', 271)],
 44: [F('GW', 653), F('WN', 142), F('AR', 255), F('LP', 33)],
 45: [F('CT', 6.2, 'THE HAGUE'), F('BN', 946), F('BN', 1957), F('LP', 10)],
 46: [P('w_Mata_Hari', cap=('Mata Hari', 'Margaretha Zelle, from Leeuwarden', 'shot at Vincennes, October 1917')), F('LP', 319), F('GF', 130), F('LP', 160)],
 47: [F('ST', 42), F('C253', 500), F('ST', 151), F('L4', 564), F('ST', 2)],
 48: [F('ST', 108, 'THE NETHERLANDS · 1922'), F('ST', 87), F('ST', 76), F('ST', 32)],
 49: [F('RH', 522), F('RH', 488), F('C253', 102), F('C253', 108)],
 50: [F('DF', 51), F('DF', 146), F('AH', 300), F('GF', 812)],
 51: [F('L4', 249), F('L4', 272), F('L4', 295), F('L4', 345)],
 52: [F('HB', 24), F('DF', 426), F('DF', 513), F('DF', 642), F('DF', 768)],
 # --- the end of the war
 53: [F('S1', 248, 'GERMANY · NOVEMBER 1918'), F('C595', 356), F('C595', 141), F('GF', 1100.5)],
 54: [F('C378', 10), F('C378', 197), F('C378', 242)],
 55: [F('C595', 313), P('w_Pieter_Jelles_Troelstra', cap=('Pieter Jelles Troelstra', 'socialist leader', 'November 1918')), F('TR', 1.2), F('HZ', 37), F('TR', 9)],
 56: [F('VL', 238), F('VL', 246), F('AM19', 165, 'AMERONGEN'), F('AM23', 113), F('AM23', 163.2)],
 57: [F('AM19', 449), F('AM23', 136), F('AM19', 326), F('AM19', 430)],
 58: [F('K75', 2, 'DOORN'), F('AM23', 100), F('AM19', 636), F('K75', 55)],
 59: [F('WD', 1, 'DOORN · NOVEMBER 1922'), F('WD', 23), F('WD', 50)],
 60: [F('K75', 12, 'DOORN · JANUARY 1934'), F('S1', 1248), F('K75', 41), F('K75', 62)],
 61: [F('C378', 30), F('FD', 204), F('C378', 160), F('C378', 282)],
 62: [F('CT', 9, 'THE HAGUE · FEBRUARY 1922'), F('CT', 37), F('CT', 80), F('CT', 107)],
 # --- the bill
 63: [F('UB', 440), F('L5', 425), F('BN', 2017), F('LP', 112), F('BN', 1062)],
 64: [F('RH', 546), F('AH', 400), F('ZU', 60), F('KO', 300)],
 65: [F('LP', 565), F('LP', 340), F('WK', 15, 'THE NETHERLANDS · 1939'), F('WK', 22)],
 66: [F('WK', 45), F('WK', 62), F('WK', 75), F('WK', 90), F('S1', 1263)],
 68: [F('FD', 300, 'THE NETHERLANDS · 10 MAY 1940'), F('FD', 368), F('S2', 48), F('S2', 373), F('S2', 413)],
 69: [F('A40', 42, 'AMSTERDAM · MAY 1940'), F('A40', 67), F('A40', 106), F('A40', 195)],
 70: [F('K41', 1, 'DOORN · JUNE 1941'), F('K41', 98), F('K41', 118), F('K41', 139)],
 71: [F('L1', 593), F('L4', 86), F('L5', 438), F('L4', 130)],
 72: [F('L5', 538.5), F('L4', 512), F('L1', 509), F('L4', 444)],
 73: [F('S2', 361), F('S2', 456), F('FD', 352), F('S2', 381)],
}
def adur(i):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + GAP
fdur = {}
def filmlen(fn):
    if fn not in fdur:
        fdur[fn] = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'media/footage_src/' + fn]))
    return fdur[fn]

fp, ovr, br, used, missing, problems, nudged = {}, {}, {}, [], [], [], []
SD = '/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/nls/log/'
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
json.dump(used, open('/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/nl_used.json', 'w'))

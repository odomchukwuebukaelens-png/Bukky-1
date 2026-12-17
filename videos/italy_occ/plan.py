"""Hand-picked, beat-by-beat visuals for "Why Italy escaped Germany's fate".
Real film first; photos only for people/events with no film. Every film range is used once (checked).
Writes beats.json, footage_plan.json, photo_overrides.json, broll.json; prints a report."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/italy_occ')
GAP = float(os.environ.get('GAP', '1.3'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in ('media/photos/art.json',):
    J = json.load(open(f))
    for k, v in J.items():
        for c in (v if isinstance(v, list) else [v]):
            if isinstance(c, dict) and c.get('file'): META[c['file']] = c

SRC = dict(BE='berlin45', MA='macarthur45', RF='ref46', EX='excel43', SI='sicily43', LC='licata43', NJ='news43jul',
           A98='adc9598', A99='adc9599', A00='adc9600', A03='adc9603', A04='adc9604', NP='adc10391', RM='adc1552',
           ML='adc4462', BO='adc4086', TL='adc5325', CA='adc6484', VE='adc1726', NB='naplesbread43', FR='fightrome44',
           LR='librome44', SP='sanpietro45', MI='milan45', MD='milandemo45', PO='pope44', ET='ethiopia36b', MU='executed45',
           F3='fdr43', F4='fdr44', LG='laguardia45', RC='romecap44', RFL='romeflag44', UN='unrra46', DD='ddt',
           YB='yearsbetween', MM='marshall_men', QB='quebec44', EL='ellis48', DW0='dw680', DW1='dw681', B4='big4_46',
           BY='byrnes46', P36='adc4336', P37='adc4337', CE='adc1390', IT='adc10335', CL='adc1765', CH='adc2196',
           MS='adc4316', FL='adc2310', TS='adc6000', EXI='adc4346', BN='adc4513', FG='adc1329', PR='adc4394',
           ER='exodusrome44', SF='sfpicnic', TU='tunisia44', TV='adc9164')
CROP = {'EX': 0.12, 'NB': 0.2, 'FR': 0.12, 'PO': 0.15, 'LC': 0.15, 'DD': 0.12, 'YB': 0.12, 'MM': 0.12, 'QB': 0.12, 'MA': 0.12}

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
 0: [F('BE', 8, 'BERLIN · 5 JUNE 1945'), F('BE', 25), F('MA', 30)],
 1: [F('RF', 92, 'ITALY · 2 JUNE 1946'), F('RF', 123), F('RF', 114)],
 3: [F('A98', 20, 'THE USUAL ANSWER'), F('A98', 112), F('CA', 167), F('A98', 50)],
 # --- the switch
 4: [F('SI', 61, 'SICILY · JULY 1943'), F('SI', 252), F('LC', 95)],
 5: [F('A98', 30, 'ALLIED MILITARY GOVERNMENT'), F('A99', 352), F('A98', 572), F('SI', 345), F('NJ', 330)],
 6: [F('LC', 110, 'CHARLES POLETTI'), F('SI', 358), F('LC', 138)],
 7: [F('EX', 30, 'ROME · 25 JULY 1943'), F('EX', 44), F('EX', 59)],
 8: [F('LR', 105, 'CASSIBILE · 3 SEPTEMBER 1943'), F('SI', 47), F('LR', 113)],
 9: [F('F3', 20, '8 SEPTEMBER 1943'), F('LR', 127), F('LR', 150)],
 10: [F('P37', 336, 'ALL GO HOME'), F('P37', 72), F('P36', 330), F('P37', 192)],
 11: [F('DW0', 893, 'SEPTEMBER 1943'), F('DW0', 971), F('DW0', 1019)],
 12: [P('guareschi', cap=('Giovannino Guareschi', 'officer and cartoonist', 'interned 1943–1945')), F('P37', 286), F('TU', 4357), F('P36', 420)],
 13: [F('DW1', 1240, 'THE SALÒ REPUBLIC'), F('DW1', 1252), F('MU', 16)],
 15: [P('badoglio', cap=('Pietro Badoglio', 'Marshal of Italy', 'head of government 1943–1944')), F('EX', 345), F('EX', 358), F('EX', 370)],
 16: [F('A00', 460, 'BRINDISI · 13 OCTOBER 1943'), F('A99', 120), F('LR', 215), F('FR', 180)],
 17: [F('A98', 40, 'THE ALLIED CONTROL COMMISSION'), F('A99', 150), F('A00', 500)],
 # --- Naples
 18: [F('NB', 144, 'NAPLES · SEPTEMBER 1943'), F('CL', 307), F('NB', 180)],
 19: [P('capuozzo', cap=('Gennaro Capuozzo', 'aged eleven', 'killed 29 September 1943')), P('quattro_giornate'), F('LR', 345, 'NAPLES · 1 OCTOBER 1943')],
 20: [F('CL', 353, 'NAPLES · 1944'), F('NP', 174), F('NB', 222), F('NB', 234)],
 21: [P('amlira100'), P('amlira1000'), F('NB', 255), F('LR', 388)],
 22: [F('RFL', 125, 'THE SHOESHINE BOYS'), F('SP', 1712), F('RFL', 145)],
 23: [F('DD', 1188, 'NAPLES · WINTER 1943–1944'), F('DD', 1263), F('DD', 1286), F('DD', 1300)],
 24: [F('VE', 30, 'VESUVIUS · MARCH 1944'), F('VE', 260), F('VE', 90)],
 25: [F('FR', 136, 'MONTE LUNGO · DECEMBER 1943'), F('SP', 927), F('FR', 190), F('SP', 1122)],
 26: [F('ER', 80, 'SOUTHERN ITALY · 1944'), F('ER', 100), F('SI', 352), F('PO', 379)],
 27: [P('togliatti', cap=('Palmiro Togliatti', 'leader of the Italian Communist Party', 'back from exile, March 1944')), F('EXI', 16), F('EXI', 40), F('EXI', 168)],
 # --- America
 28: [F('SF', 16, 'SAN FRANCISCO · 1942'), F('SF', 110), F('SF', 155)],
 29: [P('dimaggio', cap=('Joe DiMaggio', 'New York Yankees', 'son of a San Francisco fisherman')), F('EL', 260), F('EL', 530)],
 30: [P('pinza', cap=('Ezio Pinza', 'bass, Metropolitan Opera', 'held on Ellis Island, 1942')), F('EL', 20), F('EL', 100)],
 31: [F('SF', 47, 'COLUMBUS DAY · 1942'), F('SF', 192), F('SF', 284), F('EL', 330)],
 32: [F('LG', 190, 'FIORELLO LA GUARDIA'), F('LG', 250), F('LG', 330)],
 33: [F('F4', 19, 'ROOSEVELT · 1944'), F('F3', 120), F('EL', 362)],
 34: [F('QB', 422, 'HYDE PARK · SEPTEMBER 1944'), F('QB', 300), F('QB', 442)],
 35: [F('TU', 4250, 'PRISONERS WHO CHANGED SIDES'), F('EL', 140), F('EL', 160), F('EL', 70)],
 36: [F('CH', 90, 'WINSTON CHURCHILL'), F('CH', 225), F('CH', 352), F('CH', 575)],
 # --- Rome and the Resistance
 37: [F('RC', 10, 'ROME · MARCH 1944'), F('RC', 22), F('ER', 160), F('ER', 185)],
 38: [F('LR', 55, 'ROME · 4 JUNE 1944'), F('FG', 140), F('EXI', 365), F('BN', 171)],
 39: [F('P36', 290, 'NORTHERN ITALY · 1944'), F('BO', 360), F('BO', 371), F('A99', 640)],
 40: [P('anselmi', cap=('Tina Anselmi', 'partisan courier', 'aged seventeen in 1944')), F('BO', 383), F('BO', 393), F('MD', 133)],
 41: [F('A03', 112, 'THE COURIERS'), F('SP', 1624), F('A03', 128)],
 42: [F('FR', 49, 'THE PRICE OF RESISTANCE'), F('MS', 97), F('SP', 1605), F('SP', 1705)],
 43: [F('FL', 20, 'FLORENCE · AUGUST 1944'), F('FL', 300), F('FL', 351), F('FL', 100)],
 44: [F('NJ', 345, 'SUPPLIES FROM THE SKY'), F('NJ', 402), F('BO', 403), F('BO', 412)],
 45: [F('PR', 30, 'SPRING 1945'), F('PR', 425), F('MI', 240)],
 46: [F('MS', 253, 'GENOA · 25 APRIL 1945'), F('MS', 350), F('MI', 84), F('MI', 160)],
 47: [F('MS', 406, 'MILAN · APRIL 1945'), F('MS', 425), F('ML', 20)],
 48: [F('MI', 351, 'MILAN · MAY 1945'), F('MI', 470), F('MD', 86), F('MI', 582)],
 49: [P('muss_milan45', cap=('Benito Mussolini', 'Milan, 25 April 1945', 'his last photograph')), F('MU', 8), F('MU', 23), F('MI', 330)],
 50: [F('BO', 433, 'ALLIED MILITARY GOVERNMENT · 1945'), F('P37', 669), F('P37', 682), F('ML', 60)],
 51: [F('TS', 288, 'TRIESTE · MAY 1945'), F('TS', 300), F('TS', 446), F('TS', 50)],
 52: [F('CA', 255, '31 DECEMBER 1945'), F('CA', 40), F('YB', 850)],
 # --- the vote
 53: [F('RF', 153, '2 JUNE 1946'), F('RF', 161), F('RF', 100)],
 54: [F('A04', 190, 'THE REFERENDUM'), F('A04', 260), F('A00', 220), F('A00', 280)],
 55: [P('degasperi', cap=('Alcide De Gasperi', 'Prime Minister of Italy', '1945–1953')), F('A00', 30), F('A00', 100), F('A00', 160)],
 56: [F('MD', 30, 'THE NEW FEAR'), F('MD', 55), F('MD', 166), F('A04', 303)],
 57: [F('A03', 15, 'ITALY · 1946'), F('CE', 120), F('CE', 341)],
 58: [F('LG', 400, 'UNRRA · 1946'), F('UN', 9), F('UN', 30), F('SP', 1806)],
 59: [F('YB', 870, 'THE OTHER PATH'), F('YB', 610), F('YB', 1090), F('CA', 150)],
 60: [F('B4', 11, 'PARIS · 10 AUGUST 1946'), F('B4', 32), F('B4', 45), F('BY', 37), F('BY', 50)],
 61: [F('TV', 35, 'WASHINGTON'), F('TV', 160), F('TV', 250), F('EL', 300)],
 62: [F('A00', 453, '10 FEBRUARY 1947'), F('ET', 30), F('ET', 60), F('NP', 483)],
 63: [P('pola_leave'), P('esule'), F('P36', 340, 'POLA · 1947'), F('P36', 360)],
 64: [F('P36', 450, 'THE EXILES'), F('P37', 100), F('CE', 100), F('CE', 280)],
 65: [F('TL', 16, 'DECEMBER 1947'), F('TL', 50), F('TL', 112), F('TL', 150)],
 # --- the money and the election
 66: [F('MM', 90, 'THE MARSHALL PLAN'), F('MM', 400), F('YB', 1270), F('MM', 1040)],
 67: [F('EL', 405, 'THE FRIENDSHIP TRAIN'), F('UN', 18), F('UN', 42), F('EL', 180)],
 68: [F('MD', 100, 'ITALY · APRIL 1948'), F('A04', 220), F('SF', 300), F('SF', 320)],
 69: [F('SF', 266, 'LETTERS TO ITALY'), F('SF', 175), F('SF', 225)],
 70: [F('SF', 407, 'FROM THE PULPIT'), F('SF', 430), F('LG', 220)],
 71: [P('guareschi_candido', cap=('Giovannino Guareschi', 'editor of Candido', '1948')), F('A04', 320), F('MD', 45)],
 72: [F('RF', 140, '18 APRIL 1948'), F('A00', 300), F('FG', 60), F('IT', 45)],
 # --- the answer and the unpaid bill
 73: [F('MU', 40, 'THE AMNESTY'), F('A98', 80), F('A99', 185), F('A00', 540), F('A04', 450)],
 74: [F('ET', 130, 'ETHIOPIA · 1935–1936'), F('ET', 157), F('ET', 92), P('graziani', cap=('Rodolfo Graziani', 'Marshal of Italy', 'wanted by Ethiopia for war crimes'))],
 75: [F('CE', 300, 'YUGOSLAVIA · 1941–1943'), F('CE', 320), F('CE', 520), F('CE', 560)],
 76: [P('palazzo_cesi'), F('A99', 130), F('A99', 165), F('SP', 1875), F('A00', 480)],
 77: [F('IT', 408, 'THE ITALIAN MIRACLE'), F('IT', 381), F('IT', 487), F('IT', 16)],
 78: [F('P36', 380, 'EVERY WAR SENDS A BILL'), F('SP', 1880), F('CE', 505), F('SP', 1644)],
}

def adur(i):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + GAP
fdur = {}
def filmlen(fn):
    if fn not in fdur and not os.path.exists('media/footage_src/' + fn): return 9999
    if fn not in fdur:
        try: fdur[fn] = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'media/footage_src/' + fn], stderr=subprocess.DEVNULL))
        except Exception: fdur[fn] = 9999
    return fdur[fn]

fp, ovr, br, used, missing, problems, nudged = {}, {}, {}, [], [], [], []
SD = '/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/iolog/'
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
json.dump(used, open('/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/io_used.json', 'w'))

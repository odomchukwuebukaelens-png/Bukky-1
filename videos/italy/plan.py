"""Hand-picked, beat-by-beat visuals for "The Real Reason Italy Switched Sides".
Real film first; photos only for people/events with no film. Every film range is used once (checked).
Writes beats.json, footage_plan.json, photo_overrides.json, broll.json; prints a report."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/italy')
GAP = float(os.environ.get('GAP', '1.3'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in ('media/photos/loc.json', 'media/photos/art.json', 'media/photos/reuse.json'):
    if not os.path.exists(f): continue
    J = json.load(open(f))
    for k, v in J.items():
        for c in (v if isinstance(v, list) else [v]):
            if isinstance(c, dict) and c.get('file'): META[c['file']] = c

SRC = dict(EX='excel43', L40='luce340', IF='italyfascism', CR='crowd35', EXE='executed45', ET='ethiopia36', ET2='ethiopia36b',
           RC='rome_castle', NB='naplesbread43', FR='fightrome44', DC='declare40', NJ='news43jul', D80='dw680', D81='dw681',
           D79='dw679', HI='hitleritaly38', TU='tunisia44', D11='dw511', MD='mussde37', PR='prelude42', GR='greek41', L36='luce336',
           D47='dw547', L38='luce338', L66='luce366', MI='milan45', MDM='milandemo45', EXR='exodusrome44', PO='pope44', D75='dw675',
           AD='adana43', BK='balkan41', BR2='BattleOfRussiaII', SI='sicily43', LR='librome44', SP='sanpietro45', DV='divide43', NS='nazistrike43')
CROP = {'EX': 0.12, 'RC': 0.12, 'GR': 0.12, 'FR': 0.12, 'DC': 0.15, 'NB': 0.2, 'PO': 0.15}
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
 # --- cold open: the Grand Council
 0: [F('RC', 355, 'ROME · 24 JULY 1943'), F('PR', 841), F('L38', 27), F('RC', 411)],
 1: [F('IF', 366), F('MD', 1090), F('L38', 91.5)],
 2: [F('MD', 61), F('ET2', 5), F('CR', 0.2)],
 3: [F('EX', 26, 'ITALY · 25 JULY 1943'), F('MD', 44.5), F('HI', 36)],
 # --- the usual answer; the King and the Duce
 5: [F('L66', 52), F('RC', 228), F('ET2', 26), F('IF', 196)],
 6: [F('PR', 835.3, 'TURIN · 1920s'), F('PR', 709.3), F('RC', 214.5), F('PR', 1809.5)],
 7: [F('ET2', 111, 'ETHIOPIA · 1935'), F('ET2', 158), F('ET2', 93), F('ET', 140), F('PR', 702.5)],
 8: [F('PR', 2167), F('MD', 7, 'GERMANY · SEPTEMBER 1937'), F('HI', 26, 'ITALY · MAY 1938'), F('HI', 46)],
 9: [F('MD', 392), P('w_Galeazzo_Ciano', cap=('Galeazzo Ciano', 'foreign minister', "Mussolini's son-in-law")), F('MD', 1022), F('GR', 40)],
 10: [F('NS', 1735.3, 'POLAND · 1 SEPTEMBER 1939'), F('NS', 2086), F('NS', 2105)],
 11: [F('D11', 470, 'FRANCE · MAY–JUNE 1940'), F('D11', 577.3), F('D11', 637)],
 12: [F('DC', 96, 'ROME · 10 JUNE 1940'), F('DC', 123), F('DC', 175)],
 13: [F('DV', 3012.2), F('DV', 3018.6), P('w_Italian_invasion_of_France', cap=('The Alps', 'Italian troops', 'June 1940'))],
 # --- parallel war: Greece, Taranto, the desert
 15: [F('GR', 196, 'GREECE · OCTOBER 1940'), P('w_Ioannis_Metaxas', cap=('Ioannis Metaxas', 'dictator of Greece', '"Then it is war"')), F('GR', 207), F('GR', 234), F('GR', 248)],
 16: [P('w_Battle_of_Taranto', cap=('Taranto', '11–12 November 1940', 'the Italian fleet at anchor')), F('GR', 125.5), F('GR', 138.5), F('GR', 172)],
 17: [F('GR', 421, 'EGYPT AND LIBYA · DECEMBER 1940'), F('GR', 504.2), F('GR', 509), F('GR', 707), F('GR', 723)],
 18: [F('D47', 871, 'LIBYA · 1941'), F('BK', 154, 'GREECE · APRIL 1941'), F('BK', 267), F('GR', 351.5), F('GR', 360)],
 19: [F('L38', 132, 'RUSSIA · 1942'), F('L38', 176), F('L66', 219), F('L40', 405), F('L38', 375)],
 20: [F('BR2', 2266, 'THE DON · DECEMBER 1942'), F('BR2', 2322), F('BR2', 2635), F('BR2', 2670)],
 21: [F('L36', 128), F('L36', 386), F('TU', 4256, 'TUNISIA · MAY 1943'), F('TU', 4276), F('TU', 4357)],
 # --- the home front
 22: [F('NJ', 443.3), F('NB', 150), F('NB', 175), F('L66', 74)],
 23: [P('w_Fiat_Mirafiori', cap=('Fiat Mirafiori', 'Turin', 'strike of March 1943')), F('IF', 486.5), F('L66', 67)],
 24: [F('ET2', 16), F('RC', 301), F('L40', 42, 'KLESSHEIM · APRIL 1943'), F('L40', 92)],
 25: [F('AD', 449.5), F('NJ', 515), F('AD', 500.3), F('NJ', 530)],
 26: [F('SI', 62, 'SICILY · 10 JULY 1943'), F('SI', 159), F('SI', 343), F('SI', 355)],
 28: [F('L40', 73.5), F('D79', 403), F('L40', 104), F('L40', 118)],
 29: [F('NJ', 411, 'ROME · 19 JULY 1943'), F('NJ', 476), F('NJ', 489), P('w_Bombing_of_Rome_in_World_War_II', cap=('San Lorenzo', 'Rome', '19 July 1943'))],
 # --- the two conspiracies; the night of 24 July
 30: [P('w_Dino_Grandi', cap=('Dino Grandi', 'president of the Chamber', 'former ambassador in London')), F('DC', 37), F('RC', 380), F('RC', 398.3)],
 31: [P('w_Victor_Emmanuel_III_of_Italy', cap=('Victor Emmanuel III', 'King of Italy', 'aged 73 in 1943')), P('w_Vittorio_Ambrosio', cap=('Vittorio Ambrosio', 'chief of the general staff', '1943')), F('RC', 36), F('RC', 50)],
 32: [F('RC', 416.6), F('EXE', 7), F('MD', 1105)],
 33: [P('w_Benito_Mussolini', cap=('Benito Mussolini', 'arrested 25 July 1943', 'Villa Savoia, Rome')), F('EXE', 23.3), F('GR', 164.3)],
 34: [F('EX', 44, 'ITALY · 25–26 JULY 1943'), F('EX', 52.5), F('EX', 60.8)],
 35: [P('w_Pietro_Badoglio', cap=('Pietro Badoglio', 'Marshal of Italy', 'head of government from 25 July 1943')), F('ET2', 118), F('D80', 843), F('D80', 855)],
 36: [F('D80', 909, 'BRENNER PASS · AUGUST 1943'), F('D80', 924), F('D80', 935.3), F('D80', 1020)],
 37: [P('w_Giuseppe_Castellano', cap=('Giuseppe Castellano', 'brigadier general', 'sent to Lisbon, August 1943')), F('LR', 114), P('w_Walter_Bedell_Smith', cap=('Walter Bedell Smith', "Eisenhower's chief of staff", '1943')), F('SI', 47)],
 38: [P('w_Armistice_of_Cassibile', cap=('Cassibile', 'Sicily', '3 September 1943')), F('LR', 106), F('EX', 83, 'STRAIT OF MESSINA · 3 SEPTEMBER 1943'), F('D79', 762), F('EX', 106)],
 39: [F('EX', 175, '8 SEPTEMBER 1943'), F('LR', 213), F('EX', 190), F('LR', 220.2)],
 40: [F('ET2', 40), F('L36', 469), F('GR', 694.3), F('ET2', 60)],
 # --- the collapse
 42: [P('w_Battle_of_Porta_San_Paolo', cap=('Porta San Paolo', 'Rome', '10 September 1943')), F('D81', 1106), F('D81', 972), F('D81', 915)],
 43: [F('D80', 894), F('D81', 830), F('D80', 876), F('D80', 954)],
 44: [F('LR', 401.5), F('LR', 409.5), F('D80', 985)],
 45: [P('w_Italian_military_internees', cap=('Italian military internees', 'Germany', '1943–1945')), F('GR', 267), F('IF', 467), F('GR', 760)],
 46: [P('w_Massacre_of_the_Acqui_Division', cap=('Cephalonia', 'Greek island in the Ionian Sea', 'held by the Acqui Division in 1943')), F('D75', 478), F('D81', 1130)],
 47: [F('EX', 358), P('w_Italian_battleship_Roma_1940_', 'w_Italian_battleship_Roma_(1940)', cap=('The battleship Roma', 'sunk 9 September 1943', 'more than 1,250 dead')), F('NB', 8), F('D79', 1174)],
 48: [F('D81', 1236, 'GRAN SASSO · 12 SEPTEMBER 1943'), F('D81', 1252), P('w_Otto_Skorzeny', cap=('Otto Skorzeny', 'SS officer', 'Gran Sasso raid')), F('D81', 1284), F('D81', 1316)],
 49: [F('D81', 1364), F('D81', 1372), F('D81', 1404), F('D81', 1464)],
 50: [F('LR', 128), F('EX', 366), F('D80', 836.5), F('EX', 377)],
 51: [F('EXE', 39.5, 'VERONA · JANUARY 1944'), P('w_Edda_Mussolini', cap=('Edda Ciano', "Mussolini's daughter", "Ciano's wife")), F('EXE', 45.5)],
 # --- twenty months
 53: [F('NB', 146, 'NAPLES · OCTOBER 1943'), F('LR', 351), F('NB', 219), F('NB', 236)],
 54: [F('SP', 928, 'SAN PIETRO · DECEMBER 1943'), F('SP', 1606), F('SP', 1617)],
 55: [F('FR', 27, 'ANZIO · JANUARY 1944'), F('FR', 39.3), F('FR', 266, 'MONTE CASSINO · FEBRUARY 1944'), F('FR', 280), F('LR', 921)],
 56: [F('D81', 896), F('D81', 936), P('w_Ardeatine_massacre', cap=('The Ardeatine Caves', 'Rome', '24 March 1944')), F('RC', 154)],
 57: [P('w_Italian_resistance_movement', cap=('Italian partisans', 'northern Italy', '1944')), F('MI', 199), F('MI', 239), F('MI', 53)],
 58: [F('LR', 1125, 'ROME · 4 JUNE 1944'), F('LR', 1134), F('LR', 50), F('PO', 212, 'ST PETER\'S · 5 JUNE 1944'), P('w_Umberto_II_of_Italy', cap=('Umberto', 'Crown Prince', 'lieutenant general of the realm'))],
 59: [F('MI', 154, 'MILAN · 1945'), F('MI', 314), F('MI', 471), F('MI', 581)],
 60: [F('EXE', 16), F('MDM', 281, 'LAKE COMO'), P('w_Clara_Petacci', cap=('Clara Petacci', "Mussolini's companion", 'shot with him, 28 April 1945')), F('MI', 528)],
 61: [P('w_1946_Italian_institutional_referendum', cap=('2 June 1946', 'the referendum', 'monarchy or republic')), F('MDM', 85), F('MDM', 163), F('MDM', 132)],
 62: [P('w_Paris_Peace_Treaties_1947', 'w_Paris_Peace_Treaties_1947_', cap=('Paris', 'the peace treaty', '10 February 1947')), F('ET', 29), F('GR', 83), F('ET2', 81)],
 63: [F('NB', 122), F('LR', 418), F('LR', 664), F('SP', 1876)],
 64: [F('DC', 159), F('MD', 119.5), F('HI', 56), F('ET2', 173.5)],
 65: [F('SP', 1650), F('BR2', 2664), F('GR', 731), F('SP', 1711)],
 66: [F('MDM', 56), F('MDM', 103), F('MDM', 174), F('MI', 615)],
 67: [F('SP', 1732), F('SP', 1840), F('SP', 1887)],
}
def adur(i):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + GAP
fdur = {}
def filmlen(fn):
    if fn not in fdur:
        fdur[fn] = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'media/footage_src/' + fn]))
    return fdur[fn]

fp, ovr, br, used, missing, problems, nudged = {}, {}, {}, [], [], [], []
SD = '/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/its/'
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
json.dump(used, open('/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/it_used.json', 'w'))

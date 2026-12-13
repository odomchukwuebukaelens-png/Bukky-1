"""Hand-picked, beat-by-beat visuals for "Why Hitler Never Invaded Sweden".
Real film first; photos only for people/events with no film. Every film range is used once (checked).
Writes beats.json, footage_plan.json, photo_overrides.json, broll.json; prints a report."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/sweden')
GAP = float(os.environ.get('GAP', '1.3'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in ('media/photos/loc.json', 'media/photos/art.json', 'media/photos/reuse.json', 'media/photos/euro.json'):
    if not os.path.exists(f): continue
    J = json.load(open(f))
    for k, v in J.items():
        for c in (v if isinstance(v, list) else [v]):
            if isinstance(c, dict) and c.get('file'): META[c['file']] = c

SRC = dict(U2='ufa502', U8='ufa508', FI='finland40', SE='sweden_eastman', OR='orerail1911', LA='lappland1922', PA='peralbin44',
           S41='sweden41', S45='sweden45', NF='norwayfree45', QU='quisling45', NT='newsthrills40', TR='trifle', DV='divide43',
           DK='denmark44', NS='nazistrike43', W39='war39', WW='worldwar42', BR2='BattleOfRussiaII', BA='barbarossa41',
           UB='uboat45', MG='merkersG', GB='goteborg42', KS='kiruna_school', V2='v2test', IS='israel48', FV='folketsvarn40',
           FO='forsvar36', BU='budapest30', AU='ausch8556', HK='haakon45', KA='kampf40', SW='schweinfurt')
CROP = {'KA': 0.24, 'FI': 0.15, 'SE': 0.15, 'NT': 0.15, 'TR': 0.15, 'IS': 0.12, 'BU': 0.12}
def F(code, t, tag=None):
    return {'foot': [SRC[code] + '.mp4', t], 'code': code, **({'cropb': CROP[code]} if code in CROP else {}), **({'tag': tag} if tag else {})}

def slug(title): return re.sub(r'[^A-Za-z0-9]+', '_', title)[:40]
used_photo = set()
def P(*names, cap=None):
    """first existing, unused photo among names."""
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
 # --- cold open: Weserübung, Stockholm, the question
 0: [F('U2', 675, 'NORWAY · 9 APRIL 1940'), F('U2', 342), F('U2', 88), F('U2', 728), F('U2', 927)],
 1: [F('FV', 847, 'STOCKHOLM · 9 APRIL 1940'), F('SE', 442), F('U2', 1046.5), F('SE', 454), F('DV', 274)],
 2: [F('LA', 100), F('NS', 625), F('UB', 44), F('W39', 256)],
 4: [F('FV', 876), F('FO', 385), F('LA', 13), F('OR', 182)],
 # --- Kiruna, the ore line
 5: [F('SE', 53, 'KIRUNA · SWEDISH LAPLAND'), F('LA', 46), F('KA', 1752), F('LA', 122)],
 6: [F('KS', 60), F('SE', 59.5), F('KS', 782), F('LA', 66)],
 7: [F('OR', 10, 'THE ORE RAILWAY · NARVIK–KIRUNA–LULEÅ'), F('OR', 148), F('SE', 107), F('LA', 309)],
 9: [F('NS', 632), F('NS', 661), F('LA', 318), P('loc_raeder_0', cap=('Erich Raeder', 'Grand Admiral', 'commander of the German navy'))],
 10: [F('WW', 1136, 'THE BLOCKADE · SEPTEMBER 1939'), F('DV', 690), F('SE', 113.5), F('W39', 133)],
 11: [P('w_Winston_Churchill', 'loc_churchill2_0', cap=('Winston Churchill', 'First Lord of the Admiralty', 'from September 1939')), F('DV', 700), F('LA', 330), F('W39', 150)],
 12: [F('FO', 705, 'SWEDEN · 1936'), F('FO', 488), F('FO', 169), F('FV', 1060)],
 13: [F('DV', 286), F('FO', 186), F('FI', 64)],
 # --- Winter War
 14: [F('FV', 838, 'FINLAND · 30 NOVEMBER 1939'), F('FI', 106), F('FI', 118.5), F('FI', 27), F('FI', 177)],
 15: [F('FI', 361), F('FV', 964), F('FI', 125), F('PA', 3)],
 16: [F('PA', 14, 'PER ALBIN HANSSON · PRIME MINISTER'), F('PA', 25), F('PA', 40), F('PA', 58)],
 17: [F('FI', 283, 'PAJALA · FEBRUARY 1940'), F('FI', 658), F('SE', 428.5), F('FI', 212)],
 18: [F('DV', 1355), F('NT', 150), F('OR', 105), F('LA', 265)],
 20: [F('FI', 396, 'MOSCOW PEACE · 13 MARCH 1940'), F('FI', 728), F('NS', 810), F('U2', 375)],
 21: [P('w_Altmark_incident', cap=('The Altmark', 'German supply ship', 'Jøssingfjord, 16 February 1940')), F('U2', 623), F('U2', 664), F('NS', 975), F('WW', 1328)],
 22: [F('DV', 655), F('U2', 30), F('U2', 40), F('U2', 385, 'OPERATION WESERÜBUNG · 9 APRIL 1940'), F('DV', 376)],
 # --- Narvik
 24: [F('U8', 16, 'NARVIK · APRIL–MAY 1940'), F('DV', 720), F('DV', 742), F('U8', 75), F('KA', 1852)],
 25: [F('SE', 846), F('U2', 318), F('U8', 178), F('U2', 885)],
 26: [F('U8', 46, 'THE ORE RAILWAY · APRIL 1940'), F('U8', 51.5), F('OR', 118), F('OR', 40)],
 27: [F('WW', 1090, 'FRANCE · JUNE 1940'), F('NT', 175), F('U8', 200), F('KA', 1955)],
 28: [F('SE', 36), F('FV', 901), F('U2', 790)],
 29: [F('FV', 931, 'BEREDSKAP · THE READINESS'), F('FV', 940), F('FV', 1048), F('FV', 1015)],
 30: [F('OR', 128), F('SE', 462), F('OR', 160), F('FV', 913)],
 31: [F('FO', 496), F('FV', 973), F('WW', 176), F('OR', 194)],
 32: [F('FV', 889), F('GB', 50), F('GB', 72), F('UB', 32)],
 # --- the leave trains
 33: [F('U2', 870, 'THE TRANSIT AGREEMENT · 8 JULY 1940'), F('U2', 856), F('U2', 1004.5)],
 34: [F('OR', 188), F('LA', 400), F('DV', 470), F('DV', 455)],
 35: [P('w_Christian_G_nther', 'e_Christian_G_nther_1', cap=('Christian Günther', 'Foreign Minister of Sweden', '1939–1945')), F('S41', 131), F('S41', 145), P('e_Christian_G_nther_2')],
 36: [F('BA', 8, 'OPERATION BARBAROSSA · 22 JUNE 1941'), F('BA', 16), F('BA', 22), F('U2', 895)],
 37: [F('NS', 720), F('WW', 768), F('FO', 728), F('FO', 711)],
 38: [P('w_Gustaf_V', cap=('Gustaf V', 'King of Sweden', 'reigned 1907–1950')), F('SE', 476), P('loc_gustaf_2')],
 39: [F('NS', 482), F('U2', 141), F('WW', 912), F('U2', 326)],
 # --- ore, gold, bearings
 41: [F('LA', 337, 'LULEÅ · THE BALTIC ORE ROUTE'), F('GB', 57), F('U2', 1052), F('U2', 1058)],
 42: [F('NT', 186), F('NT', 215), F('NT', 240), F('UB', 57)],
 43: [F('NS', 638), F('TR', 216), F('MG', 207), F('UB', 276)],
 44: [F('UB', 230), F('MG', 214), F('UB', 284)],
 45: [F('SE', 615, 'GOTHENBURG · SKF'), F('TR', 172), F('GB', 584)],
 46: [F('TR', 770, 'SCHWEINFURT · 17 AUGUST 1943'), F('TR', 830), F('TR', 920), F('TR', 966), F('TR', 982)],
 47: [F('BR2', 2285), F('NS', 708), F('BR2', 2135), F('BA', 64)],
 # --- why not invade
 48: [F('SE', 99.5), F('LA', 420), F('FO', 196), F('WW', 1104)],
 49: [P('loc_narvik_0', cap=('Narvik, 1940', 'the harbour after the battles', 'sunken ships in the ore port')), F('U8', 28), F('DV', 730), F('KA', 1802)],
 50: [F('FO', 153, 'BOFORS · ANTI-AIRCRAFT GUNS'), F('FV', 1022), F('FV', 908), F('FO', 1033), F('FV', 980)],
 51: [F('FO', 609), F('FO', 521), F('FV', 988), F('FV', 946)],
 52: [P('w_Arne_Beurling', 'a_Arne_Beurling_0', cap=('Arne Beurling', 'Swedish mathematician', 'broke the German teleprinter code, 1940')), F('OR', 135), F('SE', 465), P('a_Arne_Beurling_1')],
 53: [F('U2', 801, 'NORWAY · FEBRUARY 1942'), F('U2', 836), F('U2', 1021), F('NS', 1096)],
 54: [F('BR2', 2045, 'STALINGRAD · FEBRUARY 1943'), F('BR2', 2541), F('BR2', 2586), F('BR2', 2736)],
 55: [F('NS', 816), F('U2', 561), F('U2', 1027.5), F('QU', 50)],
 # --- the turn: Denmark, Bohr, rescue
 57: [F('DK', 95), F('DK', 139, 'DENMARK · AUGUST 1943'), F('DK', 155), F('DK', 500)],
 58: [P('loc_bohr_0', cap=('Niels Bohr', 'Danish physicist', 'escaped to Sweden, 29 September 1943')), F('DK', 485), P('loc_bohr_2')],
 59: [F('DK', 470), F('DK', 566), F('DK', 235), F('DK', 545)],
 60: [P('e_danska_judar_1943_0', cap=('October 1943', 'the crossing to Sweden', 'Danish refugees on the Øresund')), F('SE', 357), F('DK', 590), P('e_danska_judar_1943_2', cap=('Helsingborg, October 1943', 'Danish refugees', 'arriving in Sweden'))],
 61: [P('e_danska_judar_1943_1'), F('NT', 55), F('NT', 72), F('SE', 755), F('FI', 721)],
 62: [F('WW', 241), F('TR', 179), F('SE', 626), F('LA', 343)],
 63: [F('V2', 2, 'BÄCKEBO · 13 JUNE 1944'), F('V2', 10.5), F('V2', 22), F('V2', 45)],
 64: [(P('w_Raoul_Wallenberg', cap=('Raoul Wallenberg', 'Swedish diplomat', 'Budapest, 1944')) if os.path.exists('media/photos/w_Raoul_Wallenberg.jpg') else P('e_Raoul_Wallenberg_0', cap=('Raoul Wallenberg', 'Swedish diplomat in Budapest, 1944', 'his memorial in London'))), F('BU', 80), F('AU', 80), F('BU', 176)],
 65: [F('BR2', 2000, 'BUDAPEST · JANUARY 1945'), F('BR2', 2150), F('QU', 60), F('QU', 100)],
 66: [P('w_Folke_Bernadotte', cap=('Folke Bernadotte', 'vice-president of the Swedish Red Cross', 'Germany, 1945')), F('AU', 52), F('AU', 120)],
 67: [P('w_White_Buses', 'e_Bernadotte_1945_0', cap=('Folke Bernadotte', 'Swedish Red Cross', 'Helsingborg, 1945')), F('QU', 396), F('QU', 410), F('SE', 636)],
 68: [F('DK', 512), F('SE', 826), F('QU', 265), F('DK', 572)],
 # --- the end
 69: [F('NF', 40, 'OSLO · MAY 1945'), F('HK', 160), F('HK', 362, 'KING HAAKON VII · OSLO, 7 JUNE 1945'), F('HK', 436), F('GB', 232)],
 70: [F('S45', 13, 'SWEDEN · JANUARY 1946'), F('S45', 40), F('S45', 57.5), F('S45', 76), F('S45', 90)],
 71: [F('IS', 168, 'JERUSALEM · SEPTEMBER 1948'), F('IS', 200), F('IS', 224), P('w_Assassination_of_Folke_Bernadotte')],
 72: [F('OR', 60), F('FO', 1072), F('U2', 1035), F('WW', 1408)],
 73: [F('OR', 240), F('UB', 50), F('NF', 76)],
 74: [P('loc_churchill2_1', cap=('Winston Churchill', 'Prime Minister', 'Casablanca, January 1943')), F('U2', 945), F('SE', 480), F('DV', 462)],
 75: [F('OR', 220, 'THE ORE LINE TODAY'), F('LA', 290), F('KS', 822), F('OR', 300)],
}
def adur(i):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + GAP
fdur = {}
def filmlen(fn):
    if fn not in fdur:
        fdur[fn] = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'media/footage_src/' + fn]))
    return fdur[fn]

fp, ovr, br, used, missing, problems, nudged = {}, {}, {}, [], [], [], []
SD = '/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/ses/'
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
json.dump(used, open('/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/se_used.json', 'w'))

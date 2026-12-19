"""Hand-picked, beat-by-beat visuals for "The Real Reason NATO Rejected Russia's Membership".
Real film first (NARA, DVIDS, Universal, Big Picture); photos for people/events with no film.
Every film range is used once (checked). Writes beats.json, footage_plan.json, photo_overrides.json, broll.json."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/nato_en')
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
plan = {
 # --- cold open: Moscow 2000 (100% film for the first 3 minutes)
 0: [F('moscow88', 10, 'MOSCOW'), F('moscow88', 545), F('kr_munich07', 50)],
 1: [F('kr_munich07', 150), F('kr_munich07', 690)],
 2: [F('kr_munich07', 220), F('kr_munich07', 330)],
 # 3: title
 4: [F('ua3', 87.2), F('aliwal23', 36), F('arrow22', 30)],
 5: [F('molotov45', 117), F('gorb90arr', 880), F('clyel94', 297)],
 6: [F('koniev45', 175, 'GERMANY · 1945'), F('koniev45', 205), F('koniev45', 235)],
 7: [F('yalta', 567), F('yalta', 595)],
 8: [F('airlift', 130, 'BERLIN · 1948'), F('airlift', 172), F('airlift', 236)],
 9: [F('vittles', 216), F('vittles', 150), F('vittles', 175)],
 10: [F('nat49', 20, 'WASHINGTON · 4 APRIL 1949'), F('nat49', 442), F('nat49', 541)],
 11: [F('nat49', 300), F('nat49', 143), F('nat49', 597)],
 12: [P('nat49ach'), F('nat49', 455), F('nat49b', 50)],
 13: [P('ismay1', cap=('Lord Ismay', 'first secretary general of NATO', '1887–1965')), P('ismay_ike'), F('nat49b', 140)],
 14: [F('mayday58', 485), F('mayday58', 820), F('yalta', 575)],
 15: [P('molotov_p', cap=('Vyacheslav Molotov', 'Soviet foreign minister', '1890–1986')), F('molotov45', 12), F('molotov45', 93)],
 16: [F('nat49', 75), F('nat49b', 20)],
 17: [P('molotov45p'), F('molotov45', 144), F('molotov45', 150)],
 18: [F('nat49', 637), F('nat49b', 245), F('nat49b', 300)],
 19: [F('mayday58', 230), F('mayday58', 1027), F('mayday58', 600)],
 20: [F('bonn49', 180, 'BONN'), F('bonn49', 224), F('natogames61', 26)],
 21: [F('mayday58', 260), F('mayday58', 290)],
 22: [F('hungary56', 15, 'BUDAPEST · 1956'), F('hungary56', 25), F('hungary56', 32)],
 23: [F('berlin61u', 58, 'BERLIN · 1961'), F('berlin61u', 94), F('wall62', 24)],
 24: [F('natogames61', 40), F('natogames61', 18), F('berlin61', 153)],
 25: [F('natogames61', 6), F('natogames61', 34), F('natogames61', 48), F('natogames61', 60)],
 26: [F('berlin61u', 4), F('berlin61', 252), F('berlin61u', 20)],
 27: [F('geneva85', 439, 'GENEVA · 1985'), F('geneva85', 73), F('geneva85', 366)],
 28: [F('reyk86', 18, 'REYKJAVIK · 1986'), F('reyk86', 40), F('reyk86', 75)],
 # --- 1989-1991
 29: [F('bush89', 100, 'WHITE HOUSE · 9 NOVEMBER 1989'), Q('Bundesarchiv_Bild_183_1989_1110_025', cap=('East Berliners cross into the West', 'Chausseestrasse', '10 November 1989')), F('bush89', 180)],
 30: [Q('Bundesarchiv_Bild_183_1989_1110_041'), F('bush89', 380), F('bush89', 664)],
 31: [F('moscow88', 130, 'MOSCOW'), F('moscow88', 570), F('gorb90pc', 60)],
 32: [F('gorb90pc', 85), F('gorb90arr', 1024)],
 33: [F('gorb90pc', 590), F('moscow88', 640)],
 34: [F('gorb90arr', 528, 'WASHINGTON · MAY 1990'), F('gorb90pc', 20), F('gorb90pc', 560)],
 35: [F('gorb90pc', 240), F('gorb90pc', 1440), F('gorb90pc', 340)],
 36: [F('gorb90pc', 280), F('gorb90pc', 480), F('gorb90pc', 1660)],
 37: [P('bushkohl91', cap=('Helmut Kohl', 'chancellor of West Germany', '1930–2017')), F('gorb90pc', 1240), F('gorb90arr', 1424)],
 38: [Q('Bundesarchiv_Bild_183_1990_1003_008', cap=('Brandenburg Gate', 'unity celebrations', '3 October 1990')), Q('Bundesarchiv_Bild_183_1990_1003_003'), F('gorb90pc', 1460), F('reagan87', 340)],
 39: [F('moscow88', 656), F('moscow88', 720)],
 40: [F('moscow88', 560), F('moscow88', 700), F('moscow88', 664)],
 41: [P('yeltsin94', cap=('Boris Yeltsin', 'president of Russia', '1931–2007')), P('bushyel92')],
 42: [Q('The_Honorable_Donald_H_Rumsfeld_5th'), F('gorb90pc', 845)],
 43: [F('clyel94', 303), Q('The_Honorable_Donald_H_Rumsfeld_left')],
 44: [F('reyk86', 88), F('moscow88', 576), F('moscow88', 150)],
 45: [F('moscow88', 136), F('moscow88', 64), F('moscow88', 20)],
 46: [P('walesa_bush', cap=('Lech Walesa', 'Solidarity leader, later president of Poland', 'born 1943')), F('mayday58', 130)],
 47: [F('yalta', 605), F('mayday58', 830), F('berlin61u', 72), F('berlin61u', 100)],
 48: [P('bushyel91'), F('clyel94', 310)],
 49: [F('mayday58', 838), F('mayday58', 215)],
 50: [F('clyel94', 891), F('clyel94', 940), F('kosovo99', 100)],
 51: [F('falcon99', 300), F('efp_hail17', 58), F('efp_hail17', 8)],
 52: [F('mayday58', 240), F('mayday58', 270), F('wall62', 10), F('berlin61', 630)],
 53: [F('yalta', 612), F('mayday58', 208), F('moscow88', 176)],
 54: [P('sax94'), F('clyel94', 920)],
 55: [F('clyel94', 960), F('clyel94', 975), F('clyel94', 231)],
 56: [Q('Grozny'), F('mayday58', 280), F('mayday58', 650)],
 57: [P('kennan66', cap=('George Kennan', 'American diplomat, architect of containment', '1904–2005')), F('nat49b', 380)],
 58: [F('nat49b', 420), F('nat49', 364)],
 59: [Q('Founding_Act'), F('clyel94', 905), F('kosovo99', 30)],
 60: [F('clyel94', 285), F('mayday58', 250)],
 61: [F('efp_hail17', 30), F('efp_hail17', 79), F('efp_arr17', 10)],
 62: [P('dv_af99a'), P('dv_af99b'), F('kosovo99', 60)],
 63: [P('dv_af99c'), F('kosovo99', 120)],
 64: [F('moscow88', 620), F('moscow88', 676), F('kosovo99', 200)],
 65: [F('falcon99', 330), F('falcon99', 370), P('kosref')],
 66: [F('falcon99', 390), F('falcon99', 200)],
 # --- Putin
 67: [Q('Vladimir_Putin_taking', cap=('Vladimir Putin', 'sworn in as president', '7 May 2000')), F('kr_munich07', 460)],
 68: [F('kr_munich07', 500), F('kr_munich07', 560), Q('Vladimir_Putin_28_May_2002')],
 69: [P('kr_clin00a_0'), P('kr_clin00b_0'), P('kr_clin00b_3')],
 70: [P('kr_rob2000_0', cap=('George Robertson', 'NATO secretary general', 'Moscow, February 2000')), P('kr_rob2000_1'), Q('Vladimir_Putin_with_George_Robertson')],
 71: [F('ne911', 10, 'PENTAGON · 11 SEPTEMBER 2001'), F('ne911', 200), F('ne911', 400)],
 72: [P('kr_crawford_0'), P('kr_crawford_1'), P('kr_ranch01_0')],
 73: [P('kr_rome02_0'), P('kr_rome02_1'), P('kr_rome02_2')],
 74: [P('kr_rome02_3'), P('kr_rome02_4'), P('kr_rome02_6')],
 75: [F('aliwal23', 46, 'LITHUANIA'), F('aliwal23', 56), F('efp_rail17', 20)],
 76: [F('efp_rail17', 60), F('efp_rail17', 100), F('aliwal23', 62)],
 77: [Q('Kiev_Independence_Square_Orange'), Q('Maidan_Nezalezhnosti_11_21_2004'), F('kr_munich07', 163)],
 78: [P('dv_iraq03a'), P('dv_iraq03b'), P('dv_iraq03c')],
 79: [F('nat49', 380), F('nat49', 400), F('nat49', 608)],
 80: [F('kr_munich07', 16, 'MUNICH · 10 FEBRUARY 2007'), F('kr_munich07', 72), F('kr_munich07', 192)],
 81: [F('kr_munich07', 1056), F('kr_munich07', 380), F('kr_munich07', 1120)],
 82: [Q('Tallinn_Bronze_Soldier_Protests_26_April_2007_night'), Q('Tallinn_Bronze_Soldier_Protests_26_April_2007_day'), F('kr_munich07', 540)],
 83: [F('kr_munich07', 600), F('kr_munich07', 448), F('kr_munich07', 912)],
 84: [P('kr_buch08_0'), P('kr_buch08_1'), P('kr_buch08_2')],
 85: [P('kr_buch08_3'), F('kr_munich07', 615)],
 86: [P('dv_geo08_108704'), P('dv_geo08_108705'), P('dv_geo08_108706')],
 87: [P('dv_geo08_108707'), P('dv_geo08_108708'), P('dv_c17tbilisi')],
 88: [Q('Lavrov_and_Clinton'), P('kr_lisbon10b_5'), P('kr_lisbon10b_6')],
 89: [P('kr_lisbon10b_0'), P('kr_lisbon10b_1'), P('kr_lisbon10b_2')],
 90: [P('dv_libya_barry'), P('dv_libya_barry2'), F('kr_crimea14', 220)],
 91: [Q('Euromaidan_in_Kiev_2014_02_19'), Q('Self_defense_of_Euromaidan'), F('kr_crimea14', 70)],
 92: [F('kr_crimea14', 22, 'KREMLIN · 18 MARCH 2014'), F('kr_crimea14', 120), F('kr_crimea14', 90)],
 93: [F('efp_arr17', 30, 'POLAND · 2017'), F('efp_rail17', 150), F('himars22', 14)],
 94: [P('kr_zapad21_0'), F('kr_dec21', 430), P('kr_zapad21_3')],
 95: [F('kr_dec21', 30, 'MOSCOW · DECEMBER 2021'), F('kr_dec21', 90), F('kr_dec21', 500)],
 96: [F('putin22', 100, '24 FEBRUARY 2022'), F('ua3', 24), F('ua3', 66)],
 97: [Q('230404_F_RT830_0058'), Q('Finland_flag_raising_at_NATO'), F('arrow22', 40), F('arrow23', 26)],
 98: [F('arrow22', 0), F('arrow23', 40)],
 99: [Q('Army_Wintertime_during_the_Finnish'), Q('The_War_in_Finland_1940'), F('arrow23', 60), F('arrow23', 100), F('arrow22', 57)],
 # --- the answer
 100: [F('reagan87', 323), F('gorb90arr', 64), F('kr_munich07', 128)],
 101: [F('arrow23', 120), F('arrow22', 10), F('himars22', 76)],
 102: [F('gorb90arr', 256), F('gorb90arr', 590), F('efp_hail17', 72)],
 103: [F('berlin61', 405), F('berlin61u', 78), F('efp_arr17', 50)],
 104: [F('kr_crimea14', 280), F('kr_crimea14', 380), F('kr_crimea14', 150)],
 105: [F('himars22', 64), F('arrow23', 80), F('kr_dec21', 580)],
 106: [F('molotov45', 196), P('kr_rob01_0')],
 107: [F('kr_dec21', 470), F('kr_dec21', 770), F('kr_dec21', 620)],
 108: [P('kr_rome02_5'), P('kr_crawford_3'), P('kr_ranch01_1')],
 109: [F('ua4', 16), F('ua4', 30), F('ua3', 80)],
 110: [P('kr_rob2002_0'), P('kr_rob01_1')],
 111: [F('berlin61', 640), F('arrow22', 52), F('aliwal23', 20)],

}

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
json.dump(used, open('/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/na_used.json', 'w'))

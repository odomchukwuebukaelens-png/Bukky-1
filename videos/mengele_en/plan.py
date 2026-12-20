"""Hand-picked, beat-by-beat visuals for "The The Real Reason Mengele Was Never Caught".
Real film first (NARA, DVIDS, Universal, Big Picture); photos for people/events with no film.
Every film range is used once (checked). Writes beats.json, footage_plan.json, photo_overrides.json, broll.json."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/mengele_en')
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
A36 = 'gov.archives.arc.36087'; DOC = 'gov.archives.arc.23843'; AR = 'argentinapeopleofthepampas'
plan = {
 # cold open: Bertioga 1979 -> the hunted man (film; Mengele portrait accepted exception)
 0: [F('brmedley48', 133, 'BRAZIL · 7 FEBRUARY 1979'), F('brmedley48', 142), F('brmedley48', 40)],
 1: [F('goodneig43', 660), F('fordsp48', 30)],
 2: [P('art_Josef_Mengele_Auschwitz_Album_H_cker_cropped_jpg', cap=('Josef Mengele', 'the "Angel of Death" of Auschwitz', '1911–1979')), F('ausch_ex8556', 156)],
 # 3: title
 4: [F('ausch_ex8556', 42, 'AUSCHWITZ'), F('ausch_ex8556', 114), F('ausch_ex8556', 204)],
 5: [F('westerbork44', 272, 'MAY 1944'), F('westerbork44', 290), F('westerbork44', 416)],
 6: [F('westerbork44', 310), F('westerbork44', 330), F('ausch_ex8556', 384)],
 7: [F('westerbork44', 350), F('westerbork44', 372)],
 8: [F('ausch_ex8556', 78), F('ausch_ex8556', 84), F('ausch_ex8556', 510)],
 9: [F('ausch_ex8556', 522), F('ausch_ex8556', 534), F('ausch_ex8556', 60)],
 10: [F('ausch_ex8556', 546), F('ausch_ex8556', 288), F('ausch_ex8556', 296)],
 11: [F('ausch_ex8556', 238), F('ausch_ex8556', 244), F('ausch_ex8556', 250)],
 12: [P('art_Richard_Baer_Josef_Mengele_Rudolf_Hoess_Auschwitz_Album_H_ck', cap=('Josef Mengele', 'centre, with Auschwitz SS officers', '1944')),
      P('art_GER_G_nzburg_Marktplatz_005_jpg', cap=('Günzburg', "Mengele's home town in Bavaria", 'today'))],
 13: [F('BattleOfRussiaI', 1196), F('BattleOfRussiaI', 1380)],
 14: [F('BattleOfRussiaI', 1286, 'EASTERN FRONT · 1942'), F('BattleOfRussiaI', 1650), F('BattleOfRussiaI', 1665), F('BattleOfRussiaI', 1960)],
 15: [P('art_Selection_on_the_ramp_at_Auschwitz_Birkenau_1944_Auschwitz_A', cap=('The ramp at Birkenau', 'selection of Hungarian Jews', 'May 1944')), F('ausch_ex8556', 192, 'AUSCHWITZ · 1943'), F('westerbork44', 390)],
 16: [F('ausch_ex8556', 120), F('ausch_ex8556', 162)],
 17: [F('ausch_ex8557', 189), F('ausch_ex8557', 260)],
 18: [F('ausch_ex8556', 264), F('ausch_ex8556', 272), F('ausch_ex8556', 318)],
 19: [F('ausch_ex8556', 96), F('ausch_ex8556', 102), F('ausch_ex8556', 222)],
 20: [F('ausch_ex8556', 48, 'JANUARY 1945'), F('ausch_ex8557', 147), F('ausch_ex8557', 154)],
 21: [F('ausch_ex8557', 7, 'AUSCHWITZ · 27 JANUARY 1945'), F('ausch_ex8557', 14),
      P('art_Child_survivors_of_Auschwitz_jpeg', cap=('Child survivors of Auschwitz', 'Eva and Miriam Mozes among them', 'January 1945'))],
 22: [F('ausch_ex8557', 28), F('dp45', 76)],
 23: [F('enns45', 48, 'MAY 1945'), F('enns45', 56), F('salzburg45', 245)],
 24: [F('enns45', 672, 'NEAR MISS ONE · SUMMER 1945'), F('enns45', 688)],
 25: [F('enns45', 704), F(A36, 840), F(A36, 852)],
 26: [F('enns45', 616), F('enns45', 624)],
 27: [F(A36, 132), F(A36, 216), F(A36, 516)],
 28: [F(A36, 864), F(A36, 876), F('enns45', 432)],
 29: [F(A36, 708, 'ROSENHEIM, BAVARIA · 1945–1949'), P('art_Rosenheim_X_aufgehellt_jpeg', cap=('Rosenheim', 'Bavaria, where Mengele hid as a farmhand', 'today'))],
 30: [F(A36, 780), F(A36, 792), F(A36, 432)],
 31: [F(A36, 660), F(A36, 1032), F('salzburg45', 395)],
 32: [F('nuremb45', 6, 'NUREMBERG · 1946'), F(DOC, 8), F(DOC, 56)],
 33: [F('austria50', 410, 'NEAR MISS TWO · 1949'), F('austria50', 205), F('austria50', 335)],
 34: [P('art_Aerial_view_Harbour_of_Genoa_Italy_DSC01156_JPG', cap=('Genoa', 'where Mengele got his Red Cross passport', 'today')), F(A36, 576), F(A36, 396)],
 35: [F('brmedley48', 21), F('brmedley48', 30), F('brmedley48', 50)],
 36: [F(A36, 684), F(A36, 696)],
 37: [F(AR, 700, 'BUENOS AIRES · 1949'), F(AR, 730)],
 38: [F('ARC-31482', 140), F('ARC-31482', 170), F('ARC-31482', 115)],
 39: [F(AR, 780), F(AR, 340), F(AR, 330)],
 40: [F(AR, 740), F(AR, 760)],
 41: [F(AR, 750), F(AR, 770), F(AR, 840)],
 42: [F(A36, 384), F(A36, 492)],
 43: [P('art_Engelberg_jpg', cap=('Engelberg', 'Swiss Alps, where Mengele met his son', 'today')), F('austria50', 418), F('austria50', 350)],
 44: [F(AR, 210), F(AR, 590), F(AR, 640)],
 45: [F(AR, 820), F(AR, 790), F(AR, 720)],
 46: [F('bonn59', 42), F('bonn59', 105), F(A36, 228)],
 47: [F(A36, 744, 'WEST GERMANY · 1959'), F('crim45', 8), F('crim45', 20)],
 48: [F(AR, 860), F('fordsp48', 48), F('brmedley48', 98)],
 49: [P('art_Alfredo_Stroessner_at_desk_1cropped_jpg', cap=('Alfredo Stroessner', 'dictator of Paraguay', '1912–2006')), F('goodneig43', 572, 'PARAGUAY · 1959'), F('goodneig43', 585)],
 50: [F('goodneig43', 341), F('goodneig43', 370)],
 51: [F(AR, 870, 'NEAR MISS THREE · MAY 1960'), F(AR, 890)],
 52: [P('art_Adolf_Eichman_in_Ramle_Prison1961_jpg', cap=('Adolf Eichmann', 'seized in Buenos Aires', 'in Israeli custody, 1961')), F('eich61', 48), F('eich61', 56)],
 53: [F('eich61', 6, 'JERUSALEM · 1961'), F('eich61', 14), F('eich61', 26)],
 54: [F('eich61', 62), F('eich61', 82), F('eich61', 88)],
 55: [F('eich61', 36), F('eich61', 70), F('eich61', 94)],
 56: [F('fordsp48', 42, 'SÃO PAULO, BRAZIL · 1960'), F('fordsp48', 54), F('fordsp48', 60)],
 57: [F('brmedley48', 539), F('goodneig43', 286), F('goodneig43', 355)],
 58: [F('goodneig43', 55), F('goodneig43', 70), F('brmedley48', 546)],
 59: [F('goodneig43', 100), F('goodneig43', 115)],
 60: [F('goodneig43', 595, 'NEAR MISS FOUR · 1962'), F('goodneig43', 300), F('brmedley48', 553)],
 61: [F('telaviv57', 14), F('telaviv57', 22)],
 62: [F('egypt56', 30), F('egypt56', 20), F('egypt56', 45)],
 63: [F('telaviv57', 4), F('ARC-31482', 350)],
 64: [P('art_Dr_Simon_Wiesenthal_Bestanddeelnr_932_3671_jpg', cap=('Simon Wiesenthal', 'Nazi hunter', '1908–2005')), F(A36, 924), F(A36, 960)],
 65: [P('art_Beate_Klarsfeld_1970_jpg', cap=('Beate Klarsfeld', 'with her husband Serge, hunted Nazi criminals', '1970')), F('bonn59', 114)],
 66: [F('goodneig43', 160), F('brmedley48', 400)],
 67: [F('enns45', 656), F('eich61', 102)],
 68: [F('goodneig43', 170), F('brmedley48', 385)],
 69: [F(AR, 600), F(AR, 660), F(AR, 610)],
 70: [F('PostwarG', 486), F('PostwarG', 495)],
 71: [F('PostwarG', 151, 'NEAR MISS FIVE · 1977'), F('PostwarG', 126)],
 72: [F(AR, 580), F(AR, 650)],
 73: [F('brmedley48', 252), F('brmedley48', 280)],
 74: [F(AR, 570), F('brmedley48', 210), F('brmedley48', 220)],
 75: [P('art_Vista_da_Riviera_jpg', cap=('Bertioga', 'the beach where Mengele drowned', 'today')), F('brmedley48', 343), F('brmedley48', 357), F('brmedley48', 287)],
 76: [P('art_Eva_Mozes_Kor_jpg', cap=('Eva Mozes Kor', "one of Mengele's twins", '1934–2019')), F('ausch_ex8556', 228, 'AUSCHWITZ · JANUARY 1985')],
 77: [F(A36, 144), F(A36, 156), F('ausch_ex8557', 161)],
 78: [P('art_ExteriorHolocaustHistoryMuseumYadVashemMar112023_08_jpg', cap=('Yad Vashem', 'Jerusalem', 'today')), F(A36, 888), F(A36, 948)],
 79: [F('egypt56', 85), F('bonn59', 130), F('bonn59', 138)],
 80: [F('wurzburg46', 295, 'WEST GERMANY · MAY 1985'), F('wurzburg46', 310), F('wurzburg46', 150)],
 81: [F('crim45', 40), F('PostwarG', 504)],
 82: [F('brmedley48', 110, 'SÃO PAULO · JUNE 1985'), F('brmedley48', 118)],
 83: [F(AR, 620), F(AR, 630)],
 84: [P('art_Embu_das_Artes_7964499224_jpg', cap=('Embu das Artes', 'where Mengele lay buried as "Wolfgang Gerhard"', 'near São Paulo')), F('goodneig43', 891)],
 85: [P('art_Mengele_US_Navy_Medicine_page_10_crop_jpg', cap=('Forensic examination', 'of the skeleton from Embu', '1985')), F('pohltrial47', 250)],
 86: [F('pohltrial47', 395), F('pohltrial47', 410), F('bonn59', 60)],
 87: [F('ausch_ex8557', 168), F('ausch_ex8556', 312), F('dp45', 126)],
 88: [F('bonn59', 72), F('bonn59', 84), F('bonn59', 96)],
 89: [F('ausch_ex8556', 390, 'THE ANSWER')],
 90: [F('enns45', 440), F('enns45', 448)],
 91: [F('brmedley48', 560), F('brmedley48', 595)],
 92: [F(AR, 680), F(AR, 690), F('ARC-31482', 155)],
 93: [F(AR, 930), F('brmedley48', 266)],
 94: [F('goodneig43', 380), F('brmedley48', 610), F('brmedley48', 620)],
 95: [F('enns45', 640), F(A36, 552), F(A36, 600), F('bonn59', 24)],
 96: [F('crim45', 48), F('pohltrial47', 450)],
 97: [F('pohltrial47', 10), F('guilty46', 159), F('guilty46', 201)],
 98: [F('ausch_ex8556', 552), F('ausch_ex8557', 42)],
 99: [F('westerbork44', 540, 'AUSCHWITZ · 1995'), F('ausch_ex8556', 400)],
 100: [F('westerbork44', 520), F(A36, 1020), F('ausch_ex8557', 182)],
 101: [F('westerbork44', 480), F('westerbork44', 500)],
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
json.dump(used, open('/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/me_used.json', 'w'))

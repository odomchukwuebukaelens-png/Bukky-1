"""Hand-picked, beat-by-beat visuals for "Why America never declared war on the Ottoman Empire".
Real film first; photos only for people/events with no film. Every film range is used once (checked).
Writes beats.json, footage_plan.json, photo_overrides.json, broll.json; prints a report."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/ottoman_war')
GAP = float(os.environ.get('GAP', '1.3'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in ('media/photos/art.json',):
    J = json.load(open(f))
    for k, v in J.items():
        for c in (v if isinstance(v, list) else [v]):
            if isinstance(c, dict) and c.get('file'): META[c['file']] = c

SRC = dict(H='harbord19', RA='ravished19', ST='stock222', C353='cbs353', C326='cbs326', C365='cbs365', C99='cbs99',
           C656='cbs656', C398='cbs398', FX='fox4', PA='paris19', W='wilson1721', WL='wilsonloan18', WP='wilsonparis18',
           SH='shots1718', AR='armistice18', GO='goesover', HD='harding', CO='coolidge', WA='wash2135', HC='homecoming')
CROP = {'RA': 0.18}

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
 # --- cold open (100% film)
 0: [F('SH', 103.5, 'WASHINGTON · 2 APRIL 1917'), F('SH', 113), F('SH', 219)],
 1: [F('SH', 265, 'THE UNITED STATES GOES TO WAR')],
 2: [F('C353', 250, 'CONSTANTINOPLE · 1917'), F('H', 163)],
 4: [F('C353', 600, 'THE OTTOMAN ARMY'), F('C353', 650), F('ST', 14)],
 5: [F('W', 144, 'THE QUESTION IN CONGRESS'), F('W', 155), F('WA', 18)],
 6: [F('SH', 380, 'THE USUAL ANSWER'), F('SH', 500), F('SH', 790)],
 7: [F('H', 7, 'THE OTTOMAN EMPIRE'), F('C353', 257), F('H', 120)],
 8: [F('H', 20, 'ANATOLIA'), F('H', 33), F('H', 290)],
 9: [F('H', 884, 'CONSTANTINOPLE · THE BOSPORUS'), F('H', 896), F('C656', 98)],
 10: [F('H', 907, 'ROBERT COLLEGE · BOSPORUS'), F('H', 913), F('H', 919)],
 11: [F('H', 481, 'AMERICAN SCHOOLS · OTTOMAN EMPIRE'), F('H', 488), F('H', 143), F('H', 234)],
 12: [F('C656', 105, 'CONSTANTINOPLE'), P('acg_chem', cap=('American College for Girls', 'Constantinople', '')), P('halide', cap=('Halide Edib', 'graduate of the American College for Girls', 'Constantinople, 1901')), F('H', 344)],
 # --- the network
 14: [F('H', 358, 'THE AMERICAN NETWORK'), F('H', 364), F('H', 728)],
 15: [P('dodge', cap=('Cleveland H. Dodge', 'New York businessman', 'chairman of the Robert College trustees')), F('WL', 109), F('WL', 124)],
 16: [P('wilson19', cap=('Woodrow Wilson', 'President of the United States', '1913–1921')), F('W', 43)],
 17: [F('WL', 65, 'NEW YORK · 1910s'), F('WL', 73), F('WL', 80), F('W', 476)],
 18: [F('W', 54, 'WASHINGTON · 1913'), F('W', 64), F('W', 75)],
 19: [P('morgenthau', cap=('Henry Morgenthau', 'US Ambassador to the Ottoman Empire', '1913–1916')), F('C656', 117), F('C656', 124)],
 20: [P('talaat', cap=('Talaat Pasha', 'Ottoman Minister of the Interior', 'Committee of Union and Progress')), F('C656', 38), F('H', 260)],
 21: [F('FX', 33, 'THE DARDANELLES · 1915'), F('FX', 75), F('FX', 209)],
 22: [F('RA', 225, 'RE-ENACTMENT · "RAVISHED ARMENIA" (1919)'), F('RA', 261), F('RA', 303)],
 # --- 1915
 23: [F('RA', 350, 'DEPORTATION · RE-ENACTMENT'), F('RA', 376), F('H', 299)],
 24: [F('RA', 490, 'RE-ENACTMENT · "RAVISHED ARMENIA" (1919)'), F('RA', 532), F('RA', 585)],
 25: [P('davis', cap=('Leslie A. Davis', 'US Consul at Harput', '1914–1917')), F('H', 462), F('H', 470)],
 26: [P('ussher', cap=('Dr Clarence D. Ussher', 'American missionary doctor', 'Van')), F('C326', 120), F('H', 655)],
 27: [F('C656', 6, 'THE REPORTS'), F('C656', 13), F('H', 59)],
 28: [P('morgenthau2', cap=('Henry Morgenthau', 'cabled Washington', '16 July 1915')), F('C656', 111), F('C656', 188)],
 29: [F('C656', 145, 'CONSTANTINOPLE'), F('C656', 64), F('C656', 181)],
 30: [F('WL', 29, 'NEW YORK · 1915'), F('WL', 36), F('WL', 44)],
 31: [P('morg_dodge', cap=('Morgenthau, Dutton and Dodge', 'leaders of the Armenian relief committee', 'New York')), F('PA', 311), P('ner_poster')],
 32: [F('WL', 116, 'NEW YORK · 1915'), P('shushan'), P('lest')],
 33: [F('C326', 230, 'RELIEF'), F('C326', 237), F('C326', 243)],
 34: [F('RA', 925, 'RE-ENACTMENT · "RAVISHED ARMENIA" (1919)'), F('RA', 945), F('H', 228)],
 35: [P('elkus_morg', cap=('Abram Elkus and Henry Morgenthau', 'the new ambassador and the old', '1916')), F('WP', 11), F('WP', 98)],
 # --- 1917
 36: [F('SH', 64, 'APRIL 1917'), F('SH', 45), F('C656', 70)],
 37: [F('SH', 141, 'THE HOME FRONT · 1917'), F('SH', 160), F('SH', 178)],
 38: [F('C656', 79, 'CONSTANTINOPLE · 1917'), F('C326', 166), F('C326', 177)],
 39: [P('rc1901', cap=('Robert College', 'on the Bosporus', '')), F('H', 878), F('C656', 195)],
 40: [F('W', 1301, 'WASHINGTON · 4 DECEMBER 1917'), F('W', 1327), F('W', 1348), F('W', 1284)],
 41: [P('lodge', cap=('Henry Cabot Lodge', 'Republican senator', 'Massachusetts')), F('W', 230), F('W', 241)],
 42: [P('tr', cap=('Theodore Roosevelt', 'former President', 'of the United States')), P('tr1916'), F('SH', 196)],
 43: [P('lansing', cap=('Robert Lansing', 'US Secretary of State', '1915–1920')), F('W', 97), F('W', 118)],
 44: [F('W', 32, 'THE CONFIDENTIAL LETTER'), F('W', 86), F('W', 107)],
 45: [F('H', 150, 'THE HOSTAGES'), F('H', 156), F('H', 241)],
 46: [P('daniels', cap=('Josephus Daniels', 'Secretary of the Navy', 'diary, 4 December 1917')), F('WP', 632), F('WP', 658)],
 47: [P('dodge2', cap=('Cleveland H. Dodge (centre)', 'with Henry Morgenthau', 'December 1916')), F('W', 187), F('W', 198)],
 48: [F('W', 123, "THE PRESIDENT'S CHOICE"), F('W', 134), F('H', 741)],
 49: [F('C326', 183, 'THE DOCTOR STAYS'), F('C326', 341)],
 50: [F('W', 1316, '7 DECEMBER 1917'), F('W', 1294)],
 51: [P('panaretov', cap=('Stefan Panaretov', 'Bulgarian Minister in Washington', '1914–1925')), P('rc_rumeli'), F('C99', 179)],
 52: [F('SH', 370, 'THE SECOND REASON'), F('SH', 456), F('SH', 520)],
 53: [F('SH', 543, 'THE WESTERN FRONT · 1918'), F('SH', 561), F('SH', 762)],
 54: [P('morgenthau1919', cap=('Henry Morgenthau', 'former Ambassador to Turkey', '')), F('W', 166), F('W', 177)],
 55: [F('GO', 489, 'JERUSALEM · DECEMBER 1917'), F('C398', 244)],
 56: [F('W', 1337, 'THE FOURTEEN POINTS · JANUARY 1918'), F('C656', 92), F('H', 520)],
 57: [F('C398', 403, 'THE OTTOMAN COLLAPSE · 1918'), F('C398', 416), F('C398', 276)],
 58: [F('SH', 1124, '11 NOVEMBER 1918'), F('AR', 579)],
 59: [F('C326', 34, 'CONSTANTINOPLE · 1918'), F('C326', 77), F('C353', 264)],
 # --- after the war
 60: [F('H', 175, 'THE SURVIVORS · 1919'), P('orph15'), F('H', 395)],
 61: [P('lest_we', cap=('Near East Relief', 'poster', '')), P('child_door'), F('C326', 364)],
 62: [F('C326', 204, 'THE VOLUNTEERS'), P('ner_sutton'), P('ner_carpentry')],
 63: [F('H', 631, 'ALEXANDROPOL · ARMENIA'), P('orph_harbord'), F('H', 637.5)],
 64: [F('C326', 287, 'NEAR EAST RELIEF · 1920'), F('H', 104), F('H', 125)],
 65: [F('C326', 303, 'MARASH · FEBRUARY 1920'), F('C326', 315), F('C326', 326)],
 66: [P('aurora_stamp', cap=('Aurora Mardiganian', 'survivor who played herself', 'in "Ravished Armenia" (1919)')), F('RA', 1351), F('RA', 1372)],
 67: [F('RA', 1000, 'RE-ENACTMENT · "RAVISHED ARMENIA" (1919)'), F('RA', 1065), F('RA', 1231)],
 68: [F('PA', 87, 'PARIS · 1919'), F('PA', 26), F('PA', 161)],
 69: [F('C99', 48, 'THE ARMENIAN MANDATE'), F('C99', 109), F('PA', 852)],
 70: [F('H', 52, 'THE HARBORD MISSION · 1919'), F('H', 65)],
 71: [F('H', 270, 'EASTERN ANATOLIA · 1919'), F('H', 280)],
 72: [P('harbord', cap=('Maj. Gen. James G. Harbord', 'led the American Military Mission', 'to Armenia, 1919')), P('harbord_review'), F('H', 754)],
 73: [F('PA', 709, "SYRIA'S CASE · PARIS 1919"), F('C398', 292), F('C398', 252)],
 74: [F('PA', 600, 'THE REPORT NOBODY READ'), F('PA', 635), F('PA', 1000)],
 75: [F('W', 412, 'THE LEAGUE FIGHT · 1919'), F('W', 423), F('W', 487)],
 76: [F('CO', 416, 'THE SENATE · 1 JUNE 1920'), F('SH', 186), F('SH', 230)],
 77: [P('harding1920', cap=('Warren G. Harding', 'campaigning, 1920', '')), F('HD', 65), F('HD', 155)],
 78: [F('C365', 10, 'THE REPUBLIC OF ARMENIA'), F('C365', 20), F('C365', 46)],
 79: [F('ST', 178, 'THE TURKISH NATIONALISTS'), F('C656', 166), F('ST', 55)],
 80: [P('smyrna_army', cap=('Smyrna', 'Turkish army enters the city', '9 September 1922')), P('smyrna_fire'), P('smyrna_burnt')],
 81: [F('WP', 1109, 'US DESTROYERS · SMYRNA HARBOUR'), F('WP', 1065), F('C326', 100)],
 82: [F('WP', 1091), P('smyrna_sea'), F('WP', 1120)],
 83: [P('jennings', cap=('Asa K. Jennings', 'YMCA worker at Smyrna', 'September 1922')), P('smyrna_army2'), F('C326', 276)],
 84: [F('C326', 264, 'THE EVACUATION'), F('C326', 270), P('chios_soup')],
 85: [P('milk_station', cap=('Greece', 'American relief milk station', '1922')), F('C326', 375)],
 86: [P('lausanne', cap=('Lausanne', 'peace conference cartoon', '1923')), F('ST', 150), F('ST', 164)],
 87: [F('ST', 206, 'THE NEW FRIENDSHIP'), F('ST', 220), F('CO', 424), F('ST', 263)],
 88: [P('coogan', cap=('Jackie Coogan', 'child film star', 'Near East Relief campaign, 1924')), P('coogan_train'), F('WA', 70)],
 89: [F('WA', 96, 'GOLDEN RULE SUNDAY'), F('WA', 117), F('CO', 654)],
 90: [P('coolidge_rug', cap=('President Calvin Coolidge', 'receives the orphans\' rug', '4 December 1925')), F('WA', 30), F('WA', 43)],
 91: [P('ghazir_rug', cap=('The Armenian Orphan Rug', 'woven by orphan girls in Ghazir', 'given to President Coolidge, 1925')), P('coolidge_rug2'), F('CO', 1186)],
 92: [F('C326', 211.5, 'THE ORPHANS'), P('erzurum_boys'), F('H', 600)],
 93: [P('orph_barges', cap=('Near East Relief orphans', 'leaving Constantinople', '')), P('ner_farming'), F('H', 710)],
 94: [F('WP', 65, 'THE ANSWER'), F('WP', 761), F('WP', 250)],
 95: [F('H', 40, 'THE PRICE OF THE KEY'), F('H', 859), F('C656', 153)],
 96: [F('H', 690, 'THE CHOICE'), F('C326', 255), F('C326', 335)],
 97: [P('capitol', cap=('The US Capitol', 'Congress recognised the genocide', '2019')), P('biden', cap=('President Joe Biden', 'statement of 24 April 2021', '')), P('armenian_memorial')],
 98: [F('H', 925, 'ROBERT COLLEGE · BOSPORUS'), P('acg_faculty')],
 99: [F('H', 869, 'ANATOLIA · 1919'), F('H', 852), F('H', 330)],
 100: [F('RA', 1101, 'RE-ENACTMENT · "RAVISHED ARMENIA" (1919)'), F('RA', 1186), F('RA', 1294)],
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
SD = '/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/owlog/'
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
json.dump(used, open('/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/ow_used.json', 'w'))

"""Explicit beat-by-beat b-roll for Winton: every shot chosen to match its narration.
Where no matching archive film exists, fewer (longer) shots are used rather than unrelated footage."""
import json, math, subprocess, os
os.chdir('/home/user/Bukky-1/videos/winton_en')
GAP = float(os.environ.get('GAP', '1.3'))
beats = json.load(open('beats.json'))
fp = json.load(open('footage_plan.json'))
ov = json.load(open('photo_overrides.json'))
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}
SJ = json.load(open('media/photos/search.json'))
import re
META = {c['file']: c for k, v in SJ.items() if k != '__full__' for c in v if isinstance(c, dict) and c.get('file')}
def P(*names):
    out = []
    for n in names:
        f = n + '.jpg'
        assert f in META and os.path.exists('media/photos/' + f), f
        out.append({"file": f, **{k: re.sub(r'<[^>]+>', '', str(META[f].get(k, ''))).split(chr(10))[0].replace('commons: ', '').strip() for k in ('title', 'page', 'license', 'artist')}})
    return out
def F(s, ts, cb=None):
    fn = s if '.' in s else s + '.mp4'
    return [dict({"foot": [fn, t]}, **({"cropb": cb} if cb else {})) for t in ts]
KIN = lambda *t: F('kinder38', t, 0.2)
NS = lambda *t: F('nazistrike43', t)
WW = lambda *t: F('worldwar42', t)
SUD = lambda *t: F('sudeten38', t, 0.2)
CR = lambda *t: F('crisis38', t)
LON = lambda *t: F('london39', t)
HAM = lambda *t: F('ham38', t)
WAR = lambda *t: F('war39', t)
WB = lambda *t: F('westerbork44', t)
P30 = lambda *t: F('prague30', t, 0.2)
L36 = lambda *t: F('london36', t)

plan = {
 0: L36(410, 420) + KIN(8, 16, 24),
 1: KIN(40, 48, 56) + P('Kindertransport_children_arrival_1939_0'),
 2: L36(10) + L36(50),
 3: KIN(64, 72, 80),
 4: KIN(152, 160),
 5: KIN(224),
 6: NS(1298) + NS(1352) + P('Bank_of_England_1930s_0'),
 7: P30(96) + KIN(120) + KIN(264),
 8: KIN(256, 272, 288),
 10: WW(756, 764, 788, 796),
 11: NS(1310, 1328, 1340),
 12: WW(828, 844),
 13: P('Czechoslovak_refugees_1938_0', 'Munich_Agreement_1938_0') + P30(480),
 14: SUD(48, 64, 80) + P('Evian_Conference_1938_0', 'Evian_Conference_1938_1'),
 15: P('Evian_Conference_1938_2') + KIN(32, 168, 176),
 16: CR(72),
 17: CR(54) + P30(192) + L36(120),
 18: P('Kristallnacht_synagogue_2', 'Kristallnacht_synagogue_1'),
 19: L36(270, 290) + KIN(184, 192),
 20: KIN(200, 208, 216),
 21: KIN(88, 96, 104) + P('Harwich_1938_2'),
 23: P('Hampstead_2', 'Hampstead_0') + L36(140),
 24: HAM(10, 30, 60),
 25: L36(340) + P30(112, 128) + P('Praha_hlavn_n_dra__1'),
 26: P30(160, 176, 208),
 27: P30(224),
 29: P30(240, 256) + KIN(296),
 30: P30(272, 288) + KIN(304),
 31: KIN(312, 320, 328),
 32: L36(350, 360) + P30(304) + KIN(336),
 33: KIN(344) + P30(320, 336),
 35: KIN(352, 360) + L36(160),
 36: CR(108) + L36(180, 200),
 37: L36(220, 240) + P('Hampstead_1') + L36(80),
 38: L36(300, 320) + KIN(368),
 39: KIN(376, 384, 392),
 40: KIN(400, 408, 416),
 41: KIN(424) + L36(100, 260),
 42: CR(80) + L36(370, 380),
 43: NS(1382, 1394) + P('Hitler_Prague_Castle_1939_1') + NS(1448),
 44: SUD(640, 656),
 45: P30(592, 608) + KIN(136),
 46: P('Prague_1939_Jews_0') + SUD(672, 688) + P('Wenceslas_Square_1939_0') + SUD(800),
 47: P('Hitler_Prague_Castle_1939_0', 'Hitler_Prague_Castle_1939_2') + SUD(912),
 49: L36(30, 70),
 50: P('Bank_for_International_Settlements_Basel_0', 'Bank_for_International_Settlements_Basel_1') + L36(90),
 51: P('Bank_for_International_Settlements_Basel_2') + L36(110) + L36(130),
 52: P('Montagu_Norman_0', 'Montagu_Norman_2'),
 53: L36(150, 170) + KIN(144) + P30(144),
 55: P30(512, 528) + P('Praha_hlavn_n_dra__1') + KIN(104),
 56: SUD(928) + P30(608),
 57: KIN(232, 240),
 58: P('Praha_hlavn_n_dra__2') + KIN(128) + P30(520),
 59: L36(390, 400),
 60: L36(430, 440, 450, 460),
 61: KIN(248, 280, 432),
 62: P('Alf_Dubs_1', 'Alf_Dubs_2'),
 63: L36(470, 480),
 64: P30(928) + L36(490) + P('Theresienstadt_ghetto_0', 'Theresienstadt_ghetto_2'),
 65: P('Hugo_Marom_0', 'Theresienstadt_ghetto_1'),
 66: WB(302, 316, 386, 414),
 67: WB(442, 470) + P('Kindertransport_Liverpool_Street_memorial_2'),
 68: P('Pinkas_Synagogue_names_1', 'Pinkas_Synagogue_names_0', 'Pinkas_Synagogue_names_2'),
 70: P30(544) + KIN(112),
 71: WAR(56, 64) + WAR(130, 140),
 72: WAR(80, 100, 110),
 73: WB(484, 498, 512),
 75: L36(190, 210, 230, 250) + KIN(176),
 76: L36(280, 310) + KIN(360),
 77: SUD(784, 944),
 78: NS(1286) + L36(330) + KIN(216),
 80: WAR(210, 230, 240),
 81: P('Maidenhead_0', 'Maidenhead_1'),
 82: P('Nicholas_Winton_2007_2'),
 84: P('Nicholas_Winton_2007_0') + KIN(272),
 85: KIN(288, 304, 320),
 86: P('Esther_Rantzen_1') + KIN(328, 336),
 87: P('Kindertransport_2', 'Kindertransport_children_arrival_1939_1') + KIN(344, 352),
 88: P('Kindertransport_Liverpool_Street_memorial_0') + KIN(392, 400, 408),
 89: P('Order_of_the_White_Lion_2') + KIN(416),
 90: P('Esther_Rantzen_2') + P('Kindertransport_Liverpool_Street_memorial_1') + KIN(424),
 91: P('Nicholas_Winton_statue_Prague_station_1', 'Winton_Train_2009_0', 'Winton_Train_2009_1'),
 92: P('Winton_Train_2009_2') + P30(96) + KIN(376),
 93: P('Nicholas_Winton_statue_Prague_station_2') + P30(272),
 94: P('Nicholas_Winton_2007_1', 'Kindertransport_0') + KIN(296),
 96: NS(1316) + WW(780) + KIN(8),
 97: L36(500),
 98: WB(526, 540) + P('Pinkas_Synagogue_names_2'),
 99: WW(772) + WAR(90) + NS(1292),
}
DUP = {'Harwich_1938_1.jpg', 'Kindertransport_children_arrival_1939_2.jpg'}  # same picture as Evian_Conference_1938_2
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
    n = math.ceil(dur(i) / 5.6)
    need = min(n - 1 - (str(i) in fp), 6)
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
        e = got[0]
        if len(got) > 1: e['more'] = got[1:]
        br[str(i)] = e
json.dump(br, open('broll.json', 'w'), ensure_ascii=False, indent=1)
print('short', short)
print('skipped', skipped)
print('entries', len(br), 'foot', sum(json.dumps(v).count('"foot"') for v in br.values()), 'photo', sum(json.dumps(v).count('"file"') for v in br.values()))

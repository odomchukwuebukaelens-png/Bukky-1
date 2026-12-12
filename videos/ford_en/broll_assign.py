"""Explicit beat-by-beat b-roll for Ford: every beat gets footage/photos chosen to match its narration.
Header helpers (C, Rc, R, free, META, fp, beats, GAP) are taken from broll_plan.py."""
import json, math, subprocess, os
src = open('/home/user/Bukky-1/videos/ford_en/broll_plan.py').read()
exec(src.split('FS = lambda')[0])

def F(s, a, b, step=8, cb=None):
    fn = s if '.' in s else s + '.mp4'
    return [dict({"foot": [fn, t]}, **({"cropb": cb} if cb else {})) for t in range(a, b, step)]
MI = lambda a, b, s=8: F('mirror', a, b, s, 0.2)
FS = lambda a, b, s=8: F('fordstock', a, b, s, 0.2)
F24 = lambda a, b, s=8: F('ford2040', a, b, s, 0.2)
SEL = lambda a, b, s=10: F('fordselc', a, b, s)
B27 = lambda a, b, s=8: F('berlin27a', a, b, s, 0.18)
NP = lambda a, b, s=8: F('naziplan45', a, b, s)
NS = lambda a, b, s=8: F('nazistrike43', a, b, s)
YJ = lambda a, b, s=8: F('yourjob45', a, b, s)
BOR = lambda a, b, s=8: F('bor1', a, b, s)
WIL = lambda a, b, s=10: F('willow43', a, b, s)
PW = lambda a, b, s=10: F('postwar47', a, b, s)
P = lambda *f: C(*[x + '.jpg' for x in f])

plan = {
 0: NP(330, 352) + NP(426, 450) + NP(474, 490),
 1: P('Der_internationale_Jude_Ford_0') + NP(362, 372) + NP(490, 530),
 2: SEL(120, 300, 12) + FS(144, 208),
 3: P('The_International_Jew_Dearborn_2') + NP(538, 586),
 4: SEL(1080, 1100) + MI(320, 360),
 5: NP(602, 632),
 6: SEL(300, 480, 12) + F24(80, 96),
 7: P('Henry_Ford_1919_1') + SEL(480, 560, 12),
 8: MI(360, 440) + SEL(1100, 1110),
 9: FS(304, 320),
 10: MI(200, 236) + FS(336, 352),
 11: FS(352, 456) + FS(464, 528),
 12: SEL(560, 720, 12) + FS(576, 600),
 13: P('Highland_Park_Ford_Plant_assembly_line_1913_0', 'Highland_Park_Ford_Plant_assembly_line_1913_1') + F24(232, 248) + MI(840, 920),
 14: SEL(1760, 1960, 12),
 15: MI(240, 268) + SEL(200, 220) + MI(800, 840),
 16: FS(144, 208) + SEL(1000, 1040),
 17: P('Edsel_Ford_2') + F24(96, 136),
 18: P('Peace_Ship_Oscar_II_Ford_1915_0', 'Peace_Ship_Oscar_II_Ford_1915_1') + MI(1120, 1152) + MI(1200, 1240),
 19: MI(1160, 1200) + MI(1320, 1380) + MI(1040, 1080),
 20: SEL(1240, 1275) + SEL(1160, 1200),
 21: SEL(920, 1000) + SEL(1040, 1080),
 22: [],
 23: SEL(960, 1000) + MI(1600, 1640) + SEL(1560, 1600),
 24: SEL(1120, 1160) + SEL(1520, 1560),
 25: P('The_International_Jew_Dearborn_0') + SEL(1080, 1090) + MI(440, 480),
 26: MI(1920, 1960) + MI(320, 360) + MI(680, 720),
 27: P('Protocols_of_the_Elders_of_Zion_0', 'Protocols_of_the_Elders_of_Zion_2', 'Protocols_of_the_Elders_of_Zion_1') + MI(400, 440) + MI(1440, 1480) + SEL(800, 840),
 28: F24(256, 352) + P('Ford_dealership_1920s_0'),
 29: SEL(2080, 2240, 12) + F24(80, 90),
 30: SEL(2240, 2360, 12) + MI(1400, 1440) + MI(1520, 1600),
 31: P('The_International_Jew_Dearborn_1') + SEL(840, 880),
 32: B27(576, 700) + B27(1152, 1210),
 33: B27(744, 864) + B27(1080, 1130),
 34: NP(650, 666) + B27(1176, 1250) + B27(1368, 1420),
 35: SEL(800, 900) + MI(680, 720) + MI(960, 1000),
 36: SEL(2160, 2240) + SEL(1320, 1360) + SEL(1880, 1960),
 37: SEL(1520, 1560) + SEL(880, 920) + SEL(1640, 1700) + MI(1680, 1720),
 38: MI(1880, 1920) + MI(200, 236) + MI(1760, 1800),
 39: [],
 40: NP(474, 490) + NP(506, 538) + NP(570, 586),
 41: P('Beer_Hall_Putsch_1923_0') + NP(378, 392) + YJ(470, 500) + NP(442, 458),
 42: NP(554, 600) + NP(618, 640),
 43: NP(586, 618) + NP(666, 700),
 44: NP(634, 650) + NP(682, 712),
 45: P('Baldur_von_Schirach_Nuremberg_trial_0', 'Baldur_von_Schirach_Nuremberg_trial_2') + YJ(554, 566),
 46: YJ(578, 602) + NP(1146, 1160) + NP(874, 900),
 47: [],
 48: P('Aaron_Sapiro_0') + MI(1880, 1920) + MI(200, 240),
 49: SEL(1320, 1360) + SEL(1090, 1110),
 50: SEL(1280, 1320) + SEL(1200, 1240),
 51: SEL(1200, 1240) + SEL(1240, 1280),
 52: P('Dearborn_Independent_0') + F24(368, 448),
 53: SEL(1520, 1560) + SEL(1560, 1600) + SEL(1000, 1040) + SEL(920, 960) + F24(400, 448),
 54: [],
 55: B27(1392, 1430) + F24(144, 176) + B27(1104, 1128),
 56: NP(650, 666) + B27(1104, 1150) + B27(1200, 1240),
 57: YJ(470, 500) + NS(912, 940) + NP(906, 970),
 58: NP(762, 778) + NP(986, 1040) + NP(794, 842),
 59: [],
 60: B27(912, 1056),
 61: NS(1560, 1570) + NS(924, 946) + NS(1380, 1396) + NS(996, 1006),
 62: [],
 63: FS(144, 208) + P('Order_of_the_German_Eagle_1'),
 64: FS(176, 208),
 65: FS(16, 96) + P('Order_of_the_German_Eagle_0'),
 66: NS(1176, 1196) + NS(1092, 1110) + NS(960, 996),
 67: [],
 68: NS(1572, 1586) + NS(1652, 1672) + NS(1708, 1736),
 69: P('Willow_Run_bomber_plant_0') + WIL(16, 140) + P('Willow_Run_bomber_plant_1') + WIL(144, 300),
 70: P('Charles_Lindbergh_America_First_0') + FS(112, 128) + WIL(300, 330),
 71: BOR(1290, 1306) + BOR(1350, 1404) + NS(1560, 1572),
 72: P('Ford_V3000_0', 'Ford_V3000_2') + BOR(1660, 1720),
 73: BOR(1380, 1404) + BOR(1680, 1720),
 74: BOR(1770, 1786) + BOR(1710, 1726) + BOR(1800, 1830),
 75: BOR(1950, 1966) + B27(1008, 1032) + P('Ostarbeiter_2') + B27(960, 1000),
 76: B27(936, 944) + BOR(1652, 1660) + F24(176, 200),
 77: PW(200, 336),
 78: P('Fair_Lane_Ford_estate_1', 'Fair_Lane_Ford_estate_2') + FS(16, 96),
 79: FS(240, 256) + FS(48, 96) + SEL(1040, 1080),
 80: [],
 81: P('Ford_Werke_K_ln_2') + PW(340, 476),
 82: PW(558, 640),
 83: PW(640, 720),
 84: P('Ostarbeiter_1') + PW(720, 806),
 85: F24(96, 140) + F24(144, 176),
 86: MI(1600, 1640) + F24(64, 80) + MI(80, 120) + F24(176, 200),
 87: F24(64, 80) + MI(80, 120) + MI(1640, 1680),
 88: SEL(1520, 1560) + FS(240, 272) + MI(1640, 1720),
 89: F24(80, 96) + MI(1400, 1440) + SEL(1880, 1960),
 90: FS(288, 300),
 91: FS(256, 300),
 92: MI(1920, 1960) + MI(1320, 1360) + MI(960, 1000) + MI(520, 560),
 93: MI(680, 720) + MI(1440, 1480) + MI(960, 1040),
 94: SEL(1160, 1200) + SEL(1120, 1160),
 95: SEL(2240, 2360, 12) + F24(176, 200),
 96: MI(960, 1000) + MI(1920, 1960) + MI(560, 600),
 97: MI(400, 440) + MI(320, 360),
 98: FS(576, 600) + F24(368, 448) + SEL(1880, 1960),
 99: SEL(600, 720, 12) + FS(112, 128),
 100: BOR(1652, 1672) + NP(1162, 1274, 16),
}
REJ_DUP = {'Der_internationale_Jude_Ford_1.jpg', 'Der_internationale_Jude_Ford_2.jpg', 'Ford_Model_T_1910s_0.jpg'}
def dur(i):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + GAP
used_files, used_foot = set(), []
def ok(x):
    if 'file' in x: return x['file'] not in used_files and x['file'] not in REJ_DUP and x['file'] not in OVR
    s, t = x['foot']
    if not free(x): return False
    return all(not (s == a and abs(t - b) < 6) for a, b in used_foot)
br, short = {}, []
for b in beats:
    i = b['id']
    n = math.ceil(dur(i) / 5.6)
    need = n - 1 - (str(i) in fp)
    if n < 2 or need <= 0: continue
    got = []
    for x in plan[i]:
        if len(got) >= need: break
        if not ok(x): continue
        got.append(dict(x))
        if 'file' in x: used_files.add(x['file'])
        else: used_foot.append(tuple(x['foot']))
    if len(got) < need: short.append((i, need - len(got)))
    if got:
        e = got[0];
        if len(got) > 1: e['more'] = got[1:]
        br[str(i)] = e
json.dump(br, open('broll.json', 'w'), ensure_ascii=False, indent=1)
print('short', short)
print('entries', len(br), 'foot', sum(json.dumps(v).count('"foot"') for v in br.values()), 'photo', sum(json.dumps(v).count('"file"') for v in br.values()))

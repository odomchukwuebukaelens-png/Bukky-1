import json, os, math, subprocess
os.chdir('/home/user/Bukky-1/videos/canada')
beats = json.load(open('beats.json'))
fp = json.load(open('footage_plan.json'))
ov = json.load(open('photo_overrides.json')) if os.path.exists('photo_overrides.json') else {}

def Fo(src, *ts):
    return [{"foot": [src + ('' if '.' in src else '.mp4'), t]} for t in ts]

AS = json.load(open('media/photos/art_search.json'))
META = {c['file']: c for v in AS.values() for c in v if c.get('file')}
def Fi(*prefixes):
    out = []
    for p in prefixes:
        f = next((k for k in META if k.startswith('art_' + p)), None)
        if f and os.path.exists(f'media/photos/{f}'):
            out.append({"file": f, **{k: META[f][k] for k in ('title', 'page', 'license', 'artist') if k in META[f]}})
    return out

# clips already used as main footage (around t / t2) are excluded from the b-roll pools
taken = [(v['src'], v['t']) for v in fp.values()] + [(v['src'], v['t2']) for v in fp.values() if 't2' in v]
def free(x):
    s, t = x['foot']
    return all(not (s in (a, a + '.mp4') and b - 6 <= t <= b + 16) for a, b in taken)

R = lambda a, b, s=6: list(range(a, b + 1, s))
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}
pools = [
 (0, 7, Fo('cdninf99', 20, 80, 140) + Fo('montreal01', 16, 42) + Fo('seaway59b', 12, 36, 156) + Fo('royal39', 207)
  + Fi('Articles_page1', 'Peace_Arch', 'Ambassador_Bridge_2025a', 'Ottawa_ON', '20161003_09_Parliament', 'Montreal_Quebec_skyline', 'Quebec_City_in_September')),
 (8, 27, Fi('Nicholas_Pocock_Admiral', 'Nicholas_Pocock_Regatta', 'Nicholas_Pocock_The_Battle', 'Nicholas_Pocock_The_Frigate', 'British_colonies_1763', 'Benjamin_West_005', 'Battle_of_Quebec_1759',
  'Canadian_militiamen', 'Chappel_Montgomery', 'Benedict_Arnold_1color', 'Benedict_arnold_illustration', 'Joseph_Siffrein_Duplessis', 'Treaty_of_Paris_1783', 'Plaque_Trait',
  '100th_Regiment', 'War_of_1812_Montage', 'Portrait_of_Sir_Isaac_Brock', 'Brock_s_Monument', 'Push_on_brave_York', 'Alexander_Smyth', '4756_detroit', 'Battle_of_York_jpg', 'Battle_of_York_II',
  'Battle_of_Chateauguay', 'A_Sketch_of_the_battle', 'Battle_of_Lundy', 'The_Signing_of_the_Treaty_of_G', 'John_Quincy_Adams', 'James_Madison_jpg', '1811_Sharples', 'William_Hull_Portrait', 'William_Hull_jpg',
  'Mrs_James_Secord', 'Battle_of_Queenston_Heights_1812', 'British_Raid_On_Chesapeake', 'Battle_of_Queenston_Heights_Artist', 'Death_of_General_Brock', 'Edward_Walsh_Queenstown', 'Evans_before_Queenston', 'Battle_of_Lake_Erie_1963', 'Battle_of_Lake_Erie_painting', 'Black_Hoof', 'Guy_Carleton_Lord')),
 (28, 34, Fo('quebec01', 16, 36, 60, 84, 108, 132) + Fo('cdninf99', 50, 110, 170) + Fo('york01', 15, 33, 52, 76, 102) + Fo('montreal01', 24, 60, 80)
  + Fi('Allegorical_painting_depicting', 'Joseph_Brant_2', 'Chief_Joseph_Brant', '027_NB_BigNictau', 'A_black_wood_cutter', 'An_Act_Against_Slavery')),
 (35, 45, Fi('1815_Corn_Law', '1846_Anti_Corn_Law', 'Incendie_Parlement_Montreal', 'Parlement_Canada_Montr', '1LT_John_McIntosh_Kell', 'Edouard_Manet_056', 'A_still_bigger_claimant', 'Abraham_Lincoln_O_26', 'Stranger_s_guide', '87_William_England', '90_William_England', '91_William_England', '92_William_England_The_Victoria_Bridge_Montreal_jpg', '92_William_England_The_Victoria_Bridge_Montreal2', 'Montreal_1859', 'Kingston_Mills_Construction', 'Lower_Kingston_Mills_Grand', 'Lower_Kingston_Mills_with', 'Durand_Brager', 'USS_Kearsage_vs', '_douard_Manet_French', '_douard_Manet_Kearsarge', 'Unknown_artist_The_Market', 'Vue_de_Qu_bec_1850')),
 (56, 61, Fo('kl1', 15, 24) + Fo('kl2', 15, 24) + Fo('quebec01', 24, 48, 72, 96, 120) + Fi('Birds_Eye_View_City_of_Winnipeg', 'Holy_Trinity_Anglican', 'Map_showing_the_route_of_the_Duluth', 'Alexander_Henderson_Intercolon', 'Aishihik', 'ChilkootPass_GoldenStairs2', 'ChilkootPass_steps', 'Chilkoot_trail', 'Actresses_travelling', 'Alaska_boundary_dispute', 'British_Empire_1897', 'Canadian_Pacific_System', 'Donald_A_Smith_driving')),
 (46, 61, Fi('Battle_of_Eccles_Hill', 'Fathers_of_Confederation', 'Canada_provinces_1867', 'Adams_George_Archibald', 'Andrew_Archibald_Macdonald', 'Agnes_Macdonald', 'William_H_Seward', 'Alaska_purchase_jpg',
  'Oregoncountry', 'Polk_crop', 'James_K_Polk_restored', 'Canadian_Pacific_System', 'Donald_A_Smith_driving', 'Abies_lasiocarpa', 'Driving_last_spike_on', 'CharlottetownConference1864', 'Charlottetown_Conference_Delegates', 'Canadian_confederation_and_its', 'Fathers_of_Confederation_by_Robert', 'Peres_de_la_Confederation', 'QuebecConvention1864', 'The_Founders_of_Confederation', '1870_political_cartoon', 'Map_Shewing_Line', 'Alaska_Purchase_jpg', 'Czar_s_Ratification', 'Draft_for_Payment', 'Eduard_de_Stoeckl', 'Flickr_USCapitol_Alaskan', 'Landverkauf', 'Copy_of_the_Protocol')),
 (62, 72, Fo('york01', 24, 42, 64, 88, 110, 136, 150, 156) + Fo('montreal01', 30, 52, 72, 88) + Fo('cdninf99', 32, 62, 92, 122, 152, 182)
  + Fi('Compromise_of_1850', 'Chapultepec_jpg', '03_Antonio_L_pez', '1902_Colonial_Conference', 'Sir_Wilfrid_Laurier_Bain', 'Prime_Minister_Borden', 'William_Howard_Taft', '1908RepublicanPoster')),
 (73, 80, Fo('royal39', 6, 30, 90, 102, 138, 150, 171, 183, 213, 219, 246, 312) + Fo('royal39b', 9, 24, 36, 48, 60, 66)
  + Fo('quebec43', 6, 18, 36, 48, 60, 84, 132, 138, 150, 162, 186, 198, 210, 258, 276, 288, 378, 420, 438, 450, 462, 480, 498, 516, 534, 600, 624)
  + Fo('fdr43', 6, 15, 24, 36, 60) + Fo('quebec44', 42, 54, 66, 84, 96, 120) + Fo('qc44a', 6, 30, 72, 96, 132, 180, 210, 282, 330, 360, 402, 432, 450) + Fo('cdnmil43', 42, 48, 54, 66, 78, 90)
  + Fo('alhwy42', 72, 78) + Fo('alhwy44', 180, 192, 264, 288, 312, 336, 348, 432, 456, 480, 552, 576, 612, 696, 744, 804, 840, 864, 900, 936, 972, 1176, 1212, 1224, 1260, 1296, 1392, 1500, 1560, 1572, 1632, 1680, 1704, 1752, 1824, 1872, 1968)
  + Fo('seaway59', 3, 24, 30, 36) + Fo('seaway59b', 24, 144, 168, 240, 264, 276, 312, 336, 348, 420, 432, 516, 528) + Fo('expo67', 15, 21, 27, 33, 48, 63, 72, 84)
  + Fi('King_George_VI_and_Queen', 'FDR_George_VI', 'Quebec_conference_1943', 'Churchill_and_Anthony_Eden', 'William_Lyon_Mackenzie_King_19', 'William_Lyon_Mackenzie_King_at', 'AlaskaHWY', 'St_lawrence_seaway', 'Elizabeth_II_and_Lester', 'Biosphere_montreal', 'NORADBlast', 'CC_COSPRINGS')),
 (81, 85, Fi('President_Ronald_Reagan', 'Brian_Mulroney', 'Chrystia_Freeland', 'Obama_Pe_a_y_Harper', 'Prime_Minister_Trudeau', 'Boris_Johnson_and_Justin', '_G7Biarritz', 'Ambassador_Bridge_2025a', 'Aerial_Tour_of_Gordie',
  '0_ave_british_columbia', 'Mark_Carney_2025_03_17', 'Mark_Carney_neutral', 'Prabowo_Mark_Carney', 'Mark_Carney_Argentina')),
]
pools.append((86, 94, [x for _, _, p in pools[1:] for x in p]))
pools.insert(0, (70, 71, Fo('royal39', 141, 189, 195, 201, 228)))
pools.insert(0, (45, 45, [x for a, _, p in pools if a in (35, 46) for x in p]))
pools.insert(0, (72, 72, [x for _, _, p in pools[1:7] for x in p]))
pools = [(a, z, [x for x in p if ('file' in x and x['file'] not in OVR) or ('foot' in x and free(x))]) for a, z, p in pools]

def dur(i): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + 0.32
use = {}
def pick(pool, avoid):
    for x in sorted(pool, key=lambda x: use.get(json.dumps(x, sort_keys=True), 0)):
        k = json.dumps(x, sort_keys=True)
        if x.get('file') and x['file'] in avoid: continue
        if 'foot' in x and tuple(x['foot']) in avoid: continue
        if use.get(k, 0) > 0: continue
        use[k] = use.get(k, 0) + 1
        return dict(x)
br = {}
for b in beats:
    i = b['id']
    if b['type'] == 'mapanim': continue
    a, z, pool = next(p for p in pools if p[0] <= i <= p[1])
    d = dur(i); n = math.ceil(d / 5.6)
    entry, own = {}, set()
    if str(i) in fp: own.add((fp[str(i)]['src'], fp[str(i)]['t']))
    if n < 2:
        if entry: br[str(i)] = entry
        continue
    if not entry and str(i) not in fp:
        entry = pick(pool, own) or {}
        if 'foot' in entry: own.add(tuple(entry['foot']))
    more = []
    for _ in range(min(n - 2, 5)):
        e = pick(pool, own)
        if not e: break
        if 'foot' in e: own.add(tuple(e['foot']))
        if e.get('file'): own.add(e['file'])
        more.append(e)
    if more: entry['more'] = more
    br[str(i)] = entry
json.dump(br, open('broll.json', 'w'), ensure_ascii=False, indent=1)
reps = {k: v for k, v in use.items() if v > 1}
print('entries', len(br), 'foot items', sum(json.dumps(v).count('"foot"') for v in br.values()), 'repeats', len(reps))
for a, z, p in pools:
    need = sum(('foot' in v or 'file' in v) + len(v.get('more', [])) for k, v in br.items() if a <= int(k) <= z)
    print(a, z, 'pool', len(p), 'used slots', need)

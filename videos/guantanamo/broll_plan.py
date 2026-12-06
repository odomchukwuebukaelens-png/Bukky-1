import json, os, math, subprocess
os.chdir('/home/user/Bukky-1/videos/guantanamo')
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
    return all(not (s == a + '.mp4' and b - 6 <= t <= b + 16) for a, b in taken)


G44B,RA,HR,C59,IS,BR,INV,CR,RT,PR,OW,VD,C60='gitmo44b','rally59','havrally59','castro59','invscare60','breaks61','invaded61','crisis62','redthreat62','prisoners62','oneweek63','verdict63','cuba60'
R=lambda a,b,s=6: list(range(a,b+1,s))
pools = [
 (0, 7, Fo(OW, 36, 44, 324, 342, 360, 414) + Fo(HR, 6, 12, 16) + Fo(C59, 26, 120, 126) + Fo(G44B, 10, 22, 92, 228) + Fo(C60, 448) + Fo(PR, 3888, 3920)
  + Fo(OW, 1530, 1548) + Fo(C60, 454) + Fi('Guantanamo_bay_satellite', 'Guantanamo_jpg', 'Fidel_Castro_1950s_3x4', 'Jos_Mart_retrato')),
 (8, 24, Fo('cubvol98', 16, 22, 28, 34) + Fo('santiagotrail98', *R(16, 52)) + Fo('refugees98', 16, 22, 28) + Fo('road98', *R(14, 50)) + Fo('morro98', *R(16, 58))
  + Fo('roughemb98', 16, 22, 28, 34) + Fo('shafter98', 16, 22, 28, 34) + Fo('mainebur98', *R(20, 128, 12))
  + Fi('1896_03_28_Blanco', '18980216_Blown_Up', 'USS_Maine_ACR_1', 'Combate_en_Santiago', 'Almirante_Oquendo', 'Collage_infobox_for_Spanish', 'Hero_tales', '10000_Miles', 'LC_USZC4_2678', 'Valeriano_Weyler_bust', 'Platt_amendment_page_1', 'Puck112188c', 'PulitzerHearstWarYellowKids', 'RoughRiders_jpeg', 'San_Juan_Hill_by_Kurz', 'Painting_of_the_Battle_of_Las', 'Americans_going_to_the_front', 'Antonio_Maceo_jpg', 'An_illustrated_history', 'Administration_Building_Panama', '_Map_of_the_complete_island', 'Gen_Leonard_Wood', 'Orville_Hitchcock_Platt', 'Enmienda_Platt')),
 (25, 42, Fo('evac99', *R(70, 160, 10)) + Fo('leeproc99', 40, 46) + Fo(G44B, 16, 28, 34, 40, 96) + Fo(C60, 160, 166, 334, 340, 346, 454) + Fo(VD, 34, 40, 46, 52, 58) + Fo(HR, 28, 34, 40, 46)
  + Fi('1911_panorama_of_Marines', 'Guantanamo_Bay_Naval_Base_Cuba_1916', '1952_10_02_Guantanamo', 'Cuba_Transportation_and_Sugar', 'Sugar_Mill_Matanzas', 'TAFT1909', '1905_cartoon', '1920_Centro_Asturiano', '1933_Pentarchy', '1936_FDR', 'FDR_1944', '1952Batista', 'Batista2', 'Capitolio_havana', 'Fidel_Castro_and_his_men', '2012_02_Sierra_Maestra', 'Portrait_of_Tom_s', 'Theodore_Roosevelt_by', '1952_10_02_Guantanamo', 'Hotel_Nacional_de_Cuba_Areal', 'The_Hotel_Nacional_Havana', 'Moncadabarracks1953', 'Expedicionarios_del_yate')),
 (43, 58, Fo(RA, 30, 34) + Fo(C59, 114, 132) + Fo(IS, 24) + Fo(INV, 26, 32, 96, 102, 108, 114, 120) + Fo(CR, 84, 90, 96, 104, 110, 116) + Fo(RT, 4, 10, 16, 22, 60, 80, 100)
  + Fo(PR, 288, 672, 690, 708, 960, 1152, 1680, 4224, 4260, 4300, 4512) + Fo(VD, 408, 425, 1258) + Fo(C60, 768, 2592) + Fo(OW, 378, 396)
  + Fi('Dwight_D_Eisenhower', '04052016PlayaGiron', 'April9victims', 'Construccion_de_la_Plaza', 'NorthwoodsMemorandum', 'John_F_Kennedy_White_House', '1956_Press_Photo_Communist', 'Major_general_lansdale', 'Che_Guevara_Guerrillero')),
 (64, 64, Fi('ISS014_E_8888', 'ISS036_E_4074', 'Guantanamo_Bay_windmills')),
 (59, 68, Fo(CR, 150, 156, 162, 168, 174, 210, 216, 222, 228, 234, 240) + Fo(OW, 432, 450, 540, 558, 576, 594, 612, 630, 648, 774, 792, 810, 828, 846, 864, 882, 900, 918, 1206, 1314, 1332, 1368, 1404) + Fo(RT, 120, 140, 160)
  + Fi('1962_Cuba_Missiles', 'PGM_19A_Jupiter', 'Usaf_u2_750pix', 'Lyndon_B_Johnson_photo', 'USS_Tallulah')),
 (69, 72, Fo(VD, 187, 1377, 1581, 1037, 1054, 1071) + Fo(C60, 1216, 518, 2176, 2240, 2080) + Fo(OW, 306, 1494, 1512, 1566) + Fo(HR, 20) + Fi('_panoramio', 'Cipriano_Pontigo', 'Construccion_de_la_Plaza')),
 (73, 78, Fi('A_bike_taxi', 'Guantanamo_Bay_JTF160_1', 'Guantanamo_Bay_JTF160_2', 'Guantanamo_Bay_JTF160_3', 'Guantanamo_Bay_JTF160_4', 'JTF160_6', 'Hector_Lans', 'Tom_s_Pedro_Regalado', 'USCGC_Boutwell', 'USCGC_Thetis', 'USCGC_Valiant', 'USS_Moinester', 'Guantanamo_Haitian_refugee', 'SUNDOWN_AT_GUANTANAMO', 'Bill_Clinton_jpg', 'Cold_War_border', 'Coast_Guardsmen_with', 'ISS020_E_11672', 'ISS022_E_13056')),
 (79, 88, Fi('020110_N_6967M', 'Abandoned_Camp_X_Ray', 'Camp_X_Ray_in_present', 'Camp_X_Ray_7_Years_Later_DVIDS144177', 'Camp_X_Ray_7_Years_Later_DVIDS144178', 'Camp_XRay_in_2011', 'Camp_XRay_Sally_Port', 'Defense_gov_News_Photo_020127', 'Female_GI_observes', 'Former_Guantanamo_Bay_detention', 'Former_warden_Terry', 'Prisoner_lifted', 'Ammar_al_Baluchi', 'Guant_namo_Bay_20361533414', 'Guant_namo_Bay_20958065146',
  'Raul_castro_2015', 'Cumbre_de_la_Unidad', 'U_S_Flag_Flaps', 'Havanna_1973', 'Caimanera_20363148423', 'Caimanera_20363257723', 'Caimanera_20991735691', 'Camainera_Cuba_from', 'Guant_namo_Bay_20363217753', 'Guant_namo_Bay_20796342468', '250225_D_PM193', 'Official_Presidential_Portrait', 'One_of_the_Cuban_observation', 'ISS012_E_16792', 'ISS020_E_11671', 'ISS022_E_13055', 'DJI_0197')),
]
pools.append((89, 97, [x for _, _, p in pools[1:] for x in p]))
pools = [(a, z, [x for x in p if 'file' in x or free(x)]) for a, z, p in pools]

def dur(i): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audio/beats/beat_{i:03d}.mp3'])) + 0.32
use = {}
def pick(pool, avoid):
    for x in sorted(pool, key=lambda x: use.get(json.dumps(x, sort_keys=True), 0)):
        k = json.dumps(x, sort_keys=True)
        if x.get('file') and x['file'] in avoid: continue
        if 'foot' in x and tuple(x['foot']) in avoid: continue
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
        entry = pick(pool, own)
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

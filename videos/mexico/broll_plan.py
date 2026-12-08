import json, os, math, subprocess
os.chdir('/home/user/Bukky-1/videos/mexico')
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

def mix(*ls):
    out = []
    for k in range(max(len(l) for l in ls)):
        out += [l[k] for l in ls if k < len(l)]
    return out

R = lambda a, b, s=6: list(range(a, b + 1, s))
OVR = {v['file'] for v in ov.values() if isinstance(v, dict) and 'file' in v}
OVR |= {AS[b['params']['q']][0]['file'] for b in beats if b['type'] == 'photo' and str(b['id']) not in ov and AS.get(b['params']['q'])}
pools = [
 (0, 10, Fi('_Vista_de_la_Plaza_Mayor', 'American_Progress', 'Mexican_Cession_png', 'Gilman_United', 'Nebel_Mexican_War_04_Bombardment', 'Mexican_news_LCCN', 'Richard_Caton_Woodville_War_News_from_Mexico_2010_74_Crystal', 'American_Army_Entering_the_City', 'Vista_del_panorama_de_Mejico', 'Ignacio_Serrano_Catedral', 'M_xico_Pintoresco_El_Parian', 'Centraal_plein_in_Mexico', '_Patio_de_la_Real', 'Mapa_Mexico_1848', 'Archivo_Gral_del_Ayuntamiento_005', 'Treaty_of_Guadalupe_Hidalgo_Page_2')),
 (11, 21, Fi('Agustin_I', 'Abrazo_de_Acatempan', '108_of_A_Texas', 'Campaigns_of_the_Texas', '1847_watercolor', '18360409_Augusta', 'Alamo_1936', 'The_Battle_of_San_Jacinto', 'Hon_Sam_Houston', 'Catlin_Comanche', 'Comanche_Feats', 'John_Slidell_LA', 'John_Slidell_NARA', 'Polk_crop', 'JKP', 'A_trip_to_Mexico', '03_Antonio_L_pez', 'Antonio_Lopez_de_Santa_Anna_c1853', 'Alfred_Jacob_Miller', 'Stephen_Fuller_Austin', '1854_Alamo')),
 (22, 48, Fi('Nebel_Mexican_War_01', 'Nebel_Mexican_War_02', 'Nebel_Mexican_War_03', 'Nebel_Mexican_War_05', 'Nebel_Mexican_War_06', 'Nebel_Mexican_War_07', 'Nebel_Mexican_War_08', 'Nebel_Mexican_War_10', 'A_Cazadore', 'A_little_more_grape', 'Battle_of_Monterrey', 'Battle_of_Cerro_Gordo', 'Batalla_de_Churubusco', 'Attack_of_the_Gun_Boats', 'Intervenci_n_estadounidense', 'Molino_disposition', 'Stephen_W_Kearny', 'John_Charles_Fremont', 'Robert_F_Stockton', 'Hon_Robert_F_Stockton', 'Battle_of_R_o_San_Gabriel', 'George_Ballentine', '_Capt_Nathl_Lyon', 'Remember_Your_Regiment', 'Richard_Caton_Woodville_War_News_from_Mexico_2010_74v1', 'Richard_Caton_Woodville_self', 'James_Buchanan_cropped', 'Buchanan_Cabinet', 'Whig_harmony', '1839Whig', 'Abraham_Lincoln_by_Nicholas', 'Abraham_Lincoln_O_77', 'ALUMNO_FERNANDO', 'CSA_T1_1000', 'BattleofChapultepec_jpg', 'Attack_on_Chapultepec_Sept_13th', 'Attack_on_the_Castle_Chapultepec', 'Batalla_de_chapultepec_13', 'Chapultepec_Currier', 'Chapultepec1_jpg', 'Military_College_of_Chapultepec_jpg', 'Military_College_of_Chapultepec2', 'Nebel_Mexican_War_11', 'Gen_Robert_Edward_Lee', 'Attack_of_the_gun_boats_upon', 'Bombardment_of_Vera_Cruz_LCCN', 'Bombardment_of_Vera_Cruz_March_25th', 'Capitulation_of_Vera_Cruz', 'Col_Harneys_charge', 'Grand_salute_at_Vera_Cruz', 'HWUM_D327', 'Landing_of_the_American_forces', 'Major_General_Winfield_Scott_At', 'Naval_bombardment_of_Vera_Cruz', 'NH_65708', 'NH_76084', 'Adolphe_Jean_Baptiste_Bayot')),
 (49, 72, Fi('Treaty_of_Guadalupe_Hidalgo_last', '1850_Woman_and_Men', 'James_Marshall', 'California_Clipper', 'Don_Mariano_G_Vallejo', '_General_Vallejo', '_Charge_of_the_Caballeros', '_Protecting_The_Settlers', 'United_States_Mexico_border_map', 'Death_of_Genl_Z_Taylor', 'Portrait_of_Nicholas_Philip_Trist_1835', 'Treaty_of_Guadalupe_Hidalgo_Page_3', 'Treaty_of_Guadalupe_Hidalgo2222', 'SignPgGuadHil', 'Nicholas_Philip_Trist_seal', 'Boundary_between_the_United', '10_of_Four_Months', '_1850_MAP_OF_THE_GOLD', '1851_Tallis_Map', '1852_Duvotenay', '49ers_Camp', 'California_gold_miners_with_long_tom_cro', 'California_Gold_Rush_Caricature', 'California_Gold_Rush_handbill', '26_of_Captivity_of_the_Oatman', 'Map_of_the_Gadsden_Purchase', 'USA_Territorial_Growth_1860', 'EB9_United_States_historical', 'British_Library_digitised', 'Disturnell_Schroeter_Map', '_View_of_Santa_Fe_Plaza_in_the_1850s', 'CF1850_SACRAMENTO', 'Map_of_Texas_and_Part')),
 (73, 79, Fo('washday98', 18, 30) + Fi('Batalla_de_Puebla', 'Si_ge_de_Puebla', 'Fuerte_guadalupe', '13488_2_de_abril', 'Dell_Acqua', 'Porfirio_Diaz', 'BMEX_D285', '1891_Poor', 'Bernardo_Reyes_1909', 'Bernardo_Reyes_jpg', 'Hesiquio_Iriarte', 'Map_of_the_mexican_central', 'Mexico_mapa_de_las_lineas', 'Old_Mexico_and_her_lost', '425_of_Travels_in_Mexico')),
 (80, 86, mix(Fi('Francisco_I_Madero', 'AntireelecionistaPosada', 'Decena_tr_gica', 'Victoriano_Huerta', 'Emiliano_Zapata4', 'Cartel_de_recompensa', 'SS_Ypiranga', '1A1182101', 'U_S_Navy_Destroyers', 'Thomas_Woodrow_Wilson', 'View_of_Columbus', 'Herbert_Jermain', '1st_Aero_Squadron', 'General_John_Joseph_Pershing', '1916_10_10', 'Billete_de_10', 'VillaUncleSam', 'Zimmermann_Telegram', 'Cartoon_for_a_Telegram', 'Portrait_of_Venustiano', 'Obreg_n_Salido', 'Portada_Original', '100_Aniversario'), Fo('punitive16', 18, 30, 42, 54, 66, 84, 96, 108, 120, 138, 150, 168, 192, 204, 216, 240, 252, 264, 276, 300, 312, 324, 336, 348, 360) + Fo('villa14', 60, 78, 96, 108))),
 (87, 89, mix(Fi('Decreto_Expropiatorio', 'General_L_zaro_C_rdenas_del_R_o_jpg', 'Acercamiento', 'Fuente_de_Petr'), Fo('oil30', 462, 522, 562, 782, 962, 982, 1002) + Fo('fdr42', 150, 168, 186, 204, 222)) + mix(Fo('cdmx25', 64, 80, 136, 146, 200, 212, 392, 400), Fo('oldmex21', 40, 58, 66, 114, 122, 138, 186, 218, 234, 266, 300, 384, 456, 484), Fo('cdmx20', 18, 26, 42, 90, 98, 114, 170, 178, 226, 250, 266, 274))),
 (90, 90, mix(Fi('BraceroProgram', 'Bracero_Workers', 'P47_Escuadron', 'Mexican_Repatriation'), Fo('labor50', 8, 14, 26, 32, 38, 50, 56, 62, 70))),
 (95, 100, Fo('mex60', 6, 12, 20, 28, 36) + Fi('Carlos_Salinas', 'Ernesto_Zedillo_Ponce', 'Ernesto_Zedillo_jpg', 'Chrystia_Freeland', 'Obama_Pe_a', 'Pemex_gas', 'Cantarell', 'Tijuana', 'Z_calo', 'Catedral_y_Sagrario')),
]
pools.insert(0, (68, 72, Fi('Reynolds_s_Political_Map', 'Kansas_Free_Staters_Flag', 'Pro_Slavery_Border_Ruffians_Flag_1856', 'Dred_Scott_photograph', 'Abraham_Lincoln_inauguration_1861', 'Inauguration_of_Abraham_Lincoln_March_4', 'Bombardment_of_Fort_Sumter_Charleston', 'Interior_of_Fort_Sumter', 'Fort_Sumter_after', 'Gen_U_S_Grant_at_his_Cold_Harbor', 'Gen_Grant_staff', 'Lt_Gen_Ulysses_S_Grant_standing', 'Grant_Lee', 'Death_of_Genl_Z_Taylor', 'Portrait_of_Nicholas_Philip_Trist_1835', 'Map_of_the_Gadsden_Purchase', '26_of_Captivity_of_the_Oatman', 'Catlin_Comanche', 'Comanche_Feats')))
pools.insert(-1, (91, 94, [x for a, _, p in pools if a < 91 for x in p]))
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
short = []
for b in beats:
    i = b['id']
    if b['type'] == 'mapanim': continue
    n = math.ceil(dur(i) / 5.6); have = 1 + ('foot' in br.get(str(i), {}) or 'file' in br.get(str(i), {})) + len(br.get(str(i), {}).get('more', []))
    if str(i) in fp: have += 1
    if have < n: short.append((i, n - have))
print('short', short)
json.dump(br, open('broll.json', 'w'), ensure_ascii=False, indent=1)
reps = {k: v for k, v in use.items() if v > 1}
print('entries', len(br), 'foot items', sum(json.dumps(v).count('"foot"') for v in br.values()), 'repeats', len(reps))
for a, z, p in pools:
    need = sum(('foot' in v or 'file' in v) + len(v.get('more', [])) for k, v in br.items() if a <= int(k) <= z)
    print(a, z, 'pool', len(p), 'used slots', need)

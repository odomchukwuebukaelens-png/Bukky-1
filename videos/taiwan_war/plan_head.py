"""Hand-picked, beat-by-beat visuals for "Real Reason China Hasn't Invaded Taiwan".
Real film first (NARA, DVIDS, Universal, Big Picture); photos for people/events with no film.
Every film range is used once (checked). Writes beats.json, footage_plan.json, photo_overrides.json, broll.json."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/taiwan_war')
GAP = float(os.environ.get('GAP', '1.6'))
beats = json.load(open('beats_orig.json'))
META = {}
for f in ('media/photos/art.json',):
    J = json.load(open(f))
    for k, v in J.items():
        for c in (v if isinstance(v, list) else [v]):
            if isinstance(c, dict) and c.get('file'): META[c['file']] = c

SRC = {c: c for c in '''xi_biden xi_trump25 tsai16v km_soldier parade_cna ma_crowd sun4 sun5 cks_band wu_film armytaiwan assigntaiwan chiang60 chiang_km chiang_nike cq_drill dday dday_x dulles58 dv_chancel dv_finn21a dv_finn21b dv_finn24 dv_j16 dv_lcac1 dv_lcac2 dv_nimitz dv_pla1 dv_pla2 dv_pla3 dv_pla4 dv_pla5 dv_pla6 dv_pla7 dv_pla8 dv_unsafe dv_xian formosa61 fpatrol freechina59 gnt49 kinmen_def korea50 landing52 lkinmen58 mao natman52 newyear68 occ45 q7f1 q7f2 quemoy55 quemoy_alert quemoy_coast quemoy_drill reclaim redchina59 review49 spot60 taiwan_usia un50
 ckg_jfk tsai22 pelosi_land pelosi_tsai dpp24 moto1 t101 cks_guard cna_cmdo cna_resp cna_p3c cna_cm32 cna_km cna_ma tw2021 sun1 sun2 sun3 hk1 hk2 hk3 hk4 ua1 ua2 ua3 ua4 plan_col plan_col2 plan_fin plan_fin3 trump_bj1 trump_bj2 trump_bj3 xi_putin obama_xi takaichi'''.split()}
CROP = {'trump_bj1': 0.2, 'cna_cmdo': 0.14, 'plan_fin': 0.16, 'plan_fin3': 0.1, 'pelosi_land': 0.2, 'pelosi_tsai': 0.17, 'un50': 0.3}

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


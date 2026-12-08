import json, os
AS = json.load(open('media/photos/art_search.json'))
META = {c['file']: c for v in AS.values() for c in v if c.get('file')}
want = {
 "2": "Bundesarchiv_Bild_146_1970_083_42",
 "25": "Warenhaus_Tietz",
 "26": "Ullsteinhaus",
 "33": "Myron_Taylor",
 "36": "Interior_view_of_the_destroyed_Fasanenstrasse",
 "41": "Bundesarchiv_Bild_183_H28533",
 "45": "Bundesarchiv_Bild_101III_Schilf",
 "47": "Chaim_Rumkowski_Hans_Biebow",
 "50": "Exterieur_van_het_gebouw",
 "55": "17_maerz_1938",
 "70": "Treblinka_Rail",
 "72": "Kanada_Auschwitz",
 "75": "Bundesarchiv_Bild_183_1982_0114",
 "79": "Bundesarchiv_Bild_146_2007_0056",
}
extra = json.load(open('extra_overrides.json')) if os.path.exists('extra_overrides.json') else {}
want.update(extra)
ov = {}
for b, p in want.items():
    f = next((k for k in META if k.startswith('art_' + p)), None)
    if not f or not os.path.exists('media/photos/' + f): print('MISSING', b, p); continue
    ov[b] = {"file": f, **{k: META[f][k].strip() for k in ('title', 'page', 'license', 'artist') if k in META[f]}}
json.dump(ov, open('photo_overrides.json', 'w'), ensure_ascii=False, indent=1)
print(len(ov), 'overrides')

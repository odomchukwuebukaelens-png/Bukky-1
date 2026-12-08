import json, shutil, os, re
hp = '/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/hp'
A = json.load(open('media/photos/art_search.json'))
H = json.load(open(hp + '/art_search.json'))
for k, v in H.items():
    out = []
    for c in v:
        if isinstance(c, str) and 'Bild_146' not in c: continue
        if isinstance(c, str):
            m = re.search(r'Bild_146_(\d+)_(\d+)_(\d+)', c)
            c = {"file": c, "title": f"File:Bundesarchiv Bild 146-{m[1]}-{m[2]}-{m[3]}, Magdeburg, zerstörtes jüdisches Geschäft.jpg",
                 "page": "https://commons.wikimedia.org/wiki/Category:Kristallnacht_in_Magdeburg", "license": "CC BY-SA 3.0 de", "artist": "Bundesarchiv"}
        if c.get('file') and os.path.exists(hp + '/' + c['file']):
            shutil.copy(hp + '/' + c['file'], 'media/photos/' + c['file'])
            out.append(c)
    A[k] = out
json.dump(A, open('media/photos/art_search.json', 'w'), ensure_ascii=False, indent=1)
print({k: len(v) for k, v in H.items()})

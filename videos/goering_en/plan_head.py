"""Hand-picked, beat-by-beat visuals for "What Göring Told the Nuremberg Psychologist About the Jews".
Real film first (NARA, DVIDS, Universal, Big Picture); photos for people/events with no film.
Every film range is used once (checked). Writes beats.json, footage_plan.json, photo_overrides.json, broll.json."""
import json, os, re, subprocess, sys
os.chdir('/home/user/Bukky-1/videos/goering_en')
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

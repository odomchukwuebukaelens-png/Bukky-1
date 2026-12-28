"""Find phrase boxes (normalized) in OCR'd page images: /home/user/footage/grese/docs/<page>.tsv"""
import csv, re, difflib, functools
DOC = "/home/user/footage/grese/docs/"
def norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())
@functools.lru_cache(None)
def words(page):
    import cv2
    h, w = cv2.imread(DOC + page + ".png").shape[:2]
    out = []
    for r in csv.DictReader(open(DOC + page + ".tsv"), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r["level"] == "5" and r["text"].strip() and norm(r["text"]):
            x, y, ww, hh = (int(r[k]) for k in ("left", "top", "width", "height"))
            out.append((norm(r["text"]), x / w, y / h, (x + ww) / w, (y + hh) / h))
    return out
def find(page, phrase, nth=0):
    ws = words(page); q = [norm(x) for x in phrase.split() if norm(x)]; best = []
    for i in range(len(ws) - len(q) + 1):
        sc = sum(difflib.SequenceMatcher(None, a, ws[i + j][0]).ratio() for j, a in enumerate(q)) / len(q)
        best.append((sc, i))
    best.sort(reverse=True)
    hits = sorted([b for b in best if b[0] > 0.72], key=lambda b: b[1])
    if len(hits) <= nth: raise SystemExit(f"{page}: phrase not found {phrase!r} (best {best[0][0]:.2f})")
    i = hits[nth][1]; seg = ws[i:i + len(q)]
    return [round(min(s[1] for s in seg), 4), round(min(s[2] for s in seg), 4), round(max(s[3] for s in seg), 4), round(max(s[4] for s in seg), 4)]

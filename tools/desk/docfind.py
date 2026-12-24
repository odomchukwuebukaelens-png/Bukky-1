"""Find phrases on PDF pages (pdftotext -bbox) and draw labelled-grid check images.

find(bbox_html, page, phrase) -> normalized box [x0,y0,x1,y1] of the first match on that page (1-based).
check(img_path, boxes{label: box}, out) -> labelled 10x10 grid + target boxes + zoomed crops.
"""
import html
import re
import sys

import cv2
import numpy as np

_pages = {}


def _load(path):
    if path in _pages:
        return _pages[path]
    s = open(path, encoding="utf-8").read()
    pages = []
    for pm in re.finditer(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', s, re.S):
        w, h = float(pm.group(1)), float(pm.group(2))
        words = [(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in
                 re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', pm.group(3))]
        pages.append((w, h, words))
    _pages[path] = pages
    return pages


def norm(t):
    return re.sub(r"[^\w]", "", t.lower())


def find(path, page, phrase, nth=0):
    w, h, words = _load(path)[page - 1]
    toks = [norm(t) for t in phrase.split() if norm(t)]
    seq = [norm(x[4]) for x in words]
    hits = []
    for i in range(len(seq)):
        j, k = i, 0
        while k < len(toks) and j < len(seq):
            if not seq[j]:
                j += 1
                continue
            if seq[j] != toks[k] and not (k == len(toks) - 1 and seq[j].startswith(toks[k])) \
                    and not (k == 0 and seq[j].endswith(toks[k])):
                break
            j += 1
            k += 1
        if k == len(toks):
            ws = [words[m] for m in range(i, j)]
            hits.append([min(x[0] for x in ws) / w, min(x[1] for x in ws) / h,
                         max(x[2] for x in ws) / w, max(x[3] for x in ws) / h])
    if len(hits) <= nth:
        raise KeyError(f"{phrase!r} not found on page {page} of {path}")
    return hits[nth]


def find_all(path, page, phrase):
    out, k = [], 0
    while True:
        try:
            out.append(find(path, page, phrase, k))
        except KeyError:
            return out
        k += 1


def union(*bs):
    return [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)]


def below(path, page, phrase, ref):
    """First match of phrase whose top is just below ref box (same column)."""
    c = [b for b in find_all(path, page, phrase) if b[1] > ref[1] and abs(b[0] - ref[0]) < 0.25]
    c.sort(key=lambda b: b[1])
    return c[0]


def check(img_path, boxes, out):
    im = cv2.imread(img_path)
    h, w = im.shape[:2]
    g = im.copy()
    for k in range(1, 10):
        cv2.line(g, (int(w * k / 10), 0), (int(w * k / 10), h), (200, 120, 0), 2)
        cv2.line(g, (0, int(h * k / 10)), (w, int(h * k / 10)), (200, 120, 0), 2)
    for k in range(10):
        for j in range(10):
            cv2.putText(g, f"{chr(65 + j)}{k}", (int(w * j / 10) + 6, int(h * k / 10) + 34),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.1, (200, 120, 0), 2)
    crops = []
    for lab, b in boxes.items():
        x0, y0, x1, y1 = int(b[0] * w), int(b[1] * h), int(b[2] * w), int(b[3] * h)
        cv2.rectangle(g, (x0 - 4, y0 - 4), (x1 + 4, y1 + 4), (0, 0, 230), 4)
        cv2.putText(g, lab, (x0, max(30, y0 - 10)), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 0, 230), 3)
        pad = 40
        c = im[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad].copy()
        cv2.rectangle(c, (pad - 4 if x0 >= pad else x0 - 4, pad - 4 if y0 >= pad else y0 - 4),
                      (c.shape[1] - pad + 4, c.shape[0] - pad + 4), (0, 0, 230), 2)
        s = 900 / max(1, c.shape[1])
        c = cv2.resize(c, None, fx=s, fy=s)
        cv2.putText(c, lab, (8, 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 230), 2)
        crops.append(c)
    left = cv2.resize(g, (int(w * 1600 / h), 1600))
    if crops:
        col = np.vstack([np.pad(c, ((6, 6), (0, 900 - c.shape[1]), (0, 0)), constant_values=255) for c in crops])
        if col.shape[0] < 1600:
            col = np.pad(col, ((0, 1600 - col.shape[0]), (0, 0), (0, 0)), constant_values=255)
        else:
            col = cv2.resize(col, (int(col.shape[1] * 1600 / col.shape[0]), 1600))
        left = np.hstack([left, col])
    cv2.imwrite(out, left, [cv2.IMWRITE_JPEG_QUALITY, 85])


if __name__ == "__main__":
    print(find(sys.argv[1], int(sys.argv[2]), " ".join(sys.argv[3:])))

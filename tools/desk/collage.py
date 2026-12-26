"""Vox / Johnny Harris collage pieces for the desk engine.

- cutout(img): real photo -> halftone paper cutout (person isolated with rembg, white scissor margin), BGRA.
- Board: a "living poster" plate; pieces (photo/cutout/doc/type/stamp) slide in from the frame sides one by one, pins, red string.
- MatchCut: one word held fixed centre-frame while the document behind it hard-cuts (text match cut).
All content is real archive material; nothing is generated.
"""
import math
import os

import cv2
import numpy as np

from look import PAPER, FONTS, photocopy, print_photo, trim_border, with_shadow
import marks as MK

RED = MK.RED
MUSTARD = np.array([0.08, 0.48, 0.78], np.float32)        # BGR mustard accent
_CUT_CACHE = os.path.expanduser("~/.cache/desk_cutouts")


def halftone(gray, cell=7, angle=45):
    """Amplitude-modulated dot screen of a float gray image (0 black..1 white)."""
    h, w = gray.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(angle)
    u = (xx * math.cos(a) + yy * math.sin(a)) / cell
    v = (-xx * math.sin(a) + yy * math.cos(a)) / cell
    du, dv = u - np.floor(u) - 0.5, v - np.floor(v) - 0.5
    d = np.sqrt(du * du + dv * dv) / 0.7071               # 0 centre .. 1 corner
    dark = 1.0 - cv2.GaussianBlur(gray, (0, 0), cell * 0.35)
    ink = (d < np.sqrt(np.clip(dark, 0, 1)) * 1.02).astype(np.float32)
    ink = cv2.GaussianBlur(ink, (0, 0), 0.6)
    return np.clip(1.0 - 0.88 * ink, 0, 1)


_SESS = {}


def _alpha(img, key, model="human"):
    os.makedirs(_CUT_CACHE, exist_ok=True)
    p = os.path.join(_CUT_CACHE, key + ("" if model == "human" else "_" + model) + ".png")
    if os.path.exists(p):
        return cv2.imread(p, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0
    from rembg import remove, new_session
    name = {"human": "u2net_human_seg", "general": "isnet-general-use"}[model]
    if name not in _SESS:
        _SESS[name] = new_session(name)
    rgba = remove(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), session=_SESS[name])
    a = np.asarray(rgba)[..., 3]
    cv2.imwrite(p, a)
    return a.astype(np.float32) / 255.0


def cutout(src, crop=None, maxpx=1400, margin=0.018, seed=5, accent=False, model="human"):
    """Halftone cutout of the people in a real photo. Returns premultiplied BGRA float32 (with white margin)."""
    im = cv2.imread(src, cv2.IMREAD_COLOR)
    if crop:
        h, w = im.shape[:2]
        x0, y0, x1, y1 = crop
        im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    f = min(1.0, maxpx / max(im.shape[:2]))
    if f < 1:
        im = cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    elif max(im.shape[:2]) < 700:                           # small crops: upscale before segmenting
        g = 900 / max(im.shape[:2])
        im = cv2.resize(im, None, fx=g, fy=g, interpolation=cv2.INTER_CUBIC)
    import hashlib
    key = hashlib.md5(repr((os.path.basename(src), tuple(crop or ()), im.shape)).encode()).hexdigest()[:14]
    a = _alpha(im, key, model)
    a = (cv2.GaussianBlur(a, (0, 0), 1.2) > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a)
    if n > 1:                                               # keep sizeable blobs only
        keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 0.04 * st[1:, cv2.CC_STAT_AREA].max()]
        a = np.isin(lab, keep).astype(np.uint8)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    lo, hi = np.percentile(g[a > 0], 2) if a.any() else 0, np.percentile(g[a > 0], 98) if a.any() else 1
    g = np.clip((g - lo) / max(1e-3, hi - lo), 0, 1)
    ht = halftone(g)
    ink = ht[..., None] * (np.array([0.93, 0.95, 0.96], np.float32) if not accent else MUSTARD * 0.5 + 0.5)
    m = int(max(6, margin * max(im.shape[:2])))
    pad = m + 4
    a = cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT, 0)
    ink = cv2.copyMakeBorder(ink, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(1, 1, 1))
    rng = np.random.default_rng(seed)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * m + 1, 2 * m + 1))
    outer = cv2.dilate(a, k)
    # scissor-cut wobble: jitter the outline polygon
    cs, _ = cv2.findContours(outer, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    outer = np.zeros_like(outer)
    for c in cs:
        c = cv2.approxPolyDP(c, 0.006 * max(a.shape), True).astype(np.float32)
        c += rng.normal(0, 1.2, c.shape).astype(np.float32)
        cv2.fillPoly(outer, [c.astype(np.int32)], 1, cv2.LINE_AA)
    col = np.where(a[..., None] > 0, ink, PAPER * 1.01).astype(np.float32)
    al = cv2.GaussianBlur(outer.astype(np.float32), (0, 0), 0.8)
    out = np.dstack([col * al[..., None], al]).astype(np.float32)
    ys, xs = np.nonzero(al > 0.02)                          # trim to the cut line, so w/h mean the object itself
    if len(ys):
        out = out[max(0, ys.min() - 3):ys.max() + 4, max(0, xs.min() - 3):xs.max() + 4]
    return out


def _premul(rgb, alpha=None):
    a = np.ones(rgb.shape[:2], np.float32) if alpha is None else alpha
    return np.dstack([rgb * a[..., None], a]).astype(np.float32)


def type_strip(text, size=54, seed=3, color=None):
    """Typewriter label strip (Special Elite) on paper."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(os.path.join(FONTS, "SpecialElite-Regular.ttf"), size)
    lines = text.split("\n")
    bw = max(f.getbbox(l)[2] for l in lines)
    lh = int(size * 1.35)
    w, h = bw + int(size * 1.2), lh * len(lines) + int(size * 0.8)
    im = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        d.text((int(size * 0.6), int(size * 0.35) + i * lh), l, font=f, fill=30)
    rgb = photocopy(cv2.cvtColor(np.asarray(im), cv2.COLOR_GRAY2BGR), seed, (1, 99.9))
    if color is not None:
        rgb = rgb * 0.0 + PAPER * (rgb > 0.5) + color * (rgb <= 0.5)
    return _premul(rgb.astype(np.float32))


def stamp(text, size=80, color=RED, seed=9):
    """Rubber stamp: red boxed caps with worn ink, transparent paper."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(os.path.join(FONTS, "SpecialElite-Regular.ttf"), size)
    bb = f.getbbox(text)
    w, h = bb[2] - bb[0] + size, bb[3] - bb[1] + int(size * 0.9)
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    lw = max(4, size // 14)
    d.rectangle([lw, lw, w - lw - 1, h - lw - 1], outline=255, width=lw)
    d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=255)
    a = np.asarray(im).astype(np.float32) / 255.0
    rng = np.random.default_rng(seed)
    wear = cv2.GaussianBlur(rng.random(a.shape).astype(np.float32), (0, 0), 2.0)
    a = a * np.clip((wear - 0.25) * 3.0, 0.35, 1.0) * 0.9
    rgb = np.ones(a.shape + (3,), np.float32) * color
    return _premul(rgb, a)


def doc_piece(src, crop=None, maxpx=1300, seed=4):
    im = trim_border(cv2.imread(src, cv2.IMREAD_COLOR))
    if crop:
        h, w = im.shape[:2]
        x0, y0, x1, y1 = crop
        im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    f = min(1.0, maxpx / max(im.shape[:2]))
    if f < 1:
        im = cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    return _premul(photocopy(im, seed).astype(np.float32))


def photo_piece(src, crop=None, maxpx=1100, seed=6):
    im = trim_border(cv2.imread(src, cv2.IMREAD_COLOR))
    if crop:
        h, w = im.shape[:2]
        x0, y0, x1, y1 = crop
        im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    f = min(1.0, maxpx / max(im.shape[:2]))
    if f < 1:
        im = cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    c, _ = print_photo(im, seed)
    return _premul(c.astype(np.float32))


def shadowed(piece, blur=10, off=(8, 12), k=0.32):
    """Add a soft drop shadow (premultiplied BGRA in, out, padded)."""
    p = blur * 3 + max(off)
    h, w = piece.shape[:2]
    out = np.zeros((h + 2 * p, w + 2 * p, 4), np.float32)
    a = np.zeros((h + 2 * p, w + 2 * p), np.float32)
    a[p + off[1]:p + off[1] + h, p + off[0]:p + off[0] + w] = piece[..., 3]
    a = cv2.GaussianBlur(a, (0, 0), blur) * k
    out[..., 3] = a
    reg = out[p:p + h, p:p + w]
    out[p:p + h, p:p + w] = piece + reg * (1 - piece[..., 3:4])
    return out


def over(dst, src, x, y, scale=1.0, rot=0.0, alpha=1.0):
    """Composite premultiplied BGRA src (centre at x,y) onto float BGR dst with scale/rotation."""
    h, w = src.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, scale)
    M[0, 2] += x - w / 2
    M[1, 2] += y - h / 2
    H2, W2 = dst.shape[:2]
    cs = np.float32([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]]) @ M.T
    x0, y0 = int(max(0, cs[:, 0].min() - 2)), int(max(0, cs[:, 1].min() - 2))
    x1, y1 = int(min(W2, cs[:, 0].max() + 2)), int(min(H2, cs[:, 1].max() + 2))
    if x1 <= x0 or y1 <= y0:
        return
    M[0, 2] -= x0
    M[1, 2] -= y0
    wv = cv2.warpAffine(src, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * alpha
    dst[y0:y1, x0:x1] = wv[..., :3] + dst[y0:y1, x0:x1] * (1 - wv[..., 3:4])


SLIDE = 0.5          # seconds a board piece takes to slide in from the nearest frame edge


class Board:
    """Build-on assembly board. spec keys: w,h (layer px), title, pieces[], strings[]."""

    def __init__(self, s, seed=11):
        self.s = s
        self.W, self.H = s.get("w", 2400), s.get("h", 1350)
        rng = np.random.default_rng(seed)
        base = np.ones((self.H, self.W, 3), np.float32) * np.array([0.80, 0.885, 0.93], np.float32)   # manila card
        n = cv2.GaussianBlur(rng.normal(0, 1, (self.H // 4, self.W // 4)).astype(np.float32), (0, 0), 3)
        base *= (1 + 0.025 * cv2.resize(n, (self.W, self.H)))[..., None]
        if s.get("scene"):                                   # a Vox scene: plain cream desk, no grid, no pins
            base = np.ones((self.H, self.W, 3), np.float32) * np.array([0.886, 0.933, 0.961], np.float32)
            base *= (1 + 0.02 * cv2.resize(n, (self.W, self.H)))[..., None]
            for p in s.get("pieces", []):
                p.setdefault("pin", False)
        else:
            step = 90                                        # faint blueprint grid
            for x in range(0, self.W, step):
                base[:, x:x + 2] *= 0.95
            for y in range(0, self.H, step):
                base[y:y + 2, :] *= 0.95
        self.base = base
        self.pieces = []
        for i, p in enumerate(s.get("pieces", [])):
            t = p["type"]
            if t == "cutout":
                im = cutout(p["src"], p.get("crop"), seed=20 + i, accent=p.get("accent", False), model=p.get("model", "human"))
            elif t == "photo":
                im = photo_piece(p["src"], p.get("crop"), seed=20 + i)
            elif t == "doc":
                im = doc_piece(p["src"], p.get("crop"), seed=20 + i)
            elif t == "type":
                im = type_strip(p["text"], p.get("size", 54), seed=20 + i)
            elif t == "stamp":
                im = stamp(p["text"], p.get("size", 80), MUSTARD if p.get("mustard") else RED, seed=20 + i)
            else:
                raise SystemExit("board piece type " + t)
            wpx = p["w"] * self.W
            sc = wpx / im.shape[1]
            sc = min(sc, (p.get("h") or 0.9) * self.H / im.shape[0])
            im = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
            if t != "stamp":
                im = shadowed(im)
            self.pieces.append((p, im))
        self.cache = {}

    def pin_xy(self, i):
        p, im = self.pieces[i]
        x, y = p["x"] * self.W, p["y"] * self.H
        return x + p.get("pin_dx", 0) * im.shape[1], y - im.shape[0] * 0.38 + p.get("pin_dy", 0) * im.shape[0]

    def _pin(self, img, x, y):
        cv2.circle(img, (int(x + 3), int(y + 5)), 15, (0.55, 0.55, 0.55), -1, cv2.LINE_AA)
        cv2.circle(img, (int(x), int(y)), 14, tuple(float(v) for v in RED), -1, cv2.LINE_AA)
        cv2.circle(img, (int(x - 4), int(y - 4)), 4, (0.85, 0.85, 0.95), -1, cv2.LINE_AA)

    def _string(self, img, i, j, prog, k):
        (xa, ya), (xb, yb) = self.pin_xy(i), self.pin_xy(j)
        n = 80
        s = np.linspace(0, 1, n)
        sag = 0.06 * math.hypot(xb - xa, yb - ya)
        pts = np.stack([xa + (xb - xa) * s, ya + (yb - ya) * s + sag * 4 * s * (1 - s)], 1)
        x0, y0 = np.floor(pts.min(0) - 40).astype(int)
        x1, y1 = np.ceil(pts.max(0) + 40).astype(int)
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(self.W, x1), min(self.H, y1)
        msk = MK.pencil_mask((y1 - y0, x1 - x0), pts - [x0, y0], float(prog), 7, 300 + k)
        img[y0:y1, x0:x1] = MK.multiply(img[y0:y1, x0:x1], msk, RED, 1.0)

    def at(self, t):
        landed = tuple(i for i, (p, _) in enumerate(self.pieces) if t >= p["at"] + SLIDE and not p.get("drift"))
        strs = self.s.get("strings", [])
        done = tuple(k for k, st in enumerate(strs) if t >= st["at"] + st.get("dur", 0.9))
        key = (landed, done)
        if key not in self.cache:
            if len(self.cache) > 6:
                self.cache.clear()
            img = self.base.copy()
            for i in landed:
                p, im = self.pieces[i]
                over(img, im, p["x"] * self.W, p["y"] * self.H, 1.0, p.get("rot", 0))
            for k in done:
                self._string(img, strs[k]["a"], strs[k]["b"], 1.0, k)
            for i in landed:
                if self.pieces[i][0].get("pin", True) and self.pieces[i][0]["type"] != "stamp":
                    self._pin(img, *self.pin_xy(i))
            self.cache[key] = img
        img = self.cache[key]
        active = [i for i, (p, _) in enumerate(self.pieces) if p["at"] <= t < p["at"] + SLIDE]
        drifting = [i for i, (p, _) in enumerate(self.pieces) if p.get("drift") and t >= p["at"] + SLIDE]
        if drifting:
            img = img.copy()
            for i in drifting:
                p, im = self.pieces[i]
                dt = t - p["at"] - SLIDE
                dx, dy = p["drift"]
                over(img, im, (p["x"] + dx * dt) * self.W, (p["y"] + dy * dt) * self.H, 1.0,
                     p.get("rot", 0) + 1.2 * math.sin(dt * 2.4) * p.get("wobble", 0))
        actstr = [k for k, st in enumerate(strs) if st["at"] <= t < st["at"] + st.get("dur", 0.9)]
        if not active and not actstr:
            return img
        img = img.copy() if not drifting else img
        for i in active:
            p, im = self.pieces[i]
            u = (t - p["at"]) / (0.3 if p["type"] == "stamp" else SLIDE)
            if p["type"] == "stamp" and u >= 1:
                u = 1.0
            e = 1 - (1 - u) ** 3
            if p["type"] == "stamp":
                over(img, im, p["x"] * self.W, p["y"] * self.H, 1.6 - 0.6 * e, p.get("rot", 0), min(1, u * 2.5))
            elif p.get("enter") == "pop":
                k = 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2
                over(img, im, p["x"] * self.W, p["y"] * self.H, max(0.02, k), p.get("rot", 0), min(1, u * 3))
            else:
                x, y = p["x"] * self.W, p["y"] * self.H
                side = p.get("enter") or min((("left", x), ("right", self.W - x), ("top", y), ("bottom", self.H - y)),
                                             key=lambda q: q[1])[0]
                vx, vy = {"left": (-1, 0), "right": (1, 0), "top": (0, -1), "bottom": (0, 1)}[side]
                d = (max(im.shape[:2]) * 0.6 + (x if vx < 0 else self.W - x if vx > 0 else y if vy < 0 else self.H - y))
                k = 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2      # back-out: overshoot ~6 %, settle
                over(img, im, x + vx * d * (1 - k), y + vy * d * (1 - k), 1.0,
                     p.get("rot", 0) + 5 * vx * (1 - min(1, k)) - 3 * vy * (1 - min(1, k)), 1.0)
        for k in actstr:
            st = strs[k]
            self._string(img, st["a"], st["b"], (t - st["at"]) / st.get("dur", 0.9), k)
        return img


class MatchCut:
    """Text match cut: frames [{src, box:[x0,y0,x1,y1] of the word in the page (normalized)}]."""

    def __init__(self, s, W=1920, H=1080):
        self.s = s
        self.frames = []
        wh = s.get("word_h", 120)
        for i, fr in enumerate(s["frames"]):
            im = cv2.imread(fr["src"], cv2.IMREAD_COLOR)
            ph, pw = im.shape[:2]
            x0, y0, x1, y1 = fr["box"]
            bx0, by0, bx1, by1 = x0 * pw, y0 * ph, x1 * pw, y1 * ph
            sc = wh / max(4.0, by1 - by0)
            cxw, cyw = (bx0 + bx1) / 2, (by0 + by1) / 2
            M = np.float32([[sc, 0, W / 2 - cxw * sc], [0, sc, H / 2 - cyw * sc]])
            pc = photocopy(im, 40 + i)
            out = cv2.warpAffine(pc, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                                 borderValue=tuple(float(v) for v in PAPER))
            hw, hh = (bx1 - bx0) * sc / 2 + 26, wh / 2 + 22
            box = (W / 2 - hw, H / 2 - hh, W / 2 + hw, H / 2 + hh)
            path = MK.circle_path(box, 70 + i)
            msk = MK.pencil_mask((H, W), path, 1.0, 9, 70 + i)
            out = MK.multiply(out, msk, RED, 0.95)
            self.frames.append(out.astype(np.float32))
        self.hold = s.get("hold", 0.5)

    def at(self, t):
        i = min(len(self.frames) - 1, int(max(0.0, t) / self.hold))
        return self.frames[i]

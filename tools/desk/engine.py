"""Desk documentary renderer (numpy + OpenCV -> ffmpeg). 1920x1080, 30 fps, animated on twos.

usage: python3 engine.py <shots.json> <out.mp4> [--poses a:b] [--scale 0.5] [--still t1,t2,... --stilldir d]
shots.json: {"duration": s, "shots": [ {t0, t1, kind, ...}, ... ]}  (see docs/vox_harris_style.md)
"""
import json
import math
import os
import subprocess
import sys

import cv2
cv2.setNumThreads(1)
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from look import (W, H, PAPER, FONTS, desk_tile, grid_patch, trim_border, photocopy, print_photo, add_creases,
                  with_shadow, Finish)
import marks as MK
import geo
import collage

POSE_FPS = 12
CREEP = 0.006          # slow creep in after every landing (per second)
CREEP_MAX = 0.07


def ease_strong(x):                       # speed ramp: slow, fast middle, slow landing
    return float(MK.ease_io(x, 4.0))


def ease_back(x, o=1.25):                 # overshoot then settle (pieces sliding in)
    x = min(1.0, max(0.0, x))
    return 1 + (o + 1) * (x - 1) ** 3 + o * (x - 1) ** 2


def ease_glide(x):                        # flowing glide across the desk
    x = min(max(x, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * x) if x < 1 else 1.0


# ---------------- camera ----------------
WIPE = 0.55          # s; map country fill wipes on left->right
SHAKE = 2.2          # px; tiny posterized camera drift so held frames never sit dead still


class Camera:
    def __init__(self, pose):
        self.moves = [(-1e9, 0.0, pose, pose, "none")]   # (t_start, dur, from, to, ease)

    def raw(self, t):
        i = max(k for k, m in enumerate(self.moves) if m[0] <= t) if t >= self.moves[0][0] else 0
        ts, d, a, b, e = self.moves[i]
        if d > 0 and t < ts + d:
            u = (t - ts) / d
            k = ease_strong(u) if e == "strong" else ease_glide(u)
            z = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * k)
            return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, z), True, u
        land = ts + d
        c = min(CREEP * max(0.0, t - land), CREEP_MAX)
        z = b[2] * (1 + c)
        q = math.floor(t * 6) / 6.0                 # handheld wiggle, posterized to 6 fps (JH "shake" layer)
        jx = SHAKE * (math.sin(q * 7.3) + 0.6 * math.sin(q * 2.9 + 1.1)) / z
        jy = SHAKE * (math.sin(q * 5.1 + 0.4) + 0.6 * math.sin(q * 3.7 + 2.0)) / z
        return (b[0] + jx, b[1] + jy, z), False, 1.0

    def add(self, ts, dur, to, ease="strong"):
        frm, _, _ = self.raw(ts)
        self.moves.append((ts, dur, frm, to, ease))

    def cut(self, ts, to):
        self.moves.append((ts, 0.0, to, to, "none"))


# ---------------- items ----------------
def load_img(path):
    im = cv2.imread(path, cv2.IMREAD_COLOR)
    if im is None:
        raise SystemExit("cannot read " + path)
    return im


class Item:
    """Something lying on the desk. layer: premultiplied BGRA float32 incl. shadow pad."""

    def __init__(self, shot, idx):
        self.shot, self.idx = shot, idx
        self.kind = shot["kind"]
        self.rot = 0.0
        self.pos = (0.0, 0.0)
        self.mips = None
        self.film = None
        self.build()

    # content box (without pad) in layer px
    def build(self):
        s, k = self.shot, self.kind
        seed = 100 + self.idx
        self.unfold = False
        if k == "doc":
            im = trim_border(load_img(s["src"]))
            if s.get("crop"):
                x0, y0, x1, y1 = s["crop"]
                h, w = im.shape[:2]
                im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
            lim = s.get("maxpx", 2600)
            f = min(1.0, lim / max(im.shape[:2]))
            if f < 1:
                im = cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
            page = photocopy(im, seed)
            self.unfold = page.shape[0] > page.shape[1] * 1.15 and s.get("entry", "auto") != "slide"
            if self.unfold:
                page = add_creases(page)
            self.content = page
            self.world_h = s.get("world_h", 1100.0)
        elif k == "photo":
            im = trim_border(load_img(s["src"]))
            if s.get("crop"):
                x0, y0, x1, y1 = s["crop"]
                h, w = im.shape[:2]
                im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
            lim = 2200
            f = min(1.0, lim / max(im.shape[:2]))
            if f < 1:
                im = cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
            self.content, self.border = print_photo(im, seed, color=s.get("color", False))
            self.world_h = 1000.0 if self.content.shape[0] < self.content.shape[1] else 1250.0
        elif k == "film":
            self.film_size = (1600, 900) if s.get("aspect", 16 / 9) > 1.5 else (1440, 1080)
            fw, fh = self.film_size
            b = int(0.022 * fw)
            self.border = b
            self.content = np.ones((fh + 2 * b, fw + 2 * b, 3), np.float32) * PAPER
            self.world_h = 1000.0
        elif k == "map":
            lo0, la0, lo1, la1 = s["view"]
            kk = math.cos(math.radians((la0 + la1) / 2))
            asp = (lo1 - lo0) * kk / (la1 - la0)
            if asp < 16 / 9:                                   # too tall: widen longitude
                ex = ((la1 - la0) * 16 / 9 / kk - (lo1 - lo0)) / 2
                lo0, lo1 = lo0 - ex, lo1 + ex
            else:                                              # too wide: add latitude
                ex = ((lo1 - lo0) * kk * 9 / 16 - (la1 - la0)) / 2
                la0, la1 = la0 - ex, la1 + ex
            self.sheet = geo.MapSheet([lo0, la0, lo1, la1], w=s.get("px", 2400), seed=seed)
            self.content = self.sheet.base.copy()
            self.world_h = s.get("world_h", 1000.0)
            self.labels = {}
        elif k == "board":
            self.board = collage.Board(s, seed)
            self.content = self.board.base
            self.world_h = s.get("world_h", 1000.0)
        elif k == "match":
            self.mc = collage.MatchCut(s)
            self.content = self.mc.frames[0]
            self.world_h = s.get("world_h", 1000.0)
        elif k in ("type", "number"):
            self.content, self.word_boxes = render_card(s, seed)
            for m in s.get("marks", []):
                if "words" in m and "box" not in m:
                    bs, used = [], set()
                    for wd in m["words"].lower().split():
                        key = wd.strip(".,;:!?\"'")
                        cand = self.word_boxes.get(key)
                        if not cand:
                            raise SystemExit(f"word {wd!r} not on card {s.get('lines')}")
                        bs.append(cand[0])
                    m["box"] = [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)]
            self.world_h = s.get("world_h", 620.0 if k == "type" else 700.0)
        else:
            raise SystemExit("unknown kind " + k)
        self.ch, self.cw = self.content.shape[:2]
        self.scale = self.world_h / self.ch                  # world px per layer px
        self.layer, self.pad = with_shadow(self.content)
        self.static = k in ("photo", "type", "number") and not (s.get("marks") or s.get("focus"))
        self.focus = None
        if s.get("focus"):
            self.focus = MK.Focus(self.content, self.box_px(s["focus"]["box"]))

    def box_px(self, b):
        return (b[0] * self.cw, b[1] * self.ch, b[2] * self.cw, b[3] * self.ch)

    def world_size(self):
        return self.cw * self.scale, self.ch * self.scale

    def view_pose(self, box=None, fill=0.9):
        """Camera pose that frames box (normalized content coords) of this item."""
        box = box or [0, 0, 1, 1]
        ww, wh = self.world_size()
        bx0, by0, bx1, by1 = box
        cx = self.pos[0] + ((bx0 + bx1) / 2 - 0.5) * ww
        cy = self.pos[1] + ((by0 + by1) / 2 - 0.5) * wh
        z = min(W * fill / max(1e-3, (bx1 - bx0) * ww), H * fill / max(1e-3, (by1 - by0) * wh))
        return (cx, cy, z)

    # content image at time t (shot-relative), float32 BGR
    def content_at(self, t, src_t):
        s = self.shot
        k = self.kind
        img = self.content
        if k == "film":
            img = self.film_frame(src_t)
        elif k == "map":
            img = self.map_at(t)
        elif k == "board":
            img = self.board.at(t)
        elif k == "match":
            img = self.mc.at(t)
        if self.focus is not None:
            ft = s["focus"]["at"]
            prog = MK.ease_io((t - ft - 0.55) / 0.5, 2.0) if t > ft + 0.55 else 0.0
            if prog > 0:
                img = self.focus.at(float(prog))
        if s.get("reveal"):
            rv = s["reveal"]
            fade = float(MK.ease_io((t - rv["at"]) / 0.9, 2.0)) if t > rv["at"] else 0.0
            ph = [(self.box_px(p["box"]), p["at"], p.get("dur", 0.8)) for p in rv["phrases"]]
            img = MK.reveal(img, PAPER, fade, ph, t)
        if s.get("marks"):
            img = img.copy() if img is self.content else img
            for j, m in enumerate(s["marks"]):
                if t <= m["at"]:
                    continue
                prog = min(1.0, (t - m["at"]) / m.get("dur", 0.6))
                box = self.box_px(m["box"])
                pad = 60
                x0, y0 = int(max(0, box[0] - pad - 40)), int(max(0, box[1] - pad - 40))
                x1, y1 = int(min(self.cw, box[2] + pad + 40)), int(min(self.ch, box[3] + pad + 40))
                if x1 <= x0 or y1 <= y0:
                    continue
                lb = (box[0] - x0, box[1] - y0, box[2] - x0, box[3] - y0)
                sd = 900 + self.idx * 31 + j
                if m["type"] == "highlight":
                    msk = MK.highlighter_mask((y1 - y0, x1 - x0), lb, MK.ease_io(prog, 1.4), sd)
                    img[y0:y1, x0:x1] = MK.multiply(img[y0:y1, x0:x1], msk, MK.YELLOW, 0.62)
                else:
                    path = MK.circle_path(lb, sd) if m["type"] == "circle" else MK.underline_path(lb, sd)
                    wpx = max(5, int(0.006 * max(self.cw, self.ch)))
                    msk = MK.pencil_mask((y1 - y0, x1 - x0), path, float(MK.ease_io(prog, 1.6)), wpx, sd)
                    img[y0:y1, x0:x1] = MK.multiply(img[y0:y1, x0:x1], msk, MK.RED, 0.95)
        return img

    # ---- film ----
    def film_frame(self, src_t):
        s = self.shot
        if self.film is None:
            fw, fh = self.film_size
            dur = s["t1"] - s["t0"] + 1.5
            crop = film_crop(s["src"], s.get("ss", 0), dur)
            cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", str(s.get("ss", 0)), "-t", str(dur), "-i", s["src"],
                   "-vf", f"yadif=deint=1,fps={POSE_FPS},{crop}scale={fw}:{fh}:force_original_aspect_ratio=increase,crop={fw}:{fh},format=gray",
                   "-f", "rawvideo", "-"]
            raw = subprocess.run(cmd, capture_output=True).stdout
            n = len(raw) // (fw * fh)
            self.film = np.frombuffer(raw[:n * fw * fh], np.uint8).reshape(n, fh, fw)
            if n == 0:
                raise SystemExit("no frames from " + s["src"])
            sample = self.film[::max(1, n // 8)].astype(np.float32) / 255.0
            self.film_lv = (float(np.percentile(sample, 1)), float(np.percentile(sample, 99.3)))
        i = min(len(self.film) - 1, max(0, int(src_t * POSE_FPS)))
        f = self.film[i].astype(np.float32) / 255.0
        lo, hi = self.film_lv
        f = np.clip((f - lo) / max(1e-3, hi - lo), 0, 1)
        f = 0.07 + 0.86 * f
        out = self.content.copy()
        b = self.border
        out[b:b + f.shape[0], b:b + f.shape[1]] = f[..., None] * np.array([0.985, 1.0, 1.01], np.float32)
        return out

    # ---- map ----
    def _spot_img(self, spot):
        key = spot["id"] if spot else None
        if key not in self.labels:
            if key or self.shot.get("spots"):
                lit = self.sheet.spotlight(key)
                if spot is not None and not spot.get("label"):      # quiet context tint, not a red slab
                    lit = lit * 0.35 + self.sheet.spotlight(None) * 0.65
                self.labels[key] = lit
            else:
                self.labels[key] = self.sheet.base
        return self.labels[key]

    def map_at(self, t):
        s = self.shot
        spot, prev = None, None
        for sp in s.get("spots", []):
            if t >= sp["at"]:
                prev, spot = spot, sp
        img = self._spot_img(spot).copy()
        sh = self.sheet
        if spot is not None and t - spot["at"] < WIPE:                # JH: fill wipes on left to right
            old = self._spot_img(prev)
            u = MK.ease_io((t - spot["at"]) / WIPE, 1.5)
            xs = np.arange(sh.w, dtype=np.float32)
            edge = u * (sh.w * 1.1) - sh.w * 0.05
            m = np.clip((edge - xs) / (sh.w * 0.05), 0, 1)[None, :, None]
            img = img * m + old * (1 - m)
        if spot and spot.get("label") and t - spot["at"] > WIPE * 0.6:
            if spot.get("lab_ll"):
                cx, cy = sh.xy(spot["lab_ll"])[0]
            else:
                cx, cy = sh.centroid(spot["id"])
            lab = geo.serif_label(spot["label"], int(sh.w * 0.05))
            paste(img, lab, cx - lab.shape[1] / 2, cy - lab.shape[0] / 2)
        boil = int(t * 6) % 3                                         # line edge "boils" 6x a second
        for r in s.get("routes", []):
            if t > r["at"]:
                pts = sh.xy(r["pts"])
                dense = densify(pts, 200)
                dur = r.get("dur", 1.2)
                prog = min(1.0, (t - r["at"]) / dur)
                x0, y0 = dense.min(0) - 60
                x1, y1 = dense.max(0) + 60
                x0, y0 = int(max(0, x0)), int(max(0, y0))
                x1, y1 = int(min(sh.w, x1)), int(min(sh.h, y1))
                msk = MK.pencil_mask((y1 - y0, x1 - x0), dense - [x0, y0], float(MK.ease_io(prog, 1.5)),
                                     int(sh.w * 0.0045), 77 + boil)
                img[y0:y1, x0:x1] = MK.multiply(img[y0:y1, x0:x1], msk, MK.RED, 1.0)
                if r.get("x", True) and t > r["at"] + dur:            # X marks the spot as the line lands
                    ex, ey = dense[-1]
                    a = sh.w * 0.012
                    for k, (p0, p1) in enumerate((((-a, -a), (a, a)), ((a, -a), (-a, a)))):
                        q = min(1.0, max(0.0, (t - r["at"] - dur - 0.12 * k) / 0.15))
                        if q <= 0:
                            continue
                        seg = np.float32([[ex + p0[0], ey + p0[1]], [ex + p1[0], ey + p1[1]]])
                        seg = densify(seg, 30)
                        bx0, by0 = int(max(0, ex - 2 * a)), int(max(0, ey - 2 * a))
                        bx1, by1 = int(min(sh.w, ex + 2 * a)), int(min(sh.h, ey + 2 * a))
                        mm = MK.pencil_mask((by1 - by0, bx1 - bx0), seg - [bx0, by0], q, int(sh.w * 0.005), 90 + k + boil)
                        img[by0:by1, bx0:bx1] = MK.multiply(img[by0:by1, bx0:bx1], mm, MK.RED, 1.0)
        for p in s.get("pins", []):
            if t > p["at"]:
                x, y = sh.xy(p["ll"])[0]
                u = min(1.0, (t - p["at"]) / 0.25)
                pop = 1 + 0.45 * math.sin(math.pi * u) * (1 - u) + (0 if u >= 1 else 0)
                rr = max(8, int(sh.w * 0.008 * (pop if u < 1 else 1)))
                cv2.circle(img, (int(x), int(y)), rr, (0.12, 0.1, 0.62), -1, cv2.LINE_AA)
                cv2.circle(img, (int(x), int(y)), rr, (0.1, 0.08, 0.08), 2, cv2.LINE_AA)
                if p.get("label") and u > 0.5:
                    lab = geo.serif_label(p["label"], int(sh.w * 0.036), font="DMSerifDisplay-Italic.ttf")
                    dx = p.get("dx", 1)
                    paste(img, lab, x + rr + 6 if dx > 0 else x - rr - 6 - lab.shape[1], y - lab.shape[0] / 2)
        return img

    def layer_at(self, t, src_t):
        if self.static:
            return self.layer
        c = self.content_at(t, src_t)
        lay = self.layer.copy()
        p = self.pad
        lay[p:p + self.ch, p:p + self.cw, :3] = c
        return lay


def film_crop(src, ss, dur):
    """Detect black bars over the shot and return an ffmpeg crop filter (or '')."""
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(ss), "-t", str(dur), "-i", src, "-vf",
                        "fps=3,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                         "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(pr[0]), int(pr[1])
    n = len(r) // (w * h)
    if n == 0:
        return ""
    a = np.frombuffer(r[:n * w * h], np.uint8).reshape(n, h, w).astype(np.float32).max(0)
    cols, rows = a.mean(0), a.mean(1)
    def lim(v):
        i, j = 0, len(v) - 1
        while i < len(v) // 4 and v[i] < 40: i += 1
        while j > len(v) * 3 // 4 and v[j] < 40: j -= 1
        return i, j
    x0, x1 = lim(cols)
    y0, y1 = lim(rows)
    x0, y0 = x0 + 4 if x0 else 0, y0 + 4 if y0 else 0
    x1, y1 = (x1 - 4 if x1 < w - 1 else w - 1), (y1 - 4 if y1 < h - 1 else h - 1)
    if x0 == 0 and y0 == 0 and x1 == w - 1 and y1 == h - 1:
        return ""
    return f"crop={x1 - x0 + 1}:{y1 - y0 + 1}:{x0}:{y0},"


def densify(pts, n):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    s = np.linspace(0, d[-1], n)
    return np.stack([np.interp(s, d, pts[:, 0]), np.interp(s, d, pts[:, 1])], 1)


def paste(img, lab, x, y):
    """Composite premultiplied BGRA label onto float BGR image at (x,y)."""
    x, y = int(round(x)), int(round(y))
    h, w = lab.shape[:2]
    H2, W2 = img.shape[:2]
    xa, ya, xb, yb = max(0, x), max(0, y), min(W2, x + w), min(H2, y + h)
    if xa >= xb or ya >= yb:
        return
    l = lab[ya - y:yb - y, xa - x:xb - x]
    img[ya:yb, xa:xb] = l[..., :3] + img[ya:yb, xa:xb] * (1 - l[..., 3:4])


def render_card(s, seed):
    """Typed slip (Special Elite) or a big serif number. Returns (float BGR content, word boxes)."""
    from PIL import Image, ImageDraw, ImageFont
    if s["kind"] == "number":
        fbig = ImageFont.truetype(os.path.join(FONTS, "AbrilFatface-Regular.ttf"), 330)
        fk = ImageFont.truetype(os.path.join(FONTS, "SpecialElite-Regular.ttf"), 62)
        tw = fbig.getbbox(s["text"])
        kw = fk.getbbox(s.get("kicker", "") or " ")
        w = max(tw[2] - tw[0], kw[2] - kw[0]) + 260
        h = 330 + 110 + 220
        im = Image.new("L", (w, h), 255)
        d = ImageDraw.Draw(im)
        d.text(((w - (tw[2] - tw[0])) / 2 - tw[0], 70 - tw[1]), s["text"], font=fbig, fill=30)
        if s.get("kicker"):
            d.text(((w - (kw[2] - kw[0])) / 2 - kw[0], 70 + 330 + 70), s["kicker"], font=fk, fill=45)
        arr = np.asarray(im)
        return photocopy(cv2.cvtColor(arr, cv2.COLOR_GRAY2BGR), seed, (1, 99.9)), {}
    f = ImageFont.truetype(os.path.join(FONTS, "SpecialElite-Regular.ttf"), s.get("size", 64))
    lines = s["lines"]
    lh = int(s.get("size", 64) * 1.45)
    widths = [f.getbbox(l)[2] for l in lines]
    w = max(widths) + 220
    h = lh * len(lines) + 200
    w = max(w, int(h * 1.45))
    im = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(im)
    boxes = {}
    y = 100
    for li, l in enumerate(lines):
        x = 110
        for word in l.split(" "):
            bb = f.getbbox(word)
            d.text((x, y), word, font=f, fill=35)
            boxes.setdefault(word.strip(".,;:!?\"'").lower(), []).append(
                ((x + bb[0]) / w, (y + bb[1]) / h, (x + bb[2]) / w, (y + bb[3]) / h))
            x += f.getbbox(word + " ")[2] - f.getbbox("")[2] if word else 0
        y += lh
    arr = np.asarray(im)
    return photocopy(cv2.cvtColor(arr, cv2.COLOR_GRAY2BGR), seed, (1, 99.9)), boxes


# ---------------- scene ----------------
class Scene:
    def __init__(self, spec, scale=1.0):
        self.spec = spec
        self.shots = spec["shots"]
        self.dur = spec["duration"]
        self.scale = scale
        self.tile = desk_tile()
        self.grid = grid_patch()
        self.items = {}
        self.finish = Finish()
        self.layout()

    def item(self, i):
        if i not in self.items:
            for k in list(self.items):
                if k < i - 2:
                    del self.items[k]
            self.items[i] = Item(self.shots[i], i)
            self.items[i].pos = self.positions[i]
            self.items[i].rot = self.rots[i]
        return self.items[i]

    def layout(self):
        """Place every shot on one big desk and plan the camera journey."""
        r = np.random.default_rng(42)
        self.positions, self.rots = [(0.0, 0.0)] * len(self.shots), [0.0] * len(self.shots)
        self._heading = 0.0
        # camera
        self.cam = None
        self.events = []
        prev = None
        for i, s in enumerate(self.shots):
            self.rots[i] = math.radians(float(r.uniform(-1.4, 1.4))) if s["kind"] in ("photo", "type", "doc") else 0.0
            if prev is not None:
                self._heading = max(-1.0, min(1.0, self._heading + r.uniform(-0.8, 0.8)))
                hx, hy = math.cos(self._heading), math.sin(self._heading)
                pw, ph = prev.world_size()
                it0 = Item(s, i)
                cw, ch = it0.world_size()
                ext = lambda w_, h_: abs(hx) * w_ + abs(hy) * h_
                d = (ext(pw, ph) + ext(cw, ch)) / 2 * 1.06 + 140
                self.positions[i] = (prev.pos[0] + d * hx, prev.pos[1] + d * hy)
                self.items[i] = it0
            it = self.item(i)
            it.pos, it.rot = self.positions[i], self.rots[i]
            for k in [k for k in self.items if k < i]:
                del self.items[k]
            prev = it
            rest = it.view_pose((s.get("views") or [{"box": None}])[0]["box"], s.get("fill", 0.9 if s["kind"] != "film" else 0.97))
            t0 = s["t0"]
            if self.cam is None:
                self.cam = Camera(rest)
            elif s.get("tr", "glide") == "cut":
                self.cam.cut(t0, rest)
            else:
                g = 1.25
                self.cam.add(t0 - 0.4, g, rest, "glide")
                self.events.append({"t": t0 - 0.4 + g / 2, "sfx": "woosh"})
            ent = s.get("entry_at", 0.15)
            if s["kind"] in ("doc", "photo", "film", "type") and s.get("tr", "glide") != "cut":
                self.events.append({"t": t0 + ent, "sfx": "paper"})
            if s.get("push"):                                  # Vox scene: slow push-in while the pieces arrive
                px, py, pz = rest
                self.cam.add(t0 + 0.5, max(1.0, s["t1"] - t0 - 0.6), (px, py, pz * s["push"]), "glide")
            for v in (s.get("views") or [])[1:]:
                self.cam.add(t0 + v["at"], v.get("dur", 0.9), it.view_pose(v["box"], v.get("fill", 0.9)), "strong")
                self.events.append({"t": t0 + v["at"] + v.get("dur", 0.9) / 2, "sfx": "woosh_soft"})
            if s.get("reveal"):
                a = s["reveal"]["at"]
                p, _, _ = self.cam.raw(t0 + a)
                self.cam.add(t0 + a, 0.9, (p[0], p[1], p[2] * 1.09), "strong")
            if s.get("focus"):
                a = s["focus"]["at"]
                self.cam.add(t0 + a, 0.55, it.view_pose(s["focus"]["box"], s["focus"].get("fill", 0.8)), "strong")
                self.events.append({"t": t0 + a + 0.27, "sfx": "woosh_soft"})
            for m in s.get("marks", []):
                self.events.append({"t": t0 + m["at"], "sfx": "pencil" if m["type"] != "highlight" else "marker",
                                    "dur": m.get("dur", 0.6)})
            if s["kind"] == "board":
                for pc in s.get("pieces", []):
                    self.events.append({"t": t0 + pc["at"] + 0.2, "sfx": "paper"})
                for st in s.get("strings", []):
                    self.events.append({"t": t0 + st["at"], "sfx": "pencil", "dur": st.get("dur", 0.9)})
        self.items.clear()

    def shot_at(self, t):
        i = 0
        for k, s in enumerate(self.shots):
            if s["t0"] <= t:
                i = k
        return i

    # ---- entrance transforms ----
    def entrance(self, it, t):
        """Returns (dx, dy, drot, scale, unfold_state) in world units for shot-relative time t."""
        s = it.shot
        if s.get("tr", "glide") == "cut" or it.kind == "number":
            if it.kind == "number":
                k = min(1.0, max(0.0, (t - 0.1) / 0.17))
                return 0, 0, 0, 1.05 - 0.05 * k, None
            return 0, 0, 0, 1, None
        ent = s.get("entry_at", 0.15)
        if it.kind == "map":
            return 0, 0, 0, 1, None
        if it.unfold:
            # drop folded (0.35 s), unfold top panel then bottom panel (0.4 s each)
            u = t - ent
            drop = min(1.0, max(0.0, u / 0.35))
            top = min(1.0, max(0.0, (u - 0.4) / 0.42))
            bot = min(1.0, max(0.0, (u - 0.85) / 0.42))
            return 0, 0, 0, 1.06 - 0.06 * ease_strong(drop), (ease_strong(top), ease_strong(bot), drop)
        # slide in from a frame side (Vox style): fast travel, small overshoot, settle
        u = min(1.0, max(0.0, (t - ent) / 0.6))
        r = np.random.default_rng(500 + it.idx)
        side = s.get("from") or ("left", "right", "bottom", "right", "left", "top")[it.idx % 6]
        vx, vy = {"left": (-1, 0), "right": (1, 0), "top": (0, -1), "bottom": (0, 1)}[side]
        ang = math.radians(r.uniform(3, 7)) * (1 if r.random() < .5 else -1)
        k = ease_back(u)
        return vx * 1700 * (1 - k), vy * 1100 * (1 - k), ang * (1 - min(1.0, k)), 1, None

    # ---- frame ----
    def render_pose(self, tp):
        i = self.shot_at(tp)
        pose, moving, _ = self.cam.raw(tp)
        ent_active = False
        cur = self.item(i)
        st = tp - self.shots[i]["t0"]
        if cur.unfold and st < self.shots[i].get("entry_at", 0.15) + 1.35:
            ent_active = True
        elif self.shots[i].get("tr", "glide") != "cut" and st < self.shots[i].get("entry_at", 0.15) + 0.65:
            ent_active = True
        samples = [tp]
        if moving or ent_active:
            samples = [tp + (k - 2) / (5 * 48.0) for k in range(5)]
        acc = None
        for ts in samples:
            f = self.compose(ts, i)
            acc = f if acc is None else acc + f
        return acc / len(samples)

    def compose(self, t, i):
        (cx, cy, z), moving, _ = self.cam.raw(t)
        sc = self.scale
        ow, oh = int(W * sc), int(H * sc)
        zz = z * sc
        # desk
        Md = np.float32([[1 / zz, 0, cx - ow / 2 / zz], [0, 1 / zz, cy - oh / 2 / zz]])
        img = cv2.warpAffine(self.tile, Md, (ow, oh), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                             borderMode=cv2.BORDER_WRAP)
        # which items: current, previous during its glide-out, next if its glide started
        idxs = [i]
        if i > 0 and t < self.shots[i]["t0"] + 1.0 and self.shots[i].get("tr", "glide") != "cut":
            idxs = [i - 1, i]
        if i + 1 < len(self.shots) and t > self.shots[i + 1]["t0"] - 0.45 and self.shots[i + 1].get("tr", "glide") != "cut":
            idxs = [i, i + 1]
        for j in idxs:
            it = self.item(j)
            sh = self.shots[j]
            tj = t - sh["t0"]
            if tj < -0.45:
                continue
            ww, wh = it.world_size()
            gx = it.pos[0] - ww * 0.62 * (1 if j % 2 else -1)
            gy = it.pos[1] + wh * 0.15
            self.blit(img, self.grid, (gx, gy), 0.08 * (1 if j % 2 else -1), 1.6 * max(ww, wh) / 1000 / 1.6, (cx, cy, zz))
            if tj < sh.get("entry_at", 0.15) and sh.get("tr", "glide") != "cut" and sh["kind"] != "map":
                continue                                    # arrives on the desk at entry_at
            src_t = tj + 0.0
            dx, dy, dr, s_ent, unf = self.entrance(it, tj)
            lay = it.layer_at(tj, max(0.0, src_t))
            if unf is not None and (unf[0] < 1 or unf[1] < 1):
                self.blit_unfold(img, it, lay, unf, s_ent, (cx, cy, zz))
            else:
                self.blit(img, lay, (it.pos[0] + dx, it.pos[1] + dy), it.rot + dr, it.scale * s_ent, (cx, cy, zz))
        return img

    def blit(self, img, lay, pos, rot, s, cam):
        cx, cy, z = cam
        oh, ow = img.shape[:2]
        lh, lw = lay.shape[:2]
        k = z * s
        src = lay
        f = 1.0
        while k * f < 0.55 and min(src.shape[:2]) > 64:
            src = cv2.pyrDown(src)
            f *= 2
        kk = k * f
        c, sn = math.cos(rot), math.sin(rot)
        qc = (src.shape[1] / 2, src.shape[0] / 2)
        M = np.float32([[kk * c, -kk * sn, 0], [kk * sn, kk * c, 0]])
        sx = z * (pos[0] - cx) + ow / 2
        sy = z * (pos[1] - cy) + oh / 2
        M[0, 2] = sx - (M[0, 0] * qc[0] + M[0, 1] * qc[1])
        M[1, 2] = sy - (M[1, 0] * qc[0] + M[1, 1] * qc[1])
        # cull
        corners = np.float32([[0, 0, 1], [src.shape[1], 0, 1], [0, src.shape[0], 1], [src.shape[1], src.shape[0], 1]]) @ M.T
        if corners[:, 0].max() < 0 or corners[:, 0].min() > ow or corners[:, 1].max() < 0 or corners[:, 1].min() > oh:
            return
        x0 = int(max(0, corners[:, 0].min() - 2)); x1 = int(min(ow, corners[:, 0].max() + 2))
        y0 = int(max(0, corners[:, 1].min() - 2)); y1 = int(min(oh, corners[:, 1].max() + 2))
        M2 = M.copy()
        M2[0, 2] -= x0
        M2[1, 2] -= y0
        w = cv2.warpAffine(src, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        reg = img[y0:y1, x0:x1]
        img[y0:y1, x0:x1] = w[..., :3] + reg * (1 - w[..., 3:4])

    def blit_unfold(self, img, it, lay, unf, s_ent, cam):
        """Portrait page folded in thirds: top panel opens first, then the bottom panel, in 3D."""
        top, bot, drop = unf
        cx, cy, z = cam
        oh, ow = img.shape[:2]
        p = it.pad
        page = lay[p:p + it.ch, p:p + it.cw]
        h3 = it.ch / 3.0
        k = z * it.scale * s_ent
        sx = z * (it.pos[0] - cx) + ow / 2
        sy = z * (it.pos[1] - cy) + oh / 2
        c, sn = math.cos(it.rot), math.sin(it.rot)
        A = np.float64([[k * c, -k * sn, sx - (k * c * it.cw / 2 - k * sn * it.ch / 2)],
                        [k * sn, k * c, sy - (k * sn * it.cw / 2 + k * c * it.ch / 2)], [0, 0, 1]])
        D = it.ch * 2.2                                         # camera distance in page px
        back = np.ones((int(h3) + 1, it.cw, 4), np.float32)
        back[..., :3] = PAPER * 0.97
        panels = []
        # middle panel (flat)
        panels.append((page[int(h3):int(2 * h3)], [[0, h3], [it.cw, h3], [it.cw, 2 * h3], [0, 2 * h3]], 1.0))

        def flap(src, crease, ang, up):
            # ang: 0 open, pi folded over the middle. up: True for top panel (opens upward)
            hh = h3 * math.cos(ang)
            zf = h3 * math.sin(ang)
            f = D / (D - zf)
            wpx = it.cw / 2 * f
            yfar = crease - hh * f if up else crease + hh * f
            quad = [[it.cw / 2 - wpx, yfar], [it.cw / 2 + wpx, yfar], [it.cw, crease], [0, crease]] if up else \
                   [[0, crease], [it.cw, crease], [it.cw / 2 + wpx, yfar], [it.cw / 2 - wpx, yfar]]
            showing_back = math.cos(ang) < 0
            img_src = back if showing_back else src
            if showing_back:
                img_src = img_src[::-1] if True else img_src
            shade = 0.78 + 0.22 * abs(math.cos(ang))
            return img_src, quad, shade

        a_bot = math.pi * (1 - bot)
        a_top = math.pi * (1 - top)
        b = flap(page[int(2 * h3):], 2 * h3, a_bot, False)
        tp = flap(page[:int(h3)], h3, a_top, True)
        order = [panels[0], b, tp]
        # shadow of the folded silhouette
        sil = np.zeros((oh, ow), np.float32)
        quads = [order[0][1], b[1], tp[1]]
        for q in quads:
            qq = (A @ np.c_[np.float64(q), np.ones(4)].T).T[:, :2]
            cv2.fillPoly(sil, [np.int32(qq * 4)], 1.0, cv2.LINE_AA, 2)
        lift = (1 - drop) * 30 * z + 8 * z
        shadow = cv2.GaussianBlur(cv2.warpAffine(sil, np.float32([[1, 0, lift * 0.6], [0, 1, lift]]), (ow, oh)),
                                  (0, 0), max(2, 14 * z)) * 0.3
        img *= (1 - shadow[..., None] * 0.8)
        for src, q, shade in order:
            sh, sw = src.shape[:2]
            P = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]]), np.float32(q))
            Mfull = (A @ P).astype(np.float64)
            rgba = src if src.shape[2] == 4 else np.dstack([src, np.ones(src.shape[:2], np.float32)])
            if src.shape[2] == 4 and src is not back and not np.allclose(src[..., 3], 1):
                rgba = src
            wv = cv2.warpPerspective(rgba, Mfull, (ow, oh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            wv[..., :3] *= shade
            img[:] = wv[..., :3] + img * (1 - wv[..., 3:4])

    def frame(self, pose_idx):
        tp = pose_idx / POSE_FPS
        img = self.render_pose(tp)
        if self.scale != 1.0:
            img = cv2.resize(img, (W, H), interpolation=cv2.INTER_LINEAR)
        return self.finish.apply(img, pose_idx)


def main():
    a = sys.argv[1:]
    spec = json.load(open(a[0]))
    out = a[1]
    scale = float(a[a.index("--scale") + 1]) if "--scale" in a else 1.0
    sc = Scene(spec, scale)
    if "--events" in a:
        json.dump(sc.events, open(a[a.index("--events") + 1], "w"), indent=0)
    if "--still" in a:
        d = a[a.index("--stilldir") + 1]
        os.makedirs(d, exist_ok=True)
        for t in a[a.index("--still") + 1].split(","):
            p = int(float(t) * POSE_FPS)
            cv2.imwrite(os.path.join(d, f"s_{float(t):08.2f}.jpg"), sc.frame(p), [cv2.IMWRITE_JPEG_QUALITY, 90])
        return
    n = int(math.ceil(spec["duration"] * POSE_FPS))
    p0, p1 = 0, n
    if "--poses" in a:
        p0, p1 = [int(v) for v in a[a.index("--poses") + 1].split(":")]
        p1 = min(p1, n)
    ff = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                           "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-threads", "2", "-preset", "veryfast",
                           "-crf", "14" if scale == 1.0 else "23", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for p in range(p0, p1):
        fr = sc.frame(p).tobytes()
        # 12 poses/s on a 30 fps timeline: each pose holds for 3, 2, 3, 2... frames (exact 2.5 average)
        for _ in range(3 if p % 2 == 0 else 2):
            ff.stdin.write(fr)
        if p % 120 == 0:
            print(f"pose {p}/{p1}", flush=True)
    ff.stdin.close()
    ff.wait()


if __name__ == "__main__":
    main()

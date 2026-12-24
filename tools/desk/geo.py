"""Printed map sheet from Natural Earth (world-atlas 50m, public domain) with country spotlight, pins and routes."""
import json
import os
import cv2
import numpy as np
from look import FONTS, PAPER

TOPO = os.path.join(os.path.dirname(__file__), "..", "..", "engine", "public", "static", "countries-50m.json")
_cache = {}


def countries():
    if "c" in _cache:
        return _cache["c"]
    t = json.load(open(TOPO))
    sx, sy = t["transform"]["scale"]
    tx, ty = t["transform"]["translate"]
    arcs = []
    for a in t["arcs"]:
        a = np.cumsum(np.array(a, np.float64), 0)
        arcs.append(np.stack([a[:, 0] * sx + tx, a[:, 1] * sy + ty], 1))

    def ring(ids):
        pts = []
        for i in ids:
            seg = arcs[i] if i >= 0 else arcs[~i][::-1]
            pts.append(seg if not pts else seg[1:])
        return np.concatenate(pts)

    out = {}
    for g in t["objects"]["countries"]["geometries"]:
        polys = []
        if g["type"] == "Polygon":
            polys = [[ring(r) for r in g["arcs"]]]
        elif g["type"] == "MultiPolygon":
            polys = [[ring(r) for r in p] for p in g["arcs"]]
        out[g.get("id") or g["properties"]["name"]] = {"name": g["properties"]["name"], "polys": polys}
    _cache["c"] = out
    return out


class MapSheet:
    """A printed map of a lon/lat box, rendered at (w,h) px. Land grey, sea paper, thin dark borders."""

    def __init__(self, view, w=2400, seed=5):
        self.lon0, self.lat0, self.lon1, self.lat1 = view
        self.k = np.cos(np.radians((self.lat0 + self.lat1) / 2))
        self.w = w
        self.h = int(w * (self.lat1 - self.lat0) / ((self.lon1 - self.lon0) * self.k))
        self.fills = {}
        base = np.ones((self.h, self.w, 3), np.float32) * PAPER
        land = np.zeros((self.h, self.w), np.float32)
        lines = np.zeros((self.h, self.w), np.float32)
        for cid, c in countries().items():
            allxy = [self.xy(r) for poly in c["polys"] for r in poly]
            if not allxy:
                continue
            a = np.concatenate(allxy)
            if a[:, 0].max() < 0 or a[:, 0].min() > self.w or a[:, 1].max() < 0 or a[:, 1].min() > self.h:
                continue
            m = np.zeros((self.h, self.w), np.uint8)
            for poly in c["polys"]:
                rings = [np.int32(self.xy(r) * 4) for r in poly]
                cv2.fillPoly(m, rings[:1], 255, cv2.LINE_AA, 2)
                if len(rings) > 1:
                    cv2.fillPoly(m, rings[1:], 0, cv2.LINE_AA, 2)
                cv2.polylines(lines, rings, True, 1.0, 2, cv2.LINE_AA, 2)
            if m.any():
                self.fills[cid] = m
                land = np.maximum(land, m.astype(np.float32) / 255.0)
        land_col = np.array([0.80, 0.83, 0.84], np.float32)
        base = base * (1 - land[..., None]) + land_col * land[..., None]
        lines = cv2.GaussianBlur(lines, (0, 0), 0.5)
        base = base * (1 - 0.72 * lines[..., None])
        coast = cv2.GaussianBlur(land, (0, 0), 6) * (1 - land)                  # soft engraved sea shading
        base = base * (1 - 0.07 * coast[..., None])
        r = np.random.default_rng(seed)
        tex = cv2.GaussianBlur(r.normal(0, 1, (self.h, self.w)).astype(np.float32), (0, 0), 0.7)
        self.base = np.clip(base * (1 + 0.012 * tex[..., None]), 0, 1).astype(np.float32)
        self.base = cv2.GaussianBlur(self.base, (0, 0), 0.6)

    def xy(self, lonlat):
        ll = np.asarray(lonlat, np.float64).reshape(-1, 2)
        x = (ll[:, 0] - self.lon0) / (self.lon1 - self.lon0) * self.w
        y = (self.lat1 - ll[:, 1]) / (self.lat1 - self.lat0) * self.h
        return np.stack([x, y], 1)

    def spotlight(self, cid, color=(0.11, 0.08, 0.64), fade=0.62):
        """One country in full colour, the rest faded back toward cream."""
        cream = np.array([0.89, 0.93, 0.96], np.float32)
        img = self.base * (1 - fade) + cream * fade
        if cid and cid in self.fills:
            m = (self.fills[cid].astype(np.float32) / 255.0)[..., None]
            col = np.array(color, np.float32)
            lit = self.base * 0.25 + col * 0.75
            img = img * (1 - m) + lit * m
            edge = cv2.morphologyEx(self.fills[cid], cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32) / 255.0
            img = img * (1 - 0.5 * edge[..., None])
        return img

    def centroid(self, cid):
        m = self.fills[cid]
        ys, xs = np.nonzero(m > 127)
        return float(xs.mean()), float(ys.mean())


def serif_label(text, size, color=(0.1, 0.08, 0.08), font="AbrilFatface-Regular.ttf"):
    """Bold serif label as premultiplied BGRA float32 (rendered with PIL for TTF support)."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(os.path.join(FONTS, font), size)
    l, t, r, b = f.getbbox(text)
    im = Image.new("L", (r - l + 16, b - t + 16), 0)
    ImageDraw.Draw(im).text((8 - l, 8 - t), text, font=f, fill=255)
    a = np.asarray(im, np.float32) / 255.0
    out = np.zeros(a.shape + (4,), np.float32)
    out[..., :3] = a[..., None] * np.array(color, np.float32)
    out[..., 3] = a
    return out

"""Desk look: cream desk, photocopy pages, photo prints, shadows, grid patch, finish (grain, dust, CA, vignette)."""
import os
import cv2
import numpy as np

W, H = 1920, 1080
DESK = np.array([226, 238, 245], np.float32) / 255.0      # BGR of RGB(245,238,226)
PAPER = np.array([236, 239, 240], np.float32) / 255.0     # grey-white photocopy paper (BGR)
FONTS = os.path.join(os.path.dirname(__file__), "fonts")


def rng(seed):
    return np.random.default_rng(seed)


# ---------- desk ----------
def desk_tile(size=2048, seed=7):
    """Almost flat cream with very faint low-frequency blotches. Tileable via wrap sampling."""
    r = rng(seed)
    n = r.normal(0, 1, (size // 64, size // 64)).astype(np.float32)
    n = cv2.resize(n, (size, size), interpolation=cv2.INTER_CUBIC)
    n = cv2.GaussianBlur(n, (0, 0), 40)
    n = n / (np.abs(n).max() + 1e-6)
    fine = cv2.GaussianBlur(r.normal(0, 1, (size, size)).astype(np.float32), (0, 0), 1.2)
    tile = DESK[None, None, :] * (1 + 0.012 * n[..., None] + 0.004 * fine[..., None])
    return np.clip(tile, 0, 1).astype(np.float32)


def grid_patch(w=1000, h=760, step=58, seed=3):
    """Faint, slightly wobbly white grid. Returns premultiplied BGRA float32."""
    r = rng(seed)
    a = np.zeros((h, w), np.float32)
    for x in range(step // 2, w, step):
        pts = [(x + 1.6 * np.sin(y / 97.0 + x) + r.normal(0, .25), y) for y in range(0, h, 12)]
        cv2.polylines(a, [np.int32(np.array(pts) * 4)], False, 1.0, 1, cv2.LINE_AA, 2)
    for y in range(step // 2, h, step):
        pts = [(x, y + 1.6 * np.sin(x / 103.0 + y) + r.normal(0, .25)) for x in range(0, w, 12)]
        cv2.polylines(a, [np.int32(np.array(pts) * 4)], False, 1.0, 1, cv2.LINE_AA, 2)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    edge = np.minimum.reduce([xx, w - xx, yy, h - yy]) / 90.0
    fade = np.clip(edge, 0, 1) * (0.7 + 0.3 * cv2.GaussianBlur(r.random((h, w)).astype(np.float32), (0, 0), 30))
    a = a * fade * 0.42
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = a[..., None]          # white, premultiplied
    out[..., 3] = a
    return out


# ---------- pages and prints ----------
def trim_border(img):
    """Trim black (or very dark) scanner border."""
    g = img if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    h, w = g.shape
    rows = g.mean(1)
    cols = g.mean(0)
    thr = 60
    t = 0
    while t < h // 4 and rows[t] < thr:
        t += 1
    b = h - 1
    while b > h * 3 // 4 and rows[b] < thr:
        b -= 1
    l = 0
    while l < w // 4 and cols[l] < thr:
        l += 1
    rr = w - 1
    while rr > w * 3 // 4 and cols[rr] < thr:
        rr -= 1
    pad = 4 if (t or l or b < h - 1 or rr < w - 1) else 0
    return img[t + pad:b + 1 - pad, l + pad:rr + 1 - pad]


def photocopy(img, seed=1, levels=(8, 88)):
    """Scan -> clean grey-white photocopy (float32 BGR 0..1)."""
    r = rng(seed)
    g = img if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g = g.astype(np.float32) / 255.0
    lo, hi = np.percentile(g, levels[0]), np.percentile(g, levels[1])
    if hi - lo < 0.3:                                                # sparse page: anchor black on the ink, not the paper
        lo = min(lo, np.percentile(g, 0.4))
    g = np.clip((g - lo) / max(hi - lo, 1e-3), 0, 1) ** 1.15       # punchy levels
    h, w = g.shape
    blot = cv2.GaussianBlur(r.normal(0, 1, (h // 16 + 1, w // 16 + 1)).astype(np.float32), (0, 0), 3)
    blot = cv2.resize(blot, (w, h), interpolation=cv2.INTER_CUBIC)
    g = g * (1 - 0.035 * np.clip(blot, 0, None))                     # faint blotches
    specks = r.random((h, w)) < 0.00012                              # toner specks
    g[specks] = r.uniform(0.15, 0.5, specks.sum())
    drop = (r.random((h, w)) < 0.0009) & (g < 0.35)                 # dropouts in ink
    g[drop] = r.uniform(0.6, 0.9, drop.sum())
    g = cv2.GaussianBlur(g, (0, 0), 0.6)                             # 0.6 px soft blur
    ink = np.array([0.13, 0.12, 0.12], np.float32)
    out = ink[None, None] + (PAPER - ink)[None, None] * g[..., None]
    return out.astype(np.float32)


def print_photo(img, seed=2, border=0.035, color=False):
    """Photo -> clean print with a white border (float32 BGR)."""
    r = rng(seed)
    if color and img.ndim == 3:
        f = img.astype(np.float32) / 255.0
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255.0
        f = 0.55 * f + 0.45 * gray
    else:
        g = img if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        f = np.repeat(g.astype(np.float32)[..., None] / 255.0, 3, 2)
    lo, hi = np.percentile(f, 1), np.percentile(f, 99.5)
    f = np.clip((f - lo) / max(hi - lo, 1e-3), 0, 1)
    f = 0.07 + 0.86 * f                                             # ink never pure black, soft whites
    f = f * np.array([0.985, 1.0, 1.01], np.float32)                 # faint warm print tone
    h, w = f.shape[:2]
    b = int(round(border * max(h, w)))
    out = np.ones((h + 2 * b, w + 2 * b, 3), np.float32) * PAPER
    out[b:b + h, b:b + w] = f
    out = cv2.GaussianBlur(out, (0, 0), 0.5)
    return out.astype(np.float32), b


def add_creases(page, n=3, seed=4):
    """Faint fold creases for a page folded in thirds (keeps them visible after unfolding)."""
    h, w = page.shape[:2]
    out = page.copy()
    for k in range(1, n):
        y = int(h * k / n)
        out[max(0, y - 2):y, :] *= 0.93
        out[y:y + 2, :] = np.minimum(1, out[y:y + 2, :] * 1.03)
        band = slice(int(h * (k - 1) / n), int(h * k / n))
        out[band] *= 1 - 0.012 * (k % 2)
    return out


def with_shadow(rgb, alpha=None, pad=60):
    """Premultiplied BGRA layer: page + soft drop shadow + tight contact shadow."""
    h, w = rgb.shape[:2]
    a = np.ones((h, w), np.float32) if alpha is None else alpha
    H2, W2 = h + 2 * pad, w + 2 * pad
    sil = np.zeros((H2, W2), np.float32)
    sil[pad:pad + h, pad:pad + w] = a
    M1 = np.float32([[1, 0, 10], [0, 1, 16]])
    soft = cv2.GaussianBlur(cv2.warpAffine(sil, M1, (W2, H2)), (0, 0), 22) * 0.26
    M2 = np.float32([[1, 0, 1.5], [0, 1, 2.5]])
    tight = cv2.GaussianBlur(cv2.warpAffine(sil, M2, (W2, H2)), (0, 0), 2.2) * 0.38
    sh = np.clip(soft + tight, 0, 0.6)
    out = np.zeros((H2, W2, 4), np.float32)
    out[..., 3] = sh
    shadow_col = np.array([0.18, 0.2, 0.24], np.float32)
    out[..., :3] = sh[..., None] * shadow_col
    pa = sil
    out[..., :3] = out[..., :3] * (1 - pa[..., None])
    out[..., 3] = out[..., 3] * (1 - pa)
    out[pad:pad + h, pad:pad + w, :3] += rgb * a[..., None]
    out[pad:pad + h, pad:pad + w, 3] += a
    return out, pad


# ---------- finish ----------
class Finish:
    def __init__(self, seed=11, n=12):
        r = rng(seed)
        self.grain = []
        for _ in range(n):
            g = r.normal(0, 1, (H, W)).astype(np.float32)
            g = cv2.GaussianBlur(g, (0, 0), 0.55)
            self.grain.append((g * 0.026).astype(np.float16))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        rr = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
        self.vig = (1 - 0.07 * rr / 2).astype(np.float32)[..., None]
        s = 0.0008
        self.Mr = np.float32([[1 + s, 0, -s * W / 2], [0, 1 + s, -s * H / 2]])
        self.Mb = np.float32([[1 - s, 0, s * W / 2], [0, 1 - s, s * H / 2]])
        self.r = r

    def apply(self, img, pose):
        """img float32 BGR 0..1 -> uint8 BGR."""
        r = np.random.default_rng(pose * 7919 + 13)
        g = self.grain[r.integers(len(self.grain))].astype(np.float32)
        img = img + g[..., None] * (0.6 + 0.4 * img)
        if r.random() < 0.18:                                          # the odd dust speck
            for _ in range(r.integers(1, 3)):
                x, y = int(r.uniform(0, W)), int(r.uniform(0, H))
                if r.random() < 0.7:
                    cv2.circle(img, (x, y), int(r.integers(1, 3)), (0.25, 0.25, 0.25), -1, cv2.LINE_AA)
                else:
                    pts = np.int32([[x + i * 3, y + int(4 * np.sin(i / 2.0))] for i in range(int(r.integers(4, 9)))])
                    cv2.polylines(img, [pts], False, (0.3, 0.3, 0.3), 1, cv2.LINE_AA)
        b, gch, rch = cv2.split(img)
        rch = cv2.warpAffine(rch, self.Mr, (W, H), borderMode=cv2.BORDER_REPLICATE)
        b = cv2.warpAffine(b, self.Mb, (W, H), borderMode=cv2.BORDER_REPLICATE)
        img = cv2.merge([b, gch, rch]) * self.vig
        return np.clip(img * 255 + 0.5, 0, 255).astype(np.uint8)

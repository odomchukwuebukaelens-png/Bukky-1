"""Techniques drawn in page space: red pencil, yellow highlighter, text reveal, focus pull."""
import cv2
import numpy as np

RED = np.array([0.20, 0.17, 0.78], np.float32)      # BGR red pencil
YELLOW = np.array([0.30, 0.86, 1.0], np.float32)    # BGR highlighter


def ease_io(x, p=4.0):
    x = np.clip(x, 0, 1)
    return np.where(x < .5, 0.5 * (2 * x) ** p, 1 - 0.5 * (2 * (1 - x)) ** p)


def circle_path(box, seed):
    """Hand-drawn circle that doesn't quite close. box = x0,y0,x1,y1 in layer px."""
    r = np.random.default_rng(seed)
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2 * 1.16 + 10, (y1 - y0) / 2 * 1.35 + 10
    a0 = r.uniform(-2.6, -1.9)            # start upper left
    sweep = 2 * np.pi * r.uniform(0.9, 0.96)
    s = np.linspace(0, 1, 160)
    a = a0 - sweep * s                    # counter-clockwise like a right hand
    grow = 1 + 0.07 * s
    wob = 1 + 0.025 * np.sin(s * 9 + r.uniform(0, 6)) + 0.015 * np.sin(s * 23 + r.uniform(0, 6))
    tilt = r.uniform(-0.06, 0.06)
    px = rx * grow * wob * np.cos(a)
    py = ry * grow * wob * np.sin(a)
    X = cx + px * np.cos(tilt) - py * np.sin(tilt)
    Y = cy + px * np.sin(tilt) + py * np.cos(tilt)
    return np.stack([X, Y], 1)


def underline_path(box, seed):
    r = np.random.default_rng(seed)
    x0, y0, x1, y1 = box
    s = np.linspace(0, 1, 80)
    X = x0 - 6 + (x1 - x0 + 14) * s
    Y = y1 + 6 + 3 * np.sin(s * 3 + r.uniform(0, 6)) + r.uniform(-2, 2) * s
    return np.stack([X, Y], 1)


def pencil_mask(shape, path, prog, width, seed):
    """Streaky coloured-pencil stroke, heavy at the start and light at the end. Returns float mask."""
    h, w = shape
    m = np.zeros((h, w), np.float32)
    n = max(2, int(len(path) * prog))
    if prog <= 0:
        return m
    r = np.random.default_rng(seed)
    p = path[:n]
    d = np.gradient(path, axis=0)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-6
    strands = 7
    for k in range(strands):
        off = (k / (strands - 1) - 0.5) * width
        streak = np.clip(0.55 + 0.45 * np.convolve(r.normal(0, 1, len(path) + 9), np.ones(10) / 10, 'valid')[:len(path)], 0, 1)
        q = p + nrm[:n] * off + r.normal(0, 0.35, p.shape)
        for i in range(n - 1):
            s = i / len(path)
            a = (0.95 - 0.6 * s) * streak[i] * (0.6 + 0.4 * (1 - abs(off) / (width / 2 + 1e-6)))
            cv2.line(m, tuple(np.int32(q[i] * 4)), tuple(np.int32(q[i + 1] * 4)), float(a), 1, cv2.LINE_AA, 2)
    grain = np.random.default_rng(seed + 1).random((h, w)).astype(np.float32)
    m = m * (0.55 + 0.45 * grain)
    return np.clip(cv2.GaussianBlur(m, (0, 0), 0.6) * 0.9, 0, 1)


def highlighter_mask(shape, box, prog, seed):
    """Chisel-tip yellow highlighter swept left to right. Returns float mask."""
    h, w = shape
    m = np.zeros((h, w), np.float32)
    if prog <= 0:
        return m
    r = np.random.default_rng(seed)
    x0, y0, x1, y1 = box
    hh = (y1 - y0)
    xe = x0 - 4 + (x1 - x0 + 8) * prog
    pts = np.float32([[x0 - 4, y0 - 0.12 * hh + 3], [xe, y0 - 0.12 * hh], [xe - 0.18 * hh, y1 + 0.12 * hh],
                      [x0 - 4 - 0.18 * hh, y1 + 0.12 * hh + 2]])
    cv2.fillPoly(m, [np.int32(pts * 4)], 1.0, cv2.LINE_AA, 2)
    tex = cv2.GaussianBlur(r.random((h, w)).astype(np.float32), (0, 0), 1.0)
    m = m * (0.82 + 0.18 * tex)
    return cv2.GaussianBlur(m, (0, 0), 0.8)


def multiply(img, mask, color, strength=1.0):
    k = (mask * strength)[..., None]
    return img * (1 - k * (1 - color[None, None]))


def reveal(img, paper, fade, phrases, t):
    """Text reveal: everything fades to 20% (fade 0..1), chosen phrases wipe back left to right.
    phrases: list of (box, t_start, dur)."""
    if fade <= 0:
        return img
    h, w = img.shape[:2]
    keep = np.zeros((h, w), np.float32)
    for box, ts, dur in phrases:
        if t <= ts:
            continue
        p = ease_io((t - ts) / dur, 2.2)
        x0, y0, x1, y1 = [int(v) for v in box]
        fw = max(40, int(0.35 * (x1 - x0)))                 # wide feather
        xe = x0 - fw + (x1 - x0 + 2 * fw) * p
        xs = np.arange(x0 - fw, x1 + fw)
        a = np.clip((xe - xs) / fw, 0, 1)
        y0p, y1p = max(0, y0 - 10), min(h, y1 + 10)
        xa, xb = max(0, x0 - fw), min(w, x1 + fw)
        col = a[(xa - (x0 - fw)):(xa - (x0 - fw)) + (xb - xa)]
        vy = np.clip(np.minimum(np.arange(y0p, y1p) - (y0p - 1), y1p - np.arange(y0p, y1p)) / 10.0, 0, 1)
        keep[y0p:y1p, xa:xb] = np.maximum(keep[y0p:y1p, xa:xb], vy[:, None] * col[None, :])
    dim = img * 0.2 + paper[None, None] * 0.8
    k = fade * (1 - keep)
    return img * (1 - k[..., None]) + dim * k[..., None]


class Focus:
    """Focus pull: subject sharp, surroundings blur and dim more the further away they are."""

    def __init__(self, img, box):
        self.levels = [img] + [cv2.GaussianBlur(img, (0, 0), s) for s in (3, 7, 14)]
        h, w = img.shape[:2]
        x0, y0, x1, y1 = box
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        dx = np.maximum(0, np.maximum(x0 - xx, xx - x1))
        dy = np.maximum(0, np.maximum(y0 - yy, yy - y1))
        self.d = np.clip(np.sqrt(dx ** 2 + dy ** 2) / (0.35 * max(h, w)), 0, 1).astype(np.float32)

    def at(self, prog):
        L = self.d * 3 * prog
        out = np.zeros_like(self.levels[0])
        for i, im in enumerate(self.levels):
            wgt = np.clip(1 - np.abs(L - i), 0, 1)
            out += im * wgt[..., None]
        return out * (1 - 0.14 * self.d * prog)[..., None]

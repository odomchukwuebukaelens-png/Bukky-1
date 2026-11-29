"""Procedural textures: smoky charcoal background, aged paper, manila folder."""
import numpy as np, sys
from PIL import Image, ImageFilter
rng = np.random.default_rng(7)
out = sys.argv[1]

def fractal(w, h, octaves=6, base=4):
    acc = np.zeros((h, w)); amp = 1.0; tot = 0
    for o in range(octaves):
        n = base * 2 ** o
        g = rng.random((n * h // w + 2, n + 2))
        img = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        acc += np.asarray(img, dtype=float) / 255 * amp; tot += amp; amp *= 0.55
    acc /= tot
    return (acc - acc.min()) / (acc.max() - acc.min())

# smoke: 2560x1440 so we can drift/zoom slightly
W, H = 2560, 1440
s = fractal(W, H, 7, 3)
s = np.asarray(Image.fromarray((s * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), float) / 255
yy, xx = np.mgrid[0:H, 0:W]
vig = 1 - 0.75 * (((xx - W / 2) / (W / 1.6)) ** 2 + ((yy - H / 2) / (H / 1.4)) ** 2)
v = np.clip((0.06 + 0.30 * s ** 1.4) * np.clip(vig, 0.15, 1), 0, 1)
grain = rng.normal(0, 0.008, (H, W))
v = np.clip(v + grain, 0, 1)
rgb = np.stack([v * 1.0, v * 0.98, v * 0.96], -1)
Image.fromarray((rgb * 255).astype(np.uint8)).save(f"{out}/smoke.jpg", quality=92)

def paper(w, h, base, name, spots=0.10):
    n = fractal(w, h, 6, 6)
    fine = rng.normal(0, 1, (h, w))
    fine = np.asarray(Image.fromarray(((fine * 20) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)), float) / 255 - 0.5
    yy, xx = np.mgrid[0:h, 0:w]
    edge = 1 - 0.35 * (np.abs((xx - w / 2) / (w / 2)) ** 6 + np.abs((yy - h / 2) / (h / 2)) ** 6)
    shade = (0.86 + spots * (n - 0.5) * 2 + 0.05 * fine) * edge
    rgb = np.stack([np.full((h, w), c / 255) for c in base], -1) * shade[..., None]
    Image.fromarray((rgb.clip(0, 1) * 255).astype(np.uint8)).save(f"{out}/{name}", quality=92)

paper(1400, 1000, (236, 226, 202), "paper.jpg")
paper(1600, 1100, (214, 178, 112), "manila.jpg", 0.08)
paper(900, 160, (240, 233, 214), "strip.jpg", 0.05)
print("ok")

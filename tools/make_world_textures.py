#!/usr/bin/env python3
"""Procedural textures for the desk-world renderer (no stock images):
desk.jpg  - tileable dark walnut desk surface
grain_N.png - animated film-grain frames
paper.jpg - light paper fibre texture for prints and sheets
"""
import numpy as np
from PIL import Image, ImageFilter
import os
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engine/public/world")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

def tile_noise(n, scale):
    # tileable value noise by summing wrapped sinusoids
    y, x = np.mgrid[0:n, 0:n] / n * 2 * np.pi
    acc = np.zeros((n, n))
    for _ in range(40):
        kx, ky = rng.integers(-scale, scale + 1, 2)
        ph = rng.uniform(0, 2 * np.pi)
        acc += np.sin(kx * x + ky * y + ph) / (1 + abs(kx) + abs(ky))
    return (acc - acc.min()) / (acc.max() - acc.min())

N = 1600
y, x = np.mgrid[0:N, 0:N] / N * 2 * np.pi
warp = tile_noise(N, 2) * 1.2
rings = np.sin(y * 46 + warp * 3.0) * 0.5 + np.sin(y * 113 + warp * 5.0) * 0.25
# fibres: random noise stretched along the grain (wrap-blur horizontally)
fib = rng.normal(0, 1, (N, N))
k = 61; ker = np.ones(k) / k
fib = np.real(np.fft.ifft(np.fft.fft(fib, axis=1) * np.fft.fft(np.pad(ker, (0, N - k)))[None, :], axis=1))
fib = fib / fib.std()
v = 0.5 + 0.16 * rings + 0.10 * fib + 0.18 * (tile_noise(N, 4) - 0.5)
v = np.clip(v, 0, 1)
r = 30 + 40 * v; g = 19 + 25 * v; b = 12 + 15 * v
img = np.stack([r, g, b], -1) + rng.normal(0, 1.6, (N, N, 3))
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f"{OUT}/desk.jpg", quality=90)

for k in range(6):
    n = rng.normal(128, 38, (540, 960))
    Image.fromarray(np.clip(n, 0, 255).astype(np.uint8)).save(f"{OUT}/grain_{k}.png")

P = 1024
p = 232 + 10 * (tile_noise(P, 20) - 0.5) + rng.normal(0, 3, (P, P))
pi = np.stack([p, p - 5, p - 14], -1)
Image.fromarray(np.clip(pi, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.5)).save(f"{OUT}/paper.jpg", quality=90)
print("textures ->", OUT)

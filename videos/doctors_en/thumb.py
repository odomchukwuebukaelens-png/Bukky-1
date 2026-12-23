"""Thumbnail: a torn calendar page (13 January 1953) beside Stalin (NARA Potsdam photo, PD), countdown number.
Different layout from the Golda thumbnail: dark cold palette, calendar device, portrait right, no red bar."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
P, F, OUT = sys.argv[1:4]
W, H = 1280, 720
bg = Image.new('RGBA', (W, H), (14, 17, 22, 255))
# Stalin, cropped from the Potsdam group photo, cold tone, fading into dark
st = Image.open(f'{P}/cm_stalin_potsdam45.jpg').convert('L').crop((90, 410, 560, 900))
st = ImageEnhance.Contrast(st).enhance(1.35)
st = ImageOps.colorize(st, (6, 8, 12), (214, 222, 230)).resize((int(740 * 470 / 490), 740))
from PIL import ImageChops
def ramp(n, horiz, rev):
    g = Image.linear_gradient('L').resize((st.width, st.height) if not horiz else (st.height, st.width))
    g = g.rotate(90, expand=True) if horiz else g
    return g
import numpy as np
w, h = st.size
xs = np.arange(w)[None, :]; ys = np.arange(h)[:, None]
a1 = np.clip(xs / 260, 0, 1) ** 1.6
a2 = np.clip((w - 1 - xs) / 120, 0, 1)
a3 = np.clip((h - 1 - ys) / 200, 0, 1)
m = Image.fromarray((255 * a1 * a2 * a3).astype('uint8'))
mm = m
bg.paste(st.convert('RGBA'), (W - st.width + 20, 0), mm)
# torn calendar page, tilted
pg = Image.new('RGBA', (430, 470), (238, 232, 218, 255)); dp = ImageDraw.Draw(pg)
dp.rectangle([0, 0, 430, 92], fill=(150, 20, 26, 255))
f1 = ImageFont.truetype(f'{F}/PTSerif-Bold.ttf', 50); f2 = ImageFont.truetype(f'{F}/PTSerif-Bold.ttf', 250); f3 = ImageFont.truetype(f'{F}/PTSerif-Bold.ttf', 44)
dp.text((215, 46), "JANUARY", font=f1, fill=(250, 245, 235), anchor='mm')
dp.text((215, 245), "13", font=f2, fill=(24, 24, 26), anchor='mm')
dp.text((215, 420), "1953", font=f3, fill=(90, 84, 76), anchor='mm')
for x in range(0, 430, 18): dp.polygon([(x, 470), (x + 9, 458), (x + 18, 470)], fill=(0, 0, 0, 0))
pg = pg.rotate(6, expand=True, resample=Image.BICUBIC)
sh = Image.new('RGBA', pg.size, (0, 0, 0, 0)); sh.putalpha(pg.split()[3].point(lambda v: int(v * 0.75)).filter(ImageFilter.GaussianBlur(14)))
bg.alpha_composite(sh, (92, 212)); bg.alpha_composite(pg, (70, 190))
d = ImageDraw.Draw(bg)
big = ImageFont.truetype(f'{F}/PTSerif-Bold.ttf', 132)
def ot(xy, t, f, fill, a='la'):
    for dx in (-4, 0, 4):
        for dy in (-4, 0, 4): d.text((xy[0] + dx, xy[1] + dy), t, font=f, fill=(0, 0, 0, 220), anchor=a)
    d.text(xy, t, font=f, fill=fill, anchor=a)
ot((40, 20), "51 DAYS", big, (232, 44, 44, 255))
ot((50, 160), "LEFT", ImageFont.truetype(f'{F}/PTSerif-Bold.ttf', 46), (240, 236, 226, 255))
# grain
import random
n = Image.effect_noise((W, H), 18).convert('L'); g = Image.merge('RGBA', (n, n, n, n.point(lambda v: 18)))
bg.alpha_composite(g)
bg.convert('RGB').save(OUT, quality=92)

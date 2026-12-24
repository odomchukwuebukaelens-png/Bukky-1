"""Thumbnail: cream desk, Pacelli (LOC photo, Bain) as a taped print, the real line from the
26 Sep 1942 US letter to the Vatican (FRUS 1942 v3 d660) with 'Belzek' circled in red pencil.
usage: python3 thumb.py out.jpg"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance

EP = "/home/user/Bukky-1/videos/pope_en"
FD = "/home/user/Bukky-1/tools/desk/fonts/"
W, H = 1280, 720
rng = np.random.default_rng(7)
# cream desk with paper grain and a soft vignette
base = np.full((H, W, 3), (245, 238, 226), np.float32)
base += rng.normal(0, 5, (H, W, 1))
yy, xx = np.mgrid[0:H, 0:W]
vig = 1 - 0.13 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
base *= vig[..., None]
bg = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")

def shadow_paste(im, x, y, blur=14, off=(12, 14), a=0.45):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(im.split()[3].point(lambda v: int(v * a)).filter(ImageFilter.GaussianBlur(blur)))
    bg.alpha_composite(sh, (x + off[0], y + off[1])); bg.alpha_composite(im, (x, y))

# Pacelli print: crop head and chest, photocopy contrast, white border, tilt
p = Image.open(f"{EP}/media/photos/pacelli_nuncio.jpg").convert("L")
w0, h0 = p.size
p = p.crop((int(w0 * 0.20), int(h0 * 0.06), int(w0 * 0.86), int(h0 * 0.66)))
p = ImageEnhance.Contrast(ImageOps.autocontrast(p, cutoff=1)).enhance(1.15)
ph = 600
p = p.resize((int(ph * p.width / p.height), ph), Image.LANCZOS)
p = Image.merge("RGB", [p.point(lambda v, k=k: int(18 + v * k)) for k in (0.93, 0.90, 0.84)])
card = Image.new("RGBA", (p.width + 36, p.height + 36), (250, 247, 240, 255)); card.paste(p, (18, 18))
card = card.rotate(4, expand=True, resample=Image.BICUBIC)
shadow_paste(card, 40, 40)
# tape
tape = Image.new("RGBA", (170, 46), (235, 225, 190, 170)).rotate(-8, expand=True)
bg.alpha_composite(tape, (40 + card.width // 2 - 90, 26))

# the real line from the US letter, torn strip, Belzek circled
src = Image.open("/home/user/footage/pope/docs/ad660.png").convert("L")
y0, y1, x1 = 872, 922, 1062
st = src.crop((0, y0, x1, y1))
st = ImageOps.autocontrast(st, cutoff=1)
pad = Image.new("L", (st.width + 40, st.height + 30), 250); pad.paste(st, (20, 15)); st = pad
sw = 1000
sc = sw / st.width
st = st.resize((sw, int(st.height * sc)), Image.LANCZOS)
st = Image.merge("RGB", [st.point(lambda v, k=k: int(25 + v * k)) for k in (0.97, 0.95, 0.90)]).convert("RGBA")
bx0, bx1 = (0.238 * src.width + 20) * sc, (0.3026 * src.width + 20) * sc
by0, by1 = (0.3582 * src.height - y0 + 15) * sc, (0.3687 * src.height - y0 + 15) * sc
ov = Image.new("RGBA", st.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
for k in range(3):
    do.ellipse([bx0 - 18 + 2 * k, by0 - 14 - k, bx1 + 18 - k, by1 + 12 + k], outline=(196, 32, 32, 235), width=5)
st.alpha_composite(ov)
mk = Image.new("L", st.size, 255); dm = ImageDraw.Draw(mk)
for x in range(0, st.width, 5):
    dm.rectangle([x, 0, x + 5, int(rng.uniform(0, 6))], fill=0)
    dm.rectangle([x, st.height - int(rng.uniform(0, 6)), x + 5, st.height], fill=0)
st.putalpha(mk)
st = st.rotate(-2.5, expand=True, resample=Image.BICUBIC)
shadow_paste(st, W - st.width + 30, 520)

d = ImageDraw.Draw(bg)
f_big = ImageFont.truetype(FD + "AbrilFatface-Regular.ttf", 112)
f_typ = ImageFont.truetype(FD + "SpecialElite-Regular.ttf", 33)
for i, line in enumerate(["HE WAS", "TOLD."]):
    tw = d.textlength(line, font=f_big)
    d.text((W - tw - 60, 70 + i * 128), line, font=f_big, fill=(28, 26, 24))
s2 = "a US letter to the Vatican, 1942"
d.text((W - d.textlength(s2, font=f_typ) - 62, 345), s2, font=f_typ, fill=(150, 40, 30))
# yellow highlighter under TOLD.
hl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dh = ImageDraw.Draw(hl)
tw = d.textlength("TOLD.", font=f_big)
dh.polygon([(W - tw - 75, 268), (W - 45, 262), (W - 42, 300), (W - tw - 72, 306)], fill=(255, 222, 60, 110))
bg = Image.alpha_composite(bg, hl)
d = ImageDraw.Draw(bg)
for i, line in enumerate(["HE WAS", "TOLD."]):
    tw = d.textlength(line, font=f_big)
    d.text((W - tw - 60, 70 + i * 128), line, font=f_big, fill=(28, 26, 24))
bg.convert("RGB").save(sys.argv[1], quality=92)

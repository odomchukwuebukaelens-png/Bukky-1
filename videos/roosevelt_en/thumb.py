"""Thumbnail: FDR (LOC photo) left, the real FRUS 1943 line with 'understandable' circled, a PRIVATE stamp.
usage: python3 thumb.py out.jpg"""
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance

EP = "/home/user/Bukky-1/videos/roosevelt_en"
FD = "/home/user/Bukky-1/tools/desk/fonts/"
W, H = 1280, 720
bg = Image.new("RGBA", (W, H), (22, 32, 52, 255))
# faint full FRUS page texture across the background
pg = Image.open("/dev/shm/fdr_docs/frus608.png").convert("L")
pg = ImageOps.fit(pg, (W, H), centering=(0.5, 0.45))
tex = Image.new("RGBA", (W, H), (210, 220, 235, 0)); tex.putalpha(ImageOps.invert(pg).point(lambda v: int(v * 0.045)))
bg.alpha_composite(tex)

# FDR, left, fading out to the right
fdr = Image.open(f"{EP}/media/photos/fdr_radio.jpg").convert("L")
w0, h0 = fdr.size
fdr = fdr.crop((int(w0 * 0.10), int(h0 * 0.07), int(w0 * 0.78), int(h0 * 0.93)))
fdr = ImageEnhance.Contrast(fdr).enhance(1.25)
fdr = fdr.resize((int(H * fdr.width / fdr.height), H))
fdr_rgb = Image.merge("RGB", [fdr.point(lambda v, k=k: min(255, int(v * k))) for k in (0.95, 0.98, 1.06)])
m = Image.new("L", fdr.size, 255); d = ImageDraw.Draw(m)
for x in range(260):
    d.line([(fdr.width - 260 + x, 0), (fdr.width - 260 + x, H)], fill=int(255 * (1 - x / 260) ** 1.4))
bg.paste(fdr_rgb, (-30, 0), m)

# the real line from the McCrea notes, as a torn strip
src = cv2.imread("/dev/shm/fdr_docs/frus608.png")
h, w = src.shape[:2]
y0, y1 = int(0.522 * h), int(0.62 * h)
strip = cv2.cvtColor(src[y0:y1, int(0.08 * w):int(0.97 * w)], cv2.COLOR_BGR2RGB)
st = Image.fromarray(strip).convert("L")
st = ImageOps.autocontrast(st, cutoff=2)
st = Image.merge("RGB", [st.point(lambda v, k=k: int(30 + v * k)) for k in (0.88, 0.85, 0.78)])
sw = 760
st = st.resize((sw, int(sw * st.height / st.width)), Image.LANCZOS)
# circle the word 'understandable' (OCR box 0.7171-0.8903 in page x, row 0.5335-0.5466)
ux0 = (0.7171 - 0.08) / 0.89 * sw; ux1 = (0.8903 - 0.08) / 0.89 * sw
uy0 = (0.5335 * h - y0) / (y1 - y0) * st.height; uy1 = (0.5466 * h - y0) / (y1 - y0) * st.height
ov = Image.new("RGBA", st.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
for k in range(3):
    do.ellipse([ux0 - 16 + k, uy0 - 12 - k, ux1 + 16 - k, uy1 + 12 + k], outline=(200, 30, 30, 230), width=5)
st = st.convert("RGBA"); st.alpha_composite(ov)
# torn edges
mk = Image.new("L", st.size, 255); dm = ImageDraw.Draw(mk); rnd = np.random.default_rng(4)
for x in range(0, st.width, 6):
    dm.rectangle([x, 0, x + 6, int(rnd.uniform(0, 7))], fill=0)
    dm.rectangle([x, st.height - int(rnd.uniform(0, 7)), x + 6, st.height], fill=0)
st.putalpha(mk)
st = st.rotate(-3, expand=True, resample=Image.BICUBIC)
sh = Image.new("RGBA", st.size, (0, 0, 0, 0)); sh.putalpha(st.split()[3].point(lambda v: int(v * 0.6)).filter(ImageFilter.GaussianBlur(12)))
px, py = W - st.width - 20, 300
bg.alpha_composite(sh, (px + 14, py + 16)); bg.alpha_composite(st, (px, py))

d = ImageDraw.Draw(bg)
f_big = ImageFont.truetype(FD + "SpecialElite-Regular.ttf", 92)
f_sm = ImageFont.truetype(FD + "SpecialElite-Regular.ttf", 38)
txt = "\"understandable\""
tw = d.textlength(txt, font=f_big)
d.text((W - tw - 40 + 3, 178 + 3), txt, font=f_big, fill=(0, 0, 0))
d.text((W - tw - 40, 178), txt, font=f_big, fill=(245, 238, 226))
s2 = "Roosevelt, Casablanca, 1943"
d.text((W - d.textlength(s2, font=f_sm) - 44, 272), s2, font=f_sm, fill=(230, 190, 120))

# PRIVATE stamp
stp = Image.new("RGBA", (420, 130), (0, 0, 0, 0)); ds = ImageDraw.Draw(stp)
fs = ImageFont.truetype(FD + "AbrilFatface-Regular.ttf", 80)
ds.rectangle([6, 6, 414, 124], outline=(205, 35, 35, 235), width=9)
ds.text((210, 67), "PRIVATE", font=fs, fill=(205, 35, 35, 235), anchor="mm")
grain = Image.fromarray((np.random.default_rng(2).random((130, 420)) > 0.22).astype(np.uint8) * 255)
stp.putalpha(Image.fromarray(np.minimum(np.array(stp.split()[3]), np.array(grain))))
stp = stp.rotate(7, expand=True, resample=Image.BICUBIC)
bg.alpha_composite(stp, (W - stp.width - 60, 0))
bg.convert("RGB").save(sys.argv[1], quality=92)

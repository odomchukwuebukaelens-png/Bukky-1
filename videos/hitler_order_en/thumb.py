"""Thumbnail: charcoal board, halftone paper cutout of Hitler (Universal Newsreel 1942 frame, public domain),
the real German 630-PS letterhead (IMT XXVI p.169) with 'ADOLF HITLER' circled, headline 'THE MISSING ORDER'.
usage: python3 thumb.py out.jpg"""
import sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
sys.path.insert(0, "/home/user/Bukky-1/tools/desk")
import collage
FD = "/home/user/Bukky-1/tools/desk/fonts/"
W, H = 1280, 720
rng = np.random.default_rng(11)
base = np.full((H, W, 3), (34, 32, 30), np.float32) + rng.normal(0, 4, (H, W, 1))
yy, xx = np.mgrid[0:H, 0:W]
base *= (1 - 0.25 * (((xx - W * 0.6) / W) ** 2 + ((yy - H / 2) / H) ** 2))[..., None]
bg = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")

def shadow_paste(im, x, y, blur=16, off=(14, 16), a=0.7):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(im.split()[3].point(lambda v: int(v * a)).filter(ImageFilter.GaussianBlur(blur)))
    bg.alpha_composite(sh, (x + off[0], y + off[1])); bg.alpha_composite(im, (x, y))

# halftone cutout (premultiplied BGRA float)
c = collage.cutout("/home/user/footage/hitler/photos/hitler42.png", [0, 0, 1, 0.8], seed=4)
a = np.clip(c[..., 3:4], 1e-6, 1)
rgb = np.clip(c[..., :3] / a, 0, 1)[..., ::-1]
rgb = np.where(c[..., 3:4] > 0.5, rgb ** 0.85, rgb)
cut = Image.fromarray((np.concatenate([rgb, c[..., 3:4]], 2) * 255).astype(np.uint8), "RGBA")
ch = 700; cut = cut.resize((int(ch * cut.width / cut.height), ch), Image.LANCZOS).rotate(-3, expand=True, resample=Image.BICUBIC)
shadow_paste(cut, W - cut.width + 40, H - cut.height + 30)

# the real letterhead line of 630-PS, torn strip
src = Image.open("/home/user/footage/hitler/docs/imt26_630.png").convert("L")
st = ImageOps.autocontrast(src.crop((110, 740, 1530, 850)), cutoff=1)
sw = 760; sc = sw / st.width; st = st.resize((sw, int(st.height * sc)), Image.LANCZOS)
st = Image.merge("RGB", [st.point(lambda v, k=k: int(25 + v * k)) for k in (0.97, 0.94, 0.88)]).convert("RGBA")
ov = Image.new("RGBA", st.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
x0, y0, x1, y1 = (151 - 110) * sc, (774 - 740) * sc, (485 - 110) * sc, (804 - 740) * sc
for k in range(3):
    do.ellipse([x0 - 22 + 2 * k, y0 - 18 - k, x1 + 22 - k, y1 + 16 + k], outline=(206, 36, 30, 240), width=5)
st.alpha_composite(ov)
mk = Image.new("L", st.size, 255); dm = ImageDraw.Draw(mk)
for x in range(0, st.width, 5):
    dm.rectangle([x, 0, x + 5, int(rng.uniform(0, 7))], fill=0)
    dm.rectangle([x, st.height - int(rng.uniform(0, 7)), x + 5, st.height], fill=0)
st.putalpha(mk); st = st.rotate(2, expand=True, resample=Image.BICUBIC)
shadow_paste(st, 30, 470)

d = ImageDraw.Draw(bg)
fb = ImageFont.truetype(FD + "AbrilFatface-Regular.ttf", 118)
ft = ImageFont.truetype(FD + "SpecialElite-Regular.ttf", 34)
d.text((54, 60), "THE", font=fb, fill=(244, 238, 226))
d.text((54, 180), "MISSING", font=fb, fill=(244, 238, 226))
d.text((54, 300), "ORDER", font=fb, fill=(226, 172, 40))
d.text((60, 432), "what the Nazi files say", font=ft, fill=(214, 70, 56))
bg.convert("RGB").save(sys.argv[1], quality=92)

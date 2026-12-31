"""Thumbnail: Rudolf Hess in the dock, wearing headphones (US Army Signal Corps film, USHMM RG-60.0006, 1946; frame, timecode cropped),
eyes picked out by a yellow band, "HE REMEMBERED" in yellow on black, one red accent.
New layout for the channel: face left, bold sans type right (Höss used typed paper strips, Göring a cream panel)."""
import random
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageEnhance
S = "/home/user/footage/hess/stills/hcu_255.png"
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
W, H = 1280, 720
YEL, RED = (255, 214, 0), (214, 30, 36)
bg = Image.new("RGB", (W, H), (10, 10, 10))
fr = Image.open(S).convert("L").crop((240, 10, 640, 432))
fr = ImageOps.autocontrast(fr, cutoff=1)
sc = 800 / fr.height
fr = fr.resize((int(fr.width * sc), 800), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 110, 2))
fr = ImageEnhance.Contrast(fr).enhance(1.15)
ox, oy = -70, -50
m = Image.linear_gradient("L").rotate(-90, expand=True).resize(fr.size)       # fade the right edge into black
m = m.point(lambda p: min(255, int(p * 2.0)))
face = fr.convert("RGB")
bg.paste(face, (ox, oy), m)
# eyes: a light lift on the eye line, framed in yellow
X0, Y0 = 240, 10
box = (int((296 - X0) * sc) + ox, int((112 - Y0) * sc) + oy, int((476 - X0) * sc) + ox, int((166 - Y0) * sc) + oy)
reg = bg.crop(box)
reg = ImageEnhance.Brightness(reg).enhance(1.0)
reg = ImageEnhance.Contrast(reg).enhance(1.1)
bg = ImageEnhance.Brightness(bg).enhance(0.72)
bg.paste(reg, box[:2])
ImageDraw.Draw(bg).rectangle(box, outline=YEL, width=8)
random.seed(5)
g = Image.effect_noise((W, H), 20).convert("RGB")
bg = Image.blend(bg, g, 0.05)
d = ImageDraw.Draw(bg)
fx = 640
def fit(word, maxw, start):
    n = start
    while ImageDraw.Draw(bg).textbbox((0, 0), word, font=ImageFont.truetype(B, n))[2] > maxw: n -= 2
    return ImageFont.truetype(B, n)
f1 = fit("HE", 600, 160); f2 = fit("REMEMBERED", W - fx - 36, 140)
for word, f, y in (("HE", f1, 120), ("REMEMBERED", f2, 330)):
    d.text((fx + 5, y + 7), word, font=f, fill=(0, 0, 0))
    d.text((fx, y), word, font=f, fill=YEL)
d.rectangle((fx, 470, fx + 300, 484), fill=RED)
fs = ImageFont.truetype(B, 34)
d.text((fx, 506), "NUREMBERG · 30 NOV 1945", font=fs, fill=(235, 232, 225))
bg.save("/home/user/Bukky-1/videos/hess_en/thumbnail.jpg", quality=92)
# checks: small size and greyscale
bg.resize((168, 94), Image.LANCZOS).save("/tmp/claude-0/s/651362805857/scratchpad/hess/thumb_168.png")
bg.convert("L").save("/tmp/claude-0/s/651362805857/scratchpad/hess/thumb_grey.png")
print("ok")

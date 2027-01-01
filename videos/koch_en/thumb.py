"""Thumbnail: Ilse Koch leaving the Dachau courtroom, 1947 (US Army Signal Corps photo, USHMM pa1040532, courtesy of NARA,
public domain). Right: "LIFE" struck through in red, "4 YEARS" in yellow. Face left (Oberheuser had it on the right)."""
import random
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageEnhance
S = "/home/user/footage/koch/photos/pa1040532.jpg"
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
W, H = 1280, 720
RED, WHITE, YEL = (214, 30, 36), (240, 238, 232), (255, 214, 0)
bg = Image.new("RGB", (W, H), (10, 10, 10))
fr = Image.open(S).convert("L").crop((95, 190, 445, 620))
fr = ImageOps.autocontrast(fr, cutoff=1)
sc = 780 / fr.height
fr = fr.resize((int(fr.width * sc), 780), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 120, 2))
fr = ImageEnhance.Contrast(fr).enhance(1.25)
m = Image.linear_gradient("L").rotate(-90, expand=True).resize(fr.size)         # fade the right edge into black
m = m.point(lambda p: min(255, int(p * 2.0)))
bg.paste(fr.convert("RGB"), (-10, -40), m)
random.seed(7)
bg = Image.blend(bg, Image.effect_noise((W, H), 20).convert("RGB"), 0.05)
d = ImageDraw.Draw(bg)
f1 = ImageFont.truetype(B, 190); f2 = ImageFont.truetype(B, 120)
x0 = 640
d.text((x0 + 6, 70 + 8), "LIFE", font=f1, fill=(0, 0, 0)); d.text((x0, 70), "LIFE", font=f1, fill=WHITE)
bx = d.textbbox((x0, 70), "LIFE", font=f1)
d.line((bx[0] - 15, bx[3] - 5, bx[2] + 15, bx[1] + 20), fill=RED, width=24)
d.text((x0 + 5, 336), "4 YEARS", font=f2, fill=(0, 0, 0)); d.text((x0, 330), "4 YEARS", font=f2, fill=YEL)
d.rectangle((x0, 500, x0 + 260, 512), fill=RED)
d.text((x0, 540), "THE US ARMY CUT IT", font=ImageFont.truetype(B, 44), fill=WHITE)
bg.save("/home/user/Bukky-1/videos/koch_en/thumbnail.jpg", quality=92)
bg.resize((168, 94), Image.LANCZOS).resize((504, 282), Image.NEAREST).save("/tmp/claude-0/s/651362805857/scratchpad/ko_thumb_168.png")
print("ok")

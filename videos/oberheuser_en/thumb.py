"""Thumbnail: Herta Oberheuser in the dock hearing her sentence, 20 August 1947 (US Army Signal Corps photo, USHMM pa1040824,
public domain). Left: "20 YEARS" struck through in red, "SHE SERVED 5" in white on black.
New layout for the channel: face on the RIGHT, figures on the left (Hess: face left, words right)."""
import random
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageEnhance
S = "/home/user/footage/ober/photos/pa1040824.jpg"
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
W, H = 1280, 720
RED, WHITE, YEL = (214, 30, 36), (240, 238, 232), (255, 214, 0)
bg = Image.new("RGB", (W, H), (10, 10, 10))
fr = Image.open(S).convert("L").crop((575, 330, 935, 780))
fr = ImageOps.autocontrast(fr, cutoff=1)
sc = 760 / fr.height
fr = fr.resize((int(fr.width * sc), 760), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 120, 2))
fr = ImageEnhance.Contrast(fr).enhance(1.2)
m = Image.linear_gradient("L").rotate(90, expand=True).resize(fr.size)          # fade the left edge into black
m = m.point(lambda p: min(255, int(p * 2.2)))
ox = W - fr.width + 10
bg.paste(fr.convert("RGB"), (ox, -20), m)
random.seed(7)
bg = Image.blend(bg, Image.effect_noise((W, H), 20).convert("RGB"), 0.05)
d = ImageDraw.Draw(bg)
x0 = 60
f1 = ImageFont.truetype(B, 150); f2 = ImageFont.truetype(B, 92)
for word, f, y, col in (("20", f1, 70, WHITE), ("YEARS", f1, 230, WHITE)):
    d.text((x0 + 5, y + 7), word, font=f, fill=(0, 0, 0)); d.text((x0, y), word, font=f, fill=col)
bx = d.textbbox((x0, 230), "YEARS", font=f1)
d.line((x0 - 10, 360, bx[2] + 10, 110), fill=RED, width=22)                      # the strike-through
d.text((x0 + 4, 446), "SHE SERVED 5", font=f2, fill=(0, 0, 0)); d.text((x0, 440), "SHE SERVED 5", font=f2, fill=YEL)
d.rectangle((x0, 570, x0 + 260, 582), fill=RED)
d.text((x0, 606), "NUREMBERG · 20 AUG 1947", font=ImageFont.truetype(B, 34), fill=WHITE)
bg.save("/home/user/Bukky-1/videos/oberheuser_en/thumbnail.jpg", quality=92)
bg.resize((168, 94), Image.LANCZOS).resize((504, 282), Image.NEAREST).save("/tmp/claude-0/s/651362805857/scratchpad/ob_thumb_168.png")
bg.convert("L").save("/tmp/claude-0/s/651362805857/scratchpad/ob_thumb_grey.png")
print("ok")

"""Thumbnail: Eichmann in court, headphones on (Israel GPO D482-067, public domain), full-bleed on the right,
a reel of interrogation tape on the left with "275 HOURS". Layout differs from the Höss (paper strips)
and Göring (cream panel) thumbnails."""
import random
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
F = "/home/user/Bukky-1/tools/desk/fonts/"
PH = "/home/user/footage/eich/photos/trial61.jpg"
W, H = 1280, 720
bg = Image.new("RGB", (W, H), (16, 17, 19))
fr = Image.open(PH).convert("L")
fr = fr.crop((int(fr.width * 0.08), int(fr.height * 0.04), int(fr.width * 0.95), int(fr.height * 0.62)))
fr = ImageOps.autocontrast(fr, cutoff=1)
sc = 760 / fr.height
fr = fr.resize((int(fr.width * sc), 760), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 80, 2))
fr = ImageOps.colorize(fr, (10, 12, 16), (232, 232, 226))
m = Image.linear_gradient("L").rotate(90, expand=True).resize(fr.size).point(lambda p: min(255, int(p * 2.0)))
bg.paste(fr, (W - fr.width + 60, -30), m)
d = ImageDraw.Draw(bg)

# tape reel (drawn, not a photo)
cx, cy, R = 250, 255, 170
d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(40, 36, 32), outline=(150, 140, 120), width=6)
d.ellipse((cx - R + 30, cy - R + 30, cx + R - 30, cy + R - 30), fill=(70, 52, 34))     # wound tape
for r in range(R - 40, 60, -9):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(84, 64, 42), width=1)
d.ellipse((cx - 58, cy - 58, cx + 58, cy + 58), fill=(196, 188, 170))
for k in range(3):
    import math
    a = math.radians(90 + k * 120)
    x, y = cx + 34 * math.cos(a), cy + 34 * math.sin(a)
    d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(40, 36, 32))
d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=(16, 17, 19))
# tape running off the reel to the right edge of the panel
d.line((cx + R - 30, cy + 20, 520, 470), fill=(70, 52, 34), width=7)

fb = ImageFont.truetype(F + "AbrilFatface-Regular.ttf", 128)
fs = ImageFont.truetype(F + "SpecialElite-Regular.ttf", 40)
d.text((52, 455), "275", font=fb, fill=(244, 200, 66))
d.text((300, 500), "HOURS", font=ImageFont.truetype(F + "AbrilFatface-Regular.ttf", 76), fill=(244, 200, 66))
d.rectangle((52, 625, 52 + 470, 678), fill=(176, 26, 26))
d.text((66, 630), "WHAT HE ADMITTED", font=fs, fill=(250, 246, 238))
random.seed(5)
bg = Image.blend(bg, Image.effect_noise((W, H), 18).convert("RGB"), 0.05)
bg.save("/home/user/Bukky-1/videos/eichmann_en/thumbnail.jpg", quality=92)
print("thumbnail.jpg written")

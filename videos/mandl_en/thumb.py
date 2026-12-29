"""Thumbnail: a prison-wall tally of 33 days, 32 struck through, beside Mandl at the Kraków trial (PD-Poland still)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
import random
F = "/home/user/Bukky-1/tools/desk/fonts/"
W, H = 1280, 720
img = Image.new("RGB", (W, H), (26, 24, 22))
# plaster wall texture on the left
random.seed(7)
wall = Image.new("L", (W, H), 70)
dw = ImageDraw.Draw(wall)
for _ in range(9000):
    x, y = random.randrange(W), random.randrange(H); v = random.randrange(40, 110)
    dw.point((x, y), fill=v)
wall = wall.filter(ImageFilter.GaussianBlur(1.2))
img.paste(ImageOps.colorize(wall, (20, 18, 16), (92, 84, 74)), (0, 0))
# portrait, right side, fading into the wall
p = Image.open("/home/user/footage/mandl/photos/trial1.jpg").convert("L")
p = ImageEnhance.Contrast(p).enhance(1.25)
s = H / p.height * 1.12; p = p.resize((int(p.width * s), int(p.height * s)))
p = p.crop((int(p.width * 0.18), int(p.height * 0.02), int(p.width * 0.18) + 760, int(p.height * 0.02) + H))
pc = ImageOps.colorize(p, (8, 8, 8), (236, 232, 222))
mask = Image.new("L", pc.size, 255); md = ImageDraw.Draw(mask)
for x in range(220):
    md.line([(x, 0), (x, H)], fill=int(255 * x / 220))
img.paste(pc, (W - pc.width, 0), mask)
d = ImageDraw.Draw(img)
# tally: 33 chalk strokes in groups of five, the last one left standing
chalk = (232, 226, 210)
x0, y0, gx, gy = 56, 60, 160, 150
n = 0
for row in range(3):
    for g in range(3):
        for k in range(5):
            if n >= 33: break
            bx = x0 + g * gx; by = y0 + row * gy
            if k < 4:
                xx = bx + k * 26 + random.randint(-2, 2)
                d.line([(xx, by + random.randint(-3, 3)), (xx + random.randint(-5, 5), by + 112)], fill=chalk, width=8)
            else:
                d.line([(bx - 12, by + 92), (bx + 100, by + 18)], fill=chalk, width=8)
            n += 1
# the 33rd mark: stroke in red, last in the grid
d.text((48, 560), "DAY 33", font=ImageFont.truetype(F + "AbrilFatface-Regular.ttf", 104), fill=(206, 40, 32))
d.text((54, 676), "MARIA MANDL · KRAKÓW 1948", font=ImageFont.truetype(F + "SpecialElite-Regular.ttf", 30), fill=chalk)
img.save("/home/user/Bukky-1/videos/mandl_en/thumbnail.jpg", quality=93)

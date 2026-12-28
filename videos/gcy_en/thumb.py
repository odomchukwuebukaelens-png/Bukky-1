"""Thumbnail: Göring (US Army film, May 1945) on the left, a red pencil ring at his mouth, the question on the right."""
import math
import random
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
F = "/home/user/Bukky-1/tools/desk/fonts/"
S = "/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/gcy/th_45.png"
W, H = 1280, 720
bg = Image.new("RGB", (W, H), (236, 230, 216))          # cream desk paper
fr = Image.open(S).convert("L")                          # 720x480 frame, 4:3 pixels shown 640x480
fr = fr.resize((640, 480), Image.LANCZOS)
fr = fr.crop((150, 0, 600, 480))                          # face and Knight's Cross
fr = ImageOps.autocontrast(fr, cutoff=1).filter(ImageFilter.UnsharpMask(2, 80, 2))
sc = 760 / fr.height
fr = fr.resize((int(fr.width * sc), 760), Image.LANCZOS).convert("RGB")
m = Image.linear_gradient("L").rotate(90, expand=True).resize(fr.size)     # fade the right edge into the paper
m = ImageOps.invert(m).point(lambda p: min(255, int(p * 3.0)))
bg.paste(fr, (-20, -20), m)
d = ImageDraw.Draw(bg)
# red pencil ring round the mouth, drawn as a wobbly double stroke
cx, cy, rx, ry = 375, 382, 118, 62
random.seed(7)
for k in range(2):
    pts = []
    for i in range(0, 380, 4):
        a = math.radians(i - 20)
        j = random.uniform(-3, 3)
        pts.append((cx + (rx + j + k * 6) * math.cos(a), cy + (ry + j + k * 4) * math.sin(a)))
    d.line(pts, fill=(186, 30, 26), width=7 - k * 2, joint="curve")
f1 = ImageFont.truetype(F + "AbrilFatface-Regular.ttf", 100)
f2 = ImageFont.truetype(F + "SpecialElite-Regular.ttf", 33)
x = 735
for n, line in enumerate(["WHO", "GAVE HIM", "THE", "POISON?"]):
    d.text((x, 36 + n * 112), line, font=f1, fill=(24, 22, 20))
# highlighter swipe under the key word
d.rectangle((x - 6, 420, x + 470, 456), fill=(240, 200, 60))
d.text((x, 36 + 3 * 112), "POISON?", font=f1, fill=(24, 22, 20))
d.text((x + 4, 560), "NUREMBERG, 15 OCT 1946", font=f2, fill=(186, 30, 26))
d.text((x + 4, 610), "HOURS BEFORE THE GALLOWS", font=f2, fill=(60, 56, 50))
bg.save("/home/user/Bukky-1/videos/gcy_en/thumbnail.jpg", quality=92)

"""Thumbnail: Mengele's face (Buenos Aires ID photo, c. 1956) beside the 1985 skull-face superimposition that identified
his bones (US Navy Medicine, 1986, PD). Words: he had been dead six years while the world still hunted him."""
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance, ImageFilter
F = "/home/user/Bukky-1/tools/desk/fonts/"
PH = "/home/user/footage/meng/photos/"
W, H = 1280, 720
img = Image.new("RGB", (W, H), (14, 13, 12))
# left: the living man
p = Image.open(PH + "mengele1956.jpg").convert("L")
p = ImageEnhance.Contrast(p).enhance(1.35)
s = H / p.height * 1.05; p = p.resize((int(p.width * s), int(p.height * s)))
p = p.crop(((p.width - 660) // 2, 10, (p.width - 660) // 2 + 660, 10 + H))
img.paste(ImageOps.colorize(p, (6, 6, 6), (238, 233, 222)), (0, 0))
# right: the skull laid over his face (frontal half of Helmer's comparison)
q = Image.open(PH + "navy_p12c.jpg").convert("L")
q = q.crop((int(q.width * 0.035), int(q.height * 0.05), int(q.width * 0.465), q.height))
q = ImageEnhance.Contrast(q).enhance(1.3)
s = max(H / q.height, 640 / q.width); q = q.resize((int(q.width * s) + 1, int(q.height * s) + 1))
q = q.crop(((q.width - 640) // 2, 0, (q.width - 640) // 2 + 640, H))
qc = ImageOps.colorize(q, (8, 6, 6), (226, 214, 200))
mask = Image.new("L", qc.size, 255); md = ImageDraw.Draw(mask)
for x in range(90):
    md.line([(x, 0), (x, H)], fill=int(255 * x / 90))
img.paste(qc, (W - qc.width, 0), mask)
# a dark band at the bottom for the words
band = Image.new("L", (W, 260), 0); bd = ImageDraw.Draw(band)
for y in range(260):
    bd.line([(0, y), (W, y)], fill=int(235 * min(1, y / 120)))
img.paste(Image.new("RGB", (W, 260), (10, 9, 8)), (0, H - 260), band)
d = ImageDraw.Draw(img)
big = ImageFont.truetype(F + "AbrilFatface-Regular.ttf", 118)
small = ImageFont.truetype(F + "SpecialElite-Regular.ttf", 44)
d.text((44, H - 196), "DEAD 6 YEARS", font=big, fill=(232, 40, 30), stroke_width=2, stroke_fill=(20, 6, 6))
d.text((52, H - 62), "...and the world was still hunting him", font=small, fill=(236, 230, 216))
img.save("/home/user/Bukky-1/videos/mengele_en/thumbnail.jpg", quality=93)
img.resize((320, 180)).save("/tmp/claude-0/s/651362805857/scratchpad/thumb_small.jpg")

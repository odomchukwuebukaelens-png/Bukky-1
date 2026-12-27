"""Thumbnail: Werner Goldberg's 1939 portrait, the race chart's half-black circle, one question."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
F = "/home/user/Bukky-1/tools/desk/fonts/"
W, H = 1280, 720
bg = Image.new("RGB", (W, H), (22, 22, 20))
# subtle paper grain vignette
v = Image.radial_gradient("L").resize((W, H)).point(lambda p: int(p * 0.55))
bg = Image.composite(Image.new("RGB", (W, H), (8, 8, 7)), bg, v)
ph = Image.open("/home/user/footage/jsold/photos/goldberg39.jpg").convert("L")
ph = ImageOps.autocontrast(ph, cutoff=1)
ph = ph.crop((40, 120, 1000, 1567))
ph = ph.resize((int(ph.width * 720 / ph.height * 1.05), int(720 * 1.05)))
ph = ph.convert("RGB")
x0 = W - ph.width + 30
# fade the photo's left edge into the dark
m = Image.linear_gradient("L").rotate(90, expand=True).resize(ph.size)
m = ImageOps.invert(m).point(lambda p: min(255, int(p * 3.2)))
bg.paste(ph, (x0, -20), m)
d = ImageDraw.Draw(bg)
# the chart symbol: a circle, half black, half white
cx, cy, r = 150, 560, 92
d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(240, 236, 226), outline=(240, 236, 226), width=6)
d.pieslice((cx - r, cy - r, cx + r, cy + r), 90, 270, fill=(15, 15, 14))
d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(240, 236, 226), width=6)
f1 = ImageFont.truetype(F + "AbrilFatface-Regular.ttf", 96)
f2 = ImageFont.truetype(F + "SpecialElite-Regular.ttf", 41)
f3 = ImageFont.truetype(F + "SpecialElite-Regular.ttf", 30)
d.text((58, 70), "THE IDEAL", font=f1, fill=(240, 236, 226))
d.text((58, 172), "GERMAN", font=f1, fill=(240, 236, 226))
d.text((58, 274), "SOLDIER?", font=f1, fill=(240, 236, 226))
# red stamp-like line
d.rectangle((58, 402, 690, 462), fill=(176, 28, 24))
d.text((74, 410), "HIS FATHER WAS BORN JEWISH", font=f2, fill=(250, 246, 236))
d.text((268, 520), "\"MISCHLING", font=f3, fill=(200, 196, 186))
d.text((268, 558), " 1st DEGREE\"", font=f3, fill=(200, 196, 186))
d.text((268, 600), "Berlin, 1939", font=f3, fill=(140, 136, 128))
bg.save("/home/user/Bukky-1/videos/jsold_en/thumbnail.jpg", quality=92)

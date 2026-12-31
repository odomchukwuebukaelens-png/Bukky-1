"""Thumbnail: Höss in the witness box (US Army film 111-ADC-5874, 15 April 1946) on a dark ground,
his own words typed on three paper strips. Different layout from the cream-panel Göring thumbnails."""
import random
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
F = "/home/user/Bukky-1/tools/desk/fonts/"
S = "/home/user/footage/hoess/photos/hs_cu.png"   # frame of 111-ADC-5874, 15 April 1946 (timecode cropped)
W, H = 1280, 720
bg = Image.new("RGB", (W, H), (22, 21, 20))
fr = Image.open(S).convert("L").crop((170, 60, 500, 400))            # head, shoulders, headphones
fr = ImageOps.autocontrast(fr, cutoff=1)
sc = 800 / fr.height
fr = fr.resize((int(fr.width * sc), 800), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 90, 2))
fr = ImageOps.colorize(fr, (14, 13, 12), (236, 230, 216))
m = Image.linear_gradient("L").rotate(90, expand=True).resize(fr.size)   # fade the left edge into the dark
m = m.point(lambda p: min(255, int(p * 2.2)))
bg.paste(fr, (W - fr.width + 40, -40), m)
# film grain
random.seed(3)
g = Image.effect_noise((W, H), 18).convert("RGB")
bg = Image.blend(bg, g, 0.06)
d = ImageDraw.Draw(bg)
ft = ImageFont.truetype(F + "SpecialElite-Regular.ttf", 92)
fs = ImageFont.truetype(F + "SpecialElite-Regular.ttf", 34)


def strip(text, x, y, rot, pad=(26, 14)):
    tw = d.textbbox((0, 0), text, font=ft)
    w, h = tw[2] - tw[0] + 2 * pad[0], tw[3] - tw[1] + 2 * pad[1] + 10
    s = Image.new("RGBA", (w, h), (242, 238, 226, 255))
    sd = ImageDraw.Draw(s)
    for i in range(0, w, 6):                                     # torn top and bottom edges
        sd.rectangle((i, 0, i + 6, random.randint(0, 5)), fill=(0, 0, 0, 0))
        sd.rectangle((i, h - random.randint(0, 5), i + 6, h), fill=(0, 0, 0, 0))
    sd.text((pad[0] - tw[0], pad[1] - tw[1] + 4), text, font=ft, fill=(20, 18, 16))
    s = s.rotate(rot, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", s.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 150), (0, 0), s.split()[3])
    bg.paste(sh.filter(ImageFilter.GaussianBlur(8)), (x + 8, y + 10), sh.filter(ImageFilter.GaussianBlur(8)))
    bg.paste(s, (x, y), s)
    return s.size


strip("\"I AM", 46, 92, 2.0)
strip("ENTIRELY", 58, 230, -1.5)
w, h = strip("NORMAL.\"", 40, 372, 1.2)
d = ImageDraw.Draw(bg)
# red pencil underline under NORMAL
random.seed(11)
pts = [(60 + i * 12, 372 + h + 6 + random.uniform(-3, 3) - i * 0.25) for i in range(0, 34)]
d.line(pts, fill=(200, 36, 30), width=7, joint="curve")
d.text((58, 560), "THE COMMANDANT OF AUSCHWITZ", font=fs, fill=(214, 60, 50))
d.text((58, 606), "TO THE NUREMBERG PSYCHOLOGIST, 1946", font=fs, fill=(210, 204, 192))
bg.save("/home/user/Bukky-1/videos/hoess_en/thumbnail.jpg", quality=92)
print("ok")

"""Thumbnail: the Celle portrait of Irma Grese (Sgt John Silverside, No 5 AFPU, 8 Aug 1945, IWM BU 9700, PD-UKGov)
as a taped print on a cream desk, with a red "22". Light ground and print-on-desk layout, unlike the dark
torn-strip Höss thumbnail and the cream-panel Göring ones."""
import random
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
F = "/home/user/Bukky-1/tools/desk/fonts/"
PH = "/home/user/footage/grese/photos/grese_mug.jpg"
OUT = "/home/user/Bukky-1/videos/grese_en/thumbnail.jpg"
W, H = 1280, 720
random.seed(7)
bg = Image.new("RGB", (W, H), (233, 225, 207))
g = Image.effect_noise((W, H), 24).convert("RGB")
bg = Image.blend(bg, g, 0.05)
# vignette
v = Image.radial_gradient("L").resize((W, H)).point(lambda p: int(p * 0.55))
bg = Image.composite(Image.new("RGB", (W, H), (150, 138, 118)), bg, v)

# the print: head and shoulders, white border, slight tilt, soft shadow
ph = Image.open(PH).convert("L")
w0, h0 = ph.size
ph = ph.crop((int(w0 * 0.12), int(w0 * 0.03), int(w0 * 0.88), int(h0 * 0.80)))
ph = ImageOps.autocontrast(ph, cutoff=0.5)
ph = ph.resize((560, int(560 * ph.height / ph.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
ph = ImageOps.colorize(ph, (18, 16, 14), (246, 242, 232))
pr = Image.new("RGB", (ph.width + 36, ph.height + 36), (247, 244, 236))
pr.paste(ph, (18, 18))
pr = pr.convert("RGBA").rotate(3.0, resample=Image.BICUBIC, expand=True)
sh = Image.new("RGBA", pr.size, (0, 0, 0, 0))
sh.paste((40, 30, 20, 120), (0, 0), pr.split()[3])
sh = sh.filter(ImageFilter.GaussianBlur(14))
x0, y0 = 40, (H - pr.height) // 2 + 6
bg.paste(sh, (x0 + 12, y0 + 16), sh)
bg.paste(pr, (x0, y0), pr)
# masking tape
d = ImageDraw.Draw(bg, "RGBA")
for (cx, cy, rot) in [(x0 + 70, y0 + 18, -18), (x0 + pr.width - 80, y0 + 26, 14)]:
    t = Image.new("RGBA", (150, 42), (226, 214, 176, 200))
    t = t.rotate(rot, expand=True, resample=Image.BICUBIC)
    bg.paste(t, (cx - t.width // 2, cy - t.height // 2), t)

# text block on the right
d = ImageDraw.Draw(bg)
ink, red = (34, 30, 26), (176, 30, 26)
fe = ImageFont.truetype(F + "SpecialElite-Regular.ttf", 64)
fb = ImageFont.truetype(F + "AbrilFatface-Regular.ttf", 330)
fq = ImageFont.truetype(F + "SpecialElite-Regular.ttf", 74)
xr = 700
d.text((xr + 8, 70), "HANGED AT", font=fe, fill=ink)
d.text((xr - 6, 120), "22", font=fb, fill=red)
# red pencil underline under the number
pts = [(xr + 10 + i * 18, 548 + random.uniform(-3, 3)) for i in range(25)]
d.line(pts, fill=red, width=9, joint="curve")
d.text((xr + 8, 580), "WHY?", font=fq, fill=ink)
bg.save(OUT, quality=92)
print(OUT)

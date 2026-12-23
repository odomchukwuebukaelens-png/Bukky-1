import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
S, P, F, OUT = sys.argv[1:5]
W, H = 1280, 720
def tone(im, t=(1.0, 0.93, 0.82)):
    g = ImageOps.grayscale(im).convert('RGB')
    return Image.merge('RGB', [c.point(lambda v, k=k: min(255, int(v * k))) for c, k in zip(g.split(), t)])
# background: the real 1948 crowd outside the synagogue
bg = ImageOps.fit(Image.open(f'{P}/cm_golda_moscow48.jpg').convert('RGB'), (W, H), centering=(0.5, 0.8))
bg = ImageEnhance.Brightness(tone(bg).filter(ImageFilter.GaussianBlur(1.5))).enhance(0.5).convert('RGBA')
# Stalin, Tehran 1943 film frame, right side, fading into the crowd
st = Image.open(f'{S}/th/stalin.png').convert('RGB').crop((250, 40, 1000, 720))
st = ImageEnhance.Contrast(tone(st, (1, 0.95, 0.88))).enhance(1.3)
st = st.resize((int(700 * st.width / st.height), 700))
m = Image.new('L', st.size, 255); d = ImageDraw.Draw(m)
for x in range(220): d.line([(x, 0), (x, st.height)], fill=int(255 * (x / 220) ** 1.5))
bg.paste(st, (W - st.width + 60, H - st.height), m)
# Golda, 1947, as a tilted print on the left
go = Image.open(f'{P}/cm_golda_haifa47.jpg').convert('RGB').crop((225, 45, 455, 330))
go = ImageEnhance.Contrast(tone(go)).enhance(1.15); go = go.resize((int(380 * go.width / go.height), 380))
fr = Image.new('RGBA', (go.width + 26, go.height + 26), (236, 229, 214, 255)); fr.paste(go, (13, 13))
fr = fr.rotate(-5, expand=True, resample=Image.BICUBIC)
sh = Image.new('RGBA', fr.size, (0, 0, 0, 0)); sh.putalpha(fr.split()[3].point(lambda v: int(v * 0.7)).filter(ImageFilter.GaussianBlur(10)))
bg.alpha_composite(sh, (58, 300)); bg.alpha_composite(fr, (40, 280))
# vignette
vg = Image.new('L', (W, H), 0); dv = ImageDraw.Draw(vg)
for i in range(60): dv.rectangle([i * 6, i * 4, W - i * 6, H - i * 4], outline=int(150 * (1 - i / 60)))
bg.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, 255)), (0, 0), ) if False else None
black = Image.new('RGBA', (W, H), (0, 0, 0, 0)); black.putalpha(vg.filter(ImageFilter.GaussianBlur(30))); bg.alpha_composite(black)
d = ImageDraw.Draw(bg)
big = ImageFont.truetype(f'{F}/PTSerif-Bold.ttf', 190)
mid = ImageFont.truetype(f'{F}/PTSerif-Bold.ttf', 58)
def outline_text(xy, txt, font, fill):
    x, y = xy
    for dx in range(-4, 5, 2):
        for dy in range(-4, 5, 2): d.text((x + dx, y + dy), txt, font=font, fill=(0, 0, 0, 200))
    d.text(xy, txt, font=font, fill=fill)
outline_text((46, 18), "50,000", big, (244, 236, 220, 255))
# red bar with the hook
txt = "CHEERED HER IN MOSCOW"
tw = d.textlength(txt, font=mid)
d.rectangle([46, 222, 46 + tw + 36, 222 + 78], fill=(170, 22, 28, 255))
d.text((64, 228), txt, font=mid, fill=(255, 255, 255, 255))
bg.convert('RGB').save(OUT, quality=92)

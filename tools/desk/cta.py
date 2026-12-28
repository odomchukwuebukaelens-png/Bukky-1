"""Subscribe call-to-action overlay: red SUBSCRIBE button + notification bell + mouse pointer.

The pointer glides in, clicks SUBSCRIBE (it turns grey: SUBSCRIBED), moves to the bell, clicks it,
and the bell swings. All artwork is drawn here (no third-party logos or images).

usage: python3 cta.py out.mov DURATION T_SUBSCRIBE T_BELL       (times in seconds from clip start)
       python3 cta.py --sound out.wav DURATION T_SUBSCRIBE T_BELL  (click + bell ding, 48 kHz mono)
Writes a 1920x1080 30 fps QuickTime Animation (alpha) clip to overlay on the finished picture.
"""
import math, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
RED, GREY, WHITE = (204, 0, 0), (96, 96, 96), (255, 255, 255)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def bell_shape(d, cx, cy, s, col):
    # body: a rounded bell drawn as a polygon, plus clapper and top knob (scale s ~ px)
    pts = []
    for k in range(41):
        u = k / 40                                     # 0..1 from left rim to right rim over the top
        a = math.pi * (1 - u)
        x = cx + math.cos(a) * s * 0.42
        y = cy - s * 0.10 - math.sin(a) * s * 0.42
        pts.append((x, y))
    body = [(cx - s * 0.50, cy + s * 0.28)] + [(cx - s * 0.42, cy + s * 0.05)] + pts + \
           [(cx + s * 0.42, cy + s * 0.05), (cx + s * 0.50, cy + s * 0.28)]
    d.polygon(body, fill=col)
    d.rounded_rectangle([cx - s * 0.56, cy + s * 0.24, cx + s * 0.56, cy + s * 0.34], radius=s * 0.05, fill=col)
    d.ellipse([cx - s * 0.11, cy + s * 0.34, cx + s * 0.11, cy + s * 0.52], fill=col)
    d.ellipse([cx - s * 0.07, cy - s * 0.62, cx + s * 0.07, cy - s * 0.48], fill=col)


def pointer(size=58):
    im = Image.new("RGBA", (size, int(size * 1.5)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = [(2, 2), (2, size * 1.15), (size * 0.30, size * 0.88), (size * 0.50, size * 1.38),
         (size * 0.66, size * 1.30), (size * 0.46, size * 0.82), (size * 0.84, size * 0.82)]
    d.polygon(p, fill=(0, 0, 0, 255))
    inner = [(x * 0.82 + 6, y * 0.82 + 8) for x, y in p]
    d.polygon(inner, fill=(255, 255, 255, 255))
    return im


def frame(t, dur, ts, tb):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a_in = ease(t / 0.45)
    a_out = 1 - ease((t - (dur - 0.5)) / 0.5)
    alpha = a_in * a_out
    if alpha <= 0:
        return im
    lift = (1 - a_in) * 60
    # panel geometry (bottom centre)
    bx, by, bw, bh = 700, 880 + lift, 360, 96
    gx, gy, gr = bx + bw + 80, by + bh / 2, 52                 # bell circle
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # soft shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([bx + 6, by + 10, gx + gr + 6, by + bh + 10], radius=26, fill=(0, 0, 0, 110))
    layer = Image.alpha_composite(layer, sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(layer)
    pressed = t >= ts
    press_k = 1 - 0.06 * math.exp(-((t - ts) / 0.08) ** 2) if t >= ts - 0.1 else 1
    cxb, cyb = bx + bw / 2, by + bh / 2
    hw, hh = bw / 2 * press_k, bh / 2 * press_k
    d.rounded_rectangle([cxb - hw, cyb - hh, cxb + hw, cyb + hh], radius=14, fill=GREY if pressed else RED)
    f = ImageFont.truetype(BOLD, int(40 * press_k))
    txt = "SUBSCRIBED" if pressed else "SUBSCRIBE"
    tw = d.textlength(txt, font=f)
    d.text((cxb - tw / 2, cyb - 26 * press_k), txt, font=f, fill=WHITE)
    # bell button
    rung = t >= tb
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(255, 255, 255, 245), outline=(40, 40, 40), width=3)
    bl = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
    bell_shape(ImageDraw.Draw(bl), 120, 128, 120, (30, 30, 30, 255) if not rung else RED + (255,))
    swing = 0.0
    if rung:
        u = t - tb
        swing = 22 * math.exp(-u * 2.6) * math.sin(u * 22)
    bl = bl.rotate(swing, resample=Image.BICUBIC, center=(120, 60)).resize((84, 84), Image.LANCZOS)
    layer.alpha_composite(bl, (int(gx - 42), int(gy - 44)))
    if rung and t - tb < 1.2:                              # little ring marks either side
        u = (t - tb) / 1.2
        o = int(255 * (1 - u))
        for sgn in (-1, 1):
            for r in (gr + 10 + 18 * u, gr + 24 + 18 * u):
                d.arc([gx - r, gy - r, gx + r, gy + r], 200 if sgn < 0 else -20, 250 if sgn < 0 else 30,
                      fill=(204, 0, 0, o), width=5)
    # pointer path: enter from lower right -> subscribe button -> bell
    p0 = (1500, 1080)
    p1 = (cxb + 40, cyb + 6)
    p2 = (gx + 6, gy + 10)
    t1, t2 = ts - 0.25, tb - 0.25
    if t < t1:
        k = ease((t - (ts - 1.1)) / 0.85)
        x, y = p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k
    elif t < t2:
        k = ease((t - (ts + 0.25)) / max(0.3, (t2 - ts - 0.25)))
        x, y = p1[0] + (p2[0] - p1[0]) * k, p1[1] + (p2[1] - p1[1]) * k
    else:
        x, y = p2
    pt = pointer()
    click = min(abs(t - ts), abs(t - tb))
    if click < 0.09:                                        # press: pointer dips slightly
        pt = pt.resize((int(pt.width * 0.9), int(pt.height * 0.9)), Image.LANCZOS)
    layer.alpha_composite(pt, (int(x), int(y)))
    if alpha < 1:
        a = np.array(layer)
        a[..., 3] = (a[..., 3] * alpha).astype(np.uint8)
        layer = Image.fromarray(a)
    return Image.alpha_composite(im, layer)


def video(out, dur, ts, tb):
    ff = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "qtrle", out], stdin=subprocess.PIPE)
    for n in range(int(math.ceil(dur * FPS))):
        ff.stdin.write(frame(n / FPS, dur, ts, tb).tobytes())
    ff.stdin.close()
    ff.wait()


def sound(out, dur, ts, tb, sr=48000):
    n = int(dur * sr)
    y = np.zeros(n, np.float32)
    rng = np.random.default_rng(7)

    def click(t0, g):
        k = np.arange(int(0.012 * sr))
        burst = rng.standard_normal(len(k)) * np.exp(-k / (0.0025 * sr))
        i = int(t0 * sr)
        y[i:i + len(k)] += g * burst[: n - i]

    click(ts, 0.18)
    click(tb, 0.18)
    # bell: inharmonic partials, exponential decays (synthesised, no samples)
    t = np.arange(int(2.2 * sr)) / sr
    f0 = 1318.5
    parts = [(1.0, 1.0, 1.6), (2.0, 0.5, 1.1), (2.76, 0.35, 0.8), (5.40, 0.18, 0.45), (8.93, 0.08, 0.3)]
    ding = sum(a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t / d) for r, a, d in parts)
    ding *= np.minimum(1, t / 0.004)
    i = int(tb * sr)
    m = min(len(ding), n - i)
    y[i:i + m] += 0.22 * ding[:m] / np.abs(ding).max()
    pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16)
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    if sys.argv[1] == "--sound":
        sound(sys.argv[2], *map(float, sys.argv[3:6]))
    elif sys.argv[1] == "--still":
        frame(float(sys.argv[3]), *map(float, sys.argv[4:7])).save(sys.argv[2])
    else:
        video(sys.argv[1], *map(float, sys.argv[2:5]))

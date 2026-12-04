"""Accurate contact sheet: seek to each timestamp individually (robust to odd/VFR timing)."""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
src, out, step = sys.argv[1], sys.argv[2], float(sys.argv[3])
start = float(sys.argv[4]) if len(sys.argv) > 4 else 0
end = float(sys.argv[5]) if len(sys.argv) > 5 else float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src]))
font = ImageFont.truetype("/home/user/Bukky-1/engine/public/fonts/PTMono.ttf", 14)
ts = []; t = start
while t < end - 1: ts.append(t); t += step
W, H, C = 192, 130, 10
rows = (len(ts) + C - 1) // C
sheet = Image.new("RGB", (W * C, H * rows)); d = ImageDraw.Draw(sheet)
tmp = out + ".tmp.jpg"
for i, t in enumerate(ts):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", "-vf", "scale=188:-1", tmp])
    try:
        im = Image.open(tmp); im.thumbnail((W - 4, H - 18)); sheet.paste(im, ((i % C) * W + 2, (i // C) * H + 2))
    except Exception: pass
    d.text(((i % C) * W + 4, (i // C) * H + H - 16), f"{int(t)}", fill="yellow", font=font)
sheet.save(out, quality=80); os.remove(tmp) if os.path.exists(tmp) else None
print(len(ts), "frames")

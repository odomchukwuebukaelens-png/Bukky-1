"""Contact sheets of photos chosen in timeline.json, labelled with scene id + query."""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont
tl = json.load(open(sys.argv[1])); beats = {str(b["id"]): b for b in json.load(open(sys.argv[2]))}
pub, out = sys.argv[3], sys.argv[4]
br = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else {}
items = []
for s in tl["scenes"]:
    if s.get("media", "").startswith("media/photos"):
        sid = str(s["id"]); base = sid.rstrip("bcdefg")
        q = br.get(base, {}).get("q") if sid.endswith("b") and base in br else beats[base]["params"].get("q", "")
        if s["params"].get("closeup"): q = "(closeup) " + (q or "")
        items.append((sid, q or "", f"{pub}/{s['media']}"))
font = ImageFont.truetype("/home/user/Bukky-1/engine/public/fonts/PTMono.ttf", 15)
W, H, C = 300, 250, 6
for k in range(0, len(items), 36):
    chunk = items[k:k + 36]; rows = (len(chunk) + C - 1) // C
    sheet = Image.new("RGB", (W * C, H * rows), "black"); d = ImageDraw.Draw(sheet)
    for i, (sid, q, p) in enumerate(chunk):
        x, y = (i % C) * W, (i // C) * H
        try:
            im = Image.open(p).convert("RGB"); im.thumbnail((W - 6, H - 44)); sheet.paste(im, (x + 3, y + 3))
        except Exception as e:
            d.text((x + 5, y + 50), "BAD", fill="red", font=font)
        d.text((x + 4, y + H - 40), f"{sid}", fill="yellow", font=font)
        d.text((x + 4, y + H - 22), q[:34], fill="white", font=font)
    sheet.save(f"{out}/sheet_{k // 36:02d}.jpg", quality=80)
print(len(items), "photos")

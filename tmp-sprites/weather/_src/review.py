"""Dev aid: render all frames of sheets (tiled 2x2 if tile=1) at 3x on a background, for critique.
usage: python3 review.py OUTPNG name [name...]  (env TILE=0 to disable tiling, BG=r,g,b)"""
import sys, os
from PIL import Image
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out, names = sys.argv[1], sys.argv[2:]
tile = os.environ.get('TILE', '1') == '1'
bg = tuple(int(v) for v in os.environ.get('BG', '90,120,80').split(','))
S = int(os.environ.get('SCALE', '3'))
rows = []
for n in names:
    import json
    m = json.load(open(f'{D}/manifest.json'))[n]
    sh = Image.open(f'{D}/{n}.png').convert('RGBA')
    w, h, fr = m['w'], m['h'], m['frames']
    k = 2 if tile else 1
    row = Image.new('RGBA', ((w * k * S + 6) * fr, h * k * S + 6), (30, 30, 30, 255))
    for f in range(fr):
        c = sh.crop((f * w, 0, f * w + w, h))
        cell = Image.new('RGBA', (w * k, h * k), bg + (255,))
        for i in range(k):
            for j in range(k):
                cell.alpha_composite(c, (i * w, j * h))
        row.paste(cell.resize((w * k * S, h * k * S), Image.NEAREST), (f * (w * k * S + 6), 3))
    rows.append(row)
W = max(r.width for r in rows); H = sum(r.height for r in rows)
im = Image.new('RGBA', (W, H), (30, 30, 30, 255)); y = 0
for r in rows:
    im.paste(r, (0, y)); y += r.height
im.save(out)
print(out, im.size)

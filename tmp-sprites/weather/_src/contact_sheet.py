"""Builds weather/CONTACT_SHEET.png: every weather sprite, all frames (2x), labelled.
Run after the build scripts (build_all.py does both)."""
import json
from PIL import Image, ImageDraw
import os
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 2
BG, CELL_BG, INK = (34, 38, 34), (92, 122, 84), (235, 235, 220)
m = json.load(open(f'{D}/manifest.json'))
order = sorted(m, key=lambda n: (m[n]['w'] * m[n]['h'] < 64 * 64, -m[n]['w'], n))
rows, cur, curw, MAXW = [], [], 0, 2120
for n in order:
    w = m[n]['w'] * S * m[n]['frames'] + (m[n]['frames'] - 1) * 2 + 12
    label = f"{n}  {m[n]['w']}x{m[n]['h']} x{m[n]['frames']}  {m[n]['colors']}c"
    w = max(w, len(label) * 6 + 16)
    if cur and curw + w > MAXW:
        rows.append(cur); cur, curw = [], 0
    cur.append((n, w)); curw += w
rows.append(cur)
H = sum(max(m[n]['h'] * S for n, _ in r) + 30 for r in rows) + 40
sheet = Image.new('RGBA', (MAXW + 20, H), BG + (255,))
d = ImageDraw.Draw(sheet)
d.text((10, 8), 'Everfield / weather  -  all frames at 2x (frames left to right)', fill=INK)
y = 30
for r in rows:
    rh = max(m[n]['h'] * S for n, _ in r)
    x = 10
    for n, w in r:
        e = m[n]
        sh = Image.open(f'{D}/{n}.png').convert('RGBA')
        d.text((x, y), f"{n}  {e['w']}x{e['h']} x{e['frames']}  {e['colors']}c", fill=INK)
        for f in range(e['frames']):
            fr = sh.crop((f * e['w'], 0, (f + 1) * e['w'], e['h'])).resize((e['w'] * S, e['h'] * S), Image.NEAREST)
            px = x + f * (e['w'] * S + 2)
            cell = Image.new('RGBA', fr.size, CELL_BG + (255,)); cell.alpha_composite(fr)
            sheet.paste(cell, (px, y + 14))
        x += w
    y += rh + 30
sheet.save(f'{D}/CONTACT_SHEET.png')
print('CONTACT_SHEET.png', sheet.size, len(m), 'sprites')

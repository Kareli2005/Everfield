"""Build terrain/CONTACT_SHEET.png: every terrain tile (frame 0), labelled, 2x."""
import json, os
from PIL import Image, ImageDraw
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 2
d = json.load(open(os.path.join(T, 'manifest.json')))
names = sorted(d)
cols = 8
cw, chh = 64 * S + 16, 56 * S + 22
rows = (len(names) + cols - 1) // cols
sheet = Image.new('RGBA', (cols * cw + 16, rows * chh + 40), (196, 214, 190, 255))
dr = ImageDraw.Draw(sheet)
dr.text((10, 10), f'Everfield TERRAIN - {len(names)} tiles (64x32 diamond, frame 0 shown; * = animated)', fill=(28, 36, 24, 255))
for i, n in enumerate(names):
    v = d[n]
    im = Image.open(os.path.join(T, n + '.png')).convert('RGBA').crop((0, 0, 64, v['h']))
    im = im.resize((64 * S, v['h'] * S), Image.NEAREST)
    x, y = 8 + (i % cols) * cw, 34 + (i // cols) * chh
    sheet.alpha_composite(im, (x + 4, y + (56 - v['h']) * S))
    dr.text((x + 4, y + 56 * S + 4), n + (' *' if v['frames'] > 1 else ''), fill=(28, 36, 24, 255))
sheet.save(os.path.join(T, 'CONTACT_SHEET.png'))
print(sheet.size)

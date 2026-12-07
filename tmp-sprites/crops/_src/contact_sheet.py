"""crops/CONTACT_SHEET.png: one row per crop (5 stages, 4 sway frames, dead), then icons, seed bags, FX."""
import os
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CROPS = ['wheat', 'corn', 'tomato', 'carrot', 'potato', 'pumpkin', 'strawberry', 'cabbage', 'sunflower',
         'grapes', 'rice', 'cotton', 'lettuce', 'onion', 'pepper']
STAGES = ['0_seed', '1_sprout', '2_growing', '3_mature', '4_ripe']
Z, PAD, LW = 2, 4, 84
BG, INK = (196, 214, 190, 255), (28, 36, 24, 255)


def load(n):
    return Image.open(os.path.join(D, n + '.png')).convert('RGBA')


def frames(n, w):
    im = load(n)
    return [im.crop((i * w, 0, i * w + w, im.height)) for i in range(im.width // w)]


rows = []
for c in CROPS:
    ims = [load(f'{c}_{s}') for s in STAGES] + frames(f'{c}_ripe_sway', 64) + [load(f'{c}_dead')]
    rows.append((c, ims))
rows.append(('icons', [load('icon_' + c) for c in CROPS]))
rows.append(('seed bags', [load('seeds_' + c) for c in CROPS]))
rows.append(('fx/weeds', frames('fx_water_splash', 64) + frames('fx_ready_sparkle', 16) + frames('weeds', 64)[:1]
             + frames('weeds_overlay', 64)[:1]))

W = LW + max(sum(i.width * Z + PAD for i in ims) for _, ims in rows) + PAD
H = sum(max(i.height for i in ims) * Z + PAD for _, ims in rows) + PAD + 16
sheet = Image.new('RGBA', (W, H), BG)
d = ImageDraw.Draw(sheet)
d.text((PAD, 4), 'Everfield / crops  -  seed, sprout, growing, mature, ripe | ripe sway x4 | dead', fill=INK)
y = 20
for label, ims in rows:
    rh = max(i.height for i in ims) * Z
    d.text((PAD, y + rh // 2 - 5), label, fill=INK)
    x = LW
    for im in ims:
        sheet.alpha_composite(im.resize((im.width * Z, im.height * Z), Image.NEAREST), (x, y + rh - im.height * Z))
        x += im.width * Z + PAD
    y += rh + PAD
sheet.save(os.path.join(D, 'CONTACT_SHEET.png'))
print('contact sheet', sheet.size)

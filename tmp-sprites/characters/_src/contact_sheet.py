"""Builds characters/CONTACT_SHEET.png from the exported sheets (2x, labelled rows)."""
import os, json
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S, FW, FH, LW = 2, 32, 48, 190
man = json.load(open(os.path.join(D, 'manifest.json')))
names = sorted(man)


def frames(n, idx=None):
    im = Image.open(os.path.join(D, n + '.png')).convert('RGBA')
    k = im.width // FW
    return [im.crop((i * FW, 0, i * FW + FW, FH)) for i in (idx if idx is not None else range(k))]


rows = []  # (label, [frames], section)
bases = sorted({n.rsplit('_', 2)[0] for n in names if n.endswith(('_idle_se',))})
town = [b for b in bases if b.count('_') == 0 or b in ('farmer_m', 'farmer_f', 'kid_with_dog')]
for sec, group in (('TOWNSFOLK', town),):
    rows.append((sec, None))
    for b in group:
        fr = frames(b + '_idle_se', [0]) + frames(b + '_idle_sw', [0]) + frames(b + '_walk_se') + frames(b + '_walk_sw')
        rows.append((b + '  idle se/sw | walk se | walk sw', fr))
rows.append(('FARMER ACTIONS (SE; SW files mirror-shaded)', None))
for n in names:
    if n.startswith('farmer_') and n.endswith('_se') and not n.endswith(('idle_se', 'walk_se')) or n.endswith('carry_walk_se'):
        rows.append((n, frames(n)))
cw = FW * S + 2
width = LW + 14 * cw + 8
height = sum(24 if fr is None else FH * S + 6 for _, fr in rows) + 8
sheet = Image.new('RGBA', (width, height), (38, 44, 36, 255))
dr = ImageDraw.Draw(sheet)
y = 4
for lab, fr in rows:
    if fr is None:
        dr.text((6, y + 6), lab, fill=(240, 200, 80, 255)); y += 24; continue
    dr.text((6, y + FH * S // 2 - 6), lab if len(lab) < 30 else lab.replace('  ', '\n', 1), fill=(230, 230, 220, 255))
    for i, f in enumerate(fr):
        bg = Image.new('RGBA', (FW, FH), (176, 206, 150, 255)); bg.alpha_composite(f)
        sheet.paste(bg.resize((FW * S, FH * S), Image.NEAREST), (LW + i * cw, y))
    y += FH * S + 6
sheet.save(os.path.join(D, 'CONTACT_SHEET.png'))
print('contact sheet', sheet.size, len(rows), 'rows')

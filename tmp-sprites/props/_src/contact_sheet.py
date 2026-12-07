"""props/CONTACT_SHEET.png: frame 0 of every props sprite at 2x."""
import json, os
from PIL import Image, ImageDraw, ImageFont

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUPS = [('TREES', ('tree_',)), ('NATURE', ('bush', 'berry', 'flower', 'grass', 'mushroom', 'rock', 'boulder', 'log', 'stump')),
          ('FENCES & GATES', ('fence', 'gate')),
          ('FARM', ('crate', 'barrel', 'sack', 'hay', 'scarecrow', 'wheelbarrow', 'cart', 'tractor', 'plow', 'beehive', 'pumpkin')),
          ('TOOLS (16x16)', ('tool_',)),
          ('VILLAGE & CAMP', ('sign', 'notice', 'lamp', 'campfire', 'mailbox', 'bench', 'table', 'chair', 'stool', 'picnic',
                              'rowboat', 'fishing', 'tent'))]

def main(scale=2, W=2400):
    man = json.load(open(os.path.join(D, 'manifest.json')))
    font = ImageFont.load_default()
    try:
        big = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    except Exception:
        big = font
    items = []
    used = set()
    for title, pre in GROUPS:
        names = [n for n in man if n.startswith(pre) and n not in used]
        used.update(names)
        items.append((title, names))
    # layout
    placed, y = [], 10
    for title, names in items:
        placed.append(('T', title, 10, y)); y += 32
        x, rowh = 10, 0
        for n in names:
            im = Image.open(os.path.join(D, n + '.png'))
            fw = man[n]['w']; fh = man[n]['h']
            cw = max(fw * scale, len(n) * 6) + 10
            if x + cw > W:
                x = 10; y += rowh + 16; rowh = 0
            placed.append(('I', n, x, y, im.crop((0, 0, fw, fh)).resize((fw * scale, fh * scale), Image.NEAREST)))
            x += cw; rowh = max(rowh, fh * scale)
        y += rowh + 30
    sheet = Image.new('RGBA', (W, y + 10), (190, 208, 182, 255))
    d = ImageDraw.Draw(sheet)
    for p in placed:
        if p[0] == 'T':
            d.text((p[2], p[3]), p[1], fill=(28, 36, 24), font=big)
        else:
            _, n, x, yy, im = p
            sheet.alpha_composite(im, (x, yy))
            d.text((x, yy + im.height + 2), n, fill=(28, 36, 24), font=font)
    out = os.path.join(D, 'CONTACT_SHEET.png')
    sheet.save(out)
    print(out, sheet.size, sum(1 for p in placed if p[0] == 'I'), 'sprites')

if __name__ == '__main__':
    main()

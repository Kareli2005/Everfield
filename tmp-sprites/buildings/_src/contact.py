"""buildings/CONTACT_SHEET.png: every building (frame 0), labelled."""
import json, os
from PIL import Image, ImageDraw
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '')
COLS = 6

def main():
    mf = json.load(open(D + 'manifest.json'))
    names = list(mf)
    cw = max(v['w'] for v in mf.values()) + 8
    rows = [names[i:i + COLS] for i in range(0, len(names), COLS)]
    heights = [max(mf[n]['h'] for n in r) + 18 for r in rows]
    sheet = Image.new('RGBA', (cw * COLS, sum(heights)), (196, 214, 190, 255))
    d = ImageDraw.Draw(sheet)
    y = 0
    for row, rh in zip(rows, heights):
        for i, n in enumerate(row):
            m = mf[n]
            im = Image.open(D + n + '.png').crop((0, 0, m['w'], m['h']))
            sheet.alpha_composite(im, (i * cw + (cw - m['w']) // 2, y + rh - m['h'] - 2))
            d.text((i * cw + 4, y + 3), n, fill=(28, 36, 24, 255))
        y += rh
    sheet.save(D + 'CONTACT_SHEET.png')
    print('contact sheet', sheet.size, len(mf), 'sprites')

if __name__ == '__main__':
    main()

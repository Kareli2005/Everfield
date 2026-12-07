"""Rebuild every animal sprite, validate, and render animals/CONTACT_SHEET.png.
Run: python3 build_all.py   (from anywhere)"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUT
from PIL import Image, ImageDraw
import large, small, birds, critters

ORDER = ['cow', 'pig', 'chicken', 'rooster', 'chick', 'sheep', 'sheep_sheared', 'goat',
         'horse', 'duck', 'goose', 'turkey', 'rabbit', 'dog', 'cat', 'bee',
         'butterfly', 'fish', 'frog', 'crow', 'mouse', 'donkey', 'llama']
ANIMS = ['idle', 'walk', 'eat', 'jump', 'sleep']


def build():
    mf = os.path.join(OUT, 'manifest.json')
    if os.path.exists(mf):
        os.remove(mf)
    for mod in (large, small, birds, critters):
        for n, fn in mod.ALL.items():
            fn()
            print('built', n)


def validate():
    data = json.load(open(os.path.join(OUT, 'manifest.json')))
    bad = [(k, v['colors']) for k, v in data.items() if v['colors'] > 16]
    assert not bad, bad
    for k, v in data.items():
        assert 2 <= v['frames'] <= 8, k
        assert os.path.exists(os.path.join(OUT, k + '.ase')) and os.path.exists(os.path.join(OUT, k + '.gif')), k
    print(len(data), 'sprites OK, max colors', max(v['colors'] for v in data.values()))
    return data


def contact(data):
    S, LW = 2, 120
    rows = []
    for a in ORDER:
        names = [f'{a}_{an}_{fc}' for an in ANIMS for fc in ('se', 'sw') if f'{a}_{an}_{fc}' in data]
        rows.append((a, names))
    TW, TH = 48 * S + 6, 40 * S + 14
    W = LW + max(len(n) for _, n in rows) * TW
    H = len(rows) * TH + 24
    im = Image.new('RGBA', (W, H), (200, 220, 200, 255))
    dr = ImageDraw.Draw(im)
    dr.text((6, 4), 'Everfield / animals  -  frame 0 of every sprite (2x).  columns: <anim>_<se|sw>', fill=(28, 36, 24))
    for r, (a, names) in enumerate(rows):
        y = 24 + r * TH
        if r % 2:
            dr.rectangle((0, y, W, y + TH - 1), fill=(188, 210, 188, 255))
        dr.text((6, y + TH // 2 - 6), a, fill=(28, 36, 24))
        for c, n in enumerate(names):
            sh = Image.open(os.path.join(OUT, n + '.png')).convert('RGBA')
            w, h = data[n]['w'], data[n]['h']
            fr = sh.crop((0, 0, w, h)).resize((w * S, h * S), Image.NEAREST)
            x = LW + c * TW
            im.alpha_composite(fr, (x + (48 * S - w * S) // 2, y + (40 * S - h * S)))
            lab = n[len(a) + 1:]
            dr.text((x + 2, y + TH - 12), lab, fill=(60, 70, 60))
    im.save(os.path.join(OUT, 'CONTACT_SHEET.png'))
    print('contact sheet', im.size)


if __name__ == '__main__':
    if '--no-build' not in sys.argv:
        build()
    contact(validate())

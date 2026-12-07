"""Seam check: tile each named terrain png (frame 0) in a 4x4 iso grid, write a scaled board.
usage: python3 tilecheck.py out.png name1 name2 ...  (names without .png, in terrain/)"""
import sys, os
from PIL import Image
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def board(name, n=4, scale=2):
    im = Image.open(os.path.join(T, name + '.png')).convert('RGBA')
    h = im.height
    fr = im.crop((0, 0, 64, h))
    W = n * 64
    Hh = n * 32 + h
    b = Image.new('RGBA', (W, Hh), (200, 220, 200, 255))
    for i in range(n):
        for j in range(n):
            x = (i - j) * 32 + (n - 1) * 32
            y = (i + j) * 16
            b.alpha_composite(fr, (x, y))
    return b.resize((W * scale, Hh * scale), Image.NEAREST)


if __name__ == '__main__':
    out, names = sys.argv[1], sys.argv[2:]
    bs = [board(n) for n in names]
    cols = min(4, len(bs))
    rows = (len(bs) + cols - 1) // cols
    bw, bh = bs[0].size
    sheet = Image.new('RGBA', (cols * bw, rows * bh), (160, 180, 160, 255))
    for k, b in enumerate(bs):
        sheet.paste(b, ((k % cols) * bw, (k // cols) * bh))
    sheet.save(out)

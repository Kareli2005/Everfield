"""Review sheet: python3 review.py out.png prefix1 prefix2 ...  -> rows of all sprites per prefix at 3x."""
import sys, os, glob
from PIL import Image
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out, prefixes = sys.argv[1], sys.argv[2:]
Z = int(os.environ.get('Z', 3))
rows = []
for p in prefixes:
    files = sorted(f for f in glob.glob(f'{D}/{p}*.png') if not f.endswith('.preview.png'))
    files = [f for f in files if '_dead' not in f] + [f for f in files if '_dead' in f]
    rows.append([Image.open(f).convert('RGBA') for f in files])
W = max(sum(i.width for i in r) + 4 * len(r) for r in rows) * Z
H = sum(max(i.height for i in r) + 4 for r in rows) * Z
sheet = Image.new('RGBA', (W, H), (190, 214, 190, 255))
y = 0
for r in rows:
    x = 0
    for im in r:
        sheet.alpha_composite(im.resize((im.width * Z, im.height * Z), Image.NEAREST), (x, y))
        x += (im.width + 4) * Z
    y += (max(i.height for i in r) + 4) * Z
sheet.save(out)

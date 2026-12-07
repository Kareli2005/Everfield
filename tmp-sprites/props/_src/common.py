"""Shared helpers for Everfield PROPS scripts (built on tools/gv.py, which is not modified).

Conventions used by every props script:
  * Draw a sprite WITHOUT outline, then hand it to emit(); emit() outlines every frame with
    `ol` and saves (.ase/.png/.gif/.preview.png + props/manifest.json).
  * Anchor: the object's ground-contact centre is the bottom-centre of the canvas
    (x = w//2, a few px above the bottom row). Tile-sized pieces (fences, trees) use a
    64-px wide canvas whose bottom 32 rows are the 64x32 tile diamond.
"""
import sys, copy, math, random, os
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools')))
from gv import Sprite, MASTER, noise  # noqa: F401
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REVIEW = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_review')

# ------------------------------------------------------------------ basics
def new(name, w, h, frames=1, dur=None):
    if isinstance(dur, int):
        dur = [dur] * frames
    return Sprite(name, w, h, frames, durations=dur or [150] * frames)

def key_at(s, x, y, f=None):
    fr = s.frames[s.f if f is None else f]
    if 0 <= x < s.w and 0 <= y < s.h:
        return s.keys[fr[y][x]] if fr[y][x] else None
    return None

def thick(s, x0, y0, x1, y1, k, w=1):
    """line with square brush of width w"""
    o = (w - 1) // 2
    for dx in range(w):
        for dy in range(w):
            s.line(x0 + dx - o, y0 + dy - o, x1 + dx - o, y1 + dy - o, k)

def ramp_pick(ramp, v):
    """v in 0..1 -> element of ramp (dark..light)"""
    i = int(v * len(ramp))
    return ramp[max(0, min(len(ramp) - 1, i))]

def ball(s, cx, cy, rx, ry, ramp, seed=0, rough=0.0, tex=0.15, spec=None):
    """shaded blob, light from top-left. ramp dark->light"""
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            nx = (x + .5 - cx) / rx; ny = (y + .5 - cy) / ry
            d = nx * nx + ny * ny
            lim = 1 - rough * noise(x, y, seed)
            if d > lim:
                continue
            l = 0.5 - 0.45 * nx - 0.55 * ny + (noise(x, y, seed + 7) - .5) * tex
            s.put(x, y, ramp_pick(ramp, l))
    if spec:
        s.put(int(cx - rx * .45), int(cy - ry * .5), spec)

def cyl(s, cx, ytop, rx, ry, height, ramp, top=None, rim=None):
    """vertical cylinder. ytop = top of the top ellipse. ramp dark->light (>=3)."""
    cy = ytop + ry
    for x in range(int(cx - rx), int(cx + rx) + 1):
        nx = (x + .5 - cx) / rx
        if abs(nx) > 1:
            continue
        t = ry * math.sqrt(max(0, 1 - nx * nx))
        if nx < -.55: k = ramp[-1]
        elif nx < .05: k = ramp[-2]
        elif nx < .6: k = ramp[1] if len(ramp) > 2 else ramp[0]
        else: k = ramp[0]
        for y in range(int(cy), int(cy + t + height) + 1):
            s.put(x, y, k)
    if top:
        s.ellipse(cx + .5, cy + .5, rx + .5, ry + .5, top)
    if rim:
        for x in range(int(cx - rx), int(cx + rx) + 1):
            nx = (x + .5 - cx) / rx
            if abs(nx) <= 1:
                s.put(x, int(cy + ry * math.sqrt(max(0, 1 - nx * nx))), rim)

def box(s, cx, ybot, hw, depth, height, top, left, right, edge=None):
    """iso box whose footprint diamond bottom vertex is at (cx, ybot). hw = half width,
    footprint half-height = hw//2. height = wall height."""
    hh = hw // 2
    ytop = ybot - 2 * hh - height + 1
    s.iso_box(cx, ytop, hw, hh, height, top, left, right, edge)

def poly(s, pts, k, fn=None):
    """filled polygon (even-odd scanline)"""
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        yc = y + .5; xs = []
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            if (y0 <= yc < y1) or (y1 <= yc < y0):
                xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            for x in range(int(round(a)), int(round(b))):
                s.put(x, y, fn(x, y) if fn else k)

def iso_bar(s, x0, y0, x1, y1, h, top, side, under=None):
    """a bar/plank following line (x0,y0)-(x1,y1) with thickness h downward"""
    for i in range(h):
        s.line(x0, y0 + i, x1, y1 + i, top if i == 0 else (under if (under and i == h - 1) else side))

# ------------------------------------------------------------------ animation helpers
def shear_frames(s, base_y, height, amps, src=0, power=1.6):
    """build frames by horizontal row shear of frame `src` (wind sway). amps per frame (px at top)."""
    srcf = [r[:] for r in s.frames[src]]
    for f, a in enumerate(amps):
        fr = [[0] * s.w for _ in range(s.h)]
        for y in range(s.h):
            t = max(0.0, (base_y - y) / height)
            dx = int(round(a * min(1.0, t) ** power))
            row = srcf[y]
            for x in range(s.w):
                sx = x - dx
                if 0 <= sx < s.w:
                    fr[y][x] = row[sx]
        s.frames[f] = fr

def shift_frame(s, src, dst, dx=0, dy=0, region=None):
    """copy frame src to dst moved by dx,dy (region=(x0,y0,x1,y1) limits which pixels move)"""
    a = s.frames[src]
    out = [r[:] for r in a]
    if region:
        x0, y0, x1, y1 = region
        for y in range(y0, y1):
            for x in range(x0, x1):
                out[y][x] = 0
        for y in range(y0, y1):
            for x in range(x0, x1):
                if a[y][x] and 0 <= x + dx < s.w and 0 <= y + dy < s.h:
                    out[y + dy][x + dx] = a[y][x]
    else:
        out = [[0] * s.w for _ in range(s.h)]
        for y in range(s.h):
            for x in range(s.w):
                if a[y][x] and 0 <= x + dx < s.w and 0 <= y + dy < s.h:
                    out[y + dy][x + dx] = a[y][x]
    s.frames[dst] = out

NO_OUTLINE = ()

def finalize(s, no_outline=None):
    """outline every frame; pixels whose only neighbours are `no_outline` keys (water ripples, sparks) stay bare"""
    no = NO_OUTLINE if no_outline is None else no_outline
    for f in range(len(s.frames)):
        s.frame(f)
        src = [r[:] for r in s.frames[f]]
        s.outline('ol')
        if no:
            fr = s.frames[f]
            for y in range(s.h):
                for x in range(s.w):
                    if src[y][x] == 0 and fr[y][x]:
                        nb = [src[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                              if 0 <= x + dx < s.w and 0 <= y + dy < s.h and src[y + dy][x + dx]]
                        if nb and all(s.keys[v] in no for v in nb):
                            fr[y][x] = 0
    s.f = 0

SAVED = []

def emit(s, folder=OUT, no_outline=()):
    """outline + save"""
    finalize(s, no_outline); s.save(folder)
    SAVED.append(s)
    return [s]

# ------------------------------------------------------------------ review sheets
def to_img(s, f):
    cols = [(0, 0, 0, 0)] + [tuple(int(MASTER[k][i:i + 2], 16) for i in (1, 3, 5)) + (255,) for k in s.keys[1:]]
    im = Image.new('RGBA', (s.w, s.h)); im.putdata([cols[v] for r in s.frames[f] for v in r])
    return im

def review(name, sprites=None, scale=3, maxw=1800):
    """all frames of every sprite, labelled, for visual critique"""
    sprites = sprites if sprites is not None else SAVED
    font = ImageFont.load_default()
    rows, x, y, rowh, placed = [], 4, 4, 0, []
    for s in sprites:
        fw = (s.w * scale + 2) * len(s.frames) + 2
        bw = max(fw, len(s.name) * 6 + 4)
        if x + bw > maxw and x > 4:
            x = 4; y += rowh + 14; rowh = 0
        placed.append((s, x, y)); x += bw + 8; rowh = max(rowh, s.h * scale)
    H = y + rowh + 18
    sheet = Image.new('RGBA', (maxw, H), (196, 214, 188, 255))
    d = ImageDraw.Draw(sheet)
    for s, x, y in placed:
        d.text((x, y), s.name, fill=(20, 20, 20), font=font)
        for f in range(len(s.frames)):
            im = to_img(s, f).resize((s.w * scale, s.h * scale), Image.NEAREST)
            sheet.alpha_composite(im, (x + f * (s.w * scale + 2), y + 12))
    p = os.path.join(REVIEW, f'review_{name}.png'); os.makedirs(REVIEW, exist_ok=True)
    sheet.save(p)
    print('review ->', p, sheet.size)
    return p

def fill_holes(s, k, f=None):
    """fill transparent pixels not connected to the canvas border"""
    fr = s.frames[s.f if f is None else f]
    seen = [[False] * s.w for _ in range(s.h)]
    st = [(x, y) for x in range(s.w) for y in (0, s.h - 1)] + [(x, y) for y in range(s.h) for x in (0, s.w - 1)]
    while st:
        x, y = st.pop()
        if not (0 <= x < s.w and 0 <= y < s.h) or seen[y][x] or fr[y][x]:
            continue
        seen[y][x] = True
        st += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    for y in range(s.h):
        for x in range(s.w):
            if not fr[y][x] and not seen[y][x]:
                fr[y][x] = s.idx(k)

# ------------------------------------------------------------------ world-space iso helper
class Iso:
    """World coords: +X -> screen (+1, +.5) (towards SE), +Y -> screen (-1, +.5) (towards SW), +Z up.
    A 64x32 tile is 32x32 world units. Visible box faces: top, Y-max face (left, lit), X-max face (right, shaded)."""
    def __init__(self, s, ox, oy):
        self.s, self.ox, self.oy = s, ox, oy
    def p(self, X, Y, Z=0):
        return (self.ox + X - Y, self.oy + (X + Y) / 2 - Z)
    def pi(self, X, Y, Z=0):
        x, y = self.p(X, Y, Z); return int(round(x)), int(round(y))
    def quad(self, pts, k, fn=None):
        poly(self.s, [self.p(*q) for q in pts], k, fn)
    def line(self, a, b, k):
        x0, y0 = self.pi(*a); x1, y1 = self.pi(*b); self.s.line(x0, y0, x1, y1, k)
    def box(self, X0, Y0, Z0, X1, Y1, Z1, top, left, right, edge=None):
        if left: self.quad([(X0, Y1, Z0), (X1, Y1, Z0), (X1, Y1, Z1), (X0, Y1, Z1)], left)
        if right: self.quad([(X1, Y1, Z0), (X1, Y0, Z0), (X1, Y0, Z1), (X1, Y1, Z1)], right)
        if top: self.quad([(X0, Y0, Z1), (X1, Y0, Z1), (X1, Y1, Z1), (X0, Y1, Z1)], top)
        if edge:
            self.line((X0, Y1, Z1), (X1, Y1, Z1), edge); self.line((X1, Y1, Z1), (X1, Y0, Z1), edge)
    def disc(self, c, r, plane, k, rz=None, fn=None):
        """filled circle lying in plane 'x' (X const: faces SE), 'y' (Y const: faces SW) or 'z' (horizontal)"""
        X, Y, Z = c; rz = rz or r; pts = []
        for i in range(32):
            t = 2 * math.pi * i / 32; a, b = r * math.cos(t), rz * math.sin(t)
            q = (X + a, Y, Z + b) if plane == 'y' else (X, Y + a, Z + b) if plane == 'x' else (X + a, Y + b, Z)
            pts.append(self.p(*q))
        poly(self.s, pts, k, fn)
    def ring_pts(self, c, r, plane, n=32):
        X, Y, Z = c; out = []
        for i in range(n):
            t = 2 * math.pi * i / n; a, b = r * math.cos(t), r * math.sin(t)
            q = (X + a, Y, Z + b) if plane == 'y' else (X, Y + a, Z + b) if plane == 'x' else (X + a, Y + b, Z)
            out.append(self.pi(*q))
        return out
    def wheel(self, c, r, plane, tire='ol', rim='w1', hub='w3', spokes=4, face='w2'):
        self.disc(c, r, plane, tire)
        self.disc(c, r - 1.5, plane, face)
        X, Y, Z = c
        for i in range(spokes):
            t = math.pi * i / spokes
            a, b = (r - 1.5) * math.cos(t), (r - 1.5) * math.sin(t)
            if plane == 'y': A, B = (X + a, Y, Z + b), (X - a, Y, Z - b)
            else: A, B = (X, Y + a, Z + b), (X, Y - a, Z - b)
            self.line(A, B, rim)
        x, y = self.pi(*c); self.s.put(x, y, hub); self.s.put(x - 1, y, hub)

def fit(s, ax, margin=1, min_w=0, pad_bottom=1):
    """crop an oversized sprite: keep the anchor column ax at the horizontal centre, bottom = lowest pixel.
    Leaves `margin` px around for the outline."""
    xs, ys = [], []
    for fr in s.frames:
        for y, row in enumerate(fr):
            for x, v in enumerate(row):
                if v: xs.append(x); ys.append(y)
    half = max(ax - min(xs), max(xs) - ax + 1) + margin
    w = max(min_w, 2 * half); h = max(ys) - min(ys) + 1 + margin + pad_bottom
    x0 = ax - w // 2; y0 = min(ys) - margin
    t = Sprite(s.name, w, h, len(s.frames), durations=s.durations)
    t.keys = s.keys[:]
    for f, fr in enumerate(s.frames):
        for y in range(h):
            for x in range(w):
                sx, sy = x + x0, y + y0
                if 0 <= sx < s.w and 0 <= sy < s.h:
                    t.frames[f][y][x] = fr[sy][sx]
    return t

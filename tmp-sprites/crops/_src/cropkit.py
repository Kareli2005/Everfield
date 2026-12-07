"""Everfield crops kit: tilled-soil tile, sparse plant canvases, sway shear, compositing.
Every crop sprite = 64 x H canvas; the 64x32 soil diamond (+2px bed wall) sits at the bottom.
"""
import sys, math, random
import os
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools')))
from gv import Sprite, noise, MASTER  # noqa

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOIL_KEYS = ('ol', 'w0', 'w1', 'w2', 'w3')
STAGES = ['seed', 'sprout', 'growing', 'mature', 'ripe']
FL = math.floor


def tile_top(H):
    return H - 34


def iso(u, v, H):
    """tile coords (0..1, 0..1) -> integer screen pixel of the soil diamond"""
    y0 = tile_top(H)
    return FL(32 + 32 * (u - v)), FL(y0 + 16 * (u + v))


# ------------------------------------------------------------------ soil
def soil(S, H, paddy=False):
    y0 = tile_top(H)
    low = {}
    for y in range(y0, y0 + 32):
        for x in range(64):
            X = (x + .5 - 32) / 32
            Y = (y + .5 - y0) / 16
            s = abs(X) + abs(Y - 1)
            if s > 1:
                continue
            u, v = (Y + X) / 2, (Y - X) / 2
            n = noise(x, y, 3)
            if paddy:
                if s > 0.84:                       # mud bund around the water
                    k = 'w3' if Y < 1 and s < 0.93 else ('w2' if Y < 1 else 'w1')
                    if n > 0.9: k = 'w1'
                else:
                    k = 'b1'
                    if Y < 1 and s > 0.72: k = 'b0'        # bund shadow on the water
                    elif n > 0.955 or (n > 0.9 and noise(x + 1, y, 3) > 0.5): k = 'b2'
            else:
                t = (v * 4) % 1
                if t < 0.2: k = 'w1'
                elif 0.33 <= t < 0.48: k = 'w3'
                else: k = 'w2'
                if k == 'w2' and n > 0.94: k = 'w3'
                if k == 'w2' and n < 0.035: k = 'w1'
                if s > 0.955 and Y > 1: k = 'w1'             # front rim rolls into the wall
            S.put(x, y, k)
            low[x] = max(low.get(x, 0), y)
    for x, yb in low.items():                                # 2px bed wall, lit left
        for j in (1, 2):
            S.put(x, yb + j, ('w1' if x < 32 else 'w0') if j == 1 else 'w0')
    return y0


# ------------------------------------------------------------------ sparse canvas
class Canvas:
    """local plant canvas, origin = plant base, y grows down (so up is negative).
    layers: under (flat on soil, no outline, no sway), back (rigid), px (sways), top (rigid, front)."""
    def __init__(self):
        self.under, self.back, self.px, self.top = {}, {}, {}, {}
        self.L = self.px
        self.ol = 'ol'

    def layer(self, name):
        self.L = getattr(self, name); return self

    def put(self, x, y, k):
        if k: self.L[(FL(x), FL(y))] = k

    def has(self, x, y):
        p = (FL(x), FL(y))
        return p in self.px or p in self.back or p in self.top

    def line(self, x0, y0, x1, y1, k):
        x0, y0, x1, y1 = FL(x0 + .5), FL(y0 + .5), FL(x1 + .5), FL(y1 + .5)
        dx, dy = abs(x1 - x0), -abs(y1 - y0); sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1; e = dx + dy
        while True:
            self.put(x0, y0, k)
            if x0 == x1 and y0 == y1: break
            e2 = 2 * e
            if e2 >= dy: e += dy; x0 += sx
            if e2 <= dx: e += dx; y0 += sy

    def poly(self, pts, k):
        for a, b in zip(pts, pts[1:]):
            self.line(a[0], a[1], b[0], b[1], k if not callable(k) else k(a))

    def curve(self, x0, y0, x1, y1, bend, k, n=12):
        """quadratic curve from (x0,y0) to (x1,y1); bend pushes the midpoint sideways (x) """
        mx, my = (x0 + x1) / 2 + bend, (y0 + y1) / 2
        pts = []
        for i in range(n + 1):
            t = i / n
            pts.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1,
                        (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1))
        self.poly(pts, k)
        return pts

    def qcurve(self, p0, p1, p2, k, n=14):
        """quadratic bezier through control point p1; returns the sampled points"""
        pts = []
        for i in range(n + 1):
            t = i / n
            pts.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                        (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
        if k: self.poly(pts, k)
        return pts

    def ellipse(self, cx, cy, rx, ry, k, fn=None):
        for y in range(FL(cy - ry) - 1, FL(cy + ry) + 2):
            for x in range(FL(cx - rx) - 1, FL(cx + rx) + 2):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1:
                    self.put(x, y, fn(x, y) if fn else k)

    def blob(self, cx, cy, rx, ry, ramp, speck=None, seed=0):
        """shaded ellipse, light from top-left. ramp = (light, mid, dark)"""
        lt, md, dk = ramp
        def fn(x, y):
            d = (x + .5 - cx) / rx + (y + .5 - cy) / ry
            k = lt if d < -0.55 else (dk if d > 0.6 else md)
            if speck and noise(x, y, seed) > 0.86 and k == md: k = speck
            return k
        self.ellipse(cx, cy, rx, ry, None, fn)

    def rect(self, x, y, w, h, k):
        for j in range(h):
            for i in range(w): self.put(x + i, y + j, k)


def rnd(*a):
    return random.Random('-'.join(map(str, a)))


# ------------------------------------------------------------------ compositing
def _shear(d, amp, hmax):
    if not amp: return dict(d)
    out = {}
    for (x, y), k in sorted(d.items(), key=lambda it: -it[0][1]):
        dx = FL(amp * max(0, -y) / hmax + .5)
        out[(x + dx, y)] = k
    return out


def compose(S, plants, amp=0, merge=False):
    """plants: list of (bx, by, Canvas). Back-to-front by base y."""
    plants = sorted(plants, key=lambda p: (p[1], p[0]))
    for bx, by, c in plants:                       # flat stuff first
        for (x, y), k in c.under.items(): S.put(bx + x, by + y, k)
    layers = []
    for bx, by, c in plants:
        allp = list(c.px) + list(c.back) + list(c.top)
        hmax = max([-y for x, y in allp] + [1])
        d = dict(c.back); d.update(_shear(c.px, amp, hmax)); d.update(c.top)
        layers.append((bx, by, c.ol, {(bx + x, by + y): k for (x, y), k in d.items()}))
    if merge and layers:
        m = {}
        for l in layers: m.update(l[3])
        layers = [(0, 0, layers[-1][2], m)]
    for bx, by, ol, d in layers:
        if ol:
            for (x, y) in d:
                for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (x + ex, y + ey)
                    if q not in d: S.put(q[0], q[1], ol)
        for (x, y), k in d.items():
            if y < 0: print('  warn: clipped pixel', S.name, x, y)
            S.put(x, y, k)


# ------------------------------------------------------------------ crop builder
def seed_mound(c, seedk='y2'):
    c.layer('under')
    c.put(-2, 0, 'w3'); c.put(-1, -1, 'w3'); c.put(0, -1, 'w3'); c.put(1, -1, 'w2'); c.put(2, 0, 'w2')
    c.put(-1, 0, 'w0'); c.put(0, 0, seedk); c.put(1, 0, 'w0')
    c.put(-1, 1, 'w1'); c.put(0, 1, 'w1'); c.put(1, 1, 'w1')
    c.layer('px')


class Crop:
    def __init__(self, name, draw, layout, H=56, amp=2, merge=False, paddy=False,
                 seedk='y2', seed=None, ground=None):
        self.name, self.draw, self.layout, self.H, self.amp = name, draw, layout, H, amp
        self.merge, self.paddy, self.seedk, self.seed, self.ground = merge, paddy, seedk, seed, ground

    def plants(self, stage, s=0):
        out = []
        for i, (u, v) in enumerate(self.layout):
            bx, by = iso(u, v, self.H)
            c = Canvas()
            r = rnd(self.name, i)
            if stage == 'seed':
                (self.seed or (lambda c, r, i: seed_mound(c, self.seedk)))(c, r, i)
            else:
                self.draw(c, stage, r, i, s)
            out.append((bx, by, c))
        return out

    def render(self, S, stage, s=0, amp=0):
        soil(S, self.H, paddy=self.paddy)
        if self.ground: self.ground(S, self.H, stage)
        compose(S, self.plants(stage, s), amp=amp, merge=self.merge)

    def build(self):
        out = []
        for i, st in enumerate(STAGES):
            S = Sprite(f'{self.name}_{i}_{st}', 64, self.H)
            self.render(S, st)
            S.save(OUT); out.append(S)
        seq = [0, .5, 1, .5]
        S = Sprite(f'{self.name}_ripe_sway', 64, self.H, frames=4, durations=[260, 200, 260, 200])
        for f, s in enumerate(seq):
            S.frame(f); self.render(S, 'ripe', s=s, amp=s * self.amp)
        S.save(OUT); out.append(S)
        S = Sprite(f'{self.name}_dead', 64, self.H)
        self.render(S, 'dead')
        S.save(OUT); out.append(S)
        print(self.name, [(o.name, len(o.keys) - 1) for o in out][-1], 'max colors',
              max(len(o.keys) - 1 for o in out))
        return out


def grid(us, vs, jitter=0, seed='g'):
    r = rnd(seed)
    return [(u + r.uniform(-jitter, jitter), v + r.uniform(-jitter, jitter)) for v in vs for u in us]


RIDGES = [(i + .55) / 4 for i in range(4)]

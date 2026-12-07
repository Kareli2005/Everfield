"""Farm props: crates, barrels, sacks, hay bales, haystack, scarecrow, wheelbarrow, cart, tractor, plow,
beehives, pumpkins & jack-o-lantern. Drawn in world space (common.Iso) on a big canvas, then fit()
so the footprint centre sits at the bottom-centre."""
import math, random
from common import *

BIG = 112
def canvas(name, frames=1, dur=None):
    s = new(name, BIG, BIG, frames, dur)
    return s, Iso(s, BIG // 2, BIG - 24)

def done(s, **kw):
    return emit(fit(s, BIG // 2), **kw)

# ------------------------------------------------------------------ crates / barrels / sacks
def crate_body(iso, X0, Y0, Z0, X1, Y1, Z1, fill=None):
    s = iso.s
    iso.box(X0, Y0, Z0, X1, Y1, Z1, 'w4', 'w3', 'w2')
    hz = (Z1 - Z0)
    for z in (Z0 + hz / 3, Z0 + 2 * hz / 3):           # plank seams
        iso.line((X0, Y1, z), (X1, Y1, z), 'w2'); iso.line((X1, Y1, z), (X1, Y0, z), 'w1')
    for X in (X0 + 1, X1 - 1):                            # frame
        iso.line((X, Y1, Z0), (X, Y1, Z1), 'w1')
    for Y in (Y0 + 1, Y1 - 1):
        iso.line((X1, Y, Z0), (X1, Y, Z1), 'w0')
    iso.line((X0 + 1, Y1, Z0), (X1 - 1, Y1, Z1), 'w2')   # brace
    iso.line((X1, Y1 - 1, Z0), (X1, Y0 + 1, Z1), 'w1')
    if fill:
        iso.quad([(X0 + 1, Y0 + 1, Z1), (X1 - 1, Y0 + 1, Z1), (X1 - 1, Y1 - 1, Z1), (X0 + 1, Y1 - 1, Z1)], 'w0')
        rng = random.Random(4)
        for i in range(16):
            X = rng.uniform(X0 + 3, X1 - 3); Y = rng.uniform(Y0 + 3, Y1 - 3)
            x, y = iso.pi(X, Y, Z1 + 1)
            ball(s, x, y, 2.4, 2.2, fill)
    else:
        for X in range(int(X0) + 4, int(X1), 4):
            iso.line((X, Y0, Z1), (X, Y1, Z1), 'w3')

def crate(name, fill=None, stack=False):
    s, iso = canvas(name)
    crate_body(iso, -8, -8, 0, 8, 8, 14, None if stack else fill)
    if stack:
        crate_body(iso, -7, -7, 14, 7, 7, 26, fill)
    return s

def barrel(name, water=False, lid=True):
    s = new(name, 26, 32)
    cx, ytop, rx, ry, hgt = 13, 3, 10, 4.5, 20
    cyl(s, cx, ytop, rx, ry, hgt, ['w1', 'w2', 'w3', 'w4'])
    # bulge highlights & hoops
    cy = ytop + ry
    for band in (2, 9, hgt - 2):
        for x in range(cx - rx, cx + rx + 1):
            nx = (x + .5 - cx) / rx
            if abs(nx) > 1: continue
            t = ry * math.sqrt(max(0, 1 - nx * nx))
            k = 's2' if nx < -.5 else 's1' if nx < .3 else 's0'
            s.put(x, int(cy + t + band), k); s.put(x, int(cy + t + band) + 1, 's0' if nx > -.5 else 's1')
    for x in range(cx - rx + 2, cx + rx - 1, 4):              # staves
        nx = (x + .5 - cx) / rx; t = ry * math.sqrt(max(0, 1 - nx * nx))
        s.line(x, int(cy + t + 4), x, int(cy + t + hgt - 4), 'w1' if nx > 0 else 'w2')
    if water:
        s.ellipse(cx + .5, cy + .5, rx + .5, ry + .5, 'w2')
        s.ellipse(cx + .5, cy + 1, rx - 1, ry - 1, 'b1'); s.line(cx - 4, int(cy), cx - 1, int(cy), 'b2')
    else:
        s.ellipse(cx + .5, cy + .5, rx + .5, ry + .5, 'w3')
        for dy in (-2, 0, 2):
            s.line(cx - rx + 2, int(cy) + dy, cx + rx - 2, int(cy) + dy, 'w2')
    return s

def sack_shape(s, cx, by, kind='burlap'):
    ramp = ['w2', 'w3', 'w4', 'y2'] if kind == 'burlap' else ['s1', 's2', 'k', 'k']
    ball(s, cx, by - 7, 8, 7.5, ramp, seed=cx)
    poly(s, [(cx - 3, by - 14), (cx + 3, by - 14), (cx + 2, by - 18), (cx - 2, by - 18)], ramp[1])
    s.line(cx - 3, by - 14, cx + 2, by - 14, 'w1')
    s.put(cx - 3, by - 19, ramp[2]); s.put(cx - 2, by - 19, ramp[2]); s.put(cx + 2, by - 19, ramp[1])
    s.line(cx - 4, by - 9, cx - 2, by - 5, ramp[0])     # crease
    if kind == 'flour':
        s.rect(cx - 2, by - 9, 4, 3, 'b1'); s.put(cx - 1, by - 8, 'k')

def sack(name, kind='burlap'):
    s = new(name, 22, 24); sack_shape(s, 11, 22, kind); return s

def sack_pile():
    s = new('sack_pile', 40, 30)
    sack_shape(s, 13, 22); sack_shape(s, 27, 22, 'flour'); sack_shape(s, 20, 29); sack_shape(s, 31, 29)
    return s

# ------------------------------------------------------------------ hay
def straw_tex(s, keys, x0, y0, x1, y1, seed=0):
    for y in range(y0, y1):
        for x in range(x0, x1):
            if s.get(x, y) and noise(x, y // 2, seed) < .18:
                s.put(x, y, keys[int(noise(x, y, seed + 1) * len(keys))])

def hay_bale(name):
    s, iso = canvas(name)
    iso.box(-12, -7, 0, 12, 7, 12, 'y2', 'y1', 'y0')
    straw_tex(s, ['y0', 'w3'], 0, 0, BIG, BIG, 5)
    for X in (-5, 5):
        iso.line((X, -7, 12), (X, 7, 12), 'w1'); iso.line((X, 7, 12), (X, 7, 0), 'w1')
    return s

def round_bale(name):
    s, iso = canvas(name)
    r = 11
    for Y in range(-9, 9):
        cx, cy = iso.p(0, Y, r)
        iso.disc((0, Y, r), r, 'y', None, fn=lambda x, y, cy=cy: 'y2' if y < cy - r * .5 else 'y1' if y < cy + r * .3 else 'y0')
    cx, cy = iso.p(0, 9, r)
    iso.disc((0, 9, r), r, 'y', 'y1')
    for rr in (8, 5, 2):
        for (x, y) in iso.ring_pts((0, 9, r), rr, 'y', 24)[::2]:
            s.put(x, y, 'y0')
    iso.disc((0, 9, r), r, 'y', None, fn=lambda x, y: 'y2' if (x - cx) + (y - cy) < -12 and key_at(s, x, y) == 'y1' else key_at(s, x, y))
    straw_tex(s, ['y0', 'w3'], 0, 0, BIG, BIG, 9)
    return s

def haystack(name='haystack'):
    s = new(name, 50, 44)
    ball(s, 25, 27, 22, 18, ['y0', 'y1', 'y1', 'y2'], seed=2, rough=.12, tex=.25)
    for x in range(50):
        for y in range(40, 44): s.put(x, y, 0)
    for i in range(40):                                   # straw streaks
        x = 6 + (i * 37) % 38; y = 14 + (i * 23) % 24
        if s.get(x, y) and s.get(x, y + 4):
            s.line(x, y, x + (1 if x > 25 else -1), y + 3, 'y0' if x > 24 else 'y2')
    for x in (4, 9, 15, 33, 40, 45):                     # loose straw at the base
        s.put(x, 39, 'y1'); s.put(x + 1, 38, 'y0')
    # pitchfork stuck in the top
    s.line(36, 3, 31, 20, 'w3'); s.line(37, 3, 32, 20, 'w2')
    s.line(34, 3, 39, 3, 's1'); s.line(34, 0, 34, 3, 's2'); s.line(36, 0, 36, 3, 's2'); s.line(38, 0, 38, 3, 's2')
    return s

# ------------------------------------------------------------------ scarecrow
def scarecrow():
    s = new('scarecrow', 34, 50, 4, [250, 200, 250, 200])
    cx = 17
    s.rect(cx - 1, 20, 3, 29, 'w2'); s.line(cx + 1, 20, cx + 1, 48, 'w1')            # post
    s.rect(4, 19, 26, 2, 'w2'); s.line(4, 20, 29, 20, 'w1')                            # crossbar
    s.rect(5, 18, 25, 4, 'r1'); s.line(5, 21, 29, 21, 'r0')                            # sleeves
    for x in range(7, 28, 4): s.line(x, 18, x, 21, 'r0')
    s.rect(11, 18, 13, 13, 'r1')                                                      # shirt
    for x in range(12, 24, 3): s.line(x, 18, x, 30, 'r0')
    s.line(11, 24, 23, 24, 'r0'); s.line(11, 19, 11, 30, 'r2')
    s.rect(12, 26, 11, 9, 'b0'); s.rect(12, 26, 3, 9, 'b1')                            # overalls
    s.line(13, 18, 13, 26, 'b1'); s.line(21, 18, 21, 26, 'b0'); s.put(13, 26, 'y1'); s.put(21, 26, 'y1')
    for (x, y) in ((2, 19), (2, 21), (3, 22), (31, 18), (31, 20), (30, 22)):            # straw hands
        s.put(x, y, 'y1'); s.put(x + (1 if x < 10 else -1), y, 'y2')
    for x in range(13, 23, 2): s.line(x, 35, x + (x % 3) - 1, 38, 'y1' if x % 4 else 'y0')  # straw legs
    ball(s, cx, 13, 5.5, 5, ['w2', 'w3', 'w4', 'w4'])                                 # sack head
    s.put(cx - 2, 12, 'ol'); s.put(cx + 2, 12, 'ol')
    s.line(cx - 2, 15, cx + 2, 15, 'w1'); s.put(cx - 1, 16, 'w1'); s.put(cx + 1, 16, 'w1')
    s.rect(9, 7, 17, 2, 'w1'); s.line(9, 7, 25, 7, 'w2')                              # hat brim
    s.rect(12, 1, 10, 6, 'w2'); s.rect(12, 1, 3, 6, 'w3'); s.rect(12, 5, 10, 1, 'r1')
    s.put(10, 9, 'y1'); s.put(24, 9, 'y2'); s.put(25, 10, 'y1')                          # straw hair
    shear_frames(s, 40, 38, [0, 1, 0, -1], power=1.2)
    # fluttering straw tufts per frame
    for f, d in enumerate((0, 1, 0, -1)):
        s.frame(f)
        s.put(1 + (d > 0), 19 + d, 'y2'); s.put(32 - (d < 0), 18 - d, 'y1')
        s.put(cx - 4 + d, 39, 'y2'); s.put(cx + 3 - d, 39, 'y0')
    s.f = 0
    return s

# ------------------------------------------------------------------ vehicles & tools
def wheelbarrow(name, load=None):
    s, iso = canvas(name)
    iso.line((7, -4, 6), (18, -4, 10), 'w1'); iso.line((7, -4, 0), (7, -4, 6), 'w1')  # far handle/leg
    iso.wheel((-10, 0, 4), 4, 'y', 'ol', 's1', 's2', 4, 's0')
    iso.box(-8, -6, 5, 8, 6, 12, 'w0', 'r1', 'r0')
    iso.box(-11, -5, 6, -8, 5, 12, 'w0', 'r1', 'r0')
    iso.quad([(-10, -4.5, 12), (7, -4.5, 12), (7, 5, 12), (-10, 5, 12)], 'w0')
    iso.line((-11, 6, 12), (8, 6, 12), 'r2')
    if load == 'soil':
        for i, (X, Y) in enumerate(((-6, 0), (0, -1), (4, 1), (-2, 2))):
            x, y = iso.pi(X, Y, 13); ball(s, x, y, 4.5, 2.6, ['w0', 'w1', 'w2'])
        x, y = iso.pi(0, 0, 15); s.put(x, y, 'g3'); s.put(x - 1, y - 1, 'g2')
    if load == 'hay':
        for i, (X, Y) in enumerate(((-6, 0), (0, -1), (4, 1), (-2, 2))):
            x, y = iso.pi(X, Y, 14); ball(s, x, y, 5, 3, ['y0', 'y1', 'y2'])
    iso.line((7, 6, 6), (18, 6, 10), 'w2'); iso.line((7, 6, 0), (7, 6, 6), 'w2')      # near handle/leg
    iso.line((17, 6, 10), (19, 6, 10.5), 'w3')
    return s

def cart(name, load=None):
    s, iso = canvas(name)
    iso.line((-16, -6, 9), (-34, -6, 9), 'w1')                                           # shafts
    iso.box(-16, -10, 6, 16, 10, 18, 'w3', 'w3', 'w2')
    iso.quad([(-15, -9, 18), (15, -9, 18), (15, 9, 18), (-15, 9, 18)], 'w1')               # inside
    iso.quad([(-15, -9, 18), (15, -9, 18), (15, -9, 15), (-15, -9, 15)], 'w0')
    for z in (10, 14):
        iso.line((-16, 10, z), (16, 10, z), 'w2'); iso.line((16, 10, z), (16, -10, z), 'w1')
    for X in (-16, -6, 6, 15):
        iso.line((X, 10, 6), (X, 10, 18), 'w1')
    if load == 'hay':
        rng = random.Random(3)
        for i in range(14):
            X, Y = rng.uniform(-12, 12), rng.uniform(-6, 6)
            x, y = iso.pi(X, Y, 20); ball(s, x, y, 7, 4.5, ['y0', 'y1', 'y2'], seed=i)
        straw_tex(s, ['y0', 'y2'], 0, 0, BIG, iso.pi(0, 0, 20)[1] + 2, 3)
    if load == 'pumpkins':
        for i, (X, Y) in enumerate(((-9, -4), (0, -5), (9, -3), (-5, 4), (5, 4))):
            x, y = iso.pi(X, Y, 19); pumpkin_shape(s, x, y, 4.5, 3.6)
    iso.line((-16, 6, 9), (-34, 6, 9), 'w2'); iso.line((-16, 6, 10), (-34, 6, 10), 'w3')
    iso.wheel((2, 11, 9), 9, 'y', 'ol', 'w1', 'w4', 4, 'w2')
    return s

def tractor():
    s, iso = canvas('tractor', 4, [120, 120, 120, 120])
    for f in range(4):
        s.frame(f)
        dz = 1 if f % 2 else 0
        iso.wheel((-8, -9, 9), 9, 'y', 'ol', 's0', 'y1', 6, 's0')                          # far rear wheel
        iso.wheel((13, -7, 5), 5, 'y', 'ol', 's0', 'y1', 4, 's0')
        iso.box(-6, -5, 6 + dz, 20, 5, 15 + dz, 'r2', 'r1', 'r0')                           # hood
        iso.box(-6, -5, 15 + dz, 0, 5, 16 + dz, 'r1', 'r1', 'r0')
        for z in range(8, 15, 2):                                                       # grill
            iso.line((20, 3, z + dz), (20, -3, z + dz), 'ol')
        x, y = iso.pi(20, 4, 12 + dz); s.put(x, y, 'y2'); s.put(x + 1, y, 'y2')
        iso.box(-16, -7, 6 + dz, -4, 7, 13 + dz, 'r1', 'r1', 'r0')                           # cab base
        for (X, Y) in ((-16, 7), (-4, 7), (-4, -7)):                                     # cab posts
            iso.line((X, Y, 13 + dz), (X, Y, 27 + dz), 's0')
        iso.quad([(-15.5, 7, 14 + dz), (-4.5, 7, 14 + dz), (-4.5, 7, 26 + dz), (-15.5, 7, 26 + dz)], 'b1')
        iso.quad([(-4, 6.5, 14 + dz), (-4, -6.5, 14 + dz), (-4, -6.5, 26 + dz), (-4, 6.5, 26 + dz)], 'b0')
        iso.line((-14, 7, 24 + dz), (-10, 7, 17 + dz), 'b2'); iso.line((-12, 7, 25 + dz), (-8, 7, 18 + dz), 'b2')
        x, y = iso.pi(-10, 0, 17 + dz); s.put(x, y, 'ol'); s.put(x + 1, y - 1, 'ol')     # steering wheel
        iso.box(-17, -8, 27 + dz, -3, 8, 29 + dz, 'k', 's2', 's1')                          # roof
        iso.line((12, -2, 15 + dz), (12, -2, 22 + dz), 's0')                                  # exhaust
        iso.line((13, -2, 15 + dz), (13, -2, 22 + dz), 's1')
        px, py = iso.pi(12, -2, 25 + f * 3)                                               # smoke puff
        ball(s, px + f, py, 1.5 + f * .6, 1.3 + f * .5, ['s1', 's2', 'k'])
        iso.wheel((-8, 9, 9), 9, 'y', 'ol', 's0', 'y1', 6 if f % 2 == 0 else 3, 's0')      # near rear wheel
        iso.wheel((13, 7, 5), 5, 'y', 'ol', 's0', 'y1', 4, 's0')
    s.f = 0
    return s

class ScaledIso(Iso):
    def __init__(self, s, ox, oy, k):
        super().__init__(s, ox, oy); self.k = k
    def p(self, X, Y, Z=0):
        return super().p(X * self.k, Y * self.k, Z * self.k)

def plow():
    s, _ = canvas('plow'); iso = ScaledIso(s, BIG // 2, BIG - 24, 1.6)
    iso.wheel((-14, 0, 4), 4, 'y', 'ol', 'w1', 's2', 4, 'w2')
    iso.line((-14, 0, 6), (8, 0, 9), 'w1'); iso.line((-14, 1, 6), (8, 1, 9), 'w3')          # beam
    iso.line((8, -4, 9), (16, -4, 18), 'w2'); iso.line((8, 4, 9), (16, 4, 18), 'w3')       # handles
    iso.line((16, -5, 18), (17, -5, 18), 'w4'); iso.line((16, 5, 18), (17, 5, 18), 'w4')
    iso.line((10, -4, 12), (10, 4, 12), 'w2')
    iso.quad([(-4, 0, 0), (6, -1, 0), (6, 5, 6), (-2, 2, 7)], 's1')                          # moldboard
    iso.quad([(-4, 0, 0), (-2, 2, 7), (0, 1, 8), (2, 0, 7)], 's2')
    iso.line((-6, 0, 0), (6, 0, 0), 's0')
    iso.line((2, 0, 8), (4, 0, 2), 'w1')
    return s

def beehive(kind):
    s = new(f'beehive_{kind}', 28, 34, 4, 130)
    for f in range(4):
        s.frame(f)
        if kind == 'skep':
            s.rect(4, 27, 20, 3, 'w3'); s.line(4, 29, 23, 29, 'w1'); s.rect(5, 30, 2, 3, 'w2'); s.rect(21, 30, 2, 3, 'w1')
            bands = [(26, 10), (23, 10), (20, 9.5), (17, 9), (14, 8), (11, 6.5), (8, 4.5), (6, 2.5)]
            for i, (y, r) in enumerate(bands):
                for yy in range(y - 2, y + 1):
                    for x in range(int(14 - r), int(14 + r) + 1):
                        nx = (x + .5 - 14) / r
                        k = 'y2' if nx < -.45 else 'y1' if nx < .35 else 'y0'
                        if yy == y: k = 'y0' if nx < .35 else 'w2'
                        s.put(x, yy, k)
            s.rect(12, 23, 4, 3, 'ol'); s.put(13, 23, 'w1')
        else:
            iso = Iso(s, 14, 27)
            iso.box(-6, -6, 0, 6, 6, 3, 'w2', 'w2', 'w1')
            iso.box(-5, -5, 3, 5, 5, 10, 'k', 's2', 's1')
            iso.line((-5, 5, 10), (5, 5, 10), 's1'); iso.line((5, 5, 10), (5, -5, 10), 's0')
            iso.box(-5, -5, 10, 5, 5, 17, 'k', 's2', 's1')
            iso.box(-6, -6, 17, 6, 6, 19, 'r2', 'r1', 'r0')
            x, y = iso.pi(0, 5, 4); s.line(x - 2, y - 1, x + 1, y - 2, 'ol')
        rng = random.Random(f)
        for b in range(3):                                         # bees
            a = (f / 4 + b / 3) * 2 * math.pi
            x = int(14 + math.cos(a) * (9 + b * 2)); y = int(14 + math.sin(a) * 5 - b * 3)
            s.put(x, y, 'y1'); s.put(x + 1, y, 'ol'); s.put(x, y - 1, 'k')
    s.f = 0
    return s

def pumpkin_shape(s, cx, cy, rx, ry, ramp=('r1', 'o1', 'o1', 'y1'), stem=True):
    ball(s, cx, cy, rx, ry, list(ramp), tex=0)
    for dx in (-rx * .45, rx * .1, rx * .6):
        x = int(round(cx + dx))
        for y in range(int(cy - ry * .7), int(cy + ry * .8)):
            if s.get(x, y): s.put(x, y, ramp[0] if dx > 0 else ramp[1] if dx > -rx * .3 else 'o1')
    if stem:
        s.put(int(cx), int(cy - ry), 'g1'); s.put(int(cx), int(cy - ry) - 1, 'g1'); s.put(int(cx) + 1, int(cy - ry) - 1, 'g2')

def pumpkin(name, big=False):
    s = new(name, 26 if big else 20, 22 if big else 16)
    pumpkin_shape(s, s.w / 2, s.h - (8 if big else 6), 11 if big else 8, 8 if big else 6)
    s.put(int(s.w / 2) - 3, s.h - (16 if big else 12), 'g2'); s.put(int(s.w / 2) - 2, s.h - (16 if big else 12), 'g3')
    return s

def pumpkin_patch():
    s = new('pumpkin_pile', 40, 26)
    for (x, y, r) in ((12, 16, 7), (27, 15, 8), (19, 20, 6.5), (32, 21, 5)):
        pumpkin_shape(s, x, y, r, r * .75)
    for x in range(3, 38, 5): s.put(x, 24, 'g2'); s.put(x + 1, 23, 'g3')
    return s

if __name__ == '__main__':
    done(crate('crate'))
    done(crate('crate_apples', ['r0', 'r1', 'r2']))
    done(crate('crate_stack', stack=True))
    emit(barrel('barrel'))
    emit(barrel('barrel_water', water=True))
    emit(sack('sack'))
    emit(sack('sack_flour', 'flour'))
    emit(sack_pile())
    done(hay_bale('hay_bale'))
    done(round_bale('hay_bale_round'))
    emit(haystack())
    emit(scarecrow())
    done(wheelbarrow('wheelbarrow'))
    done(wheelbarrow('wheelbarrow_soil', 'soil'))
    done(wheelbarrow('wheelbarrow_hay', 'hay'))
    done(cart('cart'))
    done(cart('cart_hay', 'hay'))
    done(cart('cart_pumpkins', 'pumpkins'))
    done(tractor())
    done(plow())
    emit(beehive('skep'))
    emit(beehive('box'))
    emit(pumpkin('pumpkin'))
    emit(pumpkin('pumpkin_large', big=True))
    emit(pumpkin_patch())
    review('farm', scale=3)

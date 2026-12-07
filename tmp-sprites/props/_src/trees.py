"""Trees: oak, apple, pine, birch, willow, cherry, palm, 4-frame wind sway.
Canvas 64x88, trunk base centred at (32, 85)."""
import math, random
from common import *

W, H = 64, 88
BX, BY = 32, 85          # trunk base (ground contact)
SWAY = [0, 1, 2, 1]
DUR = [220, 180, 220, 180]
LEAVES = ['g0', 'g1', 'g2', 'g3']

BARK = ['w0', 'w1', 'w2', 'w3']

def seg_list(rng, x, y, ang, length, width, depth, spread, out, tips, shrink=.72, nkids=(2, 3)):
    x1 = x + math.cos(ang) * length; y1 = y - math.sin(ang) * length
    out.append((x, y, x1, y1, width))
    if depth == 0:
        tips.append((x1, y1)); return
    n = rng.choice(nkids)
    for i in range(n):
        a = ang + spread * ((i / (n - 1) - .5) * 2 if n > 1 else 0) + rng.uniform(-.25, .25)
        seg_list(rng, x1, y1, a, length * rng.uniform(shrink - .08, shrink + .06), max(1, width - 1 - (width > 3)),
                 depth - 1, spread * .9, out, tips, shrink, nkids)

def draw_segs(s, segs, dark='w1', light='w2', mid=None):
    for x0, y0, x1, y1, w in segs:
        x0, y0, x1, y1 = map(lambda v: int(round(v)), (x0, y0, x1, y1))
        thick(s, x0, y0, x1, y1, dark, w)
        if w >= 3:
            thick(s, x0 - w // 2, y0, x1 - w // 2, y1, light, 1)
            if mid: thick(s, x0 - w // 2 + 1, y0, x1 - w // 2 + 1, y1, mid, 1)

def trunk(s, x, ytop, w, ramp=BARK, roots=True):
    """straight trunk, lit from left: ramp dark->light"""
    for y in range(ytop, BY + 1):
        for i in range(w):
            t = i / max(1, w - 1)
            k = ramp[3] if t < .2 else ramp[2] if t < .55 else ramp[1] if t < .85 else ramp[0]
            s.put(x - w // 2 + i, y, k)
    if roots:
        for dx, k in ((-w // 2 - 1, ramp[2]), (-w // 2 - 2, ramp[2]), (w - w // 2, ramp[1]), (w - w // 2 + 1, ramp[0])):
            s.put(x + dx, BY, k)
        s.put(x - w // 2 - 1, BY - 1, ramp[2]); s.put(x + w - w // 2, BY - 1, ramp[1])

def canopy(s, rng, cx, cy, rx, ry, ramp, n=26, rmin=5, rmax=8, extra=(), seed=1, rough=.35):
    """clumpy leaf mass of shaded blobs. ramp dark->light (4)."""
    blobs = list(extra)
    while len(blobs) < n:
        a = rng.uniform(0, 2 * math.pi); r = math.sqrt(rng.uniform(0, 1))
        blobs.append((cx + math.cos(a) * r * (rx - rmin * .6), cy + math.sin(a) * r * (ry - rmin * .6)))
    blobs.sort(key=lambda b: b[1])
    for i, (bx, by) in enumerate(blobs):
        br = rng.uniform(rmin, rmax)
        gnx = (bx - cx) / rx; gny = (by - cy) / ry
        g = .55 - .35 * gnx - .45 * gny
        for y in range(int(by - br) - 1, int(by + br) + 2):
            for x in range(int(bx - br) - 1, int(bx + br) + 2):
                nx = (x + .5 - bx) / br; ny = (y + .5 - by) / (br * .85)
                d = nx * nx + ny * ny
                if d > 1 - rough * noise(x, y, seed + i):
                    continue
                l = g + .32 * (-.5 * nx - .7 * ny) + (noise(x, y, seed + 99) - .5) * .12
                s.put(x, y, ramp_pick(ramp, l))
    return blobs

def sprinkle(s, rng, n, keys, region, light_only=False, size=1, seed=0):
    x0, y0, x1, y1 = region
    placed = 0; tries = 0
    while placed < n and tries < n * 40:
        tries += 1
        x = rng.randrange(x0, x1); y = rng.randrange(y0, y1)
        if not s.get(x, y) or not s.get(x + 1, y + 1) or not s.get(x - 1, y - 1):
            continue
        if light_only and x > (x0 + x1) // 2 + 4:
            continue
        k = keys[placed % len(keys)]
        s.put(x, y, k)
        if size > 1: s.put(x + 1, y, k); s.put(x, y + 1, keys[-1] if len(keys) > 1 else k); s.put(x + 1, y + 1, k)
        placed += 1

# ------------------------------------------------------------------ species
def deciduous(s, species, rng):
    p = dict(oak=dict(tw=7, ttop=62, depth=3, len=11, spread=.8, c=(32, 40, 29, 25), n=34, rmin=6, rmax=9),
             apple=dict(tw=5, ttop=66, depth=3, len=9, spread=.9, c=(32, 50, 24, 19), n=28, rmin=5, rmax=8),
             cherry=dict(tw=5, ttop=64, depth=3, len=10, spread=.95, c=(32, 46, 27, 21), n=30, rmin=5, rmax=8),
             birch=dict(tw=4, ttop=58, depth=3, len=10, spread=.6, c=(32, 38, 18, 27), n=40, rmin=4, rmax=7),
             willow=dict(tw=5, ttop=56, depth=3, len=10, spread=1.0, c=(32, 30, 26, 15), n=22, rmin=6, rmax=8))[species]
    segs, tips = [], []
    birch = species == 'birch'
    wr = random.Random(sum(map(ord, species)))
    seg_list(wr, BX, p['ttop'] + 2, math.pi / 2, p['len'], p['tw'] - 1, p['depth'],
             p['spread'], segs, tips)
    if birch:
        bark = ['s1', 's2', 'k', 'k']
        trunk(s, BX, p['ttop'], p['tw'], bark, roots=False)
        draw_segs(s, segs, 'w1', 'w2')
        for y in range(p['ttop'] + 2, BY, 5):           # bark marks
            x = BX - 1 + (y * 7) % 3 - 1
            s.put(x, y, 'ol'); s.put(x + 1, y, 'ol')
    else:
        trunk(s, BX, p['ttop'], p['tw'])
        draw_segs(s, segs, 'w1', 'w2')
    cx, cy, rx, ry = p['c']
    ramp = LEAVES
    canopy(s, rng, cx, cy, rx, ry, ramp, p['n'], p['rmin'], p['rmax'], extra=[t for t in tips if ((t[0]-cx)/rx)**2 + ((t[1]-cy)/ry)**2 < .55], seed=sum(map(ord, species)) % 50)
    if species == 'willow':
        # hanging curtains
        for x in range(cx - rx - 2, cx + rx + 3):
            if (x * 5) % 7 in (0, 3):
                continue
            nx = (x - cx) / (rx + 2)
            top = int(cy + ry * .2 * (1 - nx * nx))
            ln = int(22 + 12 * (1 - nx * nx) + 6 * noise(x, 3, 4))
            for y in range(top, min(BY - 8, top + ln)):
                t = (y - top) / ln
                l = .55 - .45 * nx - .35 * t
                s.put(x, y, ramp_pick(ramp, l))
        canopy(s, rng, cx, cy - 4, rx - 4, ry - 6, ramp, 10, 5, 7, seed=7)
    region = (cx - rx, cy - ry, cx + rx, cy + ry)
    if species == 'apple':
        sprinkle(s, rng, 9, ['r1', 'r2'], region, size=2)
    if species == 'cherry':
        sprinkle(s, rng, 10, ['r0', 'r1'], region)
    return segs

def pine(s, rng):
    trunk(s, BX, 70, 4)
    tiers = [(80, 22), (68, 19), (57, 16), (47, 13), (38, 10), (30, 7)]
    ramp = LEAVES
    apex_y = 12
    for i, (by, hw) in enumerate(tiers):
        ay = by - 20 if i < len(tiers) - 1 else apex_y
        for y in range(ay, by + 3):
            t = (y - ay) / max(1, by - ay)
            half = hw * min(1, t) + .5
            for x in range(int(BX - half), int(BX + half) + 1):
                nx = (x + .5 - BX) / max(1, hw)
                saw = 2 if (x // 2) % 2 == 0 else 0
                if y > by + saw - 2 and y >= by:
                    if y > by + saw:
                        continue
                l = .62 - .55 * nx - .25 * max(0, (y - by + 5) / 5)
                l += (noise(x, y, 5) - .5) * .1
                s.put(x, y, ramp_pick(ramp, l))
    sprinkle(s, rng, 6, ['g4'], (BX - 20, 14, BX, 80))

def palm(s, rng):
    # curved segmented trunk
    pts = []
    for i in range(0, 51):
        t = i / 50
        x = BX + 9 * t * t - 1 * t; y = BY - 52 * t
        pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        w = 5 if i < 15 else 4
        ring = (i // 3) % 2
        for j in range(w):
            k = ['w3', 'w2', 'w2', 'w1', 'w0'][j] if not ring else ['w4', 'w3', 'w2', 'w2', 'w1'][j]
            s.put(int(round(x)) - w // 2 + j, int(round(y)), k)
    cx, cy = int(round(pts[-1][0])), int(round(pts[-1][1]))
    ramp = LEAVES
    fronds = [(-170, 26), (-145, 24), (-120, 18), (-60, 18), (-35, 24), (-10, 26), (155, 18), (25, 18), (-90, 12)]
    for ang, ln in sorted(fronds, key=lambda f: -abs(math.sin(math.radians(f[0])))):
        a = math.radians(ang)
        for i in range(ln):
            t = i / ln
            x = cx + math.cos(a) * i
            y = cy + math.sin(a) * i * .8 + (t * t) * ln * .55
            lit = .75 - .5 * math.cos(a) * .5 - .4 * t
            k = ramp_pick(ramp, lit)
            s.put(int(round(x)), int(round(y)), k)
            s.put(int(round(x)), int(round(y)) - 1, ramp_pick(ramp, lit + .25))
            if i > 2 and i % 2 == 0:  # leaflets hanging down
                ll = int(2 + 4 * math.sin(t * math.pi))
                for j in range(1, ll + 1):
                    s.put(int(round(x)) - (1 if math.cos(a) > 0 else -1) * (j // 3), int(round(y)) + j,
                          ramp_pick(ramp, lit - .25 - j * .05))
    for dx, dy in ((-2, 3), (2, 3), (0, 5)):
        ball(s, cx + dx, cy + dy, 2.2, 2.2, ['w0', 'w1', 'w2'])

def build(species):
    s = new(f'tree_{species}', W, H, 4, DUR)
    rng = random.Random(sum(map(ord, species)) * 31)
    if species == 'pine':
        pine(s, rng)
    elif species == 'palm':
        palm(s, rng)
    else:
        deciduous(s, species, rng)
    shear_frames(s, BY - 12, 70, SWAY)
    return emit(s)

if __name__ == '__main__':
    import sys
    sp = sys.argv[1:] or ['oak', 'apple', 'pine', 'birch', 'willow', 'cherry', 'palm']
    for species in sp:
        build(species)
    review('trees', scale=2)

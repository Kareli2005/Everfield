"""Nature props: bushes, berry bushes, flowers, tall grass, mushrooms, rocks, boulders, logs, stumps."""
import math, random
from common import *
from trees import canopy, sprinkle, LEAVES

SWAY_DUR = [200, 160, 200, 160]

# ------------------------------------------------------------------ bushes
def bush(name, berries=None, big=False, seed=None):
    w, h = (48, 36) if big else (32, 28)
    s = new(name, w, h)
    rng = random.Random((seed or len(name)) * 13 + (7 if big else 0))
    ramp = LEAVES
    cx, cy = w // 2, h - (h // 2) + 1
    s.ellipse(cx, cy + 1, w // 2 - 4, h // 2 - 4, ramp[0])
    canopy(s, rng, cx, cy, w // 2 - 3, h // 2 - 3, ramp, n=16 if big else 10, rmin=5 if big else 4,
           rmax=8 if big else 6, seed=3, rough=.2)
    fill_holes(s, ramp[1])
    # flat-ish ground contact
    for x in range(w):
        for y in range(h - 2, h):
            s.put(x, y, 0)
    if berries:
        sprinkle(s, rng, 14 if big else 8, berries, (2, 3, w - 2, h - 4), size=2)
    return s

# ------------------------------------------------------------------ flowers / grass
def stems(s, rng, n, x0, x1, ybase, hmin, hmax, ramp=('g1', 'g2', 'g3'), lean=1.0):
    tops = []
    for i in range(n):
        x = rng.randint(x0, x1); hgt = rng.randint(hmin, hmax)
        bend = rng.uniform(-lean, lean)
        px, py = x, ybase
        for j in range(hgt):
            xx = int(round(x + bend * (j / hgt) ** 2 * 3)); yy = ybase - j
            s.put(xx, yy, ramp[1] if xx <= x else ramp[0])
            px, py = xx, yy
        # a leaf
        if hgt > 5:
            ly = ybase - hgt // 3
            s.put(x - 1, ly, ramp[2]); s.put(x - 2, ly - 1, ramp[2]); s.put(x + 1, ly + 1, ramp[1])
        tops.append((px, py))
    return tops

def flower(name, kind):
    tall = kind == 'sunflower'
    w, h = (24, 40) if tall else (24, 22)
    s = new(name, w, h, 4, SWAY_DUR)
    rng = random.Random(sum(map(ord, kind)))
    yb = h - 2
    if kind == 'sunflower':
        tops = stems(s, rng, 2, 9, 14, yb, 26, 34, lean=.6)
        for (x, y) in tops:
            for a in range(10):
                ang = a * math.pi / 5
                s.put(int(round(x + math.cos(ang) * 4)), int(round(y + math.sin(ang) * 3.5)), 'y1')
                s.put(int(round(x + math.cos(ang) * 3)), int(round(y + math.sin(ang) * 2.6)), 'y1' if a % 2 else 'y2')
            s.ellipse(x + .5, y + .5, 2.2, 2, 'w1'); s.put(x - 1, y - 1, 'w2')
            s.put(x - 2, y + 7, 'g3'); s.put(x - 3, y + 6, 'g3'); s.put(x - 4, y + 6, 'g2')
            s.put(x + 2, y + 10, 'g2'); s.put(x + 3, y + 9, 'g2'); s.put(x + 4, y + 9, 'g1')
    else:
        # leafy base
        for i in range(7):
            x = 5 + i * 2 + rng.randint(-1, 1)
            for j in range(rng.randint(2, 4)):
                s.put(x + (j if i > 3 else -j) // 2, yb - j, 'g2' if i < 4 else 'g1')
        heads = {'daisy': (['k', 'k', 'y1'], 6), 'tulip_red': (['r0', 'r1', 'r2'], 5),
                 'tulip_yellow': (['y0', 'y1', 'y2'], 5), 'bluebell': (['b0', 'b1', 'b2'], 7),
                 'poppy': (['r0', 'r1', 'ol'], 5), 'wildflowers': (None, 9)}[kind]
        tops = stems(s, rng, heads[1], 4, w - 5, yb, 6, 13)
        mix = [['k', 'k', 'y1'], ['r0', 'r1', 'r2'], ['y0', 'y1', 'y2'], ['b0', 'b1', 'b2']]
        for i, (x, y) in enumerate(tops):
            c = heads[0] or mix[i % 4]
            if kind in ('tulip_red', 'tulip_yellow'):
                s.rect(x - 1, y - 2, 3, 3, c[1]); s.put(x - 1, y - 3, c[1]); s.put(x + 1, y - 3, c[0])
                s.put(x, y - 3, c[2]); s.put(x - 1, y - 2, c[2]); s.put(x + 1, y, c[0])
            elif kind == 'bluebell':
                s.put(x, y - 1, c[1]); s.put(x + 1, y, c[1]); s.put(x + 1, y + 1, c[0]); s.put(x - 1, y, c[2])
            elif kind in ('daisy', 'wildflowers') and c[0] == 'k':
                for dx, dy in ((0, -2), (-2, 0), (2, 0), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)):
                    s.put(x + dx, y - 1 + dy, 'k')
                s.put(x, y - 1, 'y1')
            elif kind == 'poppy':
                s.rect(x - 1, y - 2, 3, 2, 'r1'); s.put(x - 1, y - 2, 'r2'); s.put(x, y - 1, 'ol'); s.put(x + 1, y - 1, 'r0')
            else:
                s.rect(x - 1, y - 2, 3, 2, c[1]); s.put(x - 1, y - 2, c[2]); s.put(x + 1, y - 1, c[0])
    shear_frames(s, yb, h - 4, [0, 1, 2, 1], power=1.3)
    return s

def tall_grass():
    s = new('grass_tall', 32, 28, 4, SWAY_DUR)
    rng = random.Random(5)
    ramp = ['g1', 'g2', 'g3']
    yb = 26
    blades = sorted([(rng.randint(3, 28), rng.randint(9, 22), rng.uniform(-3, 3)) for _ in range(34)], key=lambda b: b[1])
    for (x, hgt, bend) in blades:
        for j in range(hgt):
            t = j / hgt
            xx = int(round(x + bend * t * t)); yy = yb - j
            k = ramp[0] if j < hgt * .3 else ramp[1] if t < .75 else ramp[2]
            s.put(xx, yy, k)
            if j < hgt * .4: s.put(xx + 1, yy, ramp[0])
    for (x, hgt, bend) in blades[-6:]:
        xx = int(round(x + bend)); s.put(xx, yb - hgt, 'y2')
        s.put(xx, yb - hgt + 1, 'y1')
    shear_frames(s, yb, 22, [0, 1, 2, 1], power=1.4)
    return s

# ------------------------------------------------------------------ mushrooms
def mushroom(name, kind):
    s = new(name, 24, 20)
    if kind == 'red':
        for (x, y, r) in ((9, 9, 6), (17, 13, 3.5)):
            stemh = int(r) + 2
            s.rect(x - 1, y, 3, stemh + int(r // 2), 'k'); s.line(x + 1, y, x + 1, y + stemh + int(r // 2) - 1, 's2')
            for yy in range(int(y - r * .75), y + 1):
                for xx in range(int(x - r), int(x + r) + 1):
                    nx = (xx + .5 - x) / r; ny = (yy + .5 - y) / (r * .75)
                    if nx * nx + ny * ny <= 1:
                        s.put(xx, yy, 'r2' if nx + ny < -.9 else 'r1' if nx < .45 else 'r0')
            s.line(int(x - r) + 1, y + 1, int(x + r) - 1, y + 1, 'p1')
            for dx, dy in ((-3, -2), (1, -3), (3, -1), (-1, -1)):
                if abs(dx) < r - 1: s.put(x + dx, y + dy, 'k')
    else:
        for (x, y, r) in ((8, 11, 4), (14, 9, 5), (19, 14, 3)):
            s.rect(x - 1, y, 2, 6, 'p1'); s.put(x, y + 1, 'p0'); s.put(x, y + 3, 'p0')
            for yy in range(int(y - r * .7), y + 1):
                for xx in range(int(x - r), int(x + r) + 1):
                    nx = (xx + .5 - x) / r; ny = (yy + .5 - y) / (r * .7)
                    if nx * nx + ny * ny <= 1:
                        s.put(xx, yy, 'w3' if nx + ny < -.6 else 'w2' if nx < .4 else 'w1')
            s.line(int(x - r) + 1, y + 1, int(x + r) - 1, y + 1, 'w0')
    for x in range(24): s.put(x, 19, 0)
    return s

# ------------------------------------------------------------------ rocks
def rock_shape(s, cx, cy, rx, ry, seed, ramp=('s0', 's1', 's2'), cells=7, moss=False, flat=.55):
    rng = random.Random(seed)
    pts = [(cx + rng.uniform(-rx, rx) * .8, cy + rng.uniform(-ry, ry) * .8) for _ in range(cells)]
    bright = [rng.uniform(-.15, .15) for _ in pts]
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            nx = (x + .5 - cx) / rx; ny = (y + .5 - cy) / ry
            # flattened bottom, lumpy top
            d = nx * nx + (ny if ny < 0 else ny * 1.4) ** 2
            if d > 1 - .18 * noise(x // 2, y // 2, seed):
                continue
            ci = min(range(len(pts)), key=lambda i: (pts[i][0] - x) ** 2 + (pts[i][1] - y) ** 2 * 2)
            l = .55 - .5 * nx - .6 * ny + bright[ci]
            if ny > flat: l -= .3
            k = ramp_pick(list(ramp), l)
            if moss and ny < -.15 and nx < .5 and noise(x, y, seed + 1) > .35:
                k = 'g3' if l > .6 else 'g2'
            s.put(x, y, k)

def rock(name, w, h, blobs, moss=False):
    s = new(name, w, h)
    for i, (cx, cy, rx, ry) in enumerate(blobs):
        rock_shape(s, cx, cy, rx, ry, 10 + i + len(name), moss=moss)
    return s

# ------------------------------------------------------------------ logs & stumps
def log(name, direction, length=30, r=5, w=48, h=32):
    """lying log along iso axis. direction 'a' = '/' (front cap bottom-left), 'b' = '\\' (front cap bottom-right)"""
    s = new(name, w, h)
    ax, ay = (2, -1) if direction == 'a' else (2, 1)
    n = math.hypot(ax, ay); ax, ay = ax / n, ay / n
    cx, cy = w / 2, h - r - 3 - length * abs(ay) / 2
    ts = range(int(length) + 1)
    pts = [(cx + ax * (t - length / 2), cy + ay * (t - length / 2)) for t in ts]
    if direction == 'a':
        pts = pts[::-1]   # back (top-right) first, front (bottom-left) last
    for (x, y) in pts:
        for dy in range(-r, r + 1):
            t = (dy + r) / (2 * r)
            k = 'w3' if t < .25 else 'w2' if t < .6 else 'w1' if t < .9 else 'w0'
            if (int(x) * 3 + dy * 5) % 11 == 0 and .2 < t < .8: k = 'w1'
            s.put(int(round(x)), int(round(y + dy)), k)
    fx, fy = pts[-1]
    s.ellipse(fx + .5, fy + .5, r * .62, r + .3, 'w4')
    s.ellipse(fx + .5, fy + .5, r * .35, r * .6, 'w3')
    s.put(int(fx), int(fy), 'w2')
    return s

def stump(name, axe=False):
    s = new(name, 32, 28)
    cx, top = 16, 11
    # roots
    for dx, dy, k in ((-9, 0, 'w2'), (-8, 0, 'w2'), (-7, -1, 'w2'), (8, 0, 'w1'), (9, 0, 'w0'), (7, -1, 'w1'),
                      (-3, 1, 'w2'), (-2, 1, 'w2'), (3, 1, 'w1')):
        s.put(cx + dx, 24 + dy, k); s.put(cx + dx, 23 + dy, k)
    cyl(s, cx, top, 8, 4, 9, ['w0', 'w1', 'w2', 'w3'], top='w4')
    s.ellipse(cx + .5, top + 4.5, 5.5, 2.6, 'w3'); s.ellipse(cx + .5, top + 4.5, 3, 1.4, 'w4'); s.put(cx, top + 4, 'w2')
    if axe:
        thick(s, cx + 2, top + 4, cx + 11, top - 6, 'w3', 2)
        s.line(cx + 3, top + 5, cx + 12, top - 5, 'w1')
        s.rect(cx - 1, top + 2, 5, 3, 's1'); s.rect(cx - 1, top + 2, 2, 2, 's2')
    return s

def log_pile():
    s = new('log_pile', 48, 36)
    # stacked log ends seen facing front-left, iso box of logs
    for row, (n, y0) in enumerate(((4, 27), (3, 20), (2, 13))):
        for i in range(n):
            x = 10 + i * 9 + row * 4.5
            y = y0 - i * 0
            # body going back-right
            for t in range(14):
                for dy in range(-4, 5):
                    k = 'w2' if dy < -1 else 'w1' if dy < 3 else 'w0'
                    s.put(int(x + t), int(y - t / 2 + dy), k)
    for row, (n, y0) in enumerate(((4, 27), (3, 20), (2, 13))):
        for i in range(n):
            x = 10 + i * 9 + row * 4.5; y = y0
            s.ellipse(x + .5, y + .5, 4.2, 4.2, 'w4'); s.ellipse(x + .5, y + .5, 2.2, 2.2, 'w3'); s.put(int(x), int(y), 'w2')
    return s

if __name__ == '__main__':
    emit(bush('bush', seed=11))
    emit(bush('bush_large', big=True, seed=17))
    emit(bush('berry_bush_red', ['r1', 'r2']))
    emit(bush('berry_bush_blue', ['b0', 'b1']))
    emit(bush('berry_bush_empty'))
    for k in ('daisy', 'tulip_red', 'tulip_yellow', 'sunflower', 'bluebell', 'poppy', 'wildflowers'):
        emit(flower(f'flower_{k}', k))
    emit(tall_grass())
    emit(mushroom('mushroom_red', 'red'))
    emit(mushroom('mushroom_brown', 'brown'))
    emit(rock('rock_small', 20, 14, [(10, 8, 8, 5)]))
    emit(rock('rock_medium', 32, 24, [(15, 13, 12, 9), (24, 17, 6, 5)]))
    emit(rock('boulder', 48, 40, [(23, 21, 20, 17), (37, 30, 8, 7)]))
    emit(rock('boulder_mossy', 48, 40, [(23, 21, 20, 17), (37, 30, 8, 7)], moss=True))
    emit(rock('rock_cluster', 40, 24, [(12, 14, 9, 7), (27, 11, 9, 8), (33, 19, 5, 4), (20, 20, 4, 3)]))
    emit(log('log_a', 'a'))
    emit(log('log_b', 'b'))
    emit(log_pile())
    emit(stump('stump'))
    emit(stump('stump_axe', axe=True))
    review('nature', scale=3)

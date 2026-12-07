"""Ground tiles: grass, dirt, tilled, tilled_wet, sand, cobble, stone, farmpath, meadow."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tilekit import *  # noqa

# ---------------------------------------------------------------- grass
GRASS = dict(base='gm', dark='gd', light='gl', deep='g1')


def grass_fn(p, seed):
    def f(x, y):
        n = fbm(x, y, seed)
        h = ph(x, y, seed + 2)
        k = p['dark'] if n < .36 else (p['light'] if n > .66 else p['base'])
        if h < .05:
            k = p['dark']
        elif h > .965:
            k = p['light']
        return k
    return f


def tufts(g, p, n, seed, only=None):
    def pat(r):
        if r.random() < .5:
            return [(0, -1, p['light']), (0, 0, p['light']), (1, 0, p['deep'])]
        return [(-1, 0, p['light']), (1, -1, p['light']), (0, 0, p['deep']), (2, 0, p['deep'])]
    g.scatter(n, seed, pat, only)


def grass_tile(seed=11, top_only=False):
    g = Grid()
    g.top(grass_fn(GRASS, seed))
    tufts(g, GRASS, 26, seed + 1)
    if not top_only:
        g.walls(None, None, lip=GRASS['dark'], fn=dirt_wall, seed=seed)
    return g


# ---------------------------------------------------------------- dirt
DIRT = dict(base='w3', light='w4', dark='w2', speck='w4')


def pebbles(g, n, seed, hi='s2', mid='s1', sh='w0'):
    def pat(r):
        if r.random() < .5:
            return [(0, 0, hi), (1, 0, mid), (1, 1, sh), (0, 1, sh)]
        return [(0, 0, mid), (1, 0, sh)]
    g.scatter(n, seed, pat)


def dirt_tile(seed=21):
    p = DIRT
    g = Grid()

    def f(x, y):
        n = fbm(x, y, seed)
        h = ph(x, y, seed + 1)
        k = p['dark'] if n < .35 else (p['light'] if n > .68 else p['base'])
        if h < .07:
            k = p['dark']
        elif h > .96:
            k = p['speck']
        return k
    g.top(f)
    r = random.Random(seed)    # dry cracks
    for _ in range(5):
        x, y = r.randrange(64), r.randrange(32)
        for _ in range(r.randrange(4, 8)):
            g.tput(x, y, 'w1')
            x += r.choice((1, 1, 2)); y += r.choice((-1, 0, 1))
    pebbles(g, 9, seed + 2)
    g.walls(None, None, lip=None, fn=dirt_wall, seed=seed)
    return g


# ---------------------------------------------------------------- tilled soil
def tilled_tile(seed=31, wet=False):
    # 4 furrows per tile running NE-SW; band index along V (period 16), light from top-left
    bands = ['w3', 'w3', 'w2', 'w2', 'w2', 'w2', 'w1', 'w1', 'w0', 'w0', 'w0', 'w0', 'w1', 'w1', 'w2', 'w2']
    if wet:
        bands = ['w2', 'w2', 'w1', 'w1', 'w1', 'w1', 'w0', 'w0', 'TR', 'TR', 'TR', 'TR', 'w0', 'w0', 'w1', 'w1']
    g = Grid()

    def band(x, y):
        U, V = uv(x, y)
        j = 1 if ph(x, y, seed) < .1 else 0
        return (V + j) % 16

    def f(x, y):
        U, V = uv(x, y)
        b = band(x, y)
        k = bands[b]
        if k == 'TR':
            return 'b2' if ph(x, y, seed + 3) < .07 else ('b1' if b == 11 or (b == 10 and ph(x, y, 9) < .3) else 'b0')
        if ph(x, y, seed + 1) < .05:
            k = DARK.get(k, k)
        return k
    g.top(f)
    ridge = ('w2', 'w3') if not wet else ('w1', 'w2')
    g.scatter(10, seed + 2, lambda r: [(0, 0, 'w3' if not wet else 'w2'), (1, 0, 'w1' if not wet else 'w0')],
              only=ridge)
    g.walls(None, None, lip=None, fn=lambda x, d, s: dirt_wall(x, d, s, seed) if not wet else
            (('w0' if s == 'L' else 'ol') if hsh(x, d, 5) > .15 else 'w1'), seed=seed)
    return g


# ---------------------------------------------------------------- sand
SAND = dict(base='y2', dark='y1', shade='w4', peb='w3')


def sand_tile(seed=41):
    p = SAND
    g = Grid()

    def f(x, y):
        U, V = uv(x, y)
        wob = int(per1(U, seed, 8) * 4)
        r = (V + wob) % 10
        n = fbm(x, y, seed)
        k = p['base']
        if r == 0:
            k = p['dark']
        elif r == 1 and n < .5:
            k = p['shade']
        if n < .25 and ph(x, y, seed + 1) < .3:
            k = p['dark']
        if ph(x, y, seed + 2) > .985:
            k = p['peb']
        return k
    g.top(f)
    g.scatter(4, seed + 3, [(0, 0, 'k'), (1, 0, p['shade'])])  # shells
    g.scatter(3, seed + 4, lambda r: [(0, 0, 'g3'), (1, -1, 'g4'), (1, 0, 'g2')])

    def wf(x, d, s):
        h = hsh(x, d, seed)
        if s == 'L':
            return 'w4' if h > .15 else 'y1'
        return 'w3' if h > .15 else 'w2'
    g.walls(None, None, lip=p['dark'], fn=wf, seed=seed, lipdrip=.2)
    return g


# ---------------------------------------------------------------- cobble / stone
def stone_field(g, n, seed, mortar, jit=.85, gapw=1.3, warm=.3, crack=0):
    def f(x, y):
        d1, d2, sid, du, dv = voronoi(x, y, n, seed, jit)
        gap = d2 - d1
        if gap < gapw:
            return mortar(x, y) if callable(mortar) else mortar
        warmstone = hsh(*sid, seed + 9) < warm
        base, hi, sh = ('w3', 'w4', 'w2') if warmstone else ('s1', 's2', 's0')
        # direction from seed: screen rx=(du-dv)/2, ry=(du+dv)/4 ; light from top-left
        rx, ry = (du - dv) / 2, (du + dv) / 4
        lit = -(rx + 2 * ry)
        if gap < gapw + 2.2:
            if lit < -1.5:
                return sh
            if lit > 1.5:
                return hi
        if crack and ph(x, y, seed + 4) < crack:
            return sh
        if d1 < 2.5 and lit > 0:
            return hi
        return base
    g.top(f)


def cobble_tile(seed=51):
    g = Grid()
    stone_field(g, 4, seed, 'w1')
    g.scatter(6, seed + 1, [(0, 0, 'gd')], only=('w1',))

    def wf(x, d, s):
        row = (d - 1) // 3
        if (d - 1) % 3 == 2 or (x + row * 4) % 8 == 0:
            return 's0' if s == 'L' else 'ol'
        return 's1' if s == 'L' else 's0'
    g.walls(None, None, lip=None, fn=wf, seed=seed)
    return g


def stone_tile(seed=61):
    g = Grid()
    stone_field(g, 2, seed, 's0', jit=1.0, gapw=1.1, warm=0.0, crack=.025)
    g.scatter(8, seed + 2, lambda r: [(0, 0, 'y1'), (1, 0, 'y1'), (0, 1, 'y1')], only=('s1',))
    g.scatter(6, seed + 3, [(0, 0, 'gm'), (1, 0, 'gd')], only=('s0',))

    def wf(x, d, s):
        h = hsh(x // 3, d // 2, seed)
        if s == 'L':
            return 's2' if h > .85 else ('s0' if h < .1 else 's1')
        return 's1' if h > .85 else 's0'
    g.walls(None, None, lip=None, fn=wf, seed=seed)
    return g


# ---------------------------------------------------------------- farm path (directional track NE<->SW)
def farmpath_tile(seed=71, axis='v'):
    """axis 'v': track runs NW<->SE edges ; axis 'u': track runs NE<->SW edges"""
    p = GRASS
    g = Grid()
    gf = grass_fn(p, seed)

    def pathd(x, y):
        U, V = uv(x, y)
        if axis == 'u':
            U, V = V, U
        dv = ((V + 32) % 64) - 32
        return abs(dv + (per1(U, seed, 8) - .5) * 5), dv

    def f(x, y):
        d, dv = pathd(x, y)
        if d > 21:
            return gf(x, y)
        if d > 19.5:
            return p['deep']
        h = ph(x, y, seed + 1)
        if abs(dv) < 4:
            return p['dark'] if h < .25 else 'w3'
        if 7 <= abs(dv) <= 11:
            return 'w1' if (abs(dv) >= 10 or h < .15) else 'w2'
        k = 'w3'
        if h > .93:
            k = 'w4'
        elif h < .06:
            k = 'w2'
        return k
    g.top(f)
    g.scatter(6, seed + 2, [(0, 0, 's2'), (1, 0, 's1'), (1, 1, 'w1')], only=('w3',))
    tufts(g, p, 22, seed + 3, only=(p['base'], p['dark'], p['light']))
    g.walls(None, None, lip=None, fn=dirt_wall, seed=seed)
    return g


# ---------------------------------------------------------------- flower meadow
FLOWERS = [('r1', 'y1'), ('y1', 'o1'), ('b1', 'k'), ('k', 'y1')]


def meadow_tile(seed=81):
    p = GRASS
    g = Grid()
    g.top(grass_fn(p, seed))
    tufts(g, p, 20, seed + 1)

    def pat(r):
        pc, cc = r.choice(FLOWERS)
        if r.random() < .45:
            return [(0, -1, pc), (-1, 0, pc), (1, 0, pc), (0, 1, pc), (0, 0, cc), (1, 1, p['deep'])]
        return [(0, 0, pc), (1, 0, pc), (0, 1, p['deep'])]
    g.scatter(22, seed + 3, pat)
    g.walls(None, None, lip=p['dark'], fn=dirt_wall, seed=seed)
    return g


TYPES = {
    'grass': grass_tile, 'dirt': dirt_tile, 'tilled': tilled_tile,
    'tilled_wet': lambda: tilled_tile(seed=33, wet=True),
    'sand': sand_tile, 'cobble': cobble_tile, 'stone': stone_tile,
    'farmpath': farmpath_tile, 'farmpath_ne': lambda: farmpath_tile(seed=73, axis='u'), 'meadow': meadow_tile,
}

if __name__ == '__main__':
    only = sys.argv[1:]
    for t, fn in TYPES.items():
        if only and t not in only:
            continue
        emit(t, fn())

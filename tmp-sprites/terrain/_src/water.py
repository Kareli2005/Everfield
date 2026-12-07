"""Water tiles (6-frame ripple loop), sandy shoreline and grassy pond banks.
Bank/shore tiles define water by an unwrapped distance from a wavy shoreline whose wobble is periodic along
the shore, so banks continue seamlessly into neighbouring bank tiles and into open-water tiles."""
import sys, math
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tilekit import *  # noqa
from ground import grass_tile, sand_tile, GRASS

F = 6
DUR = [140] * F


def frac(a):
    return a - math.floor(a)


def water_px(x, y, t, n=F, seed=5):
    U, V = uv(x, y)
    phase = U / 16 + 1.6 * vn(x, y, 32, seed)
    crest = frac(phase - t / n)
    dash = vn(x, y, 8, seed + 1)
    if crest < .08 and dash > .4:
        return 'b2'
    if crest < .18 and dash > .45:
        return 'b1'
    body = vn(x, y, 16, seed + 2) + .18 * math.sin(2 * math.pi * (V / 32 + t / n))
    if body > .66:
        return 'b1'
    if ph(x, y, seed + 3 + t) < .004:
        return 'k'
    return 'b0'


def water_frames(seed=5, extras=True):
    frames = []
    for t in range(F):
        g = Grid()
        g.top(lambda x, y: water_px(x, y, t, F, seed))
        if extras:   # lily pads
            g.scatter(3, seed + 7, [(-1, -1, 'g3'), (0, -1, 'g3'), (1, -1, 'g3'), (-2, 0, 'g3'), (-1, 0, 'g3'), (0, 0, 'g2'), (2, 0, 'g2'),
                                   (-1, 1, 'g2'), (0, 1, 'g2'), (1, 1, 'g1'), (2, 1, 'g1'), (0, 2, 'b0'), (1, 2, 'b0')])
            g.scatter(1, seed + 8, [(0, -1, 'k'), (0, 0, 'r2')])
        frames.append(g)
    return frames, DUR


def water_walls(g, isw=lambda x: True, land_fn=None):
    def wf(x, d, s):
        if not isw(x):
            return land_fn(x, d, s)
        if s == 'L':
            return 'b1' if d < 3 or hsh(x, d, 4) < .1 else 'b0'
        return 'b0' if d < 3 or hsh(x, d, 4) < .1 else 's0'
    g.walls(None, None, fn=wf, lip=None)


# ------------------------------------------------------------- banks
def shore_dist(kind, seed):
    """returns dist(x,y): >0 water, <0 land, in u/v units (1 per x px, 2 per y px)"""
    def c1(V):
        return 30 + (per1(V, seed, 4) - .5) * 10 + (per1(V, seed + 1, 8) - .5) * 4

    def c2(U):
        return 30 + (per1(U, seed + 2, 4) - .5) * 10 + (per1(U, seed + 3, 8) - .5) * 4

    def d(x, y):
        u, v = lu(x, y)
        U, V = uv(x, y)
        du, dv = u - c1(V), v - c2(U)
        if kind == 'se':
            return du
        if kind == 'sw':
            return dv
        if kind == 'corner':
            return min(du, dv)
        return max(du, dv)   # inner
    return d


def bank_frames(land, kind, style, seed=7):
    """style 'pond' (grass bank, stone rim, reeds) or 'shore' (sand beach with surf foam)."""
    dist = shore_dist(kind, seed)
    wfr, durs = water_frames(seed, extras=False)
    n = len(wfr)
    frames = []
    for t in range(n):
        g = land.copy()
        wg = wfr[t]
        surf = 2 + 2 * math.sin(2 * math.pi * t / n)

        def f(x, y, old):
            d = dist(x, y)
            if style == 'pond':
                if d > 0:
                    if d < 2.5:
                        return 'b1' if t % 2 == 0 or ph(x, y, t) < .5 else 'b2'
                    wk = wg.g[y][x]
                    return 'b2' if wk == 'k' else wk
                if d > -3.5:   # stone rim
                    h = ph(x, y, seed)
                    return 's2' if h < .3 else ('s1' if h < .75 else 's0')
                if d > -5:
                    return 'w1'
                return old
            # shore
            if 0 <= d - surf < 2.5:
                return 'k'
            if d - surf >= 2.5:
                if d - surf < 9:
                    return 'b2' if ph(x, y, seed + t) < .06 else 'b1'
                return wg.g[y][x]
            if d > -5:
                return 'w4' if ph(x, y, seed + 2) < .85 else 'w3'
            return old
        g.mod(f)
        if style == 'pond':
            # reeds / cattails on land just behind the rim (only where land)
            r = random.Random(seed + 40)
            for _ in range(40):
                x, y = r.randrange(64), r.randrange(32)
                if not inside(x, y) or not (-13 < dist(x, y) < -6) or not (-13 < dist(x, y - 3) < -4):
                    continue
                for dy in range(3):
                    g.tput(x, y - dy, GRASS['deep'])
                g.tput(x, y - 3, 'w1'); g.tput(x, y - 4, 'w1')
                g.tput(x + 1, y - 2, GRASS['dark'])
        walls_land = (lambda x, d, s: dirt_wall(x, d, s, seed)) if style == 'pond' else \
            (lambda x, d, s: ('w4' if s == 'L' else 'w3') if hsh(x, d, 2) > .15 else ('y1' if s == 'L' else 'w2'))
        water_walls(g, isw=lambda x: dist(x, BOT[x]) > 0, land_fn=walls_land)
        frames.append(g)
    return frames, durs


def main():
    fr, du = water_frames()
    for g in fr:
        water_walls(g)
    emit('water', fr, du)
    fr, du = water_frames(extras=False)
    for g in fr:
        water_walls(g)
    emit('sea', fr, du)
    sand = sand_tile(seed=43)
    fr, du = bank_frames(sand, 'se', 'shore', seed=9)
    emit('shoreline', fr, du)
    grass = grass_tile(seed=17, top_only=True)
    for kind in ('se', 'sw', 'corner', 'inner'):
        fr, du = bank_frames(grass, kind, 'pond', seed=7)
        emit(f'pond_{kind}', fr, du)


if __name__ == '__main__':
    main()

"""Everfield terrain kit: seamless isometric ground tiles built on tools/gv.py.

Geometry: 64x32 top diamond (centre 32,16) + side walls WALL px thick -> canvas 64x40.
Seamless tiling: every texture is a function of torus coords (U,V) = ((x+2y)%64, (2y-x)%64),
which are invariant under the iso tile lattice (+-32,+16). Decals are stamped with wrapping
so anything crossing a diamond edge re-enters on the opposite edge.
"""
import sys, math, random, os
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools')))
from gv import Sprite, MASTER  # noqa

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, TH, WALL = 64, 32, 7
H = 40


def inside(x, y):
    return abs(x + .5 - 32) / 32 + abs(y + .5 - 16) / 16 <= 1


TOP = [(x, y) for y in range(TH) for x in range(W) if inside(x, y)]
COLS = sorted({x for x, _ in TOP})          # 1..62 (standard 2,6,..,62 diamond rows)
BOT = {x: max(y for (xx, y) in TOP if xx == x) for x in COLS}
TOPY = {x: min(y for (xx, y) in TOP if xx == x) for x in COLS}
OFFS = [(a * 32 - b * 32, a * 16 + b * 16) for a in (-1, 0, 1) for b in (-1, 0, 1)]


def uv(x, y):
    return (x + 2 * y) % 64, (2 * y - x) % 64


def lu(x, y):
    """unwrapped local coords: u 0 (NW edge) .. 64 (SE edge); v 0 (NE edge) .. 64 (SW edge)"""
    return x + 2 * y - 32, 2 * y - x + 32


def hsh(a, b, s=0):
    n = (a * 374761393 + b * 668265263 + s * 982451653 + 1013904223) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def ph(x, y, s=0):
    """per-pixel periodic hash"""
    U, V = uv(x, y)
    return hsh(U, V, s)


def _sm(t):
    return t * t * (3 - 2 * t)


def tnoise(U, V, cell, s=0):
    n = 64 // cell
    i, j = U // cell, V // cell
    fu, fv = _sm((U % cell) / cell), _sm((V % cell) / cell)
    a = hsh(i % n, j % n, s); b = hsh((i + 1) % n, j % n, s)
    c = hsh(i % n, (j + 1) % n, s); d = hsh((i + 1) % n, (j + 1) % n, s)
    return (a + (b - a) * fu) + ((c + (d - c) * fu) - (a + (b - a) * fu)) * fv


def vn(x, y, cell=16, s=0):
    U, V = uv(x, y)
    return tnoise(U, V, cell, s)


def fbm(x, y, s=0):
    return vn(x, y, 32, s) * .5 + vn(x, y, 16, s + 7) * .3 + vn(x, y, 8, s + 13) * .2


def per1(t, s=0, cells=4):
    """1-D periodic smooth noise of t (period 64)"""
    cell = 64 / cells
    i = int(t // cell); f = _sm((t % cell) / cell)
    a, b = hsh(i % cells, 7, s), hsh((i + 1) % cells, 7, s)
    return a + (b - a) * f


def voronoi(x, y, n, s=0, jit=.8):
    """Euclidean voronoi on the (U,V) torus (== iso-circles on screen).
    returns (d1, d2, seed_id, dU, dV) where dU,dV is pixel-minus-seed."""
    U, V = uv(x, y)
    cell = 64 / n
    best = [(1e9, None, 0, 0), (1e9, None, 0, 0)]
    for i in range(n):
        for j in range(n):
            su = (i + .5 + (hsh(i, j, s) - .5) * jit) * cell
            sv = (j + .5 + (hsh(i, j, s + 1) - .5) * jit) * cell
            for ou in (-64, 0, 64):
                for ov in (-64, 0, 64):
                    du, dv = U - (su + ou), V - (sv + ov)
                    d = math.sqrt(du * du + dv * dv)
                    if d < best[0][0]:
                        best = [(d, (i, j), du, dv), best[0]]
                    elif d < best[1][0]:
                        best[1] = (d, (i, j), du, dv)
    return best[0][0], best[1][0], best[0][1], best[0][2], best[0][3]


class Grid:
    def __init__(self, h=H):
        self.h = h
        self.g = [[None] * W for _ in range(h)]

    def top(self, fn):
        for x, y in TOP:
            self.g[y][x] = fn(x, y)

    def mod(self, fn):
        """fn(x,y,old)->new over top face"""
        for x, y in TOP:
            self.g[y][x] = fn(x, y, self.g[y][x])

    def tput(self, x, y, k):
        for ox, oy in OFFS:
            X, Y = x + ox, y + oy
            if 0 <= X < W and 0 <= Y < TH and inside(X, Y):
                self.g[Y][X] = k

    def tget(self, x, y):
        for ox, oy in OFFS:
            X, Y = x + ox, y + oy
            if 0 <= X < W and 0 <= Y < TH and inside(X, Y):
                return self.g[Y][X]

    def stamp(self, x, y, pat, only=None):
        for dx, dy, k in pat:
            if only is None or self.tget(x + dx, y + dy) in only:
                self.tput(x + dx, y + dy, k)

    def scatter(self, n, seed, pat, only=None):
        r = random.Random(seed)
        for _ in range(n):
            x, y = r.randrange(64), r.randrange(32)
            p = pat(r) if callable(pat) else pat
            self.stamp(x, y, p, only)

    def walls(self, left, right, lip=None, depth=WALL, fn=None, ol='ol', lipdrip=.45, seed=0):
        """side walls under the diamond. fn(x,d,side)->key overrides left/right."""
        for x in COLS:
            yb = BOT[x]
            side = 'L' if x < 32 else 'R'
            for d in range(1, depth + 1):
                y = yb + d
                if y >= self.h:
                    break
                if d == depth:
                    k = ol
                elif lip and (d == 1 or (d == 2 and hsh(x, 3, seed) < lipdrip)):
                    k = lip(x) if callable(lip) else lip
                elif fn:
                    k = fn(x, d, side)
                else:
                    k = left if side == 'L' else right
                self.g[y][x] = k

    def copy(self):
        c = Grid(self.h); c.g = [r[:] for r in self.g]; return c


def dirt_wall(x, d, side, seed=0):
    h = hsh(x, d, seed + 99)
    if side == 'L':
        return 'w2' if h < .12 else ('w0' if h > .93 else 'w1')
    return 'w1' if h < .12 else 'w0'


def emit(name, grids, durations=None, folder=OUT):
    if isinstance(grids, Grid):
        grids = [grids]
    h = grids[0].h
    s = Sprite(name, W, h, frames=len(grids), durations=durations)
    for i, gr in enumerate(grids):
        s.frame(i)
        for y in range(h):
            for x in range(W):
                k = gr.g[y][x]
                if k:
                    s.put(x, y, k)
    s.save(folder)
    used = {v for fr in s.frames for r in fr for v in r if v}
    print(f"{name}: {len(grids)}f {len(used)} colors {s.keys[1:]}")
    return s


# ---------- generic overlays ----------
DARK = {'gl': 'gm', 'gm': 'gd', 'gd': 'g1', 'g3': 'g2', 'g4': 'g3', 'g2': 'g1', 'g1': 'g0',
        'w4': 'w3', 'w3': 'w2', 'w2': 'w1', 'w1': 'w0', 'w0': 'ol', 's2': 's1', 's1': 's0',
        'y2': 'y1', 'y1': 'y0', 'y0': 'w2', 'k': 's2', 'o1': 'r1', 'r2': 'r1'}

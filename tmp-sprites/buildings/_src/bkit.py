"""Everfield BUILDINGS kit.
Buildings are drawn ONCE in abstract *roles* (R0..R2 roof, W0..W2 wall, G0..G2 glass, F0..F2 foliage, ...)
on an isometric 2:1 world grid, then rendered through a role->MASTER-key palette mapping.
Shared toolkit tools/gv.py does the indexed export.

World units: u -> screen (+2,+1), v -> screen (-2,+1), z -> screen (0,-1).  One 64x32 tile = 16 units.
Visible wall faces: 'L' = plane v=const (faces down-left, lit), 'R' = plane u=const (faces down-right, shade).
"""
import sys, math
import os
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools')))
from gv import Sprite, MASTER, noise

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = 16  # units per tile

BASE_ROLES = {'ol': 'ol', 'T0': 'w1', 'T1': 'w1', 'D0': 'w1', 'D1': 'w2', 'D2': 'w3', 'S0': 's0', 'S1': 's1', 'S2': 's2',
              'M0': 's0', 'M1': 's1', 'M2': 's2', 'Rc': 's1',
              'SM1': 'k', 'SM0': 's2', 'SMO': 's1', 'G0': 'b0', 'G1': 'b1', 'G2': 'b2',
              'GLOW0': 'r1', 'GLOW1': 'o1', 'GLOW2': 'y1', 'GLOW3': 'y2',
              'WA0': 'b0', 'WA1': 'b1', 'WA2': 'b2', 'F0': 'g0', 'F1': 'g1', 'F2': 'g3', 'FL': 'y1', 'FL2': 'r1',
              'PR1': 'r1', 'PR2': 'y1', 'GR': 'g2', 'GR2': 'g3'}
NO_OUTLINE = {'SM0', 'SM1', 'SMO'}


class B:
    """role canvas"""
    def __init__(self, w, h, N, frames=1):
        self.w, self.h, self.N = w, h, N
        self.cx, self.by = w / 2, h - 1
        self.F = [[[None] * w for _ in range(h)] for _ in range(frames)]
        self.f = 0

    def frame(self, i): self.f = i; return self

    # ---- projection ----
    def P(self, u, v, z=0):
        return (self.cx + 2 * (u - v), self.by - 2 * self.N + (u + v) - z)

    # ---- raster ----
    def put(self, x, y, r):
        if 0 <= x < self.w and 0 <= y < self.h: self.F[self.f][y][x] = r

    def get(self, x, y):
        return self.F[self.f][y][x] if 0 <= x < self.w and 0 <= y < self.h else None

    def fill(self, pts, r, fn=None):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        n = len(pts)
        for y in range(max(0, int(math.floor(min(ys)))), min(self.h, int(math.ceil(max(ys))) + 1)):
            py = y + .5
            xi = []
            for i in range(n):
                (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
                if (y0 <= py < y1) or (y1 <= py < y0):
                    xi.append(x0 + (py - y0) * (x1 - x0) / (y1 - y0))
            xi.sort()
            for a, b in zip(xi[0::2], xi[1::2]):
                for x in range(int(math.ceil(a - .5)), int(math.ceil(b - .5))):
                    self.put(x, y, fn(x, y) if fn else r)

    def poly(self, wpts, r, fn=None):
        self.fill([self.P(*p) for p in wpts], r, fn)

    def spix(self, X, Y):
        return int(math.floor(X - .5 + 1e-6)), int(math.floor(Y - .5 + 1e-6))

    def sline(self, X0, Y0, X1, Y1, r):
        x0, y0 = self.spix(X0, Y0); x1, y1 = self.spix(X1, Y1)
        dx, dy = abs(x1 - x0), -abs(y1 - y0); sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1; e = dx + dy
        while True:
            self.put(x0, y0, r)
            if x0 == x1 and y0 == y1: break
            e2 = 2 * e
            if e2 >= dy: e += dy; x0 += sx
            if e2 <= dx: e += dx; y0 += sy

    def line(self, a, b, r):
        self.sline(*self.P(*a), *self.P(*b), r)

    def ellipse(self, X, Y, rx, ry, r, fn=None):
        for y in range(int(Y - ry) - 1, int(Y + ry) + 2):
            for x in range(int(X - rx) - 1, int(X + rx) + 2):
                if ((x + .5 - X) / rx) ** 2 + ((y + .5 - Y) / ry) ** 2 <= 1:
                    self.put(x, y, fn(x, y) if fn else r)

    # ---- iso primitives ----
    def box(self, u0, v0, z0, du, dv, dz, top, left, right, edge=None, topedge=None):
        u1, v1, z1 = u0 + du, v0 + dv, z0 + dz
        if dz > 0:
            self.poly([(u0, v1, z0), (u1, v1, z0), (u1, v1, z1), (u0, v1, z1)], left)
            self.poly([(u1, v0, z0), (u1, v1, z0), (u1, v1, z1), (u1, v0, z1)], right)
        if top: self.poly([(u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)], top)
        if edge and dz > 1:
            X, Y = self.P(u1, v1, z0); x, _ = self.spix(X, Y)
            for y in range(int(Y - dz), int(Y)): self.put(x, y, edge)
        if topedge:
            self.line((u0, v1, z1), (u1, v1, z1), topedge)
            self.line((u1, v1, z1), (u1, v0, z1), topedge)

    def face(self, side, plane, a0, a1, z0, z1, r, fn=None):
        if side == 'L':
            self.poly([(a0, plane, z0), (a1, plane, z0), (a1, plane, z1), (a0, plane, z1)], r, fn)
        else:
            self.poly([(plane, a0, z0), (plane, a1, z0), (plane, a1, z1), (plane, a0, z1)], r, fn)

    def fline(self, side, plane, a0, z0, a1, z1, r):
        if side == 'L': self.line((a0, plane, z0), (a1, plane, z1), r)
        else: self.line((plane, a0, z0), (plane, a1, z1), r)

    def window(self, side, plane, ac, zb, wa=3, hz=8, frame='T1', cross=True, shutters=None):
        a0, a1 = ac - wa / 2, ac + wa / 2
        self.face(side, plane, a0 - .5, a1 + .5, zb - 1, zb + hz + 1, frame)
        self.face(side, plane, a0, a1, zb, zb + hz, 'G0')
        # upper-left highlight pane (left side of the window on screen)
        if side == 'L': self.face(side, plane, a0, ac, zb + hz // 2, zb + hz, 'G1')
        else: self.face(side, plane, ac, a1, zb + hz // 2, zb + hz, 'G1')
        if cross:
            self.fline(side, plane, ac, zb, ac, zb + hz - 1, frame)
            self.fline(side, plane, a0, zb + hz // 2, a1 - .5, zb + hz // 2, frame)
        self.face(side, plane, a0 - 1, a1 + 1, zb - 2, zb - 1, frame)  # sill
        if shutters:
            self.face(side, plane, a0 - 1.5, a0 - .5, zb, zb + hz, shutters)
            self.face(side, plane, a1 + .5, a1 + 1.5, zb, zb + hz, shutters)

    def door(self, side, plane, ac, zb, wa=4, hz=13, wood='D1', dark='D0', frame='T0', arch=False):
        a0, a1 = ac - wa / 2, ac + wa / 2
        self.face(side, plane, a0 - .5, a1 + .5, zb, zb + hz + 1, frame)
        self.face(side, plane, a0, a1, zb, zb + hz, wood)
        a = a0 + 1
        while a < a1 - .1:
            self.fline(side, plane, a, zb, a, zb + hz - 1, dark); a += 1
        kx = a1 - .5 if side == 'L' else a0 + .5
        self.fline(side, plane, kx, zb + hz // 2, kx, zb + hz // 2, 'k' if wood != 'k' else 'ol')

    def siding(self, side, plane, a0, a1, z0, z1, r, sp=3):
        z = z0 + sp
        while z < z1:
            self.fline(side, plane, a0, z, a1 - .5, z, r); z += sp

    def patch(self, u0, v0, du, dv, r, fn=None, z=0):
        self.poly([(u0, v0, z), (u0 + du, v0, z), (u0 + du, v0 + dv, z), (u0, v0 + dv, z)], r, fn)

    def post_(self, u, v, z0, h, roles=('D2', 'D1', 'D0'), s=1):
        self.box(u, v, z0, s, s, h, roles[0], roles[1], roles[2])

    def flowerbox(self, side, plane, ac, zb, wa=4):
        a0, a1 = ac - wa / 2 - 1, ac + wa / 2 + 1
        self.face(side, plane, a0, a1, zb - 5, zb - 2, 'D1')
        for i in range(int((a1 - a0) * 2)):
            a = a0 + i / 2 + .25
            hgt = 2 + (i % 2)
            self.fline(side, plane, a, zb - 2, a, zb - 2 + hgt, 'F1')
            if i % 2 == 0: self.fline(side, plane, a, zb - 2 + hgt, a, zb - 2 + hgt, 'FL')
            else: self.fline(side, plane, a, zb - 1, a, zb - 1, 'F2')

    def tex(self, kind, base, roles, axis='u', sp=3):
        """roof texture fn: courses parallel to the eave (axis) + seams."""
        r0, r1, r2 = roles
        alt = {r2: r1, r1: r0, r0: r1}[base]
        if not kind: return None
        def fn(x, y):
            c = (y - x / 2) if axis == 'u' else (y + x / 2)
            ci = math.floor(c / sp); ph = c - ci * sp
            if kind == 'tile':
                if ph < 1: return alt
                if (x + 3 * ci) % 6 == 0: return alt
            elif kind == 'thatch':
                if ph < 1 and noise(x, ci, 21) < .7: return alt
                if noise(x, 0, 22) < .12 and noise(x, ci, 23) < .5: return alt
            elif kind == 'plank':
                if ((x // 2) * 2 + int(ci)) % 7 == 0: return alt
                if ph < 1 and noise(int(ci), x // 6, 24) < .3: return alt
            elif kind == 'shingle':
                if ph < 1: return alt
                if (x + 2 * ci) % 4 == 0 and ph < 2: return alt
            elif kind == 'metal':
                if x % 4 == 0: return alt
            return base
        return fn

    def gable(self, u0, v0, zb, du, dv, rise, axis='u', o=2, hook=None, end='W1', roles=('R0', 'R1', 'R2'), ridge='R0', fascia='D0', both_ends=False, kind='tile', sp=3):
        """gable roof over rectangle; walls must already be drawn. o = overhang (units)."""
        u1, v1 = u0 + du, v0 + dv
        r0, r1, r2 = roles
        tx = lambda base: self.tex(kind, base, roles, axis, sp)
        zt = zb + rise
        if axis == 'u':
            vm = (v0 + v1) / 2
            # back plane (faces -v)
            self.poly([(u0 - o, v0 - o, zb - o * rise / (dv / 2)), (u1 + o, v0 - o, zb - o * rise / (dv / 2)), (u1 + o, vm, zt), (u0 - o, vm, zt)], r1, tx(r1))
            # gable end at u1 (faces +u)
            self.poly([(u1, v0, zb), (u1, v1, zb), (u1, vm, zt)], end)
            if hook: hook()
            # front plane (faces +v)
            zl = zb - o * rise / (dv / 2)
            self.poly([(u0 - o, vm, zt), (u1 + o, vm, zt), (u1 + o, v1 + o, zl), (u0 - o, v1 + o, zl)], r2, tx(r2))
            # fascia board on gable end & ridge
            self.line((u1 + o, v1 + o, zl), (u1 + o, vm, zt), fascia)
            self.line((u1 + o, vm, zt), (u1 + o, v0 - o, zl), fascia)
            self.line((u0 - o, vm, zt), (u1 + o, vm, zt), ridge)
            self.line((u0 - o, v1 + o, zl), (u1 + o, v1 + o, zl), r0)
        else:
            um = (u0 + u1) / 2
            zl = zb - o * rise / (du / 2)
            # back plane (faces -u)
            self.poly([(u0 - o, v0 - o, zl), (um, v0 - o, zt), (um, v1 + o, zt), (u0 - o, v1 + o, zl)], r2, tx(r2))
            # gable end at v1 (faces +v)
            self.poly([(u0, v1, zb), (u1, v1, zb), (um, v1, zt)], end)
            if hook: hook()
            # front plane (faces +u)
            self.poly([(um, v0 - o, zt), (u1 + o, v0 - o, zl), (u1 + o, v1 + o, zl), (um, v1 + o, zt)], r0, tx(r0))
            self.line((u0 - o, v1 + o, zl), (um, v1 + o, zt), fascia)
            self.line((um, v1 + o, zt), (u1 + o, v1 + o, zl), fascia)
            self.line((um, v0 - o, zt), (um, v1 + o, zt), ridge)
            self.line((u1 + o, v0 - o, zl), (u1 + o, v1 + o, zl), r1)

    def hip(self, u0, v0, zb, du, dv, rise, o=2, roles=('R0', 'R1', 'R2'), ridge='R0', kind='tile', sp=3):
        """hip roof, ridge along the longer axis (pyramid if square)."""
        u0 -= o; v0 -= o; du += 2 * o; dv += 2 * o; zb -= o * rise / (min(du, dv) / 2)
        u1, v1 = u0 + du, v0 + dv
        r0, r1, r2 = roles
        tu = lambda bs: self.tex(kind, bs, roles, 'u', sp); tv = lambda bs: self.tex(kind, bs, roles, 'v', sp)
        zt = zb + rise
        c00, c10, c11, c01 = (u0, v0, zb), (u1, v0, zb), (u1, v1, zb), (u0, v1, zb)
        if du >= dv:
            A = (u0 + dv / 2, v0 + dv / 2, zt); Bq = (u1 - dv / 2, v0 + dv / 2, zt)
            self.poly([c00, c10, Bq, A], r1, tu(r1)); self.poly([c00, c01, A], r2, tv(r2))
            self.poly([c01, c11, Bq, A], r1, tu(r1)); self.poly([c10, c11, Bq], r0, tv(r0))
        else:
            A = (u0 + du / 2, v0 + du / 2, zt); Bq = (u0 + du / 2, v1 - du / 2, zt)
            self.poly([c00, c10, A], r1, tu(r1)); self.poly([c00, c01, Bq, A], r2, tv(r2))
            self.poly([c01, c11, Bq], r1, tu(r1)); self.poly([c10, c11, Bq, A], r0, tv(r0))
        self.line(A, Bq, ridge)
        self.line(Bq, c11, ridge)
        self.line(c01, c11, r0); self.line(c11, c10, r0)

    def pyramid(self, uc, vc, zb, half, rise, roles=('R0', 'R1', 'R2'), ridge='R0'):
        A = (uc, vc, zb + rise)
        c = [(uc - half, vc - half, zb), (uc + half, vc - half, zb), (uc + half, vc + half, zb), (uc - half, vc + half, zb)]
        self.poly([c[0], c[1], A], roles[1]); self.poly([c[3], c[0], A], roles[2])
        self.poly([c[3], c[2], A], roles[2]); self.poly([c[1], c[2], A], roles[0])
        self.line(A, c[2], roles[1])
        self.line(c[3], c[2], ridge); self.line(c[2], c[1], ridge)

    def chimney(self, u, v, zb, h, s=3, roles=('S0', 'S1', 'S2'), cap='Rc'):
        self.box(u, v, zb, s, s, h, roles[2], roles[1], roles[0])
        self.box(u - .5, v - .5, zb + h, s + 1, s + 1, 2, cap, roles[1], roles[0])
        X, Y = self.P(u + s / 2, v + s / 2, zb + h + 2)
        self.ellipse(X, Y, 1.8, 1.0, 'ol')
        return X, Y

    # ---- round things (screen space) ----
    @staticmethod
    def band(t, roles, cuts=(-.35, .3)):
        l, m, d = roles
        return l if t < cuts[0] else (m if t < cuts[1] else d)

    def cyl(self, X, Yb, rx, hgt, roles, top=None, cuts=(-.35, .3)):
        ry = rx / 2
        for x in range(int(math.floor(X - rx)), int(math.ceil(X + rx))):
            t = (x + .5 - X) / rx
            if abs(t) > 1: continue
            yo = ry * math.sqrt(1 - t * t)
            for y in range(int(round(Yb - hgt - yo)), int(round(Yb + yo))):
                self.put(x, y, self.band(t, roles, cuts))
        if top: self.ellipse(X, Yb - hgt, rx, ry, top)

    def cone(self, X, Yb, rx, hgt, roles, cuts=(-.35, .3)):
        ry = rx / 2
        for x in range(int(math.floor(X - rx)), int(math.ceil(X + rx))):
            t = (x + .5 - X) / rx
            if abs(t) > 1: continue
            ytop = Yb - hgt * (1 - abs(t))
            yo = ry * math.sqrt(1 - t * t)
            for y in range(int(round(ytop)), int(round(Yb + yo))):
                self.put(x, y, self.band(t, roles, cuts))

    def dome(self, X, Yb, rx, hgt, roles, cuts=(-.35, .3)):
        ry = rx / 2
        for x in range(int(math.floor(X - rx)), int(math.ceil(X + rx))):
            t = (x + .5 - X) / rx
            if abs(t) > 1: continue
            s = math.sqrt(1 - t * t)
            for y in range(int(round(Yb - hgt * s)), int(round(Yb + ry * s))):
                self.put(x, y, self.band(t, roles, cuts))

    def smoke(self, X, Y, f, n, rise=26, drift=6, puffs=4, big=3.6):
        for k in range(puffs):
            p = ((f / n) + k / puffs) % 1.0
            x = X + drift * p + math.sin(p * 6.283) * 1.2
            y = Y - 2 - p * rise
            r = 1.8 + p * big
            dense = p < 0.78
            def fn(px, py, x=x, y=y, r=r, dense=dense):
                lit = (px + .5 - x) + (py + .5 - y) < -r * .3
                if not dense and (px + py) % 2: return self.get(px, py)
                return 'SM1' if lit else 'SM0'
            self.ellipse(x, y, r, r * .8, None, fn)

    def bush(self, u, v, z=0, r=3.0, seed=0):
        X, Y = self.P(u, v, z)
        def fn(x, y):
            t = (x + .5 - X) / (2 * r) + (y + .5 - (Y - r)) / r
            n = noise(x, y, seed)
            if t < -.5 or (t < 0 and n < .3): return 'F2'
            if t > .6 or (t > .3 and n < .3): return 'F0'
            return 'F1'
        self.ellipse(X, Y - r * .9, r * 1.35 + .5, r * 1.05, None, fn)

    def tuft(self, u, v, z=0):
        X, Y = self.P(u, v, z); x, y = self.spix(X, Y)
        for dx, hgt in ((-2, 2), (-1, 3), (0, 4), (1, 3), (2, 2)):
            for k in range(hgt): self.put(x + dx, y - k, 'GR2' if k == hgt - 1 else 'GR')


# ---------------- variant rendering ----------------

def post(g, w, h):
    # outline (smoke gets a soft s1 rim instead)
    out = [r[:] for r in g]
    for y in range(h):
        for x in range(w):
            if g[y][x] is not None: continue
            hit = None
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and g[ny][nx] is not None:
                    if g[ny][nx] in NO_OUTLINE: hit = hit or 'SMO'
                    else: hit = 'ol'
            if hit: out[y][x] = hit
    return out


def rgb(k): return tuple(int(MASTER[k][i:i + 2], 16) for i in (1, 3, 5))


def render(name, draw, w, h, N, frames=1, durations=None, pal=None, log=None, autocrop=True):
    b = B(w, h, N, frames)
    for f in range(frames):
        b.frame(f)
        draw(b, f)
    m = dict(BASE_ROLES); m.update(pal or {})
    top = min((y for fr in b.F for y, row in enumerate(fr) if any(r is not None for r in row)), default=0)
    crop = max(0, (top - 3) // 4 * 4) if autocrop else 0
    grids = [post(b.F[f], w, h)[crop:] for f in range(frames)]
    h = h - crop
    def key(r):
        k = m.get(r, r)
        if k not in MASTER: raise KeyError(f'{name}: role {r!r} unmapped')
        return k
    cnt = {}
    for gr in grids:
        for row in gr:
            for r in row:
                if r is not None:
                    k = key(r); cnt[k] = cnt.get(k, 0) + 1
    remap = {}
    while len(cnt) > 16:
        victim = min((k for k in cnt if k != 'ol'), key=lambda k: cnt[k])
        c = rgb(victim)
        tgt = min((k for k in cnt if k != victim), key=lambda k: sum((a - b_) ** 2 for a, b_ in zip(rgb(k), c)))
        cnt[tgt] += cnt.pop(victim); remap[victim] = tgt
        for a, bb in list(remap.items()):
            if bb == victim: remap[a] = tgt
    if remap and log is not None: log.append(f'{name}: merged {remap}')
    s = Sprite(name, w, h, frames=frames, palette=sorted(cnt, key=lambda k: list(MASTER).index(k)), durations=durations)
    for f, gr in enumerate(grids):
        s.frame(f)
        for y in range(h):
            for x in range(w):
                r = gr[y][x]
                if r is not None:
                    k = key(r); s.put(x, y, remap.get(k, k))
    s.footprint = N
    s.save(OUT)
    return s, len(cnt)


def build(spec, log):
    """spec: dict(name, draw, w, h, N, frames, durations, pal)"""
    render(spec['name'], spec['draw'], w=spec['w'], h=spec['h'], N=spec['N'], frames=spec.get('frames', 1),
           durations=spec.get('durations'), pal=spec['pal'], log=log)


def run(specs, only=None):
    log = []
    for sp in specs:
        if only and sp['name'] not in only: continue
        build(sp, log)
        print('built', sp['name'])
    for l in log: print('  NOTE', l)

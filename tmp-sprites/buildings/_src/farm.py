"""Everfield buildings: farm — barn, silo, windmill (animated), chicken coop, pig sty, stable, greenhouse, beehives (animated), compost bin."""
import os
import sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bkit import *


def stone_fn(base, mortar, rh=3, step=4, per=7):
    def fn(x, y):
        row = y // rh
        return mortar if (y % rh == 0 or (x + row * step) % per == 0) else base
    return fn


def gambrel_v(b, u0, v0, zb, du, dv, r1, r2, o=1.5, end='W1', kind='shingle'):
    """gambrel (barn) roof, ridge along v, gable end facing +v."""
    u1, v1 = u0 + du, v0 + dv
    um = (u0 + u1) / 2
    k = du * .18                      # knee inset
    zk, zt = zb + r1, zb + r1 + r2
    roles = ('R0', 'R1', 'R2')
    tv = lambda bs: b.tex(kind, bs, roles, 'v')
    # back (faces -u): lower + upper
    b.poly([(u0 - o, v0 - o, zb - o), (u0 + k, v0 - o, zk), (u0 + k, v1 + o, zk), (u0 - o, v1 + o, zb - o)], 'R2', tv('R2'))
    b.poly([(u0 + k, v0 - o, zk), (um, v0 - o, zt), (um, v1 + o, zt), (u0 + k, v1 + o, zk)], 'R1', tv('R1'))
    # gable end
    b.poly([(u0, v1, zb), (u1, v1, zb), (u1 - k, v1, zk), (um, v1, zt), (u0 + k, v1, zk)], end)
    # front (faces +u)
    b.poly([(um, v0 - o, zt), (u1 - k, v0 - o, zk), (u1 - k, v1 + o, zk), (um, v1 + o, zt)], 'R1', tv('R1'))
    b.poly([(u1 - k, v0 - o, zk), (u1 + o, v0 - o, zb - o), (u1 + o, v1 + o, zb - o), (u1 - k, v1 + o, zk)], 'R0', tv('R0'))
    for a, c in (((u0 - o, zb - o), (u0 + k, zk)), ((u0 + k, zk), (um, zt)), ((um, zt), (u1 - k, zk)), ((u1 - k, zk), (u1 + o, zb - o))):
        b.line((a[0], v1 + o, a[1]), (c[0], v1 + o, c[1]), 'T1')
    b.line((um, v0 - o, zt), (um, v1 + o, zt), 'R0')
    b.line((u1 - k, v0 - o, zk), (u1 - k, v1 + o, zk), 'R0')
    return um, zt


# ---------------------------------------------------------------- barn (3x3)
def barn(b, f):
    u0, v0, du, dv, H = 10, 6, 28, 34, 26
    u1, v1 = u0 + du, v0 + dv
    b.box(u0, v0, 0, du, dv, H, None, 'W2', 'W0', edge='W1')
    for a in range(int(u0) + 2, int(u1), 2): b.fline('L', v1, a, 0, a, H - 1, 'W1')
    for a in range(int(v0) + 2, int(v1), 2): b.fline('R', u1, a, 0, a, H - 1, 'T0')
    for a in (u0 + .5, u1 - .5): b.fline('L', v1, a, 0, a, H - 1, 'T1')
    b.fline('L', v1, u0, H - 1, u1, H - 1, 'T1'); b.fline('R', u1, v0, H - 1, v1, H - 1, 'T1')
    # big doors with X bracing
    da, db = u0 + 7, u1 - 7
    b.face('L', v1, da, db, 0, 19, 'W2')
    b.face('L', v1, da - .5, db + .5, 18.5, 19.5, 'T1')
    for (a0, a1) in ((da, (da + db) / 2), ((da + db) / 2, db)):
        for e in ((a0, 0, a0, 18), (a1 - .5, 0, a1 - .5, 18), (a0, 0, a1 - .5, 18), (a0, 18, a1 - .5, 0)):
            b.fline('L', v1, e[0], e[1], e[2], e[3], 'T1')
    # side windows + small door
    for a in (v0 + 8, v0 + 20): b.window('R', u1, a, 10, wa=4, hz=6, frame='T1')
    b.door('R', u1, v0 + 28, 0, wa=4, hz=12, frame='T1', wood='W2', dark='W1')
    um, zt = gambrel_v(b, u0, v0, H, du, dv, 10, 9, o=1.5, end='W1')
    # hay loft door
    b.face('L', v1, um - 3.5, um + 3.5, H + 1, H + 10, 'T1'); b.face('L', v1, um - 3, um + 3, H + 1.5, H + 9.5, 'ol')
    b.patch(um - 3, v1, 6, 1, 'HAY', lambda x, y: 'HAY2' if noise(x, y, 51) < .4 else 'HAY', z=H + 1.5)
    b.face('L', v1, um - 3, um + 3, H + 1.5, H + 5, 'HAY', lambda x, y: 'HAY2' if noise(x, y, 52) < .4 else 'HAY')
    # cupola on the ridge
    b.box(um - 2, v0 + 15, zt - 2, 4, 4, 6, None, 'T1', 'W1'); b.face('L', v0 + 19, um - 1, um + 1, zt, zt + 3, 'ol')
    b.pyramid(um, v0 + 17, zt + 4, 3, 5)
    X, Y = b.P(um, v0 + 17, zt + 9); b.sline(X, Y, X, Y - 4, 'M0')
    # hay bales
    for (hu, hv) in ((u1 + 2, v1 - 6), (u1 + 2, v1 - 2)):
        b.box(hu, hv, 0, 5, 3.5, 4, 'HAY2', 'HAY', 'HAY0')
    b.box(u1 + 2.5, v1 - 4.5, 4, 5, 3.5, 4, 'HAY2', 'HAY', 'HAY0')
    b.tuft(u0 + 3, v1 + 3); b.tuft(u0 + 24, v1 + 4)


BARN_PAL = {'R0': 's0', 'R1': 's1', 'R2': 's2', 'W2': 'r1', 'W1': 'r0', 'W0': 'r0', 'T0': 'w0', 'T1': 'k',
            'HAY': 'y1', 'HAY2': 'y2', 'HAY0': 'y0', 'M0': 's0', 'G0': 's0', 'G1': 'b1', 'G2': 'b1'}


# ---------------------------------------------------------------- silo (2x2)
def silo(b, f):
    X, Y = b.P(16, 16, 0)
    rx, H = 22, 78
    b.cyl(X, Y, rx, 4, ('S1', 'S1', 'S0'))
    b.cyl(X, Y - 4, rx - 2, H, ('W2', 'W1', 'W0'), cuts=(-.4, .25))
    # hoops
    for z in range(12, H, 12):
        for x in range(int(X - rx + 2), int(X + rx - 2)):
            t = (x + .5 - X) / (rx - 2)
            if abs(t) < 1:
                yy = int(round(Y - 4 - z + (rx - 2) / 2 * math.sqrt(1 - t * t)))
                b.put(x, yy, 'M1' if t < .25 else 'M0')
    # brick courses
    for y in range(int(Y - H), int(Y)):
        for x in range(int(X - rx + 2), int(X + rx - 2)):
            pass
    # dome
    b.dome(X, Y - 4 - H, rx - 2, 15, ('R2', 'R1', 'R0'), cuts=(-.35, .3))
    for x in range(int(X - rx + 3), int(X + rx - 2)):
        t = (x + .5 - X) / (rx - 2)
        if abs(t) < 1 and int(x - X) % 5 == 0:
            for y in range(int(Y - 4 - H - 15 * math.sqrt(1 - t * t)) + 1, int(Y - 4 - H + (rx - 2) / 2 * math.sqrt(1 - t * t))):
                if b.get(x, y) and b.get(x, y)[0] == 'R': b.put(x, y, 'R0' if t > .3 else 'R1')
    b.ellipse(X - 4, Y - H - 17, 2.5, 1.5, 'M1')
    # ladder along the left-front
    lx = int(X - 9)
    for y in range(int(Y - H - 2), int(Y + 6)):
        b.put(lx, y, 'M0'); b.put(lx + 4, y, 'M0')
        if y % 4 == 0:
            for x in range(lx + 1, lx + 4): b.put(x, y, 'M1')
    # chute + door
    b.face('L', 28, 12, 15, 0, 10, 'T0') if False else None
    b.tuft(4, 22); b.tuft(24, 30)


SILO_PAL = {'W2': 'r2', 'W1': 'r1', 'W0': 'r0', 'S0': 's0', 'S1': 's1', 'R2': 'k', 'R1': 's2', 'R0': 's1', 'M1': 's2', 'M0': 's0', 'T0': 'w1'}


# ---------------------------------------------------------------- windmill (2x2) 6-frame blades
def windmill(b, f):
    X, Y = b.P(16, 16, 0)
    H = 70
    rb, rt = 22, 13
    # tapered tower: per-row ellipse slices
    for x in range(int(X - rb), int(X + rb) + 1):
        pass
    for z in range(0, H):
        r = rb + (rt - rb) * z / H
        for x in range(int(math.floor(X - r)), int(math.ceil(X + r))):
            t = (x + .5 - X) / r
            if abs(t) > 1: continue
            yo = r / 2 * math.sqrt(1 - t * t)
            y = int(round(Y - z + yo)) - 1
            role = 'W2' if t < -.3 else ('W1' if t < .35 else 'W0')
            if z in (24, 46): role = {'W2': 'W1', 'W1': 'W0', 'W0': 'S0'}[role]
            for yy in range(y - 1, y + 2):
                if b.get(x, yy) is None or z in (24, 46): b.put(x, yy, role)
            if z == 0:
                for yy in range(y, int(round(Y + yo))): b.put(x, yy, role)
    # stone base ring
    for z in range(0, 6):
        r = rb + (rt - rb) * z / H
        for x in range(int(math.floor(X - r)), int(math.ceil(X + r))):
            t = (x + .5 - X) / r
            if abs(t) > 1: continue
            y = int(round(Y - z + r / 2 * math.sqrt(1 - t * t))) - 1
            b.put(x, y, 'S1' if t < .3 else 'S0')
            if z == 5: b.put(x, y, 'S2' if t < .3 else 'S1')
    # door + windows
    def opening(z0, z1, xoff, w, role):
        for z in range(z0, z1):
            r = rb + (rt - rb) * z / H
            for x in range(int(X + xoff - w / 2), int(X + xoff + w / 2)):
                t = (x + .5 - X) / r
                y = int(round(Y - z + r / 2 * math.sqrt(max(0, 1 - t * t)))) - 1
                b.put(x, y, role)
    opening(6, 20, -7, 7, 'T0'); opening(6, 19, -7, 5, 'D1')
    opening(30, 38, -6, 5, 'T0'); opening(31, 37, -6, 3, 'G0')
    opening(48, 55, 3, 4, 'T0'); opening(49, 54, 3, 2, 'G0')
    # gallery ring
    for x in range(int(X - rt - 4), int(X + rt + 4)):
        t = (x + .5 - X) / (rt + 4)
        if abs(t) < 1:
            y = int(round(Y - H + 12 + (rt + 4) / 2 * math.sqrt(1 - t * t)))
            b.put(x, y, 'D1'); b.put(x, y + 1, 'D0')
            if x % 3 == 0:
                for k in range(1, 4): b.put(x, y - k, 'D0')
            b.put(x, y - 4, 'D1')
    # cap
    b.cyl(X, Y - H + 2, rt + 2, 3, ('R2', 'R1', 'R0'))
    b.cone(X, Y - H, rt + 2, 16, ('R2', 'R1', 'R0'), cuts=(-.3, .25))
    for x in range(int(X - rt - 1), int(X + rt + 2)):
        for y in range(int(Y - H - 16), int(Y - H + 8)):
            if b.get(x, y) in ('R2', 'R1') and (y - x // 2) % 3 == 0: b.put(x, y, 'R1' if b.get(x, y) == 'R2' else 'R0')
    # blades: plane spanned by u and z, hub in front (+v) of the cap
    hu, hv, hz = 16 - 1, 16 + 5, H - 4
    HX, HY = b.P(hu, hv, hz)
    b.line((16, 16 + 2, hz), (hu, hv, hz), 'D0')
    L = 34
    ang0 = (f / 6) * (math.pi / 2)
    def at(r, th, side=0.0):
        cu = r * math.cos(th) - side * math.sin(th)
        cz = r * math.sin(th) + side * math.cos(th)
        return (HX + 2 * cu * .62, HY + cu * .62 - cz)
    for k in range(4):
        th = ang0 + k * math.pi / 2
        # sail (lattice) on one side of the stock
        quad = [at(6, th, 0), at(L, th, 0), at(L, th, 7), at(6, th, 6)]
        b.fill(quad, 'SL')
        for rr in range(8, L, 4):
            p0, p1 = at(rr, th, 0), at(rr, th, 6.5)
            b.sline(*p0, *p1, 'D1')
        p0, p1 = at(6, th, 6), at(L, th, 7)
        b.sline(*p0, *p1, 'D1')
        p0, p1 = at(0, th), at(L + 1, th)
        b.sline(*p0, *p1, 'D0')
    b.ellipse(HX, HY, 3, 3, 'D0'); b.ellipse(HX - .5, HY - .5, 1.5, 1.5, 'D2')
    b.tuft(5, 24); b.tuft(26, 31); b.bush(30, 20, r=3, seed=21)


MILL_PAL = {'W2': 'k', 'W1': 's2', 'W0': 's1', 'S0': 's0', 'S1': 's1', 'S2': 's2', 'R2': 'w3', 'R1': 'w2', 'R0': 'w1',
            'D2': 'w3', 'D1': 'w2', 'D0': 'w0', 'T0': 'w1', 'SL': 'w4', 'G0': 'b0', 'G1': 'b1'}


# ---------------------------------------------------------------- chicken coop (2x2)
def chicken(b, u, v, f=0, z=0, look=1):
    X, Y = b.P(u, v, z); x, y = int(X), int(Y)
    for (dx, dy, r) in ((0, -3, 'CK1'), (1, -3, 'CK1'), (-1, -3, 'CK1'), (0, -4, 'CK1'), (1, -4, 'CK1'), (-1, -4, 'CK0'),
                        (0, -2, 'CK0'), (1, -2, 'CK0'), (2 * look, -5, 'CK1'), (2 * look, -6, 'CK1'), (2 * look, -7, 'r1'),
                        (3 * look, -5, 'y1'), (-2 * look, -4, 'CK1'), (-2 * look, -5, 'CK0'), (0, -1, 'y1'), (1, -1, 'y1')):
        b.put(x + dx, y + dy, r)


def chicken_coop(b, f):
    # wire run
    ra, rb_, rv0, rv1 = 4, 28, 18, 29
    b.patch(ra, rv0, rb_ - ra, rv1 - rv0, 'GRD', lambda x, y: 'GRD2' if noise(x, y, 61) < .2 else 'GRD')
    for (pu, pv) in ((ra, rv0), (rb_ - 1, rv0)): b.post_(pu, pv, 0, 9)
    # coop on legs
    u0, v0, du, dv = 6, 4, 18, 13
    for (pu, pv) in ((u0 + 1, v0 + dv - 1), (u0 + du - 2, v0 + dv - 1), (u0 + du - 2, v0 + 1)): b.post_(pu, pv, 0, 6)
    b.box(u0, v0, 6, du, dv, 13, None, 'W2', 'W0', edge='W1')
    for a in range(u0 + 2, u0 + du, 2): b.fline('L', v0 + dv, a, 6, a, 18, 'W1')
    for a in range(v0 + 2, v0 + dv, 2): b.fline('R', u0 + du, a, 6, a, 18, 'T0')
    b.face('L', v0 + dv, u0 + 4, u0 + 8, 6, 12, 'ol')       # pop hole
    b.window('R', u0 + du, v0 + 6, 11, wa=3, hz=4, cross=False)
    b.gable(u0, v0, 19, du, dv, 8, axis='u', o=1.5, end='W1', kind='shingle')
    # ramp
    b.poly([(u0 + 4, v0 + dv, 6), (u0 + 8, v0 + dv, 6), (u0 + 8, v0 + dv + 6, 0), (u0 + 4, v0 + dv + 6, 0)], 'D2', lambda x, y: 'D0' if y % 2 == 0 else 'D2')
    # nest box
    b.box(u0 + du, v0 + 3, 9, 3, 6, 5, None, 'W2', 'W0'); b.poly([(u0 + du, v0 + 3, 15), (u0 + du + 4, v0 + 3, 13), (u0 + du + 4, v0 + 9, 13), (u0 + du, v0 + 9, 15)], 'R1')
    chicken(b, 14, 23, look=1); chicken(b, 20, 26, look=-1); chicken(b, 10, 27, look=1)
    for (pu, pv) in ((ra, rv1 - 1), (rb_ - 1, rv1 - 1)): b.post_(pu, pv, 0, 9)
    # wire mesh (front + right) – dotted
    b.face('L', rv1, ra, rb_, 0, 9, None, lambda x, y: 'NET' if (x + y) % 3 == 0 and (x - y) % 3 == 0 else b.get(x, y))
    b.face('R', rb_, rv0, rv1, 0, 9, None, lambda x, y: 'NET' if (x + y) % 3 == 0 and (x - y) % 3 == 0 else b.get(x, y))
    b.fline('L', rv1, ra, 9, rb_, 9, 'D1'); b.fline('R', rb_, rv0, 9, rv1, 9, 'D1')
    b.tuft(2, 14); b.tuft(30, 14)


COOP_PAL = {'R0': 'r0', 'R1': 'r1', 'R2': 'r2', 'W2': 'w4', 'W1': 'w3', 'W0': 'w2', 'T0': 'w1', 'D2': 'w3', 'D1': 'w2', 'D0': 'w1',
            'CK1': 'k', 'CK0': 's2', 'NET': 's1', 'GRD': 'w3', 'GRD2': 'w2', 'G0': 'ol', 'G1': 'w1', 'G2': 'w1'}
COOP_PAL.update(GRD='w3', GRD2='gm')


# ---------------------------------------------------------------- pig sty (2x2)
def pig(b, u, v, look=1):
    X, Y = b.P(u, v, 0)
    b.ellipse(X, Y - 3.5, 5, 3.2, None, lambda x, y: 'PG2' if (y + .5) < Y - 4.5 else 'PG1')
    hx = X + 5 * look
    b.ellipse(hx, Y - 4, 2.2, 2.2, 'PG1'); b.put(int(hx + 2 * look), int(Y - 4), 'PG0'); b.put(int(hx + 2 * look), int(Y - 3), 'PG0')
    b.put(int(hx), int(Y - 6), 'PG0'); b.put(int(hx - look), int(Y - 6), 'PG2'); b.put(int(hx + look), int(Y - 5), 'ol')
    for dx in (-3, -1, 2, 3): b.put(int(X + dx), int(Y - 1), 'PG0')
    b.put(int(X - 5 * look), int(Y - 5), 'PG0')


def pig_sty(b, f):
    b.patch(3, 3, 26, 26, 'MUD', lambda x, y: 'MUD2' if noise(x, y, 71) < .18 else ('MUD0' if noise(x, y, 72) < .12 else 'MUD'))
    # shelter at the back
    u0, v0, du, dv = 4, 4, 16, 9
    b.box(u0, v0, 0, du, dv, 10, None, 'W2', 'W0', edge='W1')
    b.face('L', v0 + dv, u0 + 3, u0 + 12, 0, 8, 'ol')
    for a in range(u0 + 2, u0 + du, 2): b.fline('R', u0 + du, v0 + (a - u0) * dv / du, 0, v0 + (a - u0) * dv / du, 9, 'T0')
    b.poly([(u0 - 1, v0 - 1, 15), (u0 + du + 1, v0 - 1, 15), (u0 + du + 1, v0 + dv + 2, 10), (u0 - 1, v0 + dv + 2, 10)], 'R2', b.tex('plank', 'R2', ('R0', 'R1', 'R2'), 'u'))
    b.poly([(u0 + du + 1, v0 - 1, 15), (u0 + du + 1, v0 + dv + 2, 10), (u0 + du + 1, v0 + dv + 2, 9), (u0 + du + 1, v0 - 1, 14)], 'R0')
    # trough
    b.box(21, 8, 0, 6, 3, 3, 'ol', 'D1', 'D0'); b.patch(21.5, 8.5, 5, 2, 'WA1', z=3)
    pig(b, 13, 20, 1); pig(b, 22, 16, -1)
    # fence: rails on the front (+v) and right (+u) edges
    for i in range(3, 30, 4): b.post_(i, 28, 0, 8, ('D2', 'D1', 'D0'))
    for i in range(3, 28, 4): b.post_(28, i, 0, 8, ('D2', 'D1', 'D0'))
    for z in (3, 6):
        b.line((3, 29, z), (29, 29, z), 'D2'); b.line((29, 29, z), (29, 3, z), 'D1')
        b.line((3, 29, z - 1), (29, 29, z - 1), 'D0'); b.line((29, 29, z - 1), (29, 3, z - 1), 'D0')
    for i in range(3, 30, 4): b.post_(i, 28, 0, 8, ('D2', 'D1', 'D0')) if False else None
    b.tuft(1, 14); b.tuft(18, 31)


STY_PAL = {'R0': 'w0', 'R1': 'w1', 'R2': 'w2', 'W2': 'w3', 'W1': 'w2', 'W0': 'w1', 'T0': 'w0', 'D2': 'w4', 'D1': 'w3', 'D0': 'w1',
           'PG2': 'p1', 'PG1': 'r2', 'PG0': 'p0', 'MUD': 'w2', 'MUD2': 'w1', 'MUD0': 'w3'}


# ---------------------------------------------------------------- stable (3x3)
def stable(b, f):
    u0, v0, du, dv, H = 6, 12, 36, 16, 22
    u1, v1 = u0 + du, v0 + dv
    b.box(u0, v0, 0, du, dv, H, None, 'W2', 'W0', edge='W1')
    b.siding('L', v1, u0, u1, 0, H, 'W1', 3); b.siding('R', u1, v0, v1, 0, H, 'T0', 3)
    for a in (u0 + .5, u1 - .5): b.fline('L', v1, a, 0, a, H - 1, 'T1')
    b.fline('L', v1, u0, H - 1, u1, H - 1, 'T1')
    # three dutch stall doors, one open with a horse head
    for i, a in enumerate((u0 + 7, u0 + 18, u0 + 29)):
        b.face('L', v1, a - 3.5, a + 3.5, 0, 15, 'T1')
        b.face('L', v1, a - 3, a + 3, 0, 14.5, 'D1')
        b.fline('L', v1, a - 3, 7, a + 2.5, 7, 'T1')
        b.fline('L', v1, a - 3, 0, a + 2.5, 7, 'T1'); b.fline('L', v1, a - 3, 7, a + 2.5, 0, 'T1')
        if i == 1:
            b.face('L', v1, a - 3, a + 3, 8, 14.5, 'ol')
            hX, hY = b.P(a, v1 + 1.5, 10)
            b.ellipse(hX + 1, hY - 1, 2.6, 3.5, 'HR1'); b.ellipse(hX - 2, hY + 1.5, 2.2, 1.8, 'HR1')
            b.put(int(hX), int(hY - 2), 'ol'); b.put(int(hX + 2), int(hY - 5), 'HR0'); b.put(int(hX + 3), int(hY - 4), 'HR0')
            b.put(int(hX - 3), int(hY + 1), 'HR0')
        else:
            b.fline('L', v1, a - 3, 14, a + 2.5, 8, 'T1') if False else None
    b.window('R', u1, v0 + 8, 9, wa=4, hz=6, frame='T1')
    b.gable(u0, v0, H, du, dv, 11, axis='u', o=1.5, end='W1', kind='shingle')
    b.face('R', u1, v0 + 5.5, v0 + 10.5, H + 1, H + 7, 'T1'); b.face('R', u1, v0 + 6, v0 + 10, H + 1.5, H + 6.5, 'ol')
    # hay rack + trough out front
    b.box(u0 + 2, v1 + 2, 0, 4, 3, 3, 'ol', 'D1', 'D0'); b.patch(u0 + 2.5, v1 + 2.5, 3, 2, 'WA1', z=3)
    b.box(u1 - 8, v1 + 2, 0, 6, 3, 4, 'HAY2', 'HAY', 'HAY0')
    # paddock fence stub on the right
    for i in range(v0, v1 + 6, 4): b.post_(u1 + 3, i, 0, 8, ('D2', 'D1', 'D0'))
    for z in (3, 6): b.line((u1 + 4, v0, z), (u1 + 4, v1 + 6, z), 'D2')
    b.tuft(u0 + 12, v1 + 5); b.bush(u0 - 2, v1 + 1, r=3, seed=33)


STABLE_PAL = {'R0': 'w0', 'R1': 'w1', 'R2': 'w2', 'W2': 'w3', 'W1': 'w2', 'W0': 'w1', 'T0': 'w0', 'T1': 'k', 'D2': 'w4', 'D1': 'w2', 'D0': 'w1',
              'HR1': 'w2', 'HR0': 'w0', 'HAY': 'y1', 'HAY2': 'y2', 'HAY0': 'y0', 'G0': 's0', 'G1': 'b1', 'G2': 'b1'}


# ---------------------------------------------------------------- greenhouse (2x2)
def greenhouse(b, f):
    u0, v0, du, dv, H = 5, 9, 22, 15, 18
    u1, v1 = u0 + du, v0 + dv
    b.box(u0, v0, 0, du, dv, 3, None, 'S1', 'S0')
    # plants inside (always green), drawn first, then glass with dither
    for i, (pu, pv) in enumerate(((u0 + 3, v0 + 4), (u0 + 8, v0 + 4), (u0 + 13, v0 + 4), (u0 + 18, v0 + 4), (u0 + 4, v0 + 11), (u0 + 10, v0 + 11), (u0 + 16, v0 + 11))):
        X, Y = b.P(pu, pv, 3)
        b.ellipse(X, Y - 9, 4.5, 8, None, lambda x, y, s=i: 'PL2' if noise(x, y, s) < .35 else ('PL0' if noise(x, y, s + 9) < .3 else 'PL1'))
        if i % 2 == 0: b.put(int(X), int(Y - 8), 'PFR'); b.put(int(X - 2), int(Y - 5), 'PFR')
    def glass_fn(lit):
        def fn(x, y):
            under = b.get(x, y)
            if under and under.startswith('PL') or under == 'PFR':
                return under if (x + y) % 2 else ('GH1' if lit else 'GH0')
            return 'GH1' if lit else 'GH0'
        return fn
    b.face('L', v1, u0, u1, 3, H, None, glass_fn(True))
    b.face('R', u1, v0, v1, 3, H, None, glass_fn(False))
    b.face('L', v1, u0 + 1, u0 + 5, 3, 7, 'GH2'); b.fline('L', v1, u0 + 2, 9, u0 + 5, 12, 'GH2')
    for a in range(u0, u1 + 1, 4): b.fline('L', v1, min(a, u1 - .5), 3, min(a, u1 - .5), H - 1, 'FR')
    for a in range(v0, v1 + 1, 5): b.fline('R', u1, min(a, v1 - .5), 3, min(a, v1 - .5), H - 1, 'FR')
    b.fline('L', v1, u0, H - 1, u1, H - 1, 'FR'); b.fline('R', u1, v0, H - 1, v1, H - 1, 'FR')
    b.fline('L', v1, u0, 9, u1, 9, 'FR'); b.fline('R', u1, v0, 9, v1, 9, 'FR')
    b.door('R', u1, v0 + 7.5, 3, wa=4, hz=11, wood='GH0', dark='FR', frame='FR')
    # glass gable roof
    vm, zt, o = v0 + dv / 2, H + 9, .5
    def roof_fn(base):
        def fn(x, y):
            under = b.get(x, y)
            if under and (under.startswith('PL') or under == 'PFR') and (x + y) % 2: return under
            return base
        return fn
    b.poly([(u1, v0, H), (u1, v1, H), (u1, vm, zt)], 'GH0', glass_fn(False))
    b.poly([(u0 - o, vm, zt), (u1 + o, vm, zt), (u1 + o, v1 + o, H - .3), (u0 - o, v1 + o, H - .3)], 'R2', roof_fn('R2'))
    for a in range(u0 + 2, u1, 4):
        b.line((a, v0 + dv / 2, H + 9), (a, v1 + .5, H - .3), 'FR')
    b.line((u0, v0 + dv / 2, H + 9), (u1, v0 + dv / 2, H + 9), 'FR')
    b.line((u0 - .5, v1 + .5, H - .3), (u1 + .5, v1 + .5, H - .3), 'FR')
    b.line((u1, v1, H), (u1, v0 + dv / 2, H + 9), 'FR'); b.line((u1, v0 + dv / 2, H + 9), (u1, v0, H), 'FR')
    for k in range(4):
        X, Y = b.P(u0 + 3 + k * 4, v1, H + 5)
        b.put(int(X) - 1, int(Y) - 1, 'GH2'); b.put(int(X), int(Y) - 1, 'GH2')
    b.bush(u0 - 1, v1 + 3, r=2.5, seed=41); b.tuft(u1 + 3, v1 + 2)


GREEN_PAL = {'S0': 's0', 'S1': 's1', 'GH1': 'b2', 'GH0': 'b1', 'GH2': 'k', 'FR': 'k', 'R2': 'b2', 'R1': 'b1', 'R0': 'b1',
             'PL2': 'g3', 'PL1': 'g2', 'PL0': 'g1', 'PFR': 'r1'}


# ---------------------------------------------------------------- beehive boxes (2x2) with buzzing bees
def beehives(b, f):
    b.patch(3, 3, 26, 26, None) if False else None
    spots = ((8, 8), (19, 6), (12, 19))
    for i, (hu, hv) in enumerate(spots):
        # stand
        b.box(hu, hv, 0, 7, 7, 3, None, 'D1', 'D0')
        # stacked supers, alternating tones
        for k in range(3):
            b.box(hu + .5, hv + .5, 3 + k * 5, 6, 6, 5, None, 'HV2' if k % 2 == 0 else 'HV1', 'HV0')
            b.fline('L', hv + 6.5, hu + .5, 3 + k * 5, hu + 6.5, 3 + k * 5, 'HV0')
        b.face('L', hv + 6.5, hu + 2.5, hu + 4.5, 3, 4, 'ol')
        # lid
        b.box(hu, hv, 18, 7, 7, 2, 'R2', 'R1', 'R0')
    # flowers around
    for (pu, pv, s) in ((4, 22, 1), (24, 22, 2), (27, 14, 3), (5, 14, 4), (21, 26, 5)):
        b.bush(pu, pv, r=2, seed=s)
        X, Y = b.P(pu, pv, 0)
        for k in range(3): b.put(int(X - 2 + 2 * k), int(Y - 3 - (k % 2) * 2), 'FL')
    # bees: little figure-eight loops (4 frames)
    for i, (hu, hv) in enumerate(spots):
        for j in range(3):
            th = (f / 4 + j / 3) * 2 * math.pi
            X, Y = b.P(hu + 3.5, hv + 3.5, 22)
            bx = X + 7 * math.sin(th + i); by = Y - 3 + 3 * math.sin(2 * th + i)
            b.put(int(bx), int(by), 'BEE'); b.put(int(bx) + 1, int(by), 'ol')


HIVE_PAL = {'D1': 'w2', 'D0': 'w1', 'HV2': 'k', 'HV1': 'y2', 'HV0': 's1', 'R2': 'w4', 'R1': 'w3', 'R0': 'w2', 'BEE': 'y1'}


# ---------------------------------------------------------------- compost bin (1x1)
def compost_bin(b, f):
    u0, v0, s, H = 2, 2, 12, 9
    b.box(u0, v0, 0, s, s, H, None, 'D1', 'D0')
    for z in range(2, H, 3):
        b.fline('L', v0 + s, u0, z, u0 + s, z, 'ol'); b.fline('R', u0 + s, v0, z, v0 + s, z, 'ol')
    b.patch(u0, v0, s, s, 'CP', lambda x, y: 'CP2' if noise(x, y, 81) < .25 else ('F1' if noise(x, y, 82) < .15 else 'CP'), z=H)
    X, Y = b.P(u0 + s / 2, v0 + s / 2, H)
    b.ellipse(X, Y - 1, 7, 3, None, lambda x, y: 'CP2' if noise(x, y, 83) < .3 else ('F1' if noise(x, y, 84) < .2 else ('F2' if noise(x, y, 85) < .08 else 'CP')))
    for (pu, pv) in ((u0, v0 + s - 1), (u0 + s - 1, v0 + s - 1), (u0 + s - 1, v0)): b.post_(pu, pv, 0, H + 2, ('D2', 'D2', 'D1'))
    b.tuft(1, 15)


COMPOST_PAL = {'D2': 'w3', 'D1': 'w2', 'D0': 'w1', 'CP': 'w0', 'CP2': 'w1'}


SPECS = [
    dict(name='barn', draw=barn, w=192, h=200, N=48, pal=BARN_PAL),
    dict(name='silo', draw=silo, w=128, h=200, N=32, pal=SILO_PAL),
    dict(name='windmill', draw=windmill, w=128, h=200, N=32, pal=MILL_PAL, frames=6, durations=[110] * 6),
    dict(name='chicken_coop', draw=chicken_coop, w=128, h=110, N=32, pal=COOP_PAL),
    dict(name='pig_sty', draw=pig_sty, w=128, h=100, N=32, pal=STY_PAL),
    dict(name='stable', draw=stable, w=192, h=160, N=48, pal=STABLE_PAL),
    dict(name='greenhouse', draw=greenhouse, w=128, h=110, N=32, pal=GREEN_PAL),
    dict(name='beehives', draw=beehives, w=128, h=100, N=32, pal=HIVE_PAL, frames=4, durations=[90] * 4),
    dict(name='compost_bin', draw=compost_bin, w=64, h=64, N=16, pal=COMPOST_PAL),
]

if __name__ == '__main__':
    run(SPECS, only=sys.argv[1:] or None)

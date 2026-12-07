"""Everfield buildings: utility — well (animated bucket), tool shed, storage shed, water tower, water mill (animated wheel), bridge, dock."""
import os
import sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bkit import *


def stone_fn(base, mortar, rh=3, step=4, per=7):
    def fn(x, y):
        row = y // rh
        return mortar if (y % rh == 0 or (x + row * step) % per == 0) else base
    return fn


# ---------------------------------------------------------------- well (1x1) bucket goes down / up
def well(b, f):
    X, Y = b.P(8, 8, 0)
    rx, H = 13, 9
    def body():
        for x in range(int(X - rx), int(X + rx)):
            t = (x + .5 - X) / rx
            if abs(t) > 1: continue
            yo = rx / 2 * math.sqrt(1 - t * t)
            for y in range(int(round(Y - H + yo)), int(round(Y + yo))):
                base = 'S2' if t < -.3 else ('S1' if t < .35 else 'S0')
                row = (y - int(Y)) // 3
                mortar = (y % 3 == 0) or ((x + row * 3) % 6 == 0)
                b.put(x, y, ('S1' if base == 'S2' else 'S0' if base == 'S1' else 'ol') if mortar else base)
    body()
    b.ellipse(X, Y - H, rx, rx / 2, 'S2')
    b.ellipse(X, Y - H, rx - 2.5, rx / 2 - 1.5, 'ol')
    b.ellipse(X, Y - H + .5, rx - 3.5, rx / 2 - 2.2, 'WA0')
    # posts + roof
    for (pu, pv) in ((8, 1.5), (8, 14.5)):
        PX, PY = b.P(pu, pv, 0)
        b.rect = None
        for y in range(int(PY - 38), int(PY - 4)):
            b.put(int(PX), y, 'D1'); b.put(int(PX) + 1, y, 'D0')
    # bucket on rope (depth cycle)
    depth = [0, 5, 10, 15, 10, 5][f]
    WX, WY = b.P(8, 8, 32)
    by_ = WY + 6 + depth
    b.sline(WX, WY, WX, by_, 'ROPE')
    b.rect_ = None
    for y in range(int(by_), int(by_) + 5):
        for x in range(int(WX) - 3, int(WX) + 3):
            b.put(x, y, 'D2' if x < WX - 1 else ('D1' if x < WX + 1 else 'D0'))
    for x in range(int(WX) - 3, int(WX) + 3): b.put(x, int(by_) + 1, 'M1')
    b.put(int(WX) - 4, int(by_), 'M0'); b.put(int(WX) + 3, int(by_), 'M0'); b.sline(WX - 4, by_ - 2, WX + 3, by_ - 2, 'M0')
    # re-draw front of the well so a lowered bucket disappears inside
    for x in range(int(X - rx), int(X + rx)):
        t = (x + .5 - X) / rx
        if abs(t) > 1: continue
        yo = rx / 2 * math.sqrt(1 - t * t)
        for y in range(int(round(Y - H + yo - 1)), int(round(Y - H + yo + 1))):
            b.put(x, y, 'S2' if t < .35 else 'S1')
    body()
    # winch axle
    b.line((8, 2, 32), (8, 14, 32), 'D0')
    cx, cy = b.P(8, 15.5, 32)
    ang = [0, 1, 2, 3, 2, 1][f] * math.pi / 3
    b.sline(cx, cy, cx + 3 * math.cos(ang), cy + 3 * math.sin(ang), 'M0')
    # roof (gable along v)
    b.gable(5.5, 1, 37, 5, 14, 6, axis='v', o=1, end='D1', kind='shingle')
    b.tuft(1, 14)


WELL_PAL = {'S0': 's0', 'S1': 's1', 'S2': 's2', 'D2': 'w3', 'D1': 'w2', 'D0': 'w1', 'R0': 'r0', 'R1': 'r1', 'R2': 'r2', 'ROPE': 'w4', 'M1': 's1', 'M0': 's0'}


# ---------------------------------------------------------------- tool shed (2x2)
def tool_shed(b, f):
    u0, v0, du, dv, H = 9, 8, 14, 14, 20
    u1, v1 = u0 + du, v0 + dv
    b.box(u0, v0, 0, du, dv, H, None, 'W2', 'W0', edge='W1')
    for a in range(u0 + 2, u1, 2): b.fline('L', v1, a, 0, a, H - 1, 'W1')
    for a in range(v0 + 2, v1, 2): b.fline('R', u1, a, 0, a, H - 4, 'T0')
    b.door('L', v1, u0 + 7, 0, wa=5, hz=14, frame='T1')
    b.window('R', u1, v0 + 7, 10, wa=3, hz=4, cross=False)
    # mono-pitch roof falling toward +u
    o = 1.5
    b.poly([(u0 - o, v0 - o, H + 7), (u1 + o, v0 - o, H - 2), (u1 + o, v1 + o, H - 2), (u0 - o, v1 + o, H + 7)], 'R1', b.tex('metal', 'R1', ('R0', 'R1', 'R2'), 'v'))
    b.poly([(u0, v1, H), (u1, v1, H - 2), (u1, v1, H - 2), (u0, v1, H + 7)], 'W2')
    b.poly([(u0 - o, v1 + o, H + 7), (u1 + o, v1 + o, H - 2), (u1 + o, v1 + o, H - 3.5), (u0 - o, v1 + o, H + 5.5)], 'T0')
    # leaning tools
    for (tu, top_off, head) in ((u0 + 12, 0, 'fork'), (u0 + 14, 1, 'shovel')):
        X0, Y0 = b.P(tu, v1 + 1.5, 0); X1, Y1 = b.P(tu - 1, v1 + .5, 17)
        b.sline(X0, Y0, X1, Y1, 'D2')
        x, y = b.spix(X0, Y0)
        if head == 'shovel':
            b.rect = None
            for yy in range(y - 4, y + 1):
                for xx in range(x - 1, x + 2): b.put(xx, yy, 'M1' if xx <= x else 'M0')
        else:
            for xx in (x - 2, x, x + 2):
                for yy in range(y - 4, y + 1): b.put(xx, yy, 'M1')
            b.sline(x - 2, y - 4, x + 2, y - 4, 'M0')
    # wheelbarrow-ish crate + watering can
    X, Y = b.P(u0 - 3, v1 - 3, 0); b.cyl(X, Y, 3, 5, ('M2', 'M1', 'M0'), top='M0'); b.sline(X + 3, Y - 4, X + 6, Y - 7, 'M1')
    b.tuft(u0 + 3, v1 + 3); b.bush(u1 + 3, v0 + 2, r=2.5, seed=91)


TOOL_PAL = {'R0': 's0', 'R1': 's1', 'R2': 's2', 'W2': 'w3', 'W1': 'w2', 'W0': 'w1', 'T0': 'w0', 'T1': 'w1', 'D2': 'w3', 'D1': 'g1', 'D0': 'g0',
            'M2': 's2', 'M1': 's1', 'M0': 's0'}


# ---------------------------------------------------------------- storage shed (2x2)
def storage_shed(b, f):
    u0, v0, du, dv, H = 5, 6, 20, 18, 20
    u1, v1 = u0 + du, v0 + dv
    b.box(u0, v0, 0, du, dv, H, None, 'W2', 'W0', edge='W1')
    b.siding('L', v1, u0, u1, 0, H, 'W1', 3); b.siding('R', u1, v0, v1, 0, H, 'T0', 3)
    b.gable(u0, v0, H, du, dv, 10, axis='v', o=1.5, end='W1', kind='metal')
    # big double doors on the gable end
    da, db = u0 + 4, u1 - 4
    b.face('L', v1, da - .5, db + .5, 0, 16, 'T1'); b.face('L', v1, da, db, 0, 15.5, 'D1')
    b.fline('L', v1, (da + db) / 2, 0, (da + db) / 2, 15, 'T1')
    for (a0, a1) in ((da, (da + db) / 2), ((da + db) / 2, db)):
        b.fline('L', v1, a0, 0, a1 - .5, 15, 'T1')
    b.window('L', v1, (u0 + u1) / 2, H + 2, wa=3, hz=4, cross=False)
    b.window('R', u1, v0 + 9, 9, wa=4, hz=5)
    # crates + barrels
    for (cu, cv, cz) in ((u1 + 1, v0 + 2, 0), (u1 + 1, v0 + 7, 0), (u1 + 1.5, v0 + 4, 5)):
        b.box(cu, cv, cz, 5, 5, 5, 'D2', 'D1', 'D0', topedge='D0')
        b.fline('R', cu + 5, cv, cz, cv + 5, cz + 5, 'D0') if cz == 0 else None
    for (bu, bv) in ((u1 + 3, v1 + 0), (u0 + 1, v1 + 3)):
        X, Y = b.P(bu, bv, 0); b.cyl(X, Y, 3.5, 7, ('D2', 'D1', 'D0'), top='D1'); b.sline(X - 3, Y - 2, X + 3, Y - 2, 'M0'); b.sline(X - 3, Y - 6, X + 3, Y - 6, 'M0')
    b.tuft(u0 + 14, v1 + 4)


STORE_SHED_PAL = {'R0': 's0', 'R1': 's1', 'R2': 's2', 'W2': 'r1', 'W1': 'r0', 'W0': 'r0', 'T0': 'w0', 'T1': 'k',
                  'D2': 'w3', 'D1': 'w2', 'D0': 'w1', 'M0': 's0'}
STORE_SHED_PAL.update({'D1': 'w2'})


# ---------------------------------------------------------------- water tower (2x2)
def water_tower(b, f):
    legs = ((7, 7), (23, 7), (7, 23), (23, 23))
    LH = 50
    # back legs + bracing first
    def leg(pu, pv):
        b.box(pu - 1, pv - 1, 0, 2, 2, LH, None, 'D1', 'D0')
    leg(7, 7); leg(23, 7); leg(7, 23)
    for z0 in (6, 28):
        b.line((7, 7, z0), (23, 7, z0 + 20), 'D0'); b.line((23, 7, z0), (7, 7, z0 + 20), 'D0')
        b.line((7, 7, z0), (7, 23, z0 + 20), 'D0'); b.line((7, 23, z0), (7, 7, z0 + 20), 'D0')
    for z0 in (6, 28):
        b.line((7, 23, z0), (23, 23, z0 + 20), 'D1'); b.line((23, 23, z0), (7, 23, z0 + 20), 'D1')
        b.line((23, 7, z0), (23, 23, z0 + 20), 'D1'); b.line((23, 23, z0), (23, 7, z0 + 20), 'D1')
    leg(23, 23)
    # platform
    b.box(4, 4, LH, 24, 24, 2, 'D2', 'D1', 'D0')
    # tank (staves + hoops)
    X, Y = b.P(16, 16, LH + 2)
    rx, TH = 26, 30
    b.cyl(X, Y, rx, TH, ('W2', 'W1', 'W0'), cuts=(-.4, .3))
    for x in range(int(X - rx), int(X + rx)):
        t = (x + .5 - X) / rx
        if abs(t) >= 1: continue
        yo = rx / 2 * math.sqrt(1 - t * t)
        if x % 4 == 0:
            for y in range(int(round(Y - TH + yo)), int(round(Y + yo))):
                b.put(x, y, 'W1' if t < -.4 else 'W0' if t < .3 else 'T0')
        for z in (5, 15, 25):
            b.put(x, int(round(Y - z + yo)), 'M1' if t < .3 else 'M0')
    b.cone(X, Y - TH, rx + 2, 16, ('R2', 'R1', 'R0'), cuts=(-.3, .3))
    for x in range(int(X - rx - 2), int(X + rx + 2)):
        for y in range(int(Y - TH - 17), int(Y - TH + 15)):
            if b.get(x, y) in ('R2', 'R1') and (y - x // 2) % 4 == 0: b.put(x, y, 'R0' if b.get(x, y) == 'R1' else 'R1')
    b.box(15, 15, LH + TH + 2 + 14, 2, 2, 4, 'M1', 'M1', 'M0') if False else None
    # ladder down the front-left leg side
    lx, ly0 = b.P(9, 25, 0)
    for y in range(int(ly0 - LH - 20), int(ly0)):
        b.put(int(lx) - 2, y, 'M0'); b.put(int(lx) + 2, y, 'M0')
        if y % 4 == 0:
            for xx in range(int(lx) - 1, int(lx) + 2): b.put(xx, y, 'M1')
    # outlet pipe
    PX, PY = b.P(20, 26, LH)
    for y in range(int(PY), int(PY) + 14): b.put(int(PX), y, 'M1'); b.put(int(PX) + 1, y, 'M0')
    b.tuft(4, 20); b.tuft(28, 24)


WT_PAL = {'D2': 'w3', 'D1': 'w2', 'D0': 'w1', 'W2': 'w4', 'W1': 'w3', 'W0': 'w2', 'T0': 'w1', 'R2': 'r2', 'R1': 'r1', 'R0': 'r0', 'M1': 's1', 'M0': 's0'}


# ---------------------------------------------------------------- water mill (3x3) animated wheel
def water_mill(b, f):
    u0, v0, du, dv, H = 10, 6, 28, 20, 26
    u1, v1 = u0 + du, v0 + dv
    # mill race (channel) along +v side
    ca, cb = v1 + 2, v1 + 11
    b.patch(0, ca, 48, cb - ca, 'WA1', lambda x, y: ('WA2' if (x + 3 * y + f * 4) % 23 < 2 else ('WA0' if (x - 2 * y - f * 3) % 31 < 2 else 'WA1')))
    b.box(0, ca - 1.5, 0, 48, 1.5, 2, 'S2', 'S1', 'S0')
    # building
    b.box(u0, v0, 0, du, dv, 6, None, 'S2', 'S0')
    b.face('L', v1, u0, u1, 0, 6, None, stone_fn('S2', 'S1'))
    b.box(u0, v0, 6, du, dv, H - 6, None, 'W2', 'W0', edge='W1')
    for a in (u0 + .5, u0 + 14, u1 - .5): b.fline('L', v1, a, 6, a, H - 1, 'T0')
    b.fline('L', v1, u0, H - 1, u1, H - 1, 'T0'); b.fline('R', u1, v0, H - 1, v1, H - 1, 'T0')
    b.fline('L', v1, u0, 6, u1, 6, 'T0'); b.fline('R', u1, v0, 6, v1, 6, 'T0')
    b.window('L', v1, u0 + 7, 12, wa=4, hz=7); b.window('L', v1, u0 + 21, 12, wa=4, hz=7)
    b.door('R', u1, v0 + 11, 0, wa=5, hz=14, frame='T0')
    b.window('R', u1, v0 + 4, 12, wa=3, hz=6)
    b.gable(u0, v0, H, du, dv, 12, axis='u', o=1.5, end='W1', kind='tile')
    # wheel in the plane (u,z) in front of the L wall
    wu, wv, wz = u0 + 14, v1 + 5, 9
    WX, WY = b.P(wu, wv, wz)
    R = 15
    k = .58
    ang0 = -(f / 6) * (math.pi / 2)
    def at(r, th): return (WX + 2 * r * math.cos(th) * k, WY + r * math.cos(th) * k - r * math.sin(th))
    # axle to the wall
    b.line((wu, v1, wz), (wu, wv, wz), 'D0')
    # back rim (offset in -v) for thickness
    for i in range(400):
        th = i / 400 * 2 * math.pi
        for r in (R, R - 1.5):
            x, y = at(r, th); b.put(int(x) + 2, int(y) - 1, 'D0')
    # spokes
    for s in range(8):
        th = ang0 + s * math.pi / 4
        b.sline(*at(0, th), *at(R - 1, th), 'D1')
    # paddles (perpendicular to the wheel plane, i.e. along v)
    for s in range(12):
        th = ang0 + s * math.pi / 6
        x, y = at(R, th)
        b.sline(x, y, x + 5, y - 2.5, 'D2')
        b.sline(x - 1, y, x + 4, y - 2.5, 'D1')
    # front rim
    for i in range(500):
        th = i / 500 * 2 * math.pi
        for r in (R, R - 1, R - 2):
            x, y = at(r, th); b.put(int(x), int(y), 'D1' if math.sin(th) > -.2 else 'D0')
    b.ellipse(WX, WY, 2.5, 2.5, 'M0'); b.put(int(WX) - 1, int(WY) - 1, 'M1')
    # water splash at the bottom of the wheel
    sx, sy = at(R, -math.pi / 2)
    for i in range(10):
        n = noise(i, f, 99)
        b.put(int(sx - 10 + i * 2 + n * 2), int(sy + 1 - n * 3), 'WA2')
    b.tuft(u1 + 4, v0 + 2)


WMILL_PAL = {'R0': 'r0', 'R1': 'r1', 'R2': 'r2', 'W2': 'k', 'W1': 's2', 'W0': 's1', 'T0': 'w1', 'S0': 's0', 'S1': 's1', 'S2': 's2',
             'D2': 'w3', 'D1': 'w2', 'D0': 'w1', 'M0': 's0', 'M1': 's1', 'G0': 'b0', 'G1': 'b1', 'G2': 'b2'}


# ---------------------------------------------------------------- bridge (3x3 canvas, spans along u)
def bridge(b, f):
    ua, ub, va, vb = 2, 46, 17, 31
    span = ub - ua
    def zf(u): return 3 + 9 * math.sin(math.pi * min(max((u - ua) / span, 0), 1))
    # stone abutments
    b.box(ua - 2, va - 1, 0, 6, vb - va + 2, 4, 'S2', 'S1', 'S0')
    # back railing
    for u in range(ua, ub + 1, 5): b.post_(u, va, zf(u), 7, ('D2', 'D1', 'D0'))
    for u in range(ua, ub):
        b.line((u, va + .5, zf(u) + 6), (u + 1, va + .5, zf(u + 1) + 6), 'D1')
    # deck slabs
    for i in range(span * 2):
        u = ua + i / 2
        z = zf(u + .25)
        b.box(u, va, z - 2, .5, vb - va, 2, 'RK2' if i % 3 else 'RK1', 'D1', 'D0')
    # underside arch beam on the front
    for u in range(ua, ub):
        b.line((u, vb, zf(u) - 2), (u + 1, vb, zf(u + 1) - 2), 'D0')
        b.line((u, vb, zf(u) - 3), (u + 1, vb, zf(u + 1) - 3), 'T0')
    b.box(ub - 4, va - 1, 0, 6, vb - va + 2, 4, 'S2', 'S1', 'S0')
    # front railing
    for u in range(ua, ub + 1, 5): b.post_(u, vb - 1, zf(u), 8, ('D2', 'D1', 'D0'))
    for u in range(ua, ub):
        b.line((u, vb - .5, zf(u) + 7), (u + 1, vb - .5, zf(u + 1) + 7), 'D2')
        b.line((u, vb - .5, zf(u) + 4), (u + 1, vb - .5, zf(u + 1) + 4), 'D1')
    # lantern on the middle post
    X, Y = b.P(ua + 20, vb - .5, zf(ua + 20) + 8)
    b.ellipse(X + .5, Y - 2, 2, 2.5, 'LAN')
    b.put(int(X), int(Y - 5), 'M0')


BRIDGE_PAL = {'RK2': 'w3', 'RK1': 'w2', 'D2': 'w3', 'D1': 'w2', 'D0': 'w1', 'T0': 'w0', 'S0': 's0', 'S1': 's1', 'S2': 's2', 'LAN': 'y1', 'M0': 's0'}


# ---------------------------------------------------------------- dock / pier (2x2)
def dock(b, f):
    posts = [(2, 10), (2, 21), (12, 10), (12, 21), (22, 10), (22, 21), (30, 10), (30, 21)]
    ph = (f % 4) / 4
    for (pu, pv) in posts:
        X, Y = b.P(pu + .5, pv + .5, 0)
        r = 3.5 + 2 * ph
        b.ellipse(X, Y, r, r / 2, None, lambda x, y, X=X, Y=Y, r=r: 'WA2' if ((x + .5 - X) / r) ** 2 + ((y + .5 - Y) / (r / 2)) ** 2 > .6 else b.get(x, y))
    # rowboat tied at the front
    BX, BY = b.P(16, 28, 0)
    b.ellipse(BX, BY - 1, 15, 5, None, lambda x, y: 'BT1' if y + .5 < BY - 2 else 'BT0')
    b.ellipse(BX, BY - 3, 12, 3.5, 'BT2')
    b.ellipse(BX, BY - 3, 10.5, 2.6, 'D0')
    b.sline(BX - 5, BY - 6, BX - 2, BY + 0, 'BT1'); b.sline(BX + 3, BY - 6, BX + 6, BY + 0, 'BT1')
    b.sline(BX - 11, BY - 1, BX + 11, BY - 1, 'BT0')
    for (pu, pv) in posts: b.post_(pu, pv, 0, 7, ('D1', 'D1', 'D0'))
    # deck planks running along v
    b.box(1, 9, 5, 31, 14, 2, None, 'D1', 'D0')
    for i in range(31):
        b.box(1 + i, 9, 6, 1, 14, 1, 'RK2' if (i % 4) else 'RK1', 'D1', 'D0')
        if noise(i, 0, 77) < .15: b.line((1 + i, 12, 7), (1 + i, 15, 7), 'D0')
    # bollards + rope coil + crate
    for (pu, pv) in ((5, 21), (27, 21)):
        X, Y = b.P(pu, pv, 7); b.cyl(X, Y, 2, 4, ('D2', 'D1', 'D0'), top='D2')
    X, Y = b.P(27, 21, 10); b.sline(X, Y, BX + 9, BY - 4, 'ROPE')
    X, Y = b.P(10, 14, 7); b.ellipse(X, Y - 1, 4, 2, 'ROPE'); b.ellipse(X, Y - 1, 1.8, .9, 'D0')
    b.box(18, 11, 7, 5, 5, 5, 'D2', 'D1', 'D0', topedge='D0')
    X, Y = b.P(24, 13, 7); b.cyl(X, Y, 3, 6, ('D2', 'D1', 'D0'), top='D1')


DOCK_PAL = {'RK2': 'w4', 'RK1': 'w3', 'D2': 'w4', 'D1': 'w3', 'D0': 'w1', 'BT2': 'w3', 'BT1': 'r1', 'BT0': 'r0', 'ROPE': 'y2'}


SPECS = [
    dict(name='well', draw=well, w=64, h=110, N=16, pal=WELL_PAL, frames=6, durations=[160, 120, 120, 200, 120, 120]),
    dict(name='tool_shed', draw=tool_shed, w=128, h=110, N=32, pal=TOOL_PAL),
    dict(name='storage_shed', draw=storage_shed, w=128, h=110, N=32, pal=STORE_SHED_PAL),
    dict(name='water_tower', draw=water_tower, w=128, h=190, N=32, pal=WT_PAL),
    dict(name='water_mill', draw=water_mill, w=192, h=170, N=48, pal=WMILL_PAL, frames=6, durations=[120] * 6),
    dict(name='bridge', draw=bridge, w=192, h=130, N=48, pal=BRIDGE_PAL),
    dict(name='dock', draw=dock, w=128, h=90, N=32, pal=DOCK_PAL, frames=4, durations=[200] * 4),
]

if __name__ == '__main__':
    run(SPECS, only=sys.argv[1:] or None)

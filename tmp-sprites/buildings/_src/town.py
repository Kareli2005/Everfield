"""Everfield buildings: town — general store, bakery, blacksmith (animated forge + smoke), town hall, market stall."""
import os
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bkit import *

ANIM6 = dict(frames=6, durations=[140] * 6)


def striped_shed(b, ua, ub, v_back, v_front, z_back, z_front, step=3, roles=('RA1', 'RA2'), scallop=True):
    """sloped awning (faces +v) with stripes running down the slope"""
    u, i = ua, 0
    while u < ub - .01:
        un = min(ub, u + step)
        b.poly([(u, v_back, z_back), (un, v_back, z_back), (un, v_front, z_front), (u, v_front, z_front)], roles[i % 2])
        if scallop:
            b.poly([(u, v_front, z_front), (un, v_front, z_front), (un, v_front, z_front - 2), (u + step / 2, v_front, z_front - 3), (u, v_front, z_front - 2)], roles[i % 2])
        u, i = un, i + 1
    b.poly([(ub, v_back, z_back), (ub, v_front, z_front), (ub, v_front, z_front - 2), (ub, v_back, z_back - 1)], roles[1] + 'd' if False else 'RA0')


def crate(b, u, v, z=0, s=4, fill=('PR1', 'PR2')):
    b.box(u, v, z, s, s, 3, None, 'D1', 'D0')
    b.patch(u, v, s, s, fill[0], lambda x, y: fill[1] if noise(x, y, 31) < .35 else fill[0], z=z + 3)
    b.line((u, v + s, z + 3), (u + s, v + s, z + 3), 'D2'); b.line((u + s, v + s, z + 3), (u + s, v, z + 3), 'D2')


# ---------------------------------------------------------------- general store (3x3)
def general_store(b, f):
    u0, v0, du, dv, H = 9, 8, 28, 24, 26
    u1, v1 = u0 + du, v0 + dv
    b.box(u0, v0, 0, du, dv, H, None, 'W2', 'W0', edge='W1')
    b.siding('L', v1, u0, u1, 0, H, 'W1', 3); b.siding('R', u1, v0, v1, 0, H, 'T0', 3)
    xy = []
    b.gable(u0, v0, H, du, dv - 2, 12, axis='v', o=1, end='W1', kind='shingle',
            hook=lambda: xy.append(b.chimney(u0 + 5, v0 + 6, H + 3, 12)))
    # false-front facade on the L side
    fz = H + 14
    b.box(u0 - 1, v1 - 2, 0, du + 2, 2, fz, 'T0', 'W2', 'W0', edge='W1')
    b.siding('L', v1, u0 - 1, u1 + 1, 0, fz, 'W1', 3)
    b.poly([(u0 + 4, v1, fz), (u1 - 4, v1, fz), (u1 - 7, v1, fz + 4), (u0 + 7, v1, fz + 4)], 'W2')
    b.line((u0 + 4, v1, fz), (u0 + 7, v1, fz + 4), 'T0'); b.line((u1 - 7, v1, fz + 4), (u1 - 4, v1, fz), 'T0')
    b.line((u0 + 7, v1, fz + 4), (u1 - 7, v1, fz + 4), 'T0')
    b.fline('L', v1, u0 - 1, fz - 1, u1 + 1, fz - 1, 'T1')
    # sign board
    b.face('L', v1, u0 + 4, u1 - 4, H + 2, H + 10, 'T1')
    b.face('L', v1, u0 + 5, u1 - 5, H + 3, H + 9, 'SG')
    for i, a in enumerate(range(u0 + 7, u1 - 6, 2)):
        if i % 4 != 3: b.fline('L', v1, a, H + 5, a, H + 7, 'T1')
    # windows + door
    b.window('L', v1, u0 + 5, 5, wa=6, hz=11)
    b.window('L', v1, u0 + 23, 5, wa=6, hz=11)
    b.door('L', v1, u0 + 14, 0, wa=5, hz=15, frame='T1')
    for a in (v0 + 6, v0 + 14): b.window('R', u1, a, 8, wa=4, hz=8)
    # awning
    striped_shed(b, u0, u1, v1, v1 + 6, 20, 15)
    # porch boards + produce crates
    b.box(u0, v1, 0, du, 7, 1, 'D2', 'D1', 'D0')
    crate(b, u0 + 1, v1 + 2, 1); crate(b, u0 + 21, v1 + 2, 1, fill=('PR2', 'PR1')); crate(b, u0 + 25, v1 + 1, 1)
    X, Y = b.P(u1 + 3, v1 + 2, 0); b.cyl(X, Y, 4, 7, ('D2', 'D1', 'D0'), top='D1')
    b.tuft(u0 - 2, v1 + 4)
    b.smoke(*xy[0], f, 6)


STORE_PAL = {'R0': 'w0', 'R1': 'w1', 'R2': 'w2', 'W2': 'g4', 'W1': 'g3', 'W0': 'g2', 'T0': 'w1', 'T1': 'k',
             'D2': 'w3', 'D1': 'w2', 'D0': 'w1', 'S0': 's0', 'S1': 's1', 'S2': 's2', 'Rc': 's1', 'SG': 'r1',
             'RA1': 'k', 'RA2': 'r1', 'RA0': 'r0', 'G0': 'b0', 'G1': 'b1', 'G2': 'b1', 'GR': 'g2', 'GR2': 'g3'}


# ---------------------------------------------------------------- bakery (2x2) with dome oven
def bakery(b, f):
    u0, v0, du, dv, H = 6, 8, 18, 18, 24
    u1, v1 = u0 + du, v0 + dv
    b.box(u0, v0, 0, du, dv, 4, None, 'S1', 'S0')
    b.box(u0, v0, 4, du, dv, H - 4, None, 'W2', 'W0', edge='W1')
    for a in (u0 + .5, u0 + 9, u1 - .5): b.fline('L', v1, a, 4, a, H - 1, 'T0')
    b.fline('L', v1, u0, H - 1, u1, H - 1, 'T0'); b.fline('R', u1, v0, H - 1, v1, H - 1, 'T0')
    b.fline('L', v1, u0, 4, u1, 4, 'T0')
    b.door('L', v1, u0 + 4.5, 4, wa=4, hz=12)
    b.window('L', v1, u0 + 13.5, 7, wa=5, hz=8)
    # loaves on sill
    for a in (u0 + 12, u0 + 14): b.fline('L', v1, a, 7, a + .5, 7, 'BR')
    b.window('R', u1, v0 + 6, 9, wa=4, hz=7)
    xy = []
    b.gable(u0, v0, H, du, dv, 11, axis='u', o=1.5, end='W1', kind='tile')
    # brick dome oven on the right side + chimney
    X, Y = b.P(u1 + 5, v0 + 12, 0)
    b.cyl(X, Y, 10, 4, ('S1', 'S1', 'S0'))
    b.dome(X, Y - 4, 10, 11, ('O2', 'O1', 'O0'))
    for yy in range(int(Y - 13), int(Y + 1), 3):
        for xx in range(int(X - 9), int(X + 10)):
            if b.get(xx, yy) in ('O2', 'O1') and (xx + yy) % 5 == 0: b.put(xx, yy, 'O0')
    b.ellipse(X - 3, Y - 3, 3, 3.5, 'ol'); b.ellipse(X - 3, Y - 2, 2, 2.2, 'GLOW1')
    cx, cy = b.P(u1 + 6, v0 + 10, 0)
    b.cyl(cx, cy - 12, 2, 12, ('O1', 'O0', 'O0'), top='ol')
    xy.append((cx, cy - 24))
    # sign
    b.line((u0 + 2, v1, 20), (u0 + 2, v1 + 5, 20), 'T0')
    b.face('R', u0 + 2, v1 + 1, v1 + 5, 13, 19, 'D2')
    b.fline('R', u0 + 2, v1 + 2, 16, v1 + 4, 16, 'BR'); b.fline('R', u0 + 2, v1 + 2.5, 17, v1 + 3.5, 17, 'BR')
    b.flowerbox('L', v1, u0 + 13.5, 7, wa=5)
    b.bush(u0 - 1, v1 + 2, r=2.8, seed=12)
    b.smoke(*xy[0], f, 6)


BAKERY_PAL = {'R0': 'w1', 'R1': 'w2', 'R2': 'w3', 'W2': 'y2', 'W1': 'w4', 'W0': 'w3', 'T0': 'w1', 'T1': 'w1',
              'D2': 'w3', 'D1': 'w2', 'D0': 'w1', 'S0': 'w0', 'S1': 'w1', 'O2': 'r1', 'O1': 'r0', 'O0': 'w0',
              'BR': 'w4', 'G0': 'w0', 'G1': 'b1', 'G2': 'b1', 'Rc': 'w1'}


# ---------------------------------------------------------------- blacksmith (2x2) animated forge glow + smoke
def blacksmith(b, f):
    u0, v0, du = 5, 5, 22
    u1 = u0 + du
    vb = v0 + 11            # front wall of the stone building
    vf = vb + 8             # front edge of the lean-to
    H = 22
    def stone(x, y, base, mortar):
        row = y // 3
        return mortar if (y % 3 == 0 or (x + row * 4) % 7 == 0) else base
    b.box(u0, v0, 0, du, vb - v0, H, None, 'S2', 'S0', edge='S2')
    b.face('L', vb, u0, u1, 0, H, None, lambda x, y: stone(x, y, 'S2', 'S1'))
    b.face('R', u1, v0, vb, 0, H, None, lambda x, y: stone(x, y, 'S0', 'S1'))
    b.patch(u0, vb, du, vf - vb, 'FLR')
    b.door('L', vb, u0 + 14.5, 0, wa=4, hz=12)
    # chimney (drawn first so roof covers its base)
    cu, cv = u0 + 4, vb - 3
    xy = []
    b.gable(u0, v0, H, du, vb - v0, 9, axis='u', o=1, end='S1', kind='shingle',
            hook=lambda: b.box(cu, cv, H - 6, 4, 3, 26, 'S2', 'S1', 'S0', edge='S2'))
    b.box(cu - .5, cv - .5, H + 20, 5, 4, 2, 'Rc', 'S1', 'S0')
    cX, cY = b.P(cu + 2, cv + 1.5, H + 22); b.ellipse(cX, cY, 1.8, 1, 'ol')
    # forge against the front wall
    b.box(u0 + 2, vb, 0, 7, 5, 7, 'S1', 'S2', 'S0', topedge='S0')
    X, Y = b.P(u0 + 5.5, vb + 2.5, 7)
    def coal(x, y):
        n = noise(x, y, 40 + f)
        return ('GLOW3' if n < .22 else 'GLOW2' if n < .5 else 'GLOW1' if n < .8 else 'GLOW0')
    b.ellipse(X, Y, 5.5, 2.6, None, coal)
    b.poly([(u0 + 2, vb, 17), (u0 + 9, vb, 17), (u0 + 8, vb + 4, 12), (u0 + 3, vb + 4, 12)], 'S2')
    b.poly([(u0 + 9, vb, 17), (u0 + 8, vb + 4, 12), (u0 + 8, vb + 4, 11), (u0 + 9, vb, 16)], 'S0')
    # flicker glow on hood underside / floor
    gX, gY = b.P(u0 + 7, vb + 6, 0)
    rr = 4 + (f % 3)
    b.ellipse(gX, gY, rr * 2, rr, None, lambda x, y: ('GLOW0' if (x + 2 * y) % 5 == 0 and b.get(x, y) == 'FLR' else b.get(x, y)))
    # anvil on stump + quench barrel
    aX, aY = b.P(u0 + 14.5, vb + 5, 0)
    b.cyl(aX, aY, 3.5, 5, ('D2', 'D1', 'D0'), top='D2')
    b.box(u0 + 13, vb + 4, 5, 3, 2, 2, 'M1', 'M1', 'M0'); b.box(u0 + 12.5, vb + 3.5, 7, 5, 3, 2, 'M2', 'M1', 'M0')
    X, Y = b.P(u1 - 1, vb + 5, 0); b.cyl(X, Y, 3.5, 6, ('D2', 'D1', 'D0'), top='WA1')
    # small plank canopy over the anvil only
    for pu in (u0 + 11, u0 + 17): b.post_(pu, vf - 1, 0, 15, ('D2', 'D1', 'D0'))
    b.poly([(u0 + 10, vb, 19), (u0 + 19, vb, 19), (u0 + 19, vf, 15), (u0 + 10, vf, 15)], 'R2', b.tex('plank', 'R2', ('R0', 'R1', 'R2'), 'u'))
    b.poly([(u0 + 10, vf, 15), (u0 + 19, vf, 15), (u0 + 19, vf, 14), (u0 + 10, vf, 14)], 'D0')
    b.poly([(u0 + 19, vb, 19), (u0 + 19, vf, 15), (u0 + 19, vf, 14), (u0 + 19, vb, 18)], 'R0')
    # horseshoe sign on the wall
    b.face('L', vb, u0 + 17, u0 + 21, 14, 19, 'D2')
    sX, sY = b.P(u0 + 19, vb, 17); b.ellipse(sX, sY, 2.2, 1.6, 'M2'); b.ellipse(sX, sY + .8, 1.2, 1.1, 'D2')
    b.tuft(u0 - 1, vf + 2); b.tuft(u1 + 2, vf - 4)
    b.smoke(cX, cY, f, 6, rise=26)


SMITH_PAL = {'R0': 'w1', 'R1': 'w2', 'R2': 'w3', 'S0': 's0', 'S1': 's1', 'S2': 's2', 'D2': 'w3', 'D1': 'w2', 'D0': 'w1',
             'T0': 'w1', 'T1': 'w1', 'M2': 's2', 'M1': 's1', 'M0': 's0', 'FLR': 'w0', 'Rc': 's1', 'G0': 's0', 'G1': 'b1', 'G2': 'b1'}


# ---------------------------------------------------------------- town hall / chapel with bell tower (3x3)
def town_hall(b, f):
    u0, v0, du, dv, H = 16, 12, 26, 20, 28
    u1, v1 = u0 + du, v0 + dv
    def stone(x, y, base, mortar):
        row = y // 4
        return mortar if (y % 4 == 0 or (x + row * 5) % 9 == 0) else base
    b.box(u0, v0, 0, du, dv, H, None, 'S2', 'S0', edge='S2')
    b.face('L', v1, u0, u1, 0, H, None, lambda x, y: stone(x, y, 'S2', 'S1'))
    b.face('R', u1, v0, v1, 0, H, None, lambda x, y: stone(x, y, 'S0', 'S1'))
    for a in (u0 + 8, u0 + 15, u0 + 22):
        b.window('L', v1, a, 9, wa=3, hz=12)
        b.face('L', v1, a - 1, a + 1, 21, 22, 'G1')
    for a in (v0 + 6, v0 + 14): b.window('R', u1, a, 9, wa=3, hz=12)
    b.gable(u0, v0, H, du, dv, 16, axis='u', o=1.5, end='S1', kind='shingle')
    b.window('R', u1, v0 + dv / 2, H + 4, wa=3, hz=6, cross=False)
    # bell tower at the -u end (front-left)
    tu, tv, ts, TH = u0 - 12, v0 + 4, 12, 58
    b.box(tu, tv, 0, ts, ts, TH, None, 'S2', 'S0', edge='S2')
    b.face('L', tv + ts, tu, tu + ts, 0, TH, None, lambda x, y: stone(x, y, 'S2', 'S1'))
    b.face('R', tu + ts, tv, tv + ts, 0, TH, None, lambda x, y: stone(x, y, 'S0', 'S1'))
    b.door('L', tv + ts, tu + 6, 0, wa=6, hz=16, frame='T0')
    b.face('L', tv + ts, tu + 3, tu + 9, 17, 18, 'T0')
    # clock
    X, Y = b.P(tu + 6, tv + ts, 38)
    b.ellipse(X, Y, 5.5, 5.5, 'T0'); b.ellipse(X, Y, 4.5, 4.5, 'CLK')
    b.sline(X, Y, X, Y - 3, 'ol'); b.sline(X, Y, X + 2, Y, 'ol')
    X, Y = b.P(tu + ts, tv + 6, 38)
    b.ellipse(X, Y, 5.5, 5.5, 'T0'); b.ellipse(X, Y, 4.5, 4.5, 'CLK'); b.sline(X, Y, X, Y - 3, 'ol')
    # belfry openings
    for a in (tu + 3.5, tu + 8.5):
        b.face('L', tv + ts, a - 1.5, a + 1.5, 46, 55, 'ol'); b.face('L', tv + ts, a - 1, a + 1, 46, 54, 'BELLD')
    b.face('R', tu + ts, tv + 4.5, tv + 7.5, 46, 55, 'ol'); b.face('R', tu + ts, tv + 5, tv + 7, 46, 54, 'BELLD')
    bX, bY = b.P(tu + 3.5, tv + ts, 50); b.ellipse(bX, bY + 1, 1.6, 2, 'Y')
    b.box(tu - 1, tv - 1, TH, ts + 2, ts + 2, 2, 'R1', 'S1', 'S0')
    b.pyramid(tu + 6, tv + 6, TH + 2, 7, 26)
    X, Y = b.P(tu + 6, tv + 6, TH + 28)
    b.sline(X, Y + 1, X, Y - 6, 'Y'); b.sline(X - 2, Y - 4, X + 2, Y - 4, 'Y')
    # steps + hedges
    b.box(tu + 2, tv + ts, 0, 8, 2, 1, 'S2', 'S1', 'S0')
    b.bush(u0 + 3, v1 + 2, r=3, seed=14); b.bush(u1 - 2, v1 + 2, r=3, seed=15); b.bush(u1 + 3, v1 - 4, r=3, seed=16)
    b.tuft(u0 + 12, v1 + 5)


HALL_PAL = {'R0': 's0', 'R1': 'b0', 'R2': 'b1', 'S0': 's0', 'S1': 's1', 'S2': 's2', 'T0': 'w1', 'T1': 'w1',
            'D1': 'w2', 'D0': 'w1', 'CLK': 'k', 'BELLD': 'ol', 'Y': 'y1', 'G0': 'b0', 'G1': 'b1', 'G2': 'b2'}


# ---------------------------------------------------------------- market stall (2x2)
def market_stall(b, f):
    u0, v0, du, dv = 6, 9, 20, 13
    u1, v1 = u0 + du, v0 + dv
    for (pu, pv) in ((u0, v0), (u1 - 1, v0)): b.post_(pu, pv, 0, 26)
    b.box(u0, v0 + 5, 0, du, dv - 5, 11, 'D2', 'D1', 'D0', edge='D2')
    for a in range(int(u0) + 2, int(u1), 3): b.fline('L', v1, a, 0, a, 10, 'D0')
    b.face('L', v1, u0, u1, 9, 11, 'D2')
    # produce: crates/baskets on the counter
    crate(b, u0 + 1, v0 + 6, 11, s=5); crate(b, u0 + 7.5, v0 + 6, 11, s=5, fill=('PR2', 'PR1')); crate(b, u0 + 14, v0 + 6, 11, s=5)
    X, Y = b.P(u0 + 4, v1 + 3, 0); b.cyl(X, Y, 4, 5, ('BK1', 'BK1', 'BK0'), top='PR1')
    X, Y = b.P(u1 + 3, v0 + 8, 0); b.cyl(X, Y, 4, 5, ('BK1', 'BK1', 'BK0'), top='PR2')
    for (pu, pv) in ((u0, v1 - 1), (u1 - 1, v1 - 1)): b.post_(pu, pv, 0, 23)
    striped_shed(b, u0 - 1, u1 + 1, v0 - 2, v1 + 2, 30, 22, step=2.75)
    b.tuft(u0 + 10, v1 + 4)


STALL_PAL = {'D2': 'w4', 'D1': 'w3', 'D0': 'w1', 'RA1': 'k', 'RA2': 'b1', 'RA0': 'b0', 'BK1': 'y0', 'BK0': 'w2'}


SPECS = [
    dict(name='general_store', draw=general_store, w=192, h=180, N=48, pal=STORE_PAL, **ANIM6),
    dict(name='bakery', draw=bakery, w=128, h=150, N=32, pal=BAKERY_PAL, **ANIM6),
    dict(name='blacksmith', draw=blacksmith, w=128, h=160, N=32, pal=SMITH_PAL, **ANIM6),
    dict(name='town_hall', draw=town_hall, w=192, h=230, N=48, pal=HALL_PAL),
    dict(name='market_stall', draw=market_stall, w=128, h=110, N=32, pal=STALL_PAL),
]

if __name__ == '__main__':
    run(SPECS, only=sys.argv[1:] or None)

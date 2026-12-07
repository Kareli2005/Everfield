"""Everfield buildings: dwellings with chimney smoke.
cottage, farmhouse, inn, fisherman's hut, mill house"""
import os
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bkit import *

SMOKE = dict(frames=6, durations=[140] * 6)


# ---------------------------------------------------------------- cottage (2x2)
def cottage(b, f):
    u0, v0, du, dv, H = 6, 8, 22, 16, 24
    b.box(u0, v0, 0, du, dv, 3, None, 'S1', 'S0')                    # stone footing
    b.box(u0, v0, 3, du, dv, H - 3, None, 'W2', 'W0', edge='W1')
    # timber framing
    for a in (u0 + .5, u0 + du - .5):
        b.fline('L', v0 + dv, a, 3, a, H - 1, 'T0')
    b.fline('L', v0 + dv, u0, H - 1, u0 + du, H - 1, 'T0')
    b.fline('R', u0 + du, v0, H - 1, v0 + dv, H - 1, 'T0')
    b.door('L', v0 + dv, u0 + 6, 3, wa=4, hz=13)
    b.window('L', v0 + dv, u0 + 14, 8, wa=4, hz=7, shutters='T1')
    b.flowerbox('L', v0 + dv, u0 + 14, 8, wa=4)
    b.window('R', u0 + du, v0 + 8, 8, wa=4, hz=7)
    cx, cy = [0], [0]
    def hook():
        X, Y = b.chimney(u0 + 14, v0 + 2, H + 3, 13)
        cx[0], cy[0] = X, Y
    b.gable(u0, v0, H, du, dv, 11, axis='u', o=1.5, hook=hook, end='W1', kind='thatch')
    b.window('R', u0 + du, v0 + dv / 2, H + 2, wa=2, hz=4, cross=False)
    b.bush(u0 + du + 1, v0 + dv + 3, r=3, seed=1)
    b.bush(u0 - 1, v0 + dv + 2, r=2.5, seed=2)
    b.tuft(u0 + 10, v0 + dv + 4)
    b.smoke(cx[0], cy[0], f, 6)


COTTAGE_PAL = {'R0': 'w2', 'R1': 'y0', 'R2': 'y1', 'W2': 'k', 'W1': 's2', 'W0': 's1', 'T0': 'w0', 'T1': 'w1',
               'D1': 'w2', 'D0': 'w1', 'S0': 's0', 'S1': 's1', 'S2': 's2', 'Rc': 's1', 'G2': 'b1', 'FL2': 'r1'}


# ---------------------------------------------------------------- farmhouse (3x3)
def farmhouse(b, f):
    u0, v0, du, dv, H = 10, 12, 30, 20, 36
    u1, v1 = u0 + du, v0 + dv
    b.box(u0, v0, 0, du, dv, 3, None, 'S1', 'S0')
    b.box(u0, v0, 3, du, dv, H - 3, None, 'W2', 'W0', edge='W1')
    b.siding('L', v1, u0, u1, 3, H, 'W1', 3)
    b.siding('R', u1, v0, v1, 3, H, 'T0', 3)
    b.fline('L', v1, u0, 19, u1, 19, 'T1'); b.fline('R', u1, v0, 19, v1, 19, 'T1')
    for a in (u0 + .5, u1 - .5): b.fline('L', v1, a, 3, a, H - 1, 'T1')
    b.door('L', v1, u0 + 15, 3, wa=5, hz=13)
    b.window('L', v1, u0 + 7, 7, wa=4, hz=8, shutters='D0')
    b.window('L', v1, u0 + 23, 7, wa=4, hz=8, shutters='D0')
    for a in (u0 + 6, u0 + 15, u0 + 24): b.window('L', v1, a, 24, wa=4, hz=8)
    for a in (v0 + 6, v0 + 14):
        b.window('R', u1, a, 7, wa=4, hz=8); b.window('R', u1, a, 24, wa=4, hz=8)
    # small porch around the door
    pa, pb = u0 + 10, u0 + 21
    b.box(pa, v1, 0, pb - pa, 5, 2, 'D2', 'D1', 'D0')
    for a in (pa + .5, pb - 1): b.post_(a, v1 + 4, 2, 16, ('T1', 'T1', 'W1'))
    b.poly([(pa - 1, v1, 21), (pb + 1, v1, 21), (pb + 1, v1 + 6, 17), (pa - 1, v1 + 6, 17)], 'R2', b.tex('tile', 'R2', ('R0', 'R1', 'R2'), 'u'))
    b.line((pa - 1, v1 + 6, 17), (pb + 1, v1 + 6, 17), 'R0')
    b.poly([(pb + 1, v1, 21), (pb + 1, v1 + 6, 17), (pb + 1, v1 + 6, 16), (pb + 1, v1, 20)], 'R0')
    xy = []
    b.gable(u0, v0, H, du, dv, 13, axis='u', o=2, end='W1', kind='tile',
            hook=lambda: xy.append(b.chimney(u0 + 21, v0 + 3, H + 4, 14, s=4)))
    b.window('R', u1, v0 + dv / 2, H + 2, wa=3, hz=6)
    X, Y = xy[0]
    b.bush(u0 - 1, v1 + 3, r=3.5, seed=3); b.bush(u1 + 3, v1 + 2, r=3, seed=4)
    b.bush(u0 + 30, v1 + 9, r=2.5, seed=5); b.tuft(u0 + 8, v1 + 10); b.tuft(u0 + 20, v1 + 11)
    b.smoke(X, Y, f, 6, rise=30)


FARM_PAL = {'R0': 'r0', 'R1': 'r1', 'R2': 'r2', 'W2': 'w4', 'W1': 'w3', 'W0': 'w2', 'T0': 'w1', 'T1': 'k',
            'D2': 'w3', 'D1': 'w2', 'D0': 'w1', 'S0': 's0', 'S1': 's1', 'S2': 's2', 'Rc': 's1', 'G0': 's0', 'G1': 'b1', 'G2': 'b1'}


# ---------------------------------------------------------------- inn (3x3, two storeys)
def inn(b, f):
    u0, v0, du, dv = 8, 10, 32, 22
    u1, v1 = u0 + du, v0 + dv
    G, H = 16, 33
    def stone(x, y):
        row = y // 3
        if y % 3 == 0 or (x + row * 3) % 6 == 0: return 'S1'
        return None
    b.box(u0, v0, 0, du, dv, G, None, 'S2', 'S0', edge='S2')
    b.face('L', v1, u0, u1, 0, G, None, lambda x, y: stone(x, y) or 'S2')
    b.face('R', u1, v0, v1, 0, G, None, lambda x, y: 'ol' if stone(x, y) else 'S0')
    # jettied upper floor
    b.box(u0 - .5, v0 - .5, G, du + 1, dv + 1, H - G, None, 'W2', 'W0', edge='W1')
    b.fline('L', v1 + .5, u0 - .5, G, u1 + .5, G, 'T0'); b.fline('R', u1 + .5, v0, G, v1 + .5, G, 'T0')
    for a in range(int(u0), int(u1) + 1, 8):
        b.fline('L', v1 + .5, a, G, a, H - 1, 'T0')
        if a + 8 <= u1: b.fline('L', v1 + .5, a, G, a + 4, H - 1, 'T0')
    for a in range(int(v0), int(v1) + 1, 11): b.fline('R', u1 + .5, a, G, a, H - 1, 'T0')
    b.fline('L', v1 + .5, u0, H - 1, u1, H - 1, 'T0')
    b.door('L', v1, u0 + 16, 0, wa=6, hz=12, frame='T0')
    for a in (u0 + 6, u0 + 26): b.window('L', v1, a, 4, wa=4, hz=7)
    for a in (u0 + 4, u0 + 12, u0 + 20, u0 + 28): b.window('L', v1 + .5, a, G + 5, wa=3, hz=8, frame='T0')
    for a in (v0 + 6, v0 + 16):
        b.window('R', u1, a, 4, wa=4, hz=7); b.window('R', u1 + .5, a, G + 5, wa=3, hz=8, frame='T0')
    xy = []
    def chim():
        pass
    b.hip(u0, v0, H, du, dv, 14, o=1, kind='shingle')
    xy.append(b.chimney(u0 + 7, v0 + 4, H + 4, 15, s=4))
    xy.append(b.chimney(u0 + 24, v0 + 5, H + 4, 13, s=4))
    # sign on bracket
    b.line((u0 + 4, v1 + .5, 26), (u0 + 4, v1 + 6, 26), 'T0')
    b.face('R', u0 + 4, v1 + 1.5, v1 + 5.5, 18, 25, 'D2'); b.fline('R', u0 + 4, v1 + 2.5, 21, v1 + 4.5, 21, 'Y')
    b.fline('R', u0 + 4, v1 + 3, 23, v1 + 4, 23, 'Y')
    # barrels
    for (bu, bv) in ((u0 + 22, v1 + 3), (u0 + 25, v1 + 2)):
        X, Y = b.P(bu, bv, 0); b.cyl(X, Y, 4, 7, ('D2', 'D1', 'D0'), top='D1')
        b.sline(X - 4, Y - 3, X + 4, Y - 3, 'T0')
    b.bush(u0 - 1, v1 + 3, r=3.5, seed=8); b.tuft(u0 + 10, v1 + 5)
    for (X, Y) in xy: b.smoke(X, Y, f, 6, rise=28)


INN_PAL = {'R0': 'b0', 'R1': 'b1', 'R2': 'b2', 'W2': 'k', 'W1': 's2', 'W0': 's1', 'T0': 'w1', 'T1': 'w1',
           'D2': 'w3', 'D1': 'w2', 'D0': 'w1', 'S0': 's0', 'S1': 's1', 'S2': 's2', 'Rc': 's1', 'Y': 'y1', 'G0': 'b0', 'G1': 'b1', 'G2': 'b2'}


# ---------------------------------------------------------------- fisherman's hut (2x2, on stilts)
def fisher_hut(b, f):
    # water ring + stilts
    for (pu, pv) in ((5, 7), (27, 7), (5, 27), (27, 27), (16, 27)):
        X, Y = b.P(pu + .5, pv + .5, 0)
        ph = (f % 6) / 6
        b.ellipse(X, Y, 4 + 2 * ph, 2 + ph, None, lambda x, y, X=X, Y=Y: 'WA2' if ((x + .5 - X) / 4) ** 2 + ((y + .5 - Y) / 2) ** 2 > .55 else None)
    for (pu, pv) in ((5, 7), (27, 7), (5, 27), (27, 27), (16, 27)): b.post_(pu, pv, 0, 8, ('D1', 'D1', 'D0'))
    b.box(4, 6, 8, 25, 23, 2, 'D2', 'D1', 'D0')
    b.patch(4, 6, 25, 23, 'D2', lambda x, y: 'D1' if (x // 2 + y) % 4 == 0 else 'D2', z=10)
    u0, v0, du, dv, H = 7, 8, 15, 13, 17
    u1, v1 = u0 + du, v0 + dv
    b.box(u0, v0, 10, du, dv, H, None, 'W2', 'W0', edge='W1')
    for a in range(u0 + 1, u1, 2): b.fline('L', v1, a, 10, a, 10 + H - 1, 'W1')
    for a in range(v0 + 1, v1, 2): b.fline('R', u1, a, 10, a, 10 + H - 1, 'T0')
    b.door('L', v1, u0 + 4, 10, wa=4, hz=12)
    b.window('L', v1, u0 + 11, 16, wa=3, hz=5, cross=False)
    b.window('R', u1, v0 + 6, 16, wa=3, hz=5, cross=False)
    xy = []
    def hook():
        X, Y = b.P(u0 + 4, v0 + 4, 10 + H + 2)
        b.cyl(X, Y + 2, 2, 14, ('M1', 'M0', 'M0'), top='ol'); xy.append((X, Y - 12))
    b.gable(u0, v0, 10 + H, du, dv, 8, axis='u', o=1.5, end='W1', kind='plank', hook=hook, fascia='D0')
    # net drying on the wall
    def net(x, y):
        return 'NET' if (x + y) % 4 == 0 or (x - y) % 4 == 0 else None
    b.face('R', u1, v0 + 9, v0 + 13, 13, 22, None, lambda x, y: net(x, y) or b.get(x, y))
    # barrel + crate on deck
    X, Y = b.P(25, 23, 10); b.cyl(X, Y, 3.5, 6, ('D2', 'D1', 'D0'), top='D1')
    b.box(7, 23, 10, 4, 4, 4, 'D2', 'D1', 'D0', topedge='D0')
    b.tuft(2, 18); b.tuft(29, 15)
    b.smoke(*xy[0], f, 6, rise=26)


FISH_PAL = {'R0': 'w0', 'R1': 'w1', 'R2': 'w2', 'W2': 'w3', 'W1': 'w2', 'W0': 'w1', 'T0': 'w0', 'T1': 'w1',
            'D2': 'w4', 'D1': 'w3', 'D0': 'w1', 'M0': 's0', 'M1': 's1', 'NET': 's2', 'Rc': 's1', 'G0': 'b0', 'G1': 'b1', 'G2': 'b2'}


# ---------------------------------------------------------------- mill house (2x2, stone, sacks)
def mill_house(b, f):
    u0, v0, du, dv, H = 8, 6, 17, 21, 22
    u1, v1 = u0 + du, v0 + dv
    def stone(x, y, base, mortar):
        row = y // 3
        return mortar if (y % 3 == 0 or (x + row * 4) % 7 == 0) else base
    b.box(u0, v0, 0, du, dv, H, None, 'S2', 'S0', edge='S2')
    b.face('L', v1, u0, u1, 0, H, None, lambda x, y: stone(x, y, 'S2', 'S1'))
    b.face('R', u1, v0, v1, 0, H, None, lambda x, y: stone(x, y, 'S0', 'S1'))
    b.door('R', u1, v0 + 13, 0, wa=5, hz=13, frame='T0')
    b.window('R', u1, v0 + 5, 7, wa=4, hz=7)
    b.window('L', v1, u0 + 6, 7, wa=4, hz=7)
    b.flowerbox('L', v1, u0 + 6, 7)
    xy = []
    def hook():
        xy.append(b.chimney(u0 + 2, v0 + 15, H + 6, 12, s=3))
    b.gable(u0, v0, H, du, dv, 12, axis='v', o=1.5, end='S1', kind='shingle', hook=hook)
    b.window('L', v1, u0 + du / 2, H + 2, wa=2, hz=5, cross=False)
    # sacks by door
    for (su, sv, r) in ((u1 + 3, v0 + 7, 3), (u1 + 5, v0 + 9, 2.6), (u1 + 3, v0 + 19, 2.8)):
        X, Y = b.P(su, sv, 0)
        b.ellipse(X, Y - r, r * 1.2, r * 1.2, None, lambda x, y, X=X, Y=Y, r=r: 'SK1' if x + .5 < X else 'SK0')
        b.put(int(X), int(Y - 2 * r - 1), 'T0')
    b.bush(u0 - 1, v1 + 2, r=3, seed=9); b.tuft(u1 + 6, v1 + 2)
    b.smoke(*xy[0], f, 6)


MILLH_PAL = {'R0': 'w0', 'R1': 'w1', 'R2': 'w2', 'S0': 's0', 'S1': 's1', 'S2': 's2', 'T0': 'w1', 'T1': 'w1',
             'D1': 'w2', 'D0': 'w1', 'Rc': 's1', 'SK1': 'w4', 'SK0': 'w3', 'G0': 'b0', 'G1': 'b1', 'G2': 'b2'}

SPECS = [
    dict(name='cottage', draw=cottage, w=128, h=140, N=32, pal=COTTAGE_PAL, **SMOKE),
    dict(name='farmhouse', draw=farmhouse, w=192, h=200, N=48, pal=FARM_PAL, **SMOKE),
    dict(name='inn', draw=inn, w=192, h=190, N=48, pal=INN_PAL, **SMOKE),
    dict(name='fisher_hut', draw=fisher_hut, w=128, h=140, N=32, pal=FISH_PAL, **SMOKE),
    dict(name='mill_house', draw=mill_house, w=128, h=140, N=32, pal=MILLH_PAL, **SMOKE),
]

if __name__ == '__main__':
    run(SPECS, only=sys.argv[1:] or None)

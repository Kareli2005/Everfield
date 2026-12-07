"""Village / camp props: signposts, lamp post (animated flame), campfire (animated), mailbox, bench,
tables & chairs, boats (bobbing), tents."""
import math, random
from common import *
from farm import canvas, done, BIG

class SwapIso(Iso):
    """same object rotated 90 degrees (runs along the other iso axis), lighting stays top-left"""
    def p(self, X, Y, Z=0):
        return Iso.p(self, Y, X, Z)
    def box(self, X0, Y0, Z0, X1, Y1, Z1, top, left, right, edge=None):
        Iso(self.s, self.ox, self.oy).box(Y0, X0, Z0, Y1, X1, Z1, top, left, right, edge)

def mk(name, swap=False, frames=1, dur=None):
    s = new(name, BIG, BIG, frames, dur)
    return s, (SwapIso if swap else Iso)(s, BIG // 2, BIG - 24)

# ------------------------------------------------------------------ signs
def signpost(name, kind='single'):
    s = new(name, 36, 44)
    cx = 18
    s.rect(cx - 1, 10, 3, 33, 'w2'); s.line(cx - 1, 10, cx - 1, 42, 'w3'); s.line(cx + 1, 10, cx + 1, 42, 'w1')
    s.put(cx - 2, 42, 'w2'); s.put(cx + 2, 42, 'w1')
    def board(x0, y0, w, h, arrow=0):
        s.rect(x0, y0, w, h, 'w3'); s.line(x0, y0, x0 + w - 1, y0, 'w4'); s.line(x0, y0 + h - 1, x0 + w - 1, y0 + h - 1, 'w1')
        if arrow > 0:
            for i in range(h // 2 + 1):
                s.line(x0 + w + i - 1, y0 + i, x0 + w + i - 1, y0 + h - 1 - i, 'w3')
            s.put(x0 + w + h // 2 - 1, y0 + h // 2, 'w2')
        if arrow < 0:
            for i in range(h // 2 + 1):
                s.line(x0 - i, y0 + i, x0 - i, y0 + h - 1 - i, 'w3')
        for j in range(2, h - 2, 2):                                   # lettering
            for x in range(x0 + 2, x0 + w - 2):
                if noise(x, y0 + j, 2) < .6: s.put(x, y0 + j, 'w1')
    if kind == 'single':
        board(cx - 11, 12, 22, 9)
        s.put(cx - 9, 13, 'w4'); s.put(cx + 9, 19, 'w1')
    elif kind == 'arrows':
        board(cx - 2, 11, 13, 7, 1); board(cx - 11, 20, 13, 7, -1); board(cx - 4, 29, 12, 6, 1)
    else:  # notice board
        s.rect(4, 8, 28, 20, 'w2'); s.rect(6, 10, 24, 16, 'w1')
        s.rect(5, 6, 26, 2, 'r1'); s.line(4, 7, 31, 7, 'r0')
        for (x, y, w, h) in ((8, 12, 7, 9), (17, 11, 10, 6), (18, 19, 8, 5)):
            s.rect(x, y, w, h, 'k'); s.line(x + 1, y + 2, x + w - 2, y + 2, 's1'); s.line(x + 1, y + 4, x + w - 3, y + 4, 's1')
            s.put(x + w // 2, y, 'r1')
        s.rect(5, 28, 2, 14, 'w2'); s.rect(29, 28, 2, 14, 'w1')
        s.rect(cx - 1, 10, 3, 0, 'w2')
    return s

# ------------------------------------------------------------------ lights & fire
def flame(s, cx, by, f, size=1.0, sparks=True):
    shapes = [(5, 9, 0), (6, 8, 1), (5, 10, -1), (6, 9, 0)]
    w, h, lean = shapes[f % 4]
    w *= size; h *= size
    for layer, (k, sc) in enumerate((('r1', 1.0), ('o1', .75), ('y1', .5), ('y2', .28))):
        hw, hh = w * sc, h * sc
        for y in range(int(by - hh), by + 1):
            t = min(1.0, (by - y) / max(1, hh))
            half = hw * (1 - t) ** .8 * (.6 + .4 * math.sin(min(1, t * 3) * math.pi / 2))
            xc = cx + lean * t * 2
            for x in range(int(xc - half), int(xc + half) + 1):
                s.put(x, y - int(layer * size * .5), k)
    if sparks:
        rng = random.Random(f)
        for i in range(2):
            s.put(cx + rng.randint(-5, 5), int(by - h - 2 - rng.randint(0, 5)), 'y2' if i else 'o1')

def lamp_post(lit=True):
    name = 'lamp_post' if lit else 'lamp_post_off'
    n = 4 if lit else 1
    s = new(name, 20, 54, n, [140, 110, 160, 120] if lit else None)
    for f in range(n):
        s.frame(f)
        cx = 10
        s.rect(cx - 3, 50, 7, 3, 's0'); s.rect(cx - 2, 48, 5, 2, 's0'); s.put(cx - 2, 50, 's1')      # base
        s.rect(cx - 1, 16, 2, 33, 's0'); s.line(cx - 1, 16, cx - 1, 48, 's1')                       # pole
        s.rect(cx - 3, 26, 6, 1, 's0')                                                             # ring
        # lantern
        s.rect(cx - 4, 14, 8, 1, 's0'); s.rect(cx - 5, 3, 10, 2, 's0'); s.rect(cx - 3, 1, 6, 2, 's0'); s.put(cx - 1, 0, 's0')
        glass = ['y2', 'y2', 'y1', 'y2'][f] if lit else 's2'
        s.rect(cx - 4, 5, 8, 9, glass)
        s.line(cx - 4, 5, cx - 4, 13, 's0'); s.line(cx + 3, 5, cx + 3, 13, 's0'); s.line(cx - 4, 9, cx + 3, 9, 's0') if not lit else None
        if lit:
            s.rect(cx - 3, 6, 6, 7, 'y1' if f != 2 else 'y0')
            fl = [(0, 0), (0, -1), (1, 0), (-1, -1)][f]
            s.rect(cx - 1 + fl[0], 8 + fl[1], 2, 4, 'y2'); s.put(cx + fl[0], 7 + fl[1], 'k'); s.put(cx - 1 + fl[0], 11, 'o1')
        else:
            s.rect(cx - 3, 6, 3, 3, 'k'); s.put(cx + 1, 11, 's1')
        s.line(cx - 3, 5, cx - 3, 13, 's1' if not lit else 'y2')
    s.f = 0
    return s

def campfire(lit=True):
    name = 'campfire' if lit else 'campfire_out'
    n = 4 if lit else 1
    s = new(name, 34, 34, n, [110, 100, 120, 100] if lit else None)
    for f in range(n):
        s.frame(f)
        cx, cy = 17, 26
        # stone ring (back half)
        stones = [(cx + math.cos(a) * 12, cy + math.sin(a) * 5.5) for a in [i * 2 * math.pi / 10 for i in range(10)]]
        for (x, y) in sorted(stones, key=lambda p: p[1]):
            if y < cy: ball(s, x, y, 3, 2.3, ['s0', 's1', 's2'])
        s.ellipse(cx + .5, cy + .5, 9, 3.6, 'w0')
        if lit:
            s.ellipse(cx + .5, cy + .5, 6, 2.4, 'r0')
        # logs
        thick(s, cx - 8, cy + 2, cx + 6, cy - 4, 'w2', 3); thick(s, cx - 7, cy + 2, cx + 7, cy - 4, 'w1', 1)
        thick(s, cx - 6, cy - 4, cx + 8, cy + 2, 'w2', 3); thick(s, cx - 6, cy - 3, cx + 8, cy + 3, 'w1', 1)
        s.put(cx - 8, cy + 2, 'w4'); s.put(cx + 8, cy + 2, 'w4')
        if lit:
            flame(s, cx, cy - 1, f, 1.25)
        else:
            for i in range(5): s.put(cx - 3 + i * 2, cy - 1 - (i % 2), 's1')
            s.put(cx - 1, cy - 4, 's2'); s.put(cx, cy - 7, 's2'); s.put(cx - 1, cy - 10, 's1')
        for (x, y) in sorted(stones, key=lambda p: p[1]):
            if y >= cy: ball(s, x, y, 3, 2.3, ['s0', 's1', 's2'])
    s.f = 0
    return s

# ------------------------------------------------------------------ mailbox, bench, furniture
def mailbox(flag=False):
    s, iso = mk('mailbox_flag' if flag else 'mailbox')
    iso.box(-1, -1, 0, 1, 1, 14, 'w3', 'w3', 'w1')
    iso.box(-6, -3, 14, 6, 3, 19, 'b1', 'b1', 'b0')
    for i in range(7):                                   # rounded lid
        a = math.pi * i / 6
        z = 19 + 3 * math.sin(a); y = -3 + 6 * (1 - math.cos(a)) / 2
    iso.quad([(-6, -3, 19), (6, -3, 19), (6, -2, 21), (-6, -2, 21)], 'b2')
    iso.quad([(-6, -2, 21), (6, -2, 21), (6, 2, 21), (-6, 2, 21)], 'b2')
    iso.quad([(-6, 2, 21), (6, 2, 21), (6, 3, 19), (-6, 3, 19)], 'b1')
    iso.quad([(6, 3, 14), (6, -3, 14), (6, -3, 19), (6, -2, 21), (6, 2, 21), (6, 3, 19)], 'b0')
    iso.line((6, 2, 15), (6, -2, 15), 'ol')               # door seam
    x, y = iso.pi(6, 0, 17); s.put(x, y, 'y1')
    if flag:
        iso.line((1, 3.2, 17), (1, 3.2, 25), 'ol'); iso.quad([(1, 3.2, 25), (-4, 3.2, 25), (-4, 3.2, 22), (1, 3.2, 22)], 'r1')
    else:
        iso.quad([(1, 3.2, 18), (-6, 3.2, 18), (-6, 3.2, 16), (1, 3.2, 16)], 'r1')
    return s

def bench(name, swap=False):
    s, iso = mk(name, swap)
    for X in (-11, 10):
        iso.box(X, -3, 0, X + 1, -2, 13, 'w2', 'w2', 'w1')                 # back legs
    iso.box(-12, -3, 9, 12, -2, 10, 'w3', 'w3', 'w1'); iso.box(-12, -3, 11.5, 12, -2, 12.5, 'w3', 'w3', 'w1')
    for X in (-11, 10):
        iso.box(X, 2, 0, X + 1, 3, 6, 'w2', 'w2', 'w1')
    for Y in (-2, 0, 2):
        iso.box(-12, Y - .9, 6, 12, Y + .9, 7, 'w4', 'w3', 'w2')
    iso.box(-12.5, -3, 7, -11.5, 3, 9, 's0', 's1', 's0'); iso.box(11, -3, 7, 12, 3, 9, 's0', 's1', 's0')
    return s

def table(name, kind='square'):
    s, iso = mk(name)
    if kind == 'round':
        iso.box(-1.5, -1.5, 0, 1.5, 1.5, 11, 'w2', 'w2', 'w1')
        iso.box(-4, -4, 0, 4, 4, 1, 'w2', 'w2', 'w1')
        for z in (11, 12):
            iso.disc((0, 0, z), 10, 'z', 'w2' if z == 11 else None)
        iso.disc((0, 0, 13), 10, 'z', 'w3')
        iso.disc((-1, -1, 13), 7, 'z', None, fn=lambda x, y: 'w4' if noise(x, y // 2, 1) < .25 else 'w3')
    else:
        for (X, Y) in ((-8, -8), (7, -8), (-8, 7), (7, 7)):
            iso.box(X, Y, 0, X + 1.5, Y + 1.5, 11, 'w2', 'w2', 'w1')
        iso.box(-9, -9, 11, 9, 9, 13, 'w4', 'w3', 'w2')
        for X in (-3, 3):
            iso.line((X, -9, 13), (X, 9, 13), 'w3')
        if kind == 'cloth':
            iso.box(-9.5, -9.5, 13, 9.5, 9.5, 13.2, 'k', 'r1', 'r0')
            iso.box(-9.5, -9.5, 9, 9.5, 9.5, 13, None, 'k', 's2')
            for X in range(-8, 9, 4):
                iso.line((X, 9.5, 9), (X, 9.5, 13), 'r1')
            x, y = iso.pi(0, 0, 14); ball(s, x, y - 1, 2.5, 2, ['r0', 'r1', 'r2'])
    return s

def chair(name, swap=False, back='-'):
    s, iso = mk(name, swap)
    by = -3.5 if back == '-' else 3.5
    def backrest():
        iso.box(-3.5, by - .5, 7, -2.5, by + .5, 16, 'w2', 'w2', 'w1'); iso.box(2.5, by - .5, 7, 3.5, by + .5, 16, 'w2', 'w2', 'w1')
        iso.box(-3.5, by - .5, 13, 3.5, by + .5, 15, 'w3', 'w3', 'w1'); iso.box(-3.5, by - .5, 10, 3.5, by + .5, 11, 'w3', 'w3', 'w1')
    for (X, Y) in ((-3.5, -3.5), (2.5, -3.5), (-3.5, 2.5), (2.5, 2.5)):
        iso.box(X, Y, 0, X + 1, Y + 1, 6, 'w2', 'w2', 'w1')
    if back == '-': backrest()
    iso.box(-4, -4, 6, 4, 4, 7.5, 'w4', 'w3', 'w2')
    if back == '+': backrest()
    return s

def stool():
    s, iso = mk('stool')
    for (X, Y) in ((-3, -3), (2, -3), (-3, 2), (2, 2)):
        iso.box(X, Y, 0, X + 1, Y + 1, 7, 'w2', 'w2', 'w1')
    iso.disc((0, 0, 7), 4.5, 'z', 'w2'); iso.disc((0, 0, 8), 4.5, 'z', 'w4'); iso.disc((-.5, -.5, 8), 2.5, 'z', 'w3')
    return s

def picnic_table(name, swap=False):
    s, iso = mk(name, swap)
    iso.box(-13, -10, 5, 13, -7, 6.5, 'w4', 'w3', 'w2')                       # far bench
    for X in (-9, 8):
        iso.line((X, -8, 0), (X, 4, 12), 'w1'); iso.line((X, 8, 0), (X, -4, 12), 'w2')
    iso.box(-14, -5, 11, 14, 5, 13, 'w4', 'w3', 'w2')
    for Y in (-2.5, 0, 2.5):
        iso.line((-14, Y, 13), (14, Y, 13), 'w3')
    iso.box(-13, 7, 5, 13, 10, 6.5, 'w4', 'w3', 'w2')                          # near bench
    for X in (-11, 10):
        iso.box(X, 8, 0, X + 1, 9, 5, 'w2', 'w2', 'w1')
    return s

# ------------------------------------------------------------------ boats
def hull(iso, L, W, H, bob, outer, inner_wall, floor, rim, stripe=None, bottom=None):
    n = 24
    xs = [-L + 2 * L * i / n for i in range(n + 1)]
    def w(X):
        t = (X + L) / (2 * L)                    # 0 bow (-X) .. 1 stern (+X)
        return W * (math.sin(min(1, t * 1.7) * math.pi / 2) * (1 - .15 * t))
    z0, z1 = bob, H + bob
    # far inner wall (seen from inside)
    for i in range(n):
        a, b = xs[i], xs[i + 1]
        iso.quad([(a, -w(a), z1), (b, -w(b), z1), (b, -w(b) * .8, z0 + 2), (a, -w(a) * .8, z0 + 2)], inner_wall)
    # floor
    iso.quad([(x, -w(x) * .8, z0 + 2) for x in xs] + [(x, w(x) * .8, z0 + 2) for x in xs[::-1]], floor)
    # stern transom (faces +X: shaded)
    iso.quad([(L, w(L), z1), (L, -w(L), z1), (L, -w(L) * .8, z0), (L, w(L) * .8, z0)], outer[0])
    # near outer hull
    for i in range(n):
        a, b = xs[i], xs[i + 1]
        k = outer[1]
        iso.quad([(a, w(a), z1), (b, w(b), z1), (b, w(b) * .8, z0), (a, w(a) * .8, z0)], k)
        if bottom:
            iso.quad([(a, w(a) * .85, z0 + 1.5), (b, w(b) * .85, z0 + 1.5), (b, w(b) * .8, z0), (a, w(a) * .8, z0)], bottom)
        if stripe:
            iso.line((a, w(a), z1 - 2), (b, w(b), z1 - 2), stripe)
    for i in range(n):                                            # gunwale rim
        a, b = xs[i], xs[i + 1]
        iso.line((a, w(a), z1), (b, w(b), z1), rim); iso.line((a, -w(a), z1), (b, -w(b), z1), rim)
    return w

def ripples(s, iso, L, W, f):
    for i in range(-L - 2, L + 4, 5):
        X = i + (f % 2) * 2
        x, y = iso.pi(X, W + 2, 0)
        s.put(x, y, 'b2'); s.put(x + 1 + f % 2, y, 'b2')
        x, y = iso.pi(X + 2, -W - 2, 0)
        s.put(x, y, 'b2')

def rowboat():
    BOB = [0, 1, 1.5, 1]
    s, iso = mk('rowboat', frames=4, dur=[200, 180, 200, 180])
    for f in range(4):
        s.frame(f)
        z = BOB[f]
        w = hull(iso, 13, 7, 6, z, ('w1', 'w2'), 'w3', 'w1', 'w4', stripe='r1')
        for X in (-3, 5):
            iso.box(X - 1, -w(X) * .9, z + 4, X + 1, w(X) * .9, z + 5, 'w4', 'w3', 'w2')
        iso.line((-8, -9, z + 5), (6, 3, z + 6), 'w3'); iso.line((-9, -10, z + 5), (-12, -12, z + 4), 'w2')   # oar
        ripples(s, iso, 13, 7, f)
    s.f = 0
    return s

def fishing_boat():
    BOB = [0, 1, 1.5, 1]
    s, iso = mk('fishing_boat', frames=4, dur=[240, 200, 240, 200])
    for f in range(4):
        s.frame(f)
        z = BOB[f]
        w = hull(iso, 20, 9, 8, z, ('s1', 'k'), 's2', 'w2', 'w3', stripe='b0', bottom='r1')
        iso.box(4, -5, z + 2, 13, 5, z + 15, 'w4', 'k', 's2')                         # cabin
        iso.quad([(4.5, 5, z + 9), (8, 5, z + 9), (8, 5, z + 12), (4.5, 5, z + 12)], 'b1')
        iso.quad([(9, 5, z + 9), (12.5, 5, z + 12), (12.5, 5, z + 9)], 'b1')
        iso.quad([(13, 3, z + 10), (13, -3, z + 10), (13, -3, z + 13), (13, 3, z + 13)], 'b0')
        iso.box(3, -6, z + 15, 14, 6, z + 16.5, 'r2', 'r1', 'r0')                        # roof
        iso.line((-6, 0, z + 2), (-6, 0, z + 30), 'w1'); iso.line((-7, 0, z + 2), (-7, 0, z + 30), 'w3')  # mast
        iso.line((-6, 0, z + 28), (-18, 0, z + 9), 's1')                                 # rigging
        iso.line((-6, 0, z + 26), (3, 0, z + 16), 's1')
        x, y = iso.pi(-6, 0, z + 31); s.put(x, y, 'r1'); s.put(x + 1, y, 'r1'); s.put(x + 2, y + 1, 'r1')
        for (X, Y) in ((-12, -2), (-9, 2)):                                               # crates/nets
            x, y = iso.pi(X, Y, z + 3); ball(s, x, y - 1, 3, 2, ['w1', 'w2', 'w3'])
        ripples(s, iso, 20, 9, f)
    s.f = 0
    return s

def tent(name, ramp=('g1', 'g2', 'g3')):
    s, iso = mk(name)
    L, Wd, Hh = 14, 11, 18
    iso.quad([(-L, 0, Hh), (L, 0, Hh), (L, Wd, 0), (-L, Wd, 0)], ramp[2])        # near slope (lit)
    iso.quad([(L, -Wd, 0), (L, Wd, 0), (L, 0, Hh)], ramp[0])                     # front gable (shaded)
    iso.quad([(L, -4, 0), (L, 4, 0), (L, 0, 10)], 'ol')                            # door opening
    iso.quad([(L, 0, 10), (L, 4, 0), (L, 5.5, 0)], ramp[1])                        # door flap
    for X in (-7, 0, 7):
        iso.line((X, 0, Hh), (X, Wd, 0), ramp[1])                                 # seams
    iso.line((-L - 1, 0, Hh), (L + 2, 0, Hh + .5), 'w1')                          # ridge pole
    iso.line((L + 2, 0, Hh + 1), (L + 2, 0, 0), 'w2')
    iso.line((L + 2, 0, Hh), (L + 9, 0, 0), 's1'); iso.line((-L, Wd, 0), (-L - 3, Wd + 4, 0), 's1')   # guy ropes
    x, y = iso.pi(L + 9, 0, 0); s.put(x, y, 'w1'); x, y = iso.pi(-L - 3, Wd + 4, 0); s.put(x, y, 'w1')
    return s

if __name__ == '__main__':
    emit(signpost('signpost'))
    emit(signpost('signpost_arrows', 'arrows'))
    emit(signpost('notice_board', 'notice'))
    emit(lamp_post(True))
    emit(lamp_post(False))
    emit(campfire(True))
    emit(campfire(False))
    done(mailbox(False))
    done(mailbox(True))
    done(bench('bench_a'))
    done(bench('bench_b', swap=True))
    done(table('table_square'))
    done(table('table_round', 'round'))
    done(table('table_cloth', 'cloth'))
    done(chair('chair_a', back='-'))
    done(chair('chair_b', swap=True, back='-'))
    done(chair('chair_a_back', back='+'))
    done(chair('chair_b_back', swap=True, back='+'))
    done(stool())
    done(picnic_table('picnic_table_a'))
    done(picnic_table('picnic_table_b', swap=True))
    done(rowboat(), no_outline=('b2', 'b1'))
    done(fishing_boat(), no_outline=('b2', 'b1'))
    done(tent('tent', ('g1', 'g2', 'g3')))
    done(tent('tent_canvas', ('w2', 'w3', 'w4')))
    review('village', scale=3)

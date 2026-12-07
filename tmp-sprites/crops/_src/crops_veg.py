"""Vegetables: tomato, carrot, potato, pumpkin, strawberry, cabbage, lettuce, onion, pepper."""
from cropkit import *

LEAF = ('g3', 'g2', 'g1')
DRY = ('w4', 'w3', 'w2')


def cotyledon(c, h=2, k1='g3', k2='g4'):
    c.ol = None
    c.line(0, 0, 0, -h, 'g2'); c.put(-1, -h - 1, k2); c.put(-2, -h - 1, k2); c.put(1, -h - 1, k1); c.put(2, -h, k1)


def fruit(c, x, y, r_, ramp, hl=None):
    c.blob(x, y, r_, r_, ramp)
    if hl: c.put(FL(x - r_ * .5), FL(y - r_ * .5), hl)


def small_flower(c, x, y, petal='k', mid='y1'):
    c.put(x, y, mid); c.put(x - 1, y, petal); c.put(x + 1, y, petal); c.put(x, y - 1, petal); c.put(x, y + 1, petal)


# ---------------------------------------------------------------- tomato (staked)
def tomato(c, st, r, i, s):
    if st == 'sprout': return cotyledon(c)
    dead = st == 'dead'
    ramp = DRY if dead else LEAF
    if st == 'growing':
        c.line(0, 0, 0, -7, 'g2')
        c.blob(-2, -6, 3, 2, ramp); c.blob(2, -4, 3, 2, ramp); c.blob(0, -9, 2, 2, ramp)
        return
    c.layer('back')
    c.line(2, 1, 2, -21, 'w3'); c.line(3, 1, 3, -21, 'w1')          # stake
    c.layer('px')
    h = 18 if not dead else 12
    for cx, cy, rx, ry in ((-3, -5, 4, 3), (3, -8, 4, 3), (-2, -12, 4, 3), (2, -15, 3, 3), (-1, -18, 3, 2)):
        if dead and cy < -h: continue
        c.blob(cx + r.randint(-1, 0), cy * (1 if not dead else .8) + (2 if dead else 0), rx, ry - (1 if dead else 0), ramp, 'g4' if not dead else None, seed=i)
    c.line(0, 0, 0, -3, 'g1' if not dead else 'w2')
    if st in ('mature', 'ripe'):
        spots = [(-4, -6), (4, -9), (-3, -13), (2, -16), (5, -4)]
        for j, (fx, fy) in enumerate(spots[: 4 + (i % 2)]):
            c.layer('top')
            if st == 'ripe' or j == 0:
                ramp_f = ('r2', 'r1', 'r0') if st == 'ripe' else ('g4', 'g3', 'g2')
                if st == 'mature' and j: ramp_f = ('g4', 'g3', 'g2')
                fruit(c, fx, fy, 1.6, ramp_f, 'k' if st == 'ripe' else None)
                c.put(fx, fy - 2, 'g1')
            else:
                fruit(c, fx, fy, 1.4, ('g4', 'g4', 'g3'))
            c.layer('px')
        if st == 'mature': small_flower(c, -1, -19, 'y1', 'y0')
    if dead:
        c.layer('top'); fruit(c, -3, -1, 1.5, ('w3', 'w2', 'w1')); c.layer('px')


TOMATO = Crop('tomato', tomato, [(.3, .3), (.72, .3), (.3, .72), (.72, .72)], H=60, amp=2, seedk='y2')


# ---------------------------------------------------------------- carrot
def carrot(c, st, r, i, s):
    if st == 'sprout':
        c.ol = None; c.line(0, 0, -1, -3, 'g3'); c.line(0, 0, 1, -2, 'g4'); return
    dead = st == 'dead'
    h = {'growing': 6, 'mature': 10, 'ripe': 11, 'dead': 4}[st]
    stem, fl, fd = ('w2', 'w4', 'w3') if dead else ('g2', 'g4', 'g3')
    if st == 'growing': c.ol = 'g0'
    for j, dx in enumerate((-4, -2, 0, 2, 4)):
        if dead:
            tip = (dx * 1.6, -h + abs(dx) // 2)
        else:
            tip = (dx * 1.1 + r.uniform(-.5, .5), -h + abs(dx) * .6 + r.randint(0, 1))
        c.curve(0, 0, tip[0], tip[1], dx * .3, stem)
        fx, fy = FL(tip[0] + .5), FL(tip[1] + .5)
        for ex, ey in ((0, 0), (-1, 0), (1, 0), (0, -1), (-1, 1), (1, 1), (0, 2)):
            if (ex + ey + j) % 3 or (ex, ey) == (0, 0):
                c.put(fx + ex, fy + ey, fl if ex < 1 and ey < 1 else fd)
    if st == 'ripe' or st == 'mature':
        c.layer('top')
        w = 1 if st == 'mature' else 2
        for x in range(-w, w + 1): c.put(x, 0, 'o1'); c.put(x, 1, 'o1' if abs(x) < w or w == 1 else None)
        c.put(-w, 0, 'y1'); c.put(w, 1 if w == 1 else 0, 'r1')
        c.layer('px')


CARROT = Crop('carrot', carrot, grid([.14, .38, .62, .86], RIDGES, .02, 'carrot'), H=56, amp=2, seedk='y0')


# ---------------------------------------------------------------- potato
def potato(c, st, r, i, s):
    if st == 'sprout': return cotyledon(c, 1)
    dead = st == 'dead'
    ramp = {'growing': LEAF, 'mature': LEAF, 'ripe': ('y1', 'g4', 'g3'), 'dead': DRY}[st]
    if st == 'growing':
        c.blob(-2, -3, 3, 2, ramp); c.blob(2, -3, 3, 2, ramp); c.blob(0, -5, 2, 2, ramp); return
    if dead:
        c.blob(-3, -1, 3, 1.5, ramp); c.blob(2, -1, 3, 1.5, ramp)
        c.line(0, 0, -2, -4, 'w2'); c.line(0, 0, 2, -3, 'w2'); return
    for cx, cy, rx, ry in ((-4, -3, 4, 3), (4, -3, 4, 3), (0, -6, 4, 3), (-2, -9, 3, 2), (3, -8, 3, 2)):
        c.blob(cx, cy * (.8 if st == 'ripe' else 1), rx, ry, ramp, 'g4' if st == 'mature' else 'y0', seed=i + 7)
    if st == 'mature':
        for fx, fy in ((-2, -11), (3, -10), (0, -8)):
            small_flower(c, fx, fy, 'k', 'y1')
    if st == 'ripe':
        c.layer('top')
        for px, py in ((-5, 1), (4, 2)):
            c.blob(px, py, 2.2, 1.6, ('p1', 'p0', 'w2'))
            c.put(px + 1, py, 'w2')
        c.layer('px')


POTATO = Crop('potato', potato, [(.25, .25), (.75, .25), (.25, .75), (.75, .75), (.5, .5)], H=56, amp=2, seedk='p0')


# ---------------------------------------------------------------- pumpkin (one sprawling vine)
def pumpkin(c, st, r, i, s):
    if st == 'sprout': return cotyledon(c, 2)
    dead = st == 'dead'
    ramp = DRY if dead else LEAF
    vine = 'w2' if dead else 'g1'
    c.layer('under')
    spread = {'growing': 9, 'mature': 20, 'ripe': 22, 'dead': 18}[st]
    for ang in (0.3, 2.0, 3.5, 5.0):
        ex, ey = math.cos(ang) * spread, math.sin(ang) * spread * .5
        c.curve(0, 0, ex, ey, 3, vine)
    c.layer('px')
    leaves = [(-8, -4), (8, -3), (-14, 2), (13, 3), (0, -7), (-4, 5), (6, 6), (-18, -1), (17, -1), (3, -2)]
    n = {'growing': 3, 'mature': 10, 'ripe': 10, 'dead': 7}[st]
    for j, (lx, ly) in enumerate(leaves[:n]):
        sc = .6 if st == 'growing' else 1
        lx, ly = lx * sc, ly * sc
        rx, ry = (4, 3) if not dead else (3, 1.5)
        c.blob(lx, ly - (3 if not dead else 1), rx, ry, ramp, 'g4' if not dead else None, seed=j)
        c.put(lx, ly - 3, 'g1' if not dead else 'w2'); c.line(lx, ly, lx, ly - 2, vine)
    if st == 'growing':
        small_flower(c, 2, -5, 'y1', 'o1')
    if st in ('mature', 'ripe'):
        c.layer('top')
        big = st == 'ripe'
        for (px, py, rx, ry) in ([(1, 3, 7, 5), (-12, 7, 4, 3)] if big else [(1, 3, 4, 3)]):
            base, dark, hl = ('o1', 'r1', 'y1') if big else ('g3', 'g1', 'g4')
            def fn(x, y, px=px, py=py, rx=rx, ry=ry):
                d = (x + .5 - px) / rx + (y + .5 - py) / ry
                k = hl if d < -0.75 else (dark if d > 0.75 else base)
                if abs((x + .5 - px)) in (rx * .45 + .5, ) or (x - px) in (-FL(rx * .5), FL(rx * .5) - 1 + (rx > 5)):
                    if abs(y + .5 - py) < ry * .75: k = dark
                return k
            c.ellipse(px, py, rx, ry, None, fn)
            c.put(px, py - ry - 1, 'w1'); c.put(px, py - ry, 'w1'); c.put(px + 1, py - ry - 2, 'g2')
        c.layer('px')
    if dead:
        c.layer('top')
        c.ellipse(2, 2, 4, 2.5, None, lambda x, y: 'w2' if x < 2 else 'w1'); c.put(2, -1, 'w0')
        c.layer('px')


PUMPKIN = Crop('pumpkin', pumpkin, [(.5, .5)], H=56, amp=2, seedk='y2')


# ---------------------------------------------------------------- strawberry
def strawberry(c, st, r, i, s):
    if st == 'sprout': return cotyledon(c, 1)
    dead = st == 'dead'
    ramp = DRY if dead else LEAF
    if st == 'growing':
        c.blob(-2, -2, 2, 1.5, ramp); c.blob(2, -2, 2, 1.5, ramp); c.blob(0, -4, 2, 1.5, ramp); return
    if dead:
        c.blob(-2, -1, 2.5, 1.2, ramp); c.blob(2, -1, 2.5, 1.2, ramp); return
    for cx, cy in ((-4, -2), (4, -2), (0, -4), (-2, -6), (3, -6), (0, -1)):
        c.blob(cx, cy, 2.5, 2, ramp, 'g4', seed=i)
        c.put(cx, cy, 'g1')
    if st == 'mature':
        small_flower(c, -2, -8, 'k', 'y1'); small_flower(c, 3, -7, 'k', 'y1')
        c.layer('top'); c.put(-5, 0, 'g4'); c.put(-5, 1, 'g4'); c.layer('px')
    if st == 'ripe':
        c.layer('top')
        for bx, by in ((-5, 0), (5, 0), (1, 1), (-1, -5)):
            c.put(bx, by - 1, 'g2')
            for (ex, ey, k) in ((-1, 0, 'r1'), (0, 0, 'r2'), (1, 0, 'r1'), (-1, 1, 'r1'), (0, 1, 'r1'), (1, 1, 'r0'), (0, 2, 'r0')):
                c.put(bx + ex, by + ey, k)
            c.put(bx - 1, by, 'r2'); c.put(bx, by + 1, 'y2')
        c.layer('px')


STRAWBERRY = Crop('strawberry', strawberry, grid([.2, .5, .8], [.2, .5, .8], .02, 'straw'), H=56, amp=2, seedk='y2')


# ---------------------------------------------------------------- cabbage
def cabbage(c, st, r, i, s):
    if st == 'sprout': return cotyledon(c, 1)
    dead = st == 'dead'
    outer = ('g2', 'g1', 'g0') if not dead else ('w3', 'w2', 'w1')
    size = {'growing': .6, 'mature': .9, 'ripe': 1.0, 'dead': .8}[st]
    for ang in range(0, 360, 60):
        a = math.radians(ang + i * 20)
        lx, ly = math.cos(a) * 5 * size, math.sin(a) * 2.5 * size - 2 * size
        c.blob(lx, ly, 4 * size + .5, 2.5 * size + .5, outer, None if dead else 'g3', seed=ang)
    if dead:
        c.blob(0, -2, 3, 2, ('w4', 'w3', 'w2')); c.put(1, -2, 'w1'); return
    if st == 'growing':
        c.blob(0, -3, 2.5, 2, ('g4', 'g3', 'g2')); return
    hr = 3.5 if st == 'mature' else 5
    c.layer('top')
    head = ('y2', 'g4', 'g3')
    c.blob(0, -hr - 1, hr, hr * .85, head)
    c.curve(-1, -1, -hr + 1, -hr * 1.6, -1, 'g3'); c.curve(1, -1, hr - 1, -hr * 1.5, 1, 'g3')
    c.line(0, -1, 0, -hr, 'g3')
    c.layer('px')


CABBAGE = Crop('cabbage', cabbage, [(.28, .28), (.72, .28), (.28, .72), (.72, .72)], H=56, amp=2, seedk='y2')


# ---------------------------------------------------------------- lettuce
def lettuce(c, st, r, i, s):
    if st == 'sprout': return cotyledon(c, 1, 'g4', 'g4')
    dead = st == 'dead'
    size = {'growing': .55, 'mature': .85, 'ripe': 1.0, 'dead': .7}[st]
    ramps = [('g3', 'g2', 'g1'), ('g4', 'g3', 'g2'), ('y2', 'g4', 'g3')] if not dead else [('w3', 'w2', 'w1'), ('w4', 'w3', 'w2')]
    rings = [(5, 2.6, 0), (3.2, 1.8, -2), (1.6, 1.2, -4)]
    for j, (rx, ry, oy) in enumerate(rings[:len(ramps)]):
        for ang in range(0, 360, 72 if j < 2 else 120):
            a = math.radians(ang + j * 36 + i * 15)
            lx, ly = math.cos(a) * rx * size, math.sin(a) * ry * size + oy * size - 1
            c.blob(lx, ly, 2.6 * size + .6, 1.8 * size + .6, ramps[j])
            if not dead: c.put(lx + 1, ly + 1, ramps[j][2])   # ruffle notch
    if dead: c.ol = 'w0'


LETTUCE = Crop('lettuce', lettuce, grid([.2, .5, .8], [.2, .5, .8], .02, 'lettuce'), H=56, amp=2, seedk='y2')


# ---------------------------------------------------------------- onion (red)
def onion(c, st, r, i, s):
    if st == 'sprout':
        c.ol = None; c.line(0, 0, 0, -3, 'g3'); c.line(1, 0, 2, -2, 'g4'); return
    dead = st == 'dead'
    h = {'growing': 7, 'mature': 11, 'ripe': 9, 'dead': 4}[st]
    if st == 'growing': c.ol = 'g0'
    for j, dx in enumerate((-2, 0, 2)):
        kk = ('g3', 'g2', 'g3')[j] if not dead else 'w3'
        if st == 'ripe' and j == 2:        # top flopped over, yellowing
            c.line(0, -2, 4, -5, 'g4'); c.line(4, -5, 6, -4, 'y1'); continue
        tip = (dx * .8, -h - (j == 1) * 2 + r.randint(0, 1))
        if dead: tip = (dx * 2, -h)
        c.line(0, -1, tip[0], tip[1], kk)
        if st == 'ripe': c.put(tip[0], tip[1], 'y1')
    if st in ('mature', 'ripe'):
        c.layer('top')
        rr = 1.5 if st == 'mature' else 2.4
        c.blob(0, -1, rr + .3, rr * .8, ('r2', 'r1', 'r0'))
        c.put(0, -1 - FL(rr * .8) - 1, 'r1' if st == 'ripe' else None)
        c.layer('px')


ONION = Crop('onion', onion, grid([.14, .38, .62, .86], RIDGES, .02, 'onion'), H=56, amp=2, seedk='k')


# ---------------------------------------------------------------- pepper
def pepper(c, st, r, i, s):
    if st == 'sprout': return cotyledon(c)
    dead = st == 'dead'
    ramp = DRY if dead else ('g3', 'g1', 'g0')
    if st == 'growing':
        c.line(0, 0, 0, -6, 'g1'); c.blob(-2, -5, 2.5, 2, ramp); c.blob(2, -6, 2.5, 2, ramp); c.blob(0, -8, 2, 1.5, ramp); return
    if dead:
        c.line(0, 0, -2, -7, 'w2'); c.line(0, -3, 3, -6, 'w2'); c.blob(-3, -1, 2, 1, DRY); c.blob(3, -1, 2, 1, DRY)
        c.layer('top'); c.line(1, 0, 3, 0, 'w1'); c.layer('px'); return
    c.line(0, 0, 0, -6, 'g1')
    for cx, cy, rx, ry in ((-4, -6, 3.5, 3), (4, -7, 3.5, 3), (0, -10, 4, 3), (-2, -14, 3, 2.5), (3, -13, 3, 2.5)):
        c.blob(cx, cy, rx, ry, ramp, 'g2', seed=i + 3)
    if st == 'mature':
        small_flower(c, -2, -16, 'k', 'y1')
    cols = [('r2', 'r1', 'r0'), ('y1', 'o1', 'r1'), ('r2', 'r1', 'r0'), ('y2', 'y1', 'y0')]
    c.layer('top')
    for j, (px, py) in enumerate(((-5, -4), (4, -5), (0, -8), (-1, -3))):
        if st == 'mature' and j > 2: break
        lt, md, dk = cols[(j + i) % 4] if st == 'ripe' else ('g4', 'g3', 'g2')
        c.put(px, py - 1, 'g1')
        c.put(px, py, lt); c.put(px + 1, py, md); c.put(px, py + 1, md); c.put(px + 1, py + 1, dk)
        c.put(px, py + 2, md); c.put(px + 1, py + 2, dk); c.put(px + 1, py + 3, dk)
    c.layer('px')


PEPPER = Crop('pepper', pepper, [(.3, .3), (.72, .3), (.3, .72), (.72, .72)], H=56, amp=2, seedk='y2')

ALL = [TOMATO, CARROT, POTATO, PUMPKIN, STRAWBERRY, CABBAGE, LETTUCE, ONION, PEPPER]
if __name__ == '__main__':
    import sys
    for cr in ALL:
        if len(sys.argv) < 2 or cr.name in sys.argv[1:]:
            cr.build()

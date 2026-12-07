"""Grains: wheat, corn, rice paddy."""
from cropkit import *


# ---------------------------------------------------------------- wheat
def wheat(c, st, r, i, s):
    if st == 'sprout':
        c.ol = None
        c.line(0, 0, -1, -3, 'g3'); c.line(1, 0, 2, -2, 'g4'); c.put(0, 0, 'g2')
        return
    n, h, stalk, head = {'growing': (4, 7, 'g2', None), 'mature': (5, 13, 'g2', 'g4'),
                         'ripe': (5, 14, 'y0', 'y1'), 'dead': (4, 8, 'w2', 'w3')}[st]
    if st == 'growing': c.ol = 'g0'
    xs = [-2, 2, -1, 1, 0][:n]
    for j, x0 in enumerate(xs):
        hh = h + r.randint(-1, 1) - abs(x0) // 2
        tx = x0 * 1.6 + r.uniform(-.4, .4)
        if st == 'dead':
            if j % 2:   # broken, bent over
                c.line(x0, 0, x0, -4, stalk); c.line(x0, -4, x0 + 3 * (1 if x0 >= 0 else -1), -2, 'w3')
                continue
        c.curve(x0 * .5, 0, tx, -hh, x0 * .3, stalk if j % 2 == 0 or st != 'growing' else 'g3')
        if head:
            tx, ty = FL(tx + .5), -hh
            hl = {'g4': 'g4', 'y1': 'y2', 'w3': 'w4'}[head]
            dk = {'g4': 'g3', 'y1': 'y0', 'w3': 'w2'}[head]
            for k in range(4):
                c.put(tx, ty + k, head); c.put(tx - 1, ty + k + 1, hl if k < 2 else head)
                c.put(tx + 1, ty + k + 1, dk if k > 0 else None)
            c.put(tx, ty - 1, hl)
    if st in ('growing', 'mature'):
        c.line(0, 0, -3, -3, 'g3'); c.line(0, 0, 3, -2, 'g1')
    if st == 'ripe':
        c.line(0, 0, -3, -2, 'y0'); c.line(0, 0, 3, -2, 'w3')


WHEAT = Crop('wheat', wheat, grid([.12, .32, .52, .72, .9], RIDGES, .03, 'wheat'), H=56, amp=2,
             merge=True, seedk='y1')


# ---------------------------------------------------------------- corn
def corn_leaf(c, x, y, side, ln, droop, kl, kd):
    """arching leaf: rises out of the stalk, then droops; thick at the base, tapering"""
    p0 = (x, y); p1 = (x + side * ln * .55, y - 5 + droop * .3); p2 = (x + side * ln, y + droop)
    pts = c.qcurve(p0, p1, p2, None)
    for j, (px, py) in enumerate(pts):
        if j < len(pts) * .6: c.put(px, py + 1, kd)
    c.poly(pts, kl)


def corn(c, st, r, i, s):
    if st == 'sprout':
        c.ol = None
        c.line(0, 0, 0, -3, 'g2'); c.line(0, -2, -2, -4, 'g4'); c.line(0, -1, 2, -3, 'g3')
        return
    dead = st == 'dead'
    h = {'growing': 14, 'mature': 30, 'ripe': 32, 'dead': 22}[st] + r.randint(-2, 2)
    k1, k2 = ('w3', 'w2') if dead else ('g3', 'g2')
    kl, kd = ('w3', 'w2') if dead else ('g3', 'g1')
    lean = r.choice([-1, 1]) * (3 if dead else 0)
    c.line(0, 0, lean, -h, k1); c.line(1, 0, 1 + lean, -h, k2 if not dead else 'w1')
    ys = list(range(5, h - 4, 6))
    for j, ly in enumerate(ys):
        side = -1 if (j + i) % 2 else 1
        ln = 9 - j // 2 if st != 'growing' else 6
        x = (lean * ly / h) + (1 if side > 0 else 0)
        corn_leaf(c, x, -ly, side, ln, (7 if dead else 3), kl, kd)
    tx = lean
    if st in ('mature', 'ripe', 'dead'):
        tk = {'mature': 'g4', 'ripe': 'y1', 'dead': 'w3'}[st]
        c.line(tx, -h, tx, -h - 3, tk); c.put(tx - 1, -h - 2, tk); c.put(tx - 2, -h - 1, tk)
        c.put(tx + 1, -h - 2, 'y0' if st == 'ripe' else tk); c.put(tx + 2, -h - 1, 'y0' if st == 'ripe' else tk)
    if st in ('mature', 'ripe'):
        ey = -h // 2 - 2
        side = 1 if i % 2 else -1
        ex = 2 if side > 0 else -2
        husk, hd = ('g4', 'g2') if st == 'mature' else ('y2', 'y0')
        c.layer('top')
        for k in range(6):
            c.put(ex, ey + k, husk); c.put(ex + side, ey + k + 1, hd if k < 4 else None)
        if st == 'ripe':
            c.put(ex, ey, 'y1'); c.put(ex, ey + 1, 'y1'); c.put(ex + side, ey + 1, 'y1')
            c.put(ex + side, ey - 1, 'w3'); c.put(ex + 2 * side, ey - 2, 'w3')
        else:
            c.put(ex + side, ey - 1, 'g4')
        c.layer('px')
    if dead:
        c.line(lean, -h // 2, lean - 2, -h // 2 + 4, 'w4')


CORN = Crop('corn', corn, grid([.25, .55, .85], [.22, .52, .82], 0, 'corn'), H=80, amp=2, seedk='y1')


# ---------------------------------------------------------------- rice paddy
def rice_seed(c, r, i):
    c.layer('under'); c.ol = None
    c.put(0, 0, 'y2'); c.put(-2, 0, 'b2'); c.put(2, 0, 'b2')
    if i % 2: c.put(1, -1, 'g4')


def rice(c, st, r, i, s):
    c.layer('under')
    c.put(-3, 0, 'b2'); c.put(-2, 1, 'b2'); c.put(3, 0, 'b2'); c.put(2, 1, 'b2')
    c.layer('px')
    if st == 'sprout':
        c.ol = None
        c.line(0, 0, -1, -3, 'g3'); c.line(1, 0, 1, -4, 'g4'); c.line(1, 0, 3, -2, 'g2')
        return
    if st == 'dead':
        c.ol = None
        c.under.clear(); c.layer('px')
        for x0 in (-2, 0, 2):
            c.line(x0, 0, x0, -1 - (x0 == 0), 'w3'); c.put(x0, 0, 'w1')
        return
    h = {'growing': 8, 'mature': 13, 'ripe': 13}[st]
    blades = 'g2' if st != 'ripe' else 'g3'
    c.ol = 'g0' if st == 'growing' else 'ol'
    for j, x0 in enumerate((-2, -1, 0, 1, 2)):
        hh = h - abs(x0) + r.randint(-1, 1)
        c.curve(x0 * .4, 0, x0 * 2, -hh, x0 * .5, blades if j % 2 else ('g3' if st != 'ripe' else 'g4'))
    if st in ('mature', 'ripe'):
        pk, ph = ('g4', 'g3') if st == 'mature' else ('y1', 'y0')
        for x0, side in ((-1, -1), (1, 1)):
            base = (x0, 0); top = (x0 * 2 + side, -h - 2)
            c.curve(base[0], 0, top[0], top[1], 0, 'g3' if st == 'mature' else 'y0')
            pts = c.qcurve(top, (top[0] + side * 4, top[1] - 1), (top[0] + side * 5, top[1] + 5), None, n=8)
            for j, (px, py) in enumerate(pts):
                c.put(px, py, pk); c.put(px + side, py + 1, ph if j % 2 else pk)
                if st == 'ripe' and j % 3 == 1: c.put(px - side, py, 'y2')


RICE = Crop('rice', rice, grid([.18, .4, .62, .84], [.17, .39, .61, .83], .02, 'rice'), H=56, amp=2,
            merge=True, paddy=True, seed=rice_seed)

if __name__ == '__main__':
    for cr in (WHEAT, CORN, RICE):
        cr.build()

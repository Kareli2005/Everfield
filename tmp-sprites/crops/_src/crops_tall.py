"""Tall / structured crops: sunflower, grapes on trellis, cotton."""
from cropkit import *
from crops_veg import cotyledon, small_flower, LEAF, DRY


# ---------------------------------------------------------------- sunflower
def sun_leaf(c, x, y, side, ramp):
    c.blob(x + side * 3, y + 1, 3, 2, ramp)
    c.line(x, y, x + side * 3, y + 1, ramp[2])


def sunflower(c, st, r, i, s):
    if st == 'sprout': return cotyledon(c, 3)
    dead = st == 'dead'
    ramp = DRY if dead else LEAF
    h = {'growing': 14, 'mature': 30, 'ripe': 36, 'dead': 28}[st] + r.randint(-2, 2)
    k1, k2 = ('w3', 'w2') if dead else ('g2', 'g1')
    c.line(0, 0, 0, -h, k1); c.line(1, 0, 1, -h, k2)
    for j, ly in enumerate(range(5, h - 4, 6)):
        side = -1 if (j + i) % 2 else 1
        sun_leaf(c, (0 if side < 0 else 1), -ly + (3 if dead else 0), side, ramp)
    if st == 'growing':
        c.blob(0.5, -h - 1, 2, 1.5, LEAF); return
    if st == 'mature':                                   # bud just opening
        c.blob(.5, -h - 2, 3, 2.5, ('g3', 'g2', 'g1'))
        for px in (-2, 0, 2): c.put(px, -h - 5, 'y1')
        c.put(-3, -h - 3, 'y1'); c.put(4, -h - 3, 'y1')
        return
    if dead:                                             # head drooped, petals gone
        c.layer('top')
        hx, hy = 3, -h + 2
        c.line(1, -h, hx, hy - 1, 'w2')
        c.blob(hx + 1, hy + 2, 3, 3, ('w2', 'w1', 'w0'))
        c.layer('px'); return
    c.layer('top')
    cx, cy = .5, -h - 4
    def petal(x, y):
        d = (x + .5 - cx) / 6 + (y + .5 - cy) / 6
        return 'y2' if d < -0.5 else ('y0' if d > 0.45 else 'y1')
    for ang in range(0, 360, 30):
        a = math.radians(ang + (15 if i % 2 else 0))
        px, py = cx + math.cos(a) * 4.6, cy + math.sin(a) * 4.6
        c.put(px, py, petal(px, py)); c.put(cx + math.cos(a) * 3.5, cy + math.sin(a) * 3.5, petal(px, py))
    c.ellipse(cx, cy, 4.2, 4.2, None, petal)
    c.ellipse(cx, cy, 2.6, 2.6, None, lambda x, y: 'w2' if (x + y) % 3 == 0 else ('w0' if x + .5 > cx and y + .5 > cy else 'w1'))
    c.layer('px')


SUNFLOWER = Crop('sunflower', sunflower, [(.3, .3), (.72, .28), (.28, .72), (.7, .7)], H=84, amp=2, seedk='w0')


# ---------------------------------------------------------------- grapes on trellis (one structure)
P1, P2 = (-13, -6), (13, 6)                 # trellis posts along the tile's u axis (base offsets)
WIRES = (12, 22)


def trellis(c, dead=False):
    c.layer('back')
    for (px, py) in (P1, P2):
        for y in range(py - 27, py + 1):
            c.put(px, y, 'w3'); c.put(px + 1, y, 'w1')
        c.put(px, py - 28, 'w2'); c.put(px + 1, py - 28, 'w1')
        if dead: c.put(px, py - 28, 'k'); c.put(px + 1, py - 28, 'k')
    for wh in WIRES:
        c.line(P1[0] + 2, P1[1] - wh, P2[0] - 1, P2[1] - wh, 's1')
    c.layer('px')


def wire_y(x, wh):
    t = (x - P1[0]) / (P2[0] - P1[0])
    return P1[1] + (P2[1] - P1[1]) * t - wh


def grape_seed(c, r, i):
    from cropkit import seed_mound
    trellis(c); seed_mound(c, 'w0')


def bunch(c, x, y, ramp):
    """inverted-triangle grape bunch, berries in a checker of mid/dark with lit top-left"""
    lt, md, dk = ramp
    c.put(x, y - 1, 'w1')
    for j, (x0, w) in enumerate(((-2, 5), (-2, 4), (-1, 3), (-1, 2), (0, 1))):
        for k in range(w):
            c.put(x + x0 + k, y + j, md if (k + j) % 2 == 0 else dk)
    c.put(x - 2, y, lt); c.put(x - 1, y + 1, lt); c.put(x, y, lt)


def grapes(c, st, r, i, s):
    dead = st == 'dead'
    trellis(c, dead)
    c.ol = 'ol'
    vk1, vk2 = 'w2', 'w1'
    if st == 'sprout':
        c.line(0, 0, 0, -4, 'g2'); c.put(-1, -4, 'g3'); c.put(1, -5, 'g4'); c.put(-1, -5, 'g3'); return
    top = {'growing': WIRES[0], 'mature': WIRES[1], 'ripe': WIRES[1], 'dead': WIRES[1]}[st]
    c.line(0, 0, 0, wire_y(0, top), vk1); c.line(1, 0, 1, wire_y(1, top), vk2)       # trunk
    # cordons along the wire
    reach = 7 if st == 'growing' else 12
    for x in range(-reach, reach + 1):
        c.put(x, wire_y(x, top) - (1 if (x // 4) % 2 and dead else 0), vk1 if x < 0 else vk2)
    if dead:
        for x in (-10, -4, 5, 11):
            c.line(x, wire_y(x, top), x + 2, wire_y(x, top) - 4, 'w2')
        return
    leaves = range(-reach, reach + 1, 4)
    ramp = LEAF
    for j, x in enumerate(leaves):
        y = wire_y(x, top)
        c.blob(x, y - 1, 3, 2.5, ramp, 'g4', seed=j)
        c.put(x, y - 1, 'g1')
    if st != 'growing':
        for j, x in enumerate(range(-reach + 2, reach, 4)):
            y = wire_y(x, top)
            c.blob(x, y - 4, 2.5, 2, ramp, 'g4', seed=j + 9)
            c.blob(x + 1, y + 7 - abs(x) // 3, 2.5, 2, ramp)                     # drooping shoots
    if st in ('mature', 'ripe'):
        c.layer('top')
        ramp_g = ('b2', 'b1', 'b0') if st == 'ripe' else ('y2', 'g4', 'g3')
        for x in (-9, -2, 5, 11):
            bunch(c, x, wire_y(x, top) + 2, ramp_g)
        c.layer('px')


GRAPES = Crop('grapes', grapes, [(.5, .5)], H=72, amp=2, seed=grape_seed)


# ---------------------------------------------------------------- cotton
def boll(c, x, y, ripe):
    if ripe:
        c.put(x, y, 'k'); c.put(x + 1, y, 'k'); c.put(x, y - 1, 'k'); c.put(x - 1, y, 'k')
        c.put(x + 1, y + 1, 's2'); c.put(x, y + 1, 's2'); c.put(x + 1, y - 1, 'k'); c.put(x - 1, y + 1, 'w1')
    else:
        c.put(x, y, 'g4'); c.put(x + 1, y, 'g3'); c.put(x, y + 1, 'g3')


def cotton(c, st, r, i, s):
    if st == 'sprout': return cotyledon(c, 2)
    dead = st == 'dead'
    ramp = DRY if dead else LEAF
    if st == 'growing':
        c.line(0, 0, 0, -7, 'w1'); c.blob(-2, -6, 2.5, 2, ramp); c.blob(2, -7, 2.5, 2, ramp); c.blob(0, -9, 2, 1.5, ramp); return
    h = 16 if not dead else 12
    c.line(0, 0, 0, -h, 'w1'); c.line(0, -6, -4, -10, 'w1'); c.line(0, -8, 4, -12, 'w1'); c.line(0, -3, 3, -6, 'w1')
    if dead:
        c.line(0, -h, -2, -h - 2, 'w2')
        for x, y in ((-4, -10), (4, -12), (0, -h)): c.layer('top'); c.put(x, y, 'k'); c.put(x + 1, y, 's2'); c.layer('px')
        c.blob(-3, -1, 2, 1, DRY); c.blob(3, -1, 2, 1, DRY)
        return
    for cx, cy, rx, ry in ((-4, -7, 3, 2.5), (4, -9, 3, 2.5), (0, -12, 3.5, 2.5), (-2, -15, 2.5, 2), (3, -15, 2.5, 2), (2, -4, 3, 2)):
        c.blob(cx, cy, rx, ry, ramp, 'g4', seed=i)
    c.layer('top')
    if st == 'mature':
        for x, y in ((-4, -10), (4, -12)): boll(c, x, y, False)
        small_flower(c, 0, -16, 'y2', 'r2'); small_flower(c, -3, -5, 'y2', 'r2')
    else:
        for x, y in ((-4, -10), (4, -12), (0, -16), (-2, -5), (3, -6), (-5, -14)): boll(c, x, y, True)
    c.layer('px')


COTTON = Crop('cotton', cotton, grid([.22, .52, .82], [.3, .72], .02, 'cotton'), H=60, amp=2, seedk='k')

ALL = [SUNFLOWER, GRAPES, COTTON]
if __name__ == '__main__':
    import sys
    for cr in ALL:
        if len(sys.argv) < 2 or cr.name in sys.argv[1:]:
            cr.build()

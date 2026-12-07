"""16x16 harvested-item icons (icon_<crop>) and seed bags (seeds_<crop>)."""
from cropkit import *

ICONS = {}


def icon(fn):
    ICONS[fn.__name__] = fn; return fn


def to_sprite(name, c, w=16, h=16, ox=0, oy=0, ol='ol'):
    S = Sprite(name, w, h)
    for (x, y), k in c.px.items(): S.put(x + ox, y + oy, k)
    if ol: S.outline(ol)
    return S


@icon
def wheat(c):
    for j, x in enumerate((5, 7, 9, 11)):
        c.line(8, 14, x, 6, 'y0')
        for k in range(4):
            c.put(x - 1 + (j > 1), 2 + k, 'y2' if k < 2 else 'y1'); c.put(x + (j > 1), 3 + k, 'y1' if k < 3 else 'y0')
        c.put(x - 1 + (j > 1), 1, 'y2')
    c.rect(6, 10, 5, 2, 'w2'); c.put(6, 10, 'w3'); c.put(7, 10, 'w3')
    c.line(8, 12, 7, 14, 'y0'); c.line(9, 12, 10, 14, 'y0')


@icon
def corn(c):
    c.ellipse(8, 7, 3.2, 6, None, lambda x, y: 'y2' if x < 7 and (x + y) % 2 else ('y0' if x > 9 else 'y1'))
    for y in range(4, 14): c.put(5 if y > 5 else 6, y, 'g3'); c.put(4, y + 1, 'g3' if y > 7 else None)
    c.line(11, 13, 12, 6, 'g2'); c.line(10, 14, 11, 9, 'g2'); c.line(9, 14, 13, 4, 'g1')
    c.put(8, 0, 'w3'); c.put(9, 0, 'w3')


@icon
def tomato(c):
    c.blob(8, 9, 6, 5.2, ('r2', 'r1', 'r0'))
    c.put(5, 6, 'k'); c.put(6, 6, 'r2'); c.put(5, 7, 'r2')
    for p in ((7, 4), (8, 4), (9, 4), (6, 4), (10, 5), (8, 3), (8, 2)): c.put(*p, 'g2')
    c.put(9, 2, 'g3')


@icon
def carrot(c):
    for j in range(9):
        w = max(0, 2 - j // 3)
        for k in range(-w, w + 1):
            c.put(6 + j * .7 + k, 5 + j, 'y1' if k == -w else ('r1' if k == w else 'o1'))
    c.put(8, 8, 'r1'); c.put(9, 11, 'r1'); c.put(6, 7, 'r1')
    c.line(6, 4, 3, 0, 'g2'); c.line(7, 4, 7, 0, 'g3'); c.line(8, 4, 11, 1, 'g2'); c.line(7, 3, 5, 0, 'g4')


@icon
def potato(c):
    c.blob(8, 9, 6, 4.5, ('p1', 'p0', 'w2'))
    for p in ((6, 8), (10, 10), (9, 7), (5, 11)): c.put(*p, 'w2')
    c.put(5, 7, 'k')


@icon
def pumpkin(c):
    def fn(x, y):
        d = (x + .5 - 8) / 7 + (y + .5 - 9) / 5.5
        k = 'y1' if d < -.8 else ('r1' if d > .7 else 'o1')
        if x in (5, 10) and 6 < y < 13: k = 'r1'
        return k
    c.ellipse(8, 9.5, 7, 5.5, None, fn)
    c.rect(7, 2, 2, 3, 'w1'); c.put(7, 2, 'w2'); c.line(9, 3, 11, 2, 'g2'); c.put(12, 3, 'g2')


@icon
def strawberry(c):
    rows = [(3, 11), (3, 11), (4, 10), (4, 10), (5, 9), (6, 8), (7, 7)]
    for j, (a, b) in enumerate(rows):
        for x in range(a, b + 1):
            c.put(x, 6 + j, 'r2' if x < a + 2 and j < 3 else ('r0' if x > b - 1 else 'r1'))
    for p in ((5, 8), (8, 7), (10, 9), (7, 10), (6, 12), (9, 11), (4, 7)): c.put(*p, 'y2')
    for p in ((4, 5), (5, 5), (6, 4), (7, 5), (8, 4), (9, 5), (10, 5), (11, 5), (7, 3), (8, 2)): c.put(*p, 'g2')
    c.put(6, 5, 'g3'); c.put(9, 4, 'g3')


@icon
def cabbage(c):
    c.blob(8, 9, 7, 5.5, ('g3', 'g2', 'g1'))
    c.blob(8, 8, 4.5, 4, ('y2', 'g4', 'g3'))
    c.curve(8, 12, 5, 5, -1, 'g3'); c.curve(9, 12, 11, 5, 1, 'g3'); c.line(8, 11, 8, 5, 'g3')
    c.put(2, 7, 'g3'); c.put(14, 8, 'g1')


@icon
def sunflower(c):
    def petal(x, y):
        d = (x + .5 - 8) / 7 + (y + .5 - 8) / 7
        return 'y2' if d < -.5 else ('y0' if d > .45 else 'y1')
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        c.put(8 + math.cos(a) * 6.5, 8 + math.sin(a) * 6.5, petal(8 + math.cos(a) * 6, 8 + math.sin(a) * 6))
    c.ellipse(8, 8, 6, 6, None, petal)
    c.ellipse(8, 8, 3.5, 3.5, None, lambda x, y: 'w2' if (x + y) % 3 == 0 else ('w0' if x > 8 and y > 8 else 'w1'))


@icon
def grapes(c):
    c.line(8, 1, 8, 3, 'w1'); c.blob(11, 2, 2.5, 1.5, ('g3', 'g2', 'g1'))
    berries = [(4, 5), (7, 4), (10, 5), (13, 5), (5, 7), (8, 7), (11, 7), (6, 9), (9, 9), (12, 9), (7, 11), (10, 11), (8, 13)]
    for (x, y) in berries:
        c.blob(x, y, 1.8, 1.8, ('b1', 'b1', 'b0'))
    for (x, y) in berries:
        c.put(x - 1, y - 1, 'b2')


@icon
def rice(c):                                     # wooden bowl heaped with rice
    c.ellipse(8, 7, 6, 3.5, None, lambda x, y: 'k' if x < 9 or y < 6 else 's2')
    for p in ((5, 5), (8, 4), (10, 6), (6, 7)): c.put(*p, 's2')
    for y in range(8, 14):
        w = 7 - max(0, y - 10)
        for x in range(8 - w, 8 + w): c.put(x, y, 'w3' if x < 6 else ('w1' if x > 10 else 'w2'))
    c.line(1, 8, 14, 8, 'w3')
    c.line(12, 0, 7, 6, 'w4'); c.line(14, 1, 8, 6, 'w3')


@icon
def cotton(c):
    for cx, cy in ((5, 7), (10, 6), (8, 10), (5, 11), (11, 11)):
        c.blob(cx, cy, 3, 2.8, ('k', 'k', 's2'))
    for p in ((7, 8), (8, 7), (9, 9), (7, 12), (10, 12)): c.put(*p, 's1')
    c.put(8, 14, 'w1'); c.put(7, 14, 'w1'); c.put(9, 14, 'w1')


@icon
def lettuce(c):                                  # loose frilly leaf bunch, paler than cabbage
    for j, (x, y, rx, ry) in enumerate(((4, 8, 3.5, 5), (12, 8, 3.5, 5), (8, 6, 4, 5), (6, 11, 4, 3), (10, 11, 4, 3))):
        c.blob(x, y, rx, ry, ('y2', 'g4', 'g3'))
    for x in range(1, 16):                           # frilled top edge
        for y in range(16):
            if c.has(x, y):
                if x % 2: c.put(x, y, 'g3')
                break
    c.line(8, 14, 8, 6, 'k'); c.line(8, 10, 5, 7, 'y2'); c.line(8, 10, 11, 7, 'y2')
    c.rect(7, 13, 3, 2, 'g2')


@icon
def onion(c):
    c.blob(8, 10, 5.5, 4.5, ('r2', 'r1', 'r0'))
    c.curve(8, 13, 6, 7, -1, 'r0'); c.curve(8, 13, 10, 7, 1, 'r0')
    c.put(5, 8, 'k'); c.rect(7, 4, 2, 2, 'r1'); c.line(7, 3, 6, 0, 'g3'); c.line(8, 3, 10, 0, 'g2')
    c.put(7, 15, 'w3'); c.put(9, 15, 'w3'); c.put(8, 15, 'w3')


@icon
def pepper(c):
    rows = [(4, 11), (4, 11), (4, 11), (4, 11), (5, 10), (5, 10), (6, 9), (7, 9), (8, 9), (8, 8)]
    for j, (a, b) in enumerate(rows):
        for x in range(a, b + 1):
            k = 'r1'
            if x <= a + 1 and j < 7: k = 'r2'
            if x == b: k = 'r0'
            if x == 8 and j < 6: k = 'r0'
            c.put(x, 4 + j, k)
    c.put(5, 5, 'k')
    c.rect(5, 2, 6, 2, 'g2'); c.put(5, 2, 'g3'); c.put(6, 2, 'g3'); c.line(8, 1, 10, 0, 'g2')


SEEDCOL = {  # label emblem colours for seed bags (two keys)
    'wheat': ('y1', 'y0'), 'corn': ('y1', 'g3'), 'tomato': ('r1', 'g2'), 'carrot': ('o1', 'g3'),
    'potato': ('p0', 'w1'), 'pumpkin': ('o1', 'g2'), 'strawberry': ('r1', 'g3'), 'cabbage': ('g4', 'g2'),
    'sunflower': ('y1', 'w1'), 'grapes': ('b1', 'g2'), 'rice': ('y2', 'g3'), 'cotton': ('s1', 'g2'),
    'lettuce': ('g4', 'g3'), 'onion': ('r1', 'g3'), 'pepper': ('r1', 'g2')}


SHAPE = {'carrot': 'long', 'pepper': 'long', 'corn': 'long', 'wheat': 'grain', 'rice': 'grain',
         'sunflower': 'flower', 'cotton': 'flower'}


def seed_bag(name):
    c = Canvas()
    # burlap sack: tied neck, bulging body, light from top-left
    def body(x, y):
        d = (x + .5 - 8) / 6 + (y + .5 - 10) / 5
        k = 'w4' if d < -.6 else ('w2' if d > .55 else 'w3')
        if (x + y * 3) % 7 == 0 and k == 'w3': k = 'w4'
        return k
    c.ellipse(8, 10.5, 6, 5, None, body)
    c.rect(6, 4, 4, 2, 'w3'); c.put(6, 4, 'w4'); c.put(9, 5, 'w2')
    c.line(5, 2, 7, 4, 'w4'); c.line(10, 2, 9, 4, 'w2'); c.put(8, 3, 'w3'); c.put(7, 2, 'w3')
    c.line(6, 6, 9, 6, 'w1')                                    # twine
    a, b = SEEDCOL[name]
    # label patch with emblem: a stylised fruit + leaf
    c.rect(5, 8, 6, 5, 'k'); c.line(5, 13, 10, 13, 's2'); c.line(11, 9, 11, 12, 's2')
    shape = SHAPE.get(name, 'round')
    pts = {'round': [(7, 10), (8, 10), (6, 11), (7, 11), (8, 11), (9, 11), (7, 12), (8, 12), (6, 10), (9, 10)],
           'long': [(6, 9), (7, 10), (8, 11), (9, 12), (7, 9), (8, 10)],
           'grain': [(7, 9), (6, 10), (8, 10), (7, 11), (9, 9), (8, 12)],
           'flower': [(8, 9), (7, 10), (9, 10), (8, 11), (6, 10), (10, 10), (8, 12)]}[shape]
    for p in pts: c.put(*p, a)
    if shape == 'flower': c.put(8, 10, b)
    elif shape == 'grain': c.line(8, 12, 9, 12, b); c.put(10, 12, b)
    else: c.put(8 if shape == 'round' else 6, 8, b); c.put(9 if shape == 'round' else 5, 8 if shape == 'round' else 9, b)
    S = to_sprite('seeds_' + name, c)
    return S


if __name__ == '__main__':
    for n, fn in ICONS.items():
        c = Canvas(); fn(c)
        S = to_sprite('icon_' + n, c); S.save(OUT)
        B = seed_bag(n); B.save(OUT)
    print('icons', len(ICONS))

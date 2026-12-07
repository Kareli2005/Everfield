"""Held props / companions for Everfield characters. Each returns a draw fn(g, ctx)."""
from charbase import Grid, rnd


def cane():
    def f(g, c):
        hx, hy = c['nh']
        g.line(hx, hy + 1, hx - 1, c['G'], 'dwood.cane')
        g.put(hx, hy - 1, 'dwood.cane'); g.put(hx + 1, hy - 1, 'dwood.cane'); g.put(hx + 2, hy, 'dwood.cane')
    return f


def crook():
    def f(g, c):
        hx, hy = c['nh']
        top = c['A']['ht'] - 3
        g.line(hx, c['G'], hx, top, 'wood.staff')
        g.put(hx - 1, top - 1, 'wood.hook'); g.put(hx - 2, top - 1, 'wood.hook')
        g.put(hx - 3, top, 'wood.hook'); g.put(hx - 3, top + 1, 'wood.hook')
        g.put(hx - 2, top + 2, 'wood.hook')
    return f


def rod_shoulder():
    def f(g, c):
        hx, hy = c['nh']
        g.line(hx + 1, hy + 1, hx - 7, c['A']['ht'] - 7, 'dwood.rod')
        g.fxput(hx - 8, c['A']['ht'] - 6, 'ol'); g.fxput(hx - 8, c['A']['ht'] - 5, 'ol')
        g.fxput(hx - 8, c['A']['ht'] - 4, 'r1')
    return f


def hammer():
    def f(g, c):
        hx, hy = c['nh']
        g.line(hx + 1, hy, hx + 1, hy + 3, 'wood.handle')
        g.rect(hx - 1, hy + 4, 5, 2, 'metal.head')
    return f


def bread():
    def f(g, c):
        hx, hy = c['nh']
        g.ellipse(hx + 1.5, hy + 1.5, 3.2, 1.6, 'bread.loaf')
        g.put(hx, hy + 1, 'bread.cut'); g.put(hx + 2, hy + 1, 'bread.cut')
    return f


def smoker():
    def f(g, c):
        hx, hy = c['nh']
        g.rect(hx - 1, hy + 1, 3, 4, 'metal.can')
        g.put(hx, hy, 'metal.lid'); g.put(hx + 1, hy - 1, 'metal.lid')
        t = c['P'].get('t', 0)
        puffs = [(hx + 2, hy - 3), (hx + 3, hy - 5), (hx + 2, hy - 7)]
        for i, (x, y) in enumerate(puffs):
            if (i + t) % 3 != 2:
                yy = y - (t % 2)
                g.fxput(x, yy, 'k'); g.fxput(x + 1, yy, 's2')
    return f


def sack_shoulder():
    def f(g, c):
        A = c['A']
        cx, cy = A['x0'] - 0.5, A['sh'] - 2
        g.ellipse(cx, cy, 3.4, 2.8, 'sack.bag')
        g.put(cx - 3, cy - 2, 'sack.tie'); g.put(cx - 4, cy - 3, 'sack.tie')
        g.put(cx, cy, 'sack.mark'); g.put(cx + 1, cy, 'sack.mark'); g.put(cx, cy + 1, 'sack.mark')
    return f


def backpack():
    def f(g, c):
        A = c['A']
        x0, sh = A['x0'] - 3, A['sh'] - 5
        g.rect(x0, sh + 2, 7, 12, 'pack.box')
        g.hl(x0, x0 + 6, sh + 6, 'pack.flap')
        g.rect(x0 - 1, sh, 8, 2, 'roll.r')
        g.put(x0 + 2, sh + 7, 'acc.buckle')
    return f


def coinbag():
    def f(g, c):
        hx, hy = c['nh']
        g.ellipse(hx + 1, hy + 2.5, 2.0, 2.0, 'acc.bag')
        g.put(hx + 1, hy + 1, 'acc.tie')
    return f


def dog(walk):
    """small terrier trotting/standing beside the kid, front-right (local SE)."""
    def f(g, c):
        t = c['P'].get('t', 0)
        G = c['G']
        bx, by = 24, G - 4
        bob = (t % 3 == 0) if walk else 0
        by += bob
        g.ellipse(bx, by, 3.6, 1.9, 'dog.body')
        # legs
        if walk:
            ph = [1, 0, -1, -1, 0, 1][t % 6]
        else:
            ph = 0
        for lx, s in ((bx - 2, ph), (bx + 2, -ph)):
            g.line(lx, by + 1, lx + s, G - 1, 'dog.leg')
        for lx, s in ((bx - 1, -ph), (bx + 3, ph)):
            g.line(lx, by + 1, lx + s, G, 'dog.legN')
        # head + snout + ear
        hx, hy = bx + 4, by - 3 + (0 if walk else (t % 2 == 1) * 0)
        g.ellipse(hx, hy, 2.2, 2.0, 'dog.head')
        g.rect(hx + 1, hy, 2, 2, 'dog.snout')
        g.put(hx + 3, hy, 'ink'); g.put(hx, hy - 1, 'eye')
        g.put(hx - 1, hy - 2, 'ear.e'); g.put(hx - 2, hy - 1, 'ear.e'); g.put(hx - 1, hy - 1, 'ear.e')
        if walk and t % 2 == 0:
            g.put(hx + 2, hy + 2, 'tongue')
        # tail
        wag = [0, 1, 0, -1, 0, 1][t % 6] if not walk else 0
        g.line(bx - 4, by - 1, bx - 5 + wag, by - 4, 'dog.tail')
    return f


# --------------------------------------------------------------- farm tools
def stick(x0, y0, x1, y1, mat='wood.handle'):
    def f(g, c):
        g.line(x0, y0, x1, y1, mat)
    return f

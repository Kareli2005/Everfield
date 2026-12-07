"""Critters (32x32): bee, butterfly, fish (pond koi), frog.
Run: python3 critters.py [names...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

W, H = 32, 32
SCR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_review')


def two_facings(name, anim, n, dur, fn, srx, **kw):
    out = []
    for fc in ('se', 'sw'):
        d = 1 if fc == 'se' else -1
        nm = f'{name}_{anim}_{fc}'
        build(nm, W, H, n, dur, lambda sp, i, d=d: fn(Pen(sp, d, kw.get('pal')), i), srx,
              no_shadow=kw.get('no_shadow', False), post=(lambda sp, i, d=d: kw['post'](Pen(sp, d, kw.get('pal')), i))
              if kw.get('post') else None)
        out.append(nm)
    return out


# ------------------------------------------------------------------ BEE (flies ~8px above its shadow)
def bee(p, i, fly=False):
    bob = [0, -1, -1, 0][i] if not fly else [0, -1, 0, -1][i]
    x, y = 15, 14 + bob
    tilt = 0.25 if fly else 0.0
    up = i % 2 == 0
    # far wing
    if up:
        p.blob(x - 1, y - 4, 1.6, 2.4, 'b2', slope=0.4)
    else:
        p.blob(x - 2, y - 1, 2.6, 1.2, 'b2')
    p.blob(x, y, 3.4, 2.4, ('y0', 'y1', 'y2'), slope=tilt)
    for sx in (-1, 1):
        for yy in range(-3, 4):
            p.on(x + sx, y + yy + int(tilt * sx), 'ol')
    p.put(x - 4, y + 0, 'ol')  # stinger
    p.blob(x + 3.5, y - 0.2 + tilt * 3, 1.5, 1.5, ('ol', 's0', 's0'))  # head
    p.put(x + 4, y - 1 + int(tilt * 3), 'k')
    p.put(x + 4, y - 3, 'ol'); p.put(x + 5, y - 3, 'ol')  # antenna
    # near wing
    if up:
        p.blob(x + 0.5, y - 4, 1.6, 2.6, 'k', slope=-0.3)
    else:
        p.blob(x + 0.5, y - 2, 2.8, 1.3, 'k')


# ------------------------------------------------------------------ BUTTERFLY
def butterfly(p, i, fly=False):
    open_ = [2, 1, 0, 1][i]  # 2 wide, 1 half, 0 closed
    bob = [0, -1, -2, -1][i] if fly else [0, 0, 0, 0][i]
    x, y = 15, 14 + bob
    if open_ == 2:
        p.blob(x - 3, y - 2, 3, 2.6, ('o1', 'o1', 'y1')); p.blob(x - 2, y + 2, 2.2, 1.8, 'o1')
        p.blob(x + 3, y - 2, 3, 2.6, ('o1', 'o1', 'y1')); p.blob(x + 2, y + 2, 2.2, 1.8, 'o1')
        for sx in (-1, 1):
            p.put(x + 5 * sx, y - 3, 'k'); p.put(x + 4 * sx, y - 4, 'ol'); p.put(x + 2 * sx, y - 1, 'ol')
            p.put(x + 3 * sx, y + 3, 'k')
    elif open_ == 1:
        p.blob(x - 2, y - 2, 1.8, 2.6, ('o1', 'o1', 'y1')); p.blob(x + 2, y - 2, 1.8, 2.6, ('o1', 'o1', 'y1'))
        p.blob(x - 1.5, y + 2, 1.5, 1.6, 'o1'); p.blob(x + 1.5, y + 2, 1.5, 1.6, 'o1')
        p.put(x - 3, y - 3, 'k'); p.put(x + 3, y - 3, 'k')
    else:
        p.blob(x - 1, y - 2, 1.5, 3.4, ('r0', 'o1', 'y1'), slope=0.5)
        p.put(x - 1, y - 4, 'k')
    p.rect(x, y - 2, 1, 5, 'ol')  # body
    p.put(x + 1, y - 3, 'ol'); p.put(x + 2, y - 5, 'ol'); p.put(x + 1, y - 4, 'ol')  # head/antenna


# ------------------------------------------------------------------ FISH (orange koi in a pond ripple)
def ripple(p, i, cx=15.5, cy=22, r=9):
    """pond water patch drawn *under* the outlined fish (only into empty pixels)"""
    rr = r
    for yy in range(int(cy - rr), int(cy + rr) + 1):
        for xx in range(int(cx - rr * 1.2) - 1, int(cx + rr * 1.2) + 2):
            e = ((xx + .5 - cx) / (rr * 1.2)) ** 2 + ((yy + .5 - cy) / (rr * 0.55)) ** 2
            if e <= 0.82 and p.get(xx, yy) == 0:
                p.put(xx, yy, 'b0' if e > 0.55 else 'b1')
    for k in range(5):
        xx = 9 + (k * 5 + i * 2) % 14
        yy = 19 + k % 3 * 2
        for dx in (0, 1):
            if p.get(xx + dx, yy) and p.sp.keys[p.get(xx + dx, yy)] == 'b1':
                p.put(xx + dx, yy, 'b2')
    for yy in range(int(cy - rr), int(cy + rr) + 1):
        for xx in range(int(cx - rr * 1.2) - 1, int(cx + rr * 1.2) + 2):
            e = ((xx + .5 - cx) / (rr * 1.2)) ** 2 + ((yy + .5 - cy) / (rr * 0.55)) ** 2
            if 0.82 < e <= 1.0 and p.get(xx, yy) == 0:
                p.put(xx, yy, 'b2' if (xx + i) % 4 else 'k')


def fish(p, i, swim=False):
    """seen from above at iso angle (body along the SE diagonal), half under water"""
    w = [0, 1, 0, -1][i]
    x, y = 14, 21
    # forked tail at the back (upper-left end), waggles
    tx, ty = x - 3, y - 2
    p.line(tx, ty, tx - 3, ty - 2 + w, 'o1'); p.line(tx, ty + 1, tx - 3, ty + 1 + w, 'o1')
    p.line(tx - 1, ty, tx - 3, ty - 1 + w, 'y1')
    # body along the SE diagonal
    p.blob(x + 1, y, 4.4, 2.0, ('r1', 'o1', 'y1'), slope=0.5)
    p.on(x, y - 1, 'k'); p.on(x + 1, y - 1, 'k'); p.on(x + 2, y + 1, 'k')  # koi patches
    p.put(x + 4, y + 1, 'ol')  # eye
    p.put(x + 1, y + 2 + (i % 2), 'o1'); p.put(x + 2, y - 2, 'r1')  # fins
    if i in (1, 2):
        p.put(x + 7, y + 1 - i, 'k')  # bubble


def fish_jump(p, i):
    """6-frame leap out of the water with a splash"""
    arc = [(10, 21, 0.6, 'in'), (12, 15, -0.9, 'up'), (16, 11, 0.0, 'top'), (20, 15, 0.9, 'down'),
           (22, 21, 0.6, 'in'), (15, 21, 0.5, 'splash')][i]
    x, y, sl, ph = arc
    if ph in ('up', 'top', 'down'):
        p.blob(x, y, 3.8, 1.8, ('r1', 'o1', 'y1'), slope=sl)
        tx = x - 3.5 if sl <= 0 else x - 3
        ty = y + (3 if sl < 0 else -2 if sl > 0 else 0)
        p.blob(tx, ty, 1.6, 1.3, 'o1')
        p.on(x, y, 'k')
        ex = x + 3 if sl >= 0 else x + 2
        ey = y + (1 if sl > 0 else -2 if sl < 0 else 0)
        p.put(ex, ey, 'ol')
        # drops
        for dx, dy in ((-5, 6), (-3, 8), (4, 7)):
            if ph != 'top':
                p.put(x + dx, y + dy, 'b2')
    if ph in ('in', 'splash'):
        for k, (dx, dy) in enumerate(((-2, -2), (0, -4), (2, -3), (-3, -5), (3, -6))):
            if ph == 'splash' and k > 2:
                continue
            p.put(x + dx, y + dy, 'k'); p.put(x + dx, y + dy + 1, 'b2')


# ------------------------------------------------------------------ FROG
def frog(p, i, mode='idle'):
    x, gy = 15, 26
    hop = 0
    legs_out = False
    if mode == 'hop':
        hop = [0, 1, 4, 5, 3, 0][i]
        legs_out = i in (2, 3, 4)
        x += [0, 0, 1, 2, 3, 3][i] - 1
    y = gy - 3 - hop
    crouch = mode == 'hop' and i == 1
    # back leg (big thigh)
    if legs_out:
        p.line(x - 3, y + 1, x - 7, y + 3, 'g1'); p.line(x - 3, y + 2, x - 7, y + 4, 'g1'); p.rect(x - 9, y + 4, 3, 1, 'g1')
    else:
        p.blob(x - 2, y + 1, 2.6, 1.8 - crouch * 0.4, ('g1', 'g2', 'g3'))
        p.rect(x - 4, y + 3, 4, 1, 'g1')
    # body
    p.blob(x, y - (0 if not crouch else -1), 4, 2.8, ('g1', 'g2', 'g3'), slope=-0.2)
    p.blob(x + 0.5, y + 1.6, 2.6, 1.0, 'y2', only=True)  # belly
    # throat pulse
    if mode == 'idle' and i in (1, 2):
        p.blob(x + 3, y + 1.4, 1.6, 1.3, 'y2')
    # front leg
    if legs_out:
        p.line(x + 2, y + 2, x + 4, y + 4, 'g2')
    else:
        p.rect(x + 2, y + 2, 1, 2, 'g2'); p.rect(x + 2, gy - 1 - hop if False else y + 3, 2, 1, 'g2')
    # eyes on top
    p.blob(x + 1.5, y - 2.5, 1.3, 1.3, 'g3'); p.blob(x - 1, y - 2.6, 1.1, 1.1, 'g2')
    blink = mode == 'idle' and i == 3
    p.put(x + 1, y - 3, 'g3' if blink else 'y2')
    p.put(x + 2, y - 3, 'g2' if blink else 'ol')
    p.put(x + 3, y, 'ol')  # mouth corner
    p.on(x - 2, y - 1, 'g1'); p.on(x, y - 1, 'g1')  # spots
    if mode == 'eat':  # tongue snap catching a fly
        L = [0, 3, 6, 2][i]
        for k in range(L):
            p.put(x + 4 + k, y - k // 2, 'r2')
        if i in (0, 1):
            p.put(x + 10, y - 4, 'ol'); p.put(x + 10, y - 5, 's2')
        if i == 2:
            p.put(x + 10, y - 3, 'ol')


def frog_shadow_rx(mode):
    return (lambda i: [4, 4, 3, 3, 3, 4][i]) if mode == 'hop' else 4


def make_bee():
    b = two_facings('bee', 'idle', 4, [60] * 4, lambda p, i: bee(p, i), 2)
    b += two_facings('bee', 'walk', 4, [50] * 4, lambda p, i: bee(p, i, True), 2)
    return b


def make_butterfly():
    b = two_facings('butterfly', 'idle', 4, [300, 120, 300, 120], lambda p, i: butterfly(p, i), 2)
    b += two_facings('butterfly', 'walk', 4, [90] * 4, lambda p, i: butterfly(p, i, True), 2)
    return b


def make_fish():
    kw = dict(no_shadow=True, post=lambda p, i: ripple(p, i))
    b = two_facings('fish', 'idle', 4, [200] * 4, lambda p, i: fish(p, i), 0, **kw)
    b += two_facings('fish', 'walk', 4, [110] * 4, lambda p, i: fish(p, i, True), 0, **kw)
    b += two_facings('fish', 'jump', 6, [120, 90, 120, 90, 120, 200], fish_jump, 0, **kw)
    return b


def make_frog():
    b = two_facings('frog', 'idle', 4, [400, 200, 200, 300], lambda p, i: frog(p, i, 'idle'), 4)
    b += two_facings('frog', 'walk', 6, [160, 80, 70, 70, 80, 200], lambda p, i: frog(p, i, 'hop'),
                     frog_shadow_rx('hop'))
    b += two_facings('frog', 'eat', 4, [300, 50, 80, 80], lambda p, i: frog(p, i, 'eat'), 4)
    return b


ALL = dict(bee=make_bee, butterfly=make_butterfly, fish=make_fish, frog=make_frog)

if __name__ == '__main__':
    names = sys.argv[1:] or list(ALL)
    for n in names:
        b = ALL[n]()
        review(b, f'{SCR}/rv_{n}.png')
        print(n, len(b))

"""Fences (wood rail, white picket, stone wall), straight + corner pieces in both iso directions, gates.
Canvas 64x48: the bottom 32 rows are the 64x32 tile diamond (top vertex (32,16), bottom vertex (32,47)).
Fences run along the tile centre lines, from edge midpoint to edge midpoint, so neighbours connect:
  _a  = '/'  : SW edge-mid (16,40) -> NE edge-mid (48,24)
  _b  = '\\' : NW edge-mid (16,24) -> SE edge-mid (48,40)
  _corner_<e1>_<e2> joins two edge midpoints through the tile centre (32,32).
Gates: 4 frames, frame 0 closed -> frame 3 fully open (play reversed to close)."""
import math
from common import *

W, H = 64, 48
MID = {'ne': (0, -32), 'se': (32, 0), 'sw': (0, 32), 'nw': (-32, 0)}

def scr(X, Y, Z=0):
    return 32 + (X - Y) / 2, 32 + (X + Y) / 4 - Z

def P(X, Y, Z=0):
    x, y = scr(X, Y, Z); return int(round(x)), int(round(y))

# ------------------------------------------------------------------ primitives
def post(s, X, Y, h, ramp=('w1', 'w2', 'w3', 'w4'), wide=3, cap=None):
    x, y = P(X, Y)
    for i in range(wide):
        k = ramp[2] if i == 0 else ramp[1] if i < wide - 1 else ramp[0]
        s.line(x - wide // 2 + i, y - h, x - wide // 2 + i, y, k)
    s.put(x - wide // 2, y - h, ramp[3]); s.put(x - wide // 2 + 1, y - h, ramp[3] if wide > 2 else ramp[2])
    if cap:
        s.put(x - wide // 2 + 1, y - h - 1, cap)

def rail(s, A, B, z, th=2, top='w3', side='w2', bot='w1'):
    x0, y0 = P(A[0], A[1], z); x1, y1 = P(B[0], B[1], z)
    for i in range(th):
        s.line(x0, y0 + i, x1, y1 + i, top if i == 0 else (bot if i == th - 1 and th > 2 else side))

def arm_pts(e1, e2=None):
    """returns list of (A,B) segments for a straight or corner piece"""
    if e2 is None:
        return [e1]
    return [((0, 0), MID[e1]), ((0, 0), MID[e2])]

def seg_depth(seg):
    (a, b) = seg
    return (a[0] + a[1] + b[0] + b[1]) / 2

def ext(A, B, d):
    """extend segment A->B by d at A end (to close joints)"""
    dx, dy = B[0] - A[0], B[1] - A[1]; n = math.hypot(dx, dy)
    return (A[0] - dx / n * d, A[1] - dy / n * d)

# ------------------------------------------------------------------ fence styles
def wood_segment(s, A, B, posts=True):
    n = 2
    if posts:
        for i in range(n + 1):
            t = i / n
            post(s, A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t, 13)
    rail(s, A, B, 10); rail(s, A, B, 5)

def picket_segment(s, A, B):
    rail(s, A, B, 8, 2, 's2', 's1'); rail(s, A, B, 3, 2, 's2', 's1')
    L = math.hypot(B[0] - A[0], B[1] - A[1]); n = int(L / 7)
    for i in range(n + 1):
        t = i / n
        X, Y = A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t
        x, y = P(X, Y)
        s.line(x, y - 12, x, y, 'k'); s.line(x + 1, y - 11, x + 1, y, 's2')
        s.put(x, y - 13, 'k')
    for i in (0, n):
        t = i / n
        post(s, A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t, 14, ('s1', 's2', 'k', 'k'))

def stone_segment(s, A, B, hgt=11, th=8):
    """low dry-stone wall along A->B"""
    dx, dy = B[0] - A[0], B[1] - A[1]; n = math.hypot(dx, dy)
    px, py = -dy / n * th / 2, dx / n * th / 2
    if px + py < 0: px, py = -px, -py           # (px,py) points toward the viewer
    F0 = (A[0] + px, A[1] + py); F1 = (B[0] + px, B[1] + py)
    K0 = (A[0] - px, A[1] - py); K1 = (B[0] - px, B[1] - py)
    # which way does the visible face look? facing +X (right, shaded) or +Y (left, lit)
    lit = py > px
    face = 's1' if lit else 's0'
    poly(s, [scr(*F0, 0), scr(*F1, 0), scr(*F1, hgt), scr(*F0, hgt)], face)
    # side end caps (visible at the near end)
    poly(s, [scr(*F0, hgt), scr(*F1, hgt), scr(*K1, hgt), scr(*K0, hgt)], 's2')
    # stone joints on the face
    L = n
    for z in (4, 8):
        x0, y0 = P(*F0, z); x1, y1 = P(*F1, z)
        s.line(x0, y0, x1, y1, 's0' if lit else 's1')
    for row, z0 in enumerate((0, 4, 8)):
        off = 5 if row % 2 else 0
        t = off
        while t < L:
            X = F0[0] + dx / n * t; Y = F0[1] + dy / n * t
            x, y = P(X, Y, z0)
            for zz in range(1, 4):
                if z0 + zz < hgt: s.put(x, y - zz, 's0' if lit else 's1')
            t += 10
    # top highlights / moss specks
    for t in range(2, int(L) - 1, 6):
        X = A[0] + dx / n * t; Y = A[1] + dy / n * t
        x, y = P(X, Y, hgt)
        s.put(x, y, 'k' if (t // 6) % 3 == 0 else 's2')
        if (t // 6) % 4 == 1: s.put(x + 1, y, 'g3')

def piece(name, style, e1, e2=None):
    s = new(name, W, H)
    if e2 is None:
        segs = [(MID[e1[0]], MID[e1[1]])]
    else:
        segs = arm_pts(e1, e2)
    segs.sort(key=seg_depth)
    for (A, B) in segs:
        if style == 'wood':
            wood_segment(s, A, B)
        elif style == 'picket':
            picket_segment(s, A, B)
        else:
            stone_segment(s, ext(A, B, 4) if e2 else A, B)
    return s

# ------------------------------------------------------------------ gates
def gate(name, style, direction):
    s = new(name, W, H, 4, [120, 120, 120, 400])
    A, B = (MID['sw'], MID['ne']) if direction == 'a' else (MID['nw'], MID['se'])
    dx, dy = B[0] - A[0], B[1] - A[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    # perpendicular pointing away from viewer (gate swings inwards/backwards)
    px, py = -uy, ux
    if px + py > 0: px, py = -px, -py
    hinge = (A[0] + ux * 6, A[1] + uy * 6)
    plen = L - 12
    for f, ang in enumerate((0, 30, 60, 88)):
        s.frame(f)
        a = math.radians(ang)
        end = (hinge[0] + plen * (math.cos(a) * ux + math.sin(a) * px), hinge[1] + plen * (math.cos(a) * uy + math.sin(a) * py))
        def draw_panel():
            if style == 'stone':
                for z in range(2, 14):
                    rail(s, hinge, end, z, 1, 'w2' if z % 3 else 'w1', 'w2')
                rail(s, hinge, end, 14, 1, 'w3', 'w3')
                for t in (0.0, .5, 1.0):
                    X = hinge[0] + (end[0] - hinge[0]) * t; Y = hinge[1] + (end[1] - hinge[1]) * t
                    x0, y0 = P(X, Y, 2); s.line(x0, y0, x0, y0 - 12, 'w1')
                rail(s, hinge, end, 11, 1, 's0', 's0'); rail(s, hinge, end, 5, 1, 's0', 's0')
            else:
                rail(s, hinge, end, 11); rail(s, hinge, end, 4)
                hx, hy = P(*hinge, 2); ex, ey = P(*end, 2)
                s.line(hx, hy - 9, hx, hy, 'w2'); s.line(ex, ey - 9, ex, ey, 'w3')
                s.line(hx, hy, ex, ey - 9, 'w2')   # diagonal brace
        if style == 'stone':
            far, near = (A, B) if A[0] + A[1] < B[0] + B[1] else (B, A)
            def pillar(Pt):
                x, y = P(*Pt)
                s.iso_box(x, y - 22, 5, 2.5, 18, 's2', 's1', 's0')
                s.put(x, y - 22, 'k')
            draw_panel() if ang > 45 else None
            pillar(far)
            draw_panel() if ang <= 45 else None
            pillar(near)
        else:
            post(s, *A, 15, cap='w3'); post(s, *B, 15, cap='w3')
            draw_panel()
    s.f = 0
    return s

if __name__ == '__main__':
    for style in ('wood', 'picket', 'stone'):
        emit(piece(f'fence_{style}_a', style, ('sw', 'ne')))
        emit(piece(f'fence_{style}_b', style, ('nw', 'se')))
        for e1, e2 in (('nw', 'ne'), ('ne', 'se'), ('se', 'sw'), ('sw', 'nw')):
            emit(piece(f'fence_{style}_corner_{e1}_{e2}', style, e1, e2))
    s = new('fence_wood_post', W, H); post(s, 0, 0, 15, cap='w3'); emit(s)
    s = new('fence_stone_pillar', W, H); s.iso_box(32, 32 - 22, 5, 2.5, 18, 's2', 's1', 's0'); emit(s)
    for style in ('wood', 'stone'):
        for d in ('a', 'b'):
            emit(gate(f'gate_{style}_{d}', style, d))
    review('fences', scale=3)

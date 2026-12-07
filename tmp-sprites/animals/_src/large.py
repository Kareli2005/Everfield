"""Large animals (48x40): cow, horse, donkey, llama.
Run: python3 large.py [names...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

SCR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_review')

W, H = 48, 40


# ------------------------------------------------------------------ COW
def cow_head(pen, x, y, pose, P):
    down = pose.get('head') == 'down'
    # ear (behind, sticks out back) + horns
    ey = y - 2 + (1 if pose.get('ear') else 0)
    pen.rect(x - 5, ey, 3, 2, 'SP'); pen.put(x - 5, ey + 1, 'M0')
    pen.put(x - 1, y - 4, 'HN'); pen.put(x - 1, y - 5, 'HN'); pen.put(x + 2, y - 4, 'HN')
    # head: black with white blaze, long face toward muzzle
    pen.blob(x, y, 3.2, 3, ('SP', 'SP', 'S2'))
    pen.blob(x + 1.5, y + 1.8, 2.6, 2.4, ('SP', 'SP', 'S2'))
    pen.line(x + 1, y - 2, x + 2, y + 1, 'B2')
    mx, my = x + 3, y + 3
    pen.blob(mx, my, 2.4, 1.8, ('M0', 'M1', 'M1'))
    pen.put(mx + 1, my, 'M0')
    if pose.get('eye') == 'c':
        pen.put(x - 1, y, 'S2'); pen.put(x, y, 'S2')
    else:
        pen.put(x - 1, y - 1, 'B2'); pen.put(x, y - 1, 'B2'); pen.put(x, y, 'ol')
    if pose.get('chew'):
        pen.put(mx, my + 1, 'ol')
    if down:
        pen.put(mx + 2, my + 2, 'GR'); pen.put(mx + 3, my + 1, 'GR'); pen.put(mx + 1, my + 3, 'GR')


def cow_tail(pen, x, y, pose, P):
    ph = pose.get('tail', 0) % 4
    sway = [0, 1, 0, -1][ph]
    if pose.get('lie'):
        pen.line(x, y + 1, x - 3, y + 4, 'B0'); pen.rect(x - 4, y + 4, 2, 2, 'SP'); return
    pen.line(x, y, x - 1, y + 3, 'B0')
    pen.line(x - 1, y + 3, x - 1 + sway, y + 8, 'B0')
    pen.rect(x - 2 + sway, y + 8, 2, 2, 'SP')


def cow_marks(pen, ctx):
    cx, cy = ctx['cx'], ctx['cy']
    for (ox, oy, rx, ry) in ((-4, -2, 3.2, 2.4), (3, 1, 2.6, 2.2), (-8, 2, 2, 2)):
        pen.blob(cx + ox, cy + oy + ctx['s'] * ox, rx, ry, ('SP', 'SP', 'S2'), only=True)
    # udder
    if not ctx['pose'].get('lie'):
        ux = cx + 2
        uy = cy + ctx['b'] * 0.85 + ctx['s'] * 2
        pen.rect(ux, uy, 3, 2, 'M1'); pen.put(ux, uy + 2, 'M0'); pen.put(ux + 2, uy + 2, 'M0')


COW = dict(a=11, b=6, slope=0.2, leg=8, lw=2, lb=8, lf=6, far_dx=3, ox=-3, neck_r=3.2, p=2.6,
           head_up=(5, -2), head_down=(6, 7), head_rest=(7, 3), hoof='HF', hoof_h=1,
           head=cow_head, tail=cow_tail, marks=cow_marks, shadow_dx=-1,
           zpos=lambda c: (c['hx'] + 2, c['hy'] - 10))
COW_PAL = dict(B0='s1', B1='s2', B2='k', SP='ol', S2='s0', M0='p0', M1='p1', HF='s0', HN='y2', GR='g3')


def cow():
    an = dict(idle=idle_poses(), walk=walk_poses(4, 2, 1), eat=graze_poses(), sleep=sleep_poses())
    return quad_set('cow', W, H, COW, COW_PAL, an, 13)


# ------------------------------------------------------------------ HORSE / DONKEY (shared head shape)
def equine_head(pen, x, y, pose, P):
    down = pose.get('head') == 'down'
    long_ear = P.get('long_ear', False)
    ef = 1 if pose.get('ear') else 0
    # ears
    if long_ear:
        pen.line(x - 2, y - 2, x - 3 - ef, y - 7, 'B0'); pen.line(x - 1, y - 2, x - 2 - ef, y - 7, 'B1')
        pen.put(x - 2 - ef, y - 6, 'ol')
        pen.line(x, y - 2, x + 1, y - 6 + ef, 'B1')
    else:
        pen.put(x - 1, y - 3, 'B0'); pen.put(x - 1 - ef, y - 4, 'B0')
        pen.put(x + 1, y - 3, 'B1'); pen.put(x + 1, y - 4, 'B1')
    pen.blob(x, y, 2.6, 2.4, ('B0', 'B1', 'B2'))
    # long face sloping down-forward
    pen.blob(x + 2, y + 2, 2.0, 1.9, ('B0', 'B1', 'B2'), slope=0.8)
    pen.blob(x + 3.4, y + 3.4, 1.9, 1.6, ('MZ0', 'MZ', 'MZ'))
    pen.put(x + 4, y + 3, 'ol')  # nostril
    if P.get('blaze'):
        pen.line(x + 1, y - 1, x + 3, y + 2, 'BZ')
    if pose.get('eye') == 'c':
        pen.put(x - 1, y, 'ol'); pen.put(x, y, 'ol')
    else:
        pen.put(x, y - 1, 'ol'); pen.put(x, y, 'ol')
    if pose.get('chew'):
        pen.put(x + 3, y + 5, 'ol')
    if down:
        pen.put(x + 5, y + 5, 'GR'); pen.put(x + 4, y + 6, 'GR')


def equine_tail(pen, x, y, pose, P):
    ph = pose.get('tail', 0) % 4
    sw = [0, 1, 0, -1][ph]
    if pose.get('lie'):
        pen.line(x, y + 1, x - 4, y + 5, 'MN'); pen.line(x - 1, y + 1, x - 5, y + 4, 'MN'); return
    if P.get('tuft'):  # donkey: thin tail with tuft
        pen.line(x, y, x - 2, y + 5, 'B0'); pen.rect(x - 3 + sw, y + 5, 2, 3, 'MN'); return
    pen.line(x, y - 1, x - 3, y + 2, 'MN')
    pen.line(x - 1, y - 1, x - 4, y + 3, 'MN2')
    pen.line(x - 3, y + 2, x - 3 + sw, y + 9, 'MN')
    pen.line(x - 4, y + 3, x - 4 + sw, y + 8, 'MN2')


def equine_after(pen, ctx):
    ax, ay, hx, hy = ctx['nax'], ctx['nay'], ctx['hx'], ctx['hy']
    P = ctx['P']
    import math
    vx, vy = (hx - ax) * 0.85, (hy - ay) * 0.85
    ln = math.hypot(vx, vy) or 1
    nx, ny = vy / ln, -vx / ln          # normal; pick the one pointing up/back
    if nx + ny > 0:
        nx, ny = -nx, -ny
    r = P.get('neck_r', 2.5)
    n = max(4, int(ln) + 1)
    for i in range(n + 1):
        t = i / n
        x = ax + vx * t + nx * (r * (1 - 0.25 * t) - 0.3)
        y = ay + vy * t + ny * (r * (1 - 0.25 * t) - 0.3)
        pen.put(x, y, 'MN'); pen.put(x + nx, y + ny, 'MN2' if P.get('mane2') else 'MN')
    # forelock
    pen.put(hx, hy - 3, 'MN')


HORSE = dict(a=10, b=5.2, slope=0.18, leg=11, lw=2, lb=7, lf=6, far_dx=3, ox=-3, neck_r=2.8, p=2.4,
             head_up=(5, -8), head_down=(7, 8), head_rest=(7, -4), hoof='HF', hoof_h=1, blaze=True,
             head=equine_head, tail=equine_tail, after=equine_after, shadow_dx=-1, mane2=True,
             zpos=lambda c: (c['hx'] + 3, c['hy'] - 10))
HORSE_PAL = dict(B0='w1', B1='w2', B2='w3', MZ0='w1', MZ='w1', MN='w0', MN2='ol', HF='ol', BZ='k', GR='g3')
DONKEY = dict(a=9, b=5, slope=0.18, leg=8, lw=2, lb=6, lf=5, far_dx=3, ox=-3, neck_r=2.8, p=2.3,
              head_up=(5, -5), head_down=(6, 7), head_rest=(6, 1), hoof='HF', hoof_h=1, long_ear=True,
              head=equine_head, tail=equine_tail, after=equine_after, shadow_dx=-1, tuft=True,
              zpos=lambda c: (c['hx'] + 3, c['hy'] - 11))


def donkey_belly(pen, ctx):
    cx, cy, b, s = ctx['cx'], ctx['cy'], ctx['b'], ctx['s']
    pen.blob(cx, cy + b * 0.8, ctx['a'] * 0.7, b * 0.45, 'BL0', slope=s, only=True)


DONKEY['belly'] = donkey_belly
DONKEY_PAL = dict(B0='s0', B1='s1', B2='s2', MZ0='s2', MZ='k', MN='ol', MN2='ol', HF='ol', GR='g3', BL0='s2')


def horse():
    an = dict(idle=idle_poses(), walk=walk_poses(6, 2, 1), eat=graze_poses(), sleep=sleep_poses())
    b = quad_set('horse', W, H, HORSE, HORSE_PAL, an, 12, walk_ms=110)
    return b


def donkey():
    an = dict(idle=idle_poses(), walk=walk_poses(4, 2, 1), eat=graze_poses(), sleep=sleep_poses())
    return quad_set('donkey', W, H, DONKEY, DONKEY_PAL, an, 11)


# ------------------------------------------------------------------ LLAMA
def llama_head(pen, x, y, pose, P):
    ef = 1 if pose.get('ear') else 0
    # banana ears
    pen.line(x - 2, y - 2, x - 2 - ef, y - 6, 'B0'); pen.put(x - 1 - ef, y - 7, 'B0')
    pen.line(x, y - 2, x + 1, y - 6 + ef, 'B1'); pen.put(x + 2, y - 7 + ef, 'B1')
    pen.blob(x, y, 2.5, 2.3, ('B0', 'B1', 'B2'))
    pen.blob(x + 2.5, y + 1, 1.8, 1.5, ('FC0', 'FC', 'FC'))
    pen.put(x + 3, y + 1, 'ol')
    if pose.get('eye') == 'c':
        pen.put(x - 1, y, 'ol'); pen.put(x, y, 'ol')
    else:
        pen.put(x, y - 1, 'ol'); pen.put(x, y, 'ol')
    if pose.get('chew'):
        pen.put(x + 3, y + 2, 'FC0')
    if pose.get('head') == 'down':
        pen.put(x + 4, y + 3, 'GR'); pen.put(x + 3, y + 4, 'GR')


def llama_tail(pen, x, y, pose, P):
    up = [0, 0, 1, 0][pose.get('tail', 0) % 4]
    pen.blob(x - 1, y + 1 - up, 1.8, 2.2, ('B0', 'B1', 'B2'))


def llama_marks(pen, ctx):
    # fluffy fleece texture + blanket saddle stripe
    cx, cy, a, b, s = ctx['cx'], ctx['cy'], ctx['a'], ctx['b'], ctx['s']
    for x in range(int(cx - a), int(cx + a)):
        for y in range(int(cy - b - 2), int(cy + b + 2)):
            if noise(x, y, 7) < 0.12:
                pen.on(x, y, 'B2')
    for x in range(int(cx - 2), int(cx + 3)):
        for y in range(int(cy - b - 2), int(cy + 2)):
            pen.on(x, y + int(s * (x - cx)), 'RG' if (x % 2 == 0) else 'RG2')


LLAMA = dict(a=8, b=5, slope=0.12, leg=9, lw=2, lb=5, lf=5, far_dx=3, ox=-3, neck_r=2.6, p=2.0,
             head_up=(3, -12), head_down=(6, 7), head_rest=(5, -6), hoof='HF', hoof_h=1,
             head=llama_head, tail=llama_tail, marks=llama_marks, shadow_dx=-1, tail_behind=False,
             zpos=lambda c: (c['hx'] + 3, c['hy'] - 10))
LLAMA_PAL = dict(B0='w3', B1='w4', B2='k', FC0='w2', FC='w3', HF='w0', GR='g3', RG='r1', RG2='y1')


def llama():
    an = dict(idle=idle_poses(), walk=walk_poses(4, 2, 1), eat=graze_poses(), sleep=sleep_poses())
    return quad_set('llama', W, H, LLAMA, LLAMA_PAL, an, 10)


ALL = dict(cow=cow, horse=horse, donkey=donkey, llama=llama)

if __name__ == '__main__':
    names = sys.argv[1:] or list(ALL)
    for n in names:
        b = ALL[n]()
        review(b, os.path.join(SCR, f'rv_{n}.png'))
        zoom([b[0], b[1], b[2], b[4], b[6]], os.path.join(SCR, f'zm_{n}.png'), 6)
        print(n, len(b))

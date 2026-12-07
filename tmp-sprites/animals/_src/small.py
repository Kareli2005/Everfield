"""Small/medium quadrupeds (32x32): pig, sheep (woolly/sheared), goat, dog, cat, rabbit, mouse.
Run: python3 small.py [names...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

W, H = 32, 32
SCR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_review')


def eye(pen, x, y, pose, k='ol'):
    if pose.get('eye') == 'c':
        pen.put(x - 1, y, k); pen.put(x, y, k)
    else:
        pen.put(x, y, k)


# ------------------------------------------------------------------ PIG
def pig_head(pen, x, y, pose, P):
    ef = 1 if pose.get('ear') else 0
    pen.blob(x, y, 2.8, 2.6, ('B0', 'B1', 'B2'))
    # floppy ears pointing forward
    pen.put(x - 1, y - 3, 'B0'); pen.put(x, y - 3, 'B0'); pen.put(x + 1, y - 3 + ef, 'B0'); pen.put(x - 1, y - 4, 'B0')
    # snout disc
    pen.rect(x + 2, y, 2, 3, 'SN'); pen.put(x + 4, y + 1, 'SN')
    pen.put(x + 3, y + 1, 'SN0'); pen.put(x + 3, y + 2, 'SN0') if pose.get('chew') else None
    eye(pen, x + 1, y - 1, pose)
    if pose.get('head') == 'down':
        pen.put(x + 4, y + 3, 'DI'); pen.put(x + 2, y + 4, 'DI'); pen.put(x + 5, y + 4, 'DI')


def pig_tail(pen, x, y, pose, P):
    ph = pose.get('tail', 0) % 2
    pen.put(x, y, 'B0'); pen.put(x - 1, y - 1, 'B0'); pen.put(x - 1 - ph, y - 2, 'B0'); pen.put(x - ph, y - 2, 'B0')


PIG = dict(a=7, b=4.6, slope=0.15, leg=3, lw=2, lb=4, lf=4, far_dx=2, ox=-2, neck_r=2.6, p=2.2,
           head_up=(3, 0), head_down=(4, 3), head_rest=(4, 2), hoof='HF', hoof_h=1,
           head=pig_head, tail=pig_tail, zpos=lambda c: (c['hx'] + 1, c['hy'] - 8))
PIG_PAL = dict(B0='p0', B1='p1', B2='p1', SN='r2', SN0='r1', HF='w1', DI='w2')


# ------------------------------------------------------------------ SHEEP
def sheep_head(pen, x, y, pose, P):
    ef = 1 if pose.get('ear') else 0
    pen.rect(x - 4, y - 1 + ef, 2, 1, 'F0')  # ear
    pen.blob(x + 0.5, y + 0.5, 2.2, 2.6, ('F0', 'F1', 'F2'), slope=0.6)
    pen.put(x + 2, y + 2, 'F0')
    if P.get('wool_top', True):
        pen.blob(x - 0.5, y - 2.2, 1.8, 1.3, ('B0', 'B1', 'B2'))
    eye(pen, x + 1, y, pose, 'EY')
    if pose.get('head') == 'down':
        pen.put(x + 3, y + 3, 'GR'); pen.put(x + 2, y + 4, 'GR')


def sheep_tail(pen, x, y, pose, P):
    pen.blob(x, y + 1 + (pose.get('tail', 0) % 2), 1.5, 1.5, ('B0', 'B1', 'B2'))


def wool(pen, ctx):
    cx, cy, a, b, s = ctx['cx'], ctx['cy'], ctx['a'], ctx['b'], ctx['s']
    import math
    br = 1 if ctx['pose'].get('breathe') else 0
    for i in range(11):
        t = math.pi + i * math.pi / 10  # top half puffs
        px = cx + math.cos(t) * a * 0.92
        py = cy + math.sin(t) * (b * 0.92) + s * (px - cx) - br * 0
        pen.blob(px, py, 1.8, 1.6, ('B0', 'B1', 'B2'))
    for x in range(int(cx - a), int(cx + a)):
        for y in range(int(cy - b), int(cy + b)):
            if noise(x, y, 3) < 0.10:
                pen.on(x, y, 'B0')


SHEEP = dict(a=7, b=4.6, slope=0.12, leg=4, lw=1, lb=4, lf=4, far_dx=2, ox=-2, neck_r=2.0, p=2.0,
             head_up=(3, -2), head_down=(4, 4), head_rest=(4, 1), hoof='F0', hoof_h=1, leg_hi=None,
             head=sheep_head, tail=sheep_tail, marks=wool, zpos=lambda c: (c['hx'] + 1, c['hy'] - 8))
SHEEP_SHORN = dict(SHEEP, a=5.5, b=3.6, leg=4, marks=None, wool_top=False, neck_r=1.6,
                   head_up=(3, -2), head_down=(4, 5))
SHEEP_PAL = dict(B0='s2', B1='k', B2='k', F0='ol', F1='s0', F2='s1', EY='k', GR='g3')
SHEEP_SHORN_PAL = dict(B0='p0', B1='s2', B2='k', F0='ol', F1='s0', F2='s1', EY='k', GR='g3')
# hack: legs use B1 (wool) by default; sheep legs should be dark -> override via leg colour roles
for _p in (SHEEP, SHEEP_SHORN):
    _p['leg_col'] = 'F1'; _p['leg_far'] = 'F0'


# ------------------------------------------------------------------ GOAT
def goat_head(pen, x, y, pose, P):
    ef = 1 if pose.get('ear') else 0
    pen.line(x - 1, y - 2, x - 3, y - 5, 'HN'); pen.line(x, y - 2, x - 2, y - 5, 'HN0')  # horns swept back
    pen.rect(x - 4, y + ef, 2, 1, 'B0')
    pen.blob(x + 0.5, y + 0.5, 2.0, 2.4, ('B0', 'B1', 'B2'), slope=0.7)
    pen.put(x + 2, y + 2, 'B0')
    pen.line(x + 1, y + 3, x + 1, y + 5, 'BD')  # beard
    eye(pen, x + 1, y, pose)
    if pose.get('chew'):
        pen.put(x + 2, y + 3, 'ol')
    if pose.get('head') == 'down':
        pen.put(x + 3, y + 3, 'GR'); pen.put(x + 3, y + 4, 'GR')


def goat_tail(pen, x, y, pose, P):
    up = pose.get('tail', 0) % 2
    pen.put(x, y - up, 'B1'); pen.put(x - 1, y - 1 - up, 'B1'); pen.put(x - 1, y - 2 - up, 'B0')


def goat_marks(pen, ctx):
    cx, cy, a, b, s = ctx['cx'], ctx['cy'], ctx['a'], ctx['b'], ctx['s']
    pen.blob(cx - 2, cy - 1, 2.5, 2, ('SP', 'SP', 'SP2'), only=True)


GOAT = dict(a=6, b=3.8, slope=0.12, leg=5, lw=1, lb=4, lf=4, far_dx=2, ox=-2, neck_r=1.8, p=2.2,
            head_up=(3, -4), head_down=(4, 5), head_rest=(4, 0), hoof='HF', hoof_h=1,
            head=goat_head, tail=goat_tail, marks=goat_marks, zpos=lambda c: (c['hx'] + 1, c['hy'] - 9))
GOAT_PAL = dict(B0='s1', B1='s2', B2='k', HN='w2', HN0='w1', BD='s2', HF='s0', GR='g3', SP='w3', SP2='w4')


# ------------------------------------------------------------------ DOG
def dog_head(pen, x, y, pose, P):
    ef = 1 if pose.get('ear') else 0
    pen.blob(x, y, 2.5, 2.3, ('B0', 'B1', 'B2'))
    pen.blob(x + 2.5, y + 1, 1.6, 1.2, ('MZ0', 'MZ', 'MZ'))
    pen.put(x + 4, y + 0, 'ol')  # nose
    # floppy ear
    pen.rect(x - 2, y - 2 - ef, 2, 1, 'EA'); pen.rect(x - 2, y - 1, 2, 3, 'EA')
    eye(pen, x + 1, y - 1, pose)
    if pose.get('pant'):
        pen.put(x + 2, y + 2, 'TG'); pen.put(x + 2, y + 3, 'TG')


def dog_tail(pen, x, y, pose, P):
    if pose.get('lie'):
        pen.line(x, y + 2, x + 3, y + 5, 'B1'); return
    w = [0, 1, 2, 1][pose.get('tail', 0) % 4] if pose.get('wag', True) else 0
    pen.line(x, y, x - 2, y - 3 + w, 'B1'); pen.put(x - 2, y - 4 + w, 'TP')


DOG = dict(a=5.5, b=3.2, slope=0.1, leg=4, lw=1, lb=4, lf=4, far_dx=2, ox=-2, neck_r=1.8, p=2.2,
           head_up=(2, -4), head_down=(4, 4), head_rest=(4, 1), hoof='PW', hoof_h=1,
           head=dog_head, tail=dog_tail, zpos=lambda c: (c['hx'] + 1, c['hy'] - 8))
DOG_PAL = dict(B0='w2', B1='w3', B2='w4', MZ0='w4', MZ='k', EA='w1', TG='r2', TP='k', PW='k')
# ------------------------------------------------------------------ CAT
def cat_head(pen, x, y, pose, P):
    ef = 1 if pose.get('ear') else 0
    pen.blob(x, y, 2.4, 2.1, ('B0', 'B1', 'B2'))
    pen.put(x - 2, y - 2, 'B0'); pen.put(x - 2, y - 3 + ef, 'B0'); pen.put(x - 1, y - 2, 'B0')  # ears
    pen.put(x + 1, y - 2, 'B1'); pen.put(x + 1, y - 3, 'B1'); pen.put(x + 2, y - 2, 'B1')
    pen.put(x + 2, y + 1, 'MZ'); pen.put(x + 1, y + 1, 'MZ')
    pen.put(x + 3, y, 'NS')
    if pose.get('eye') == 'c':
        pen.put(x, y, 'ol'); pen.put(x + 1, y, 'ol')
    else:
        pen.put(x + 1, y - 1, 'EY'); pen.put(x + 1, y, 'ol')


def cat_tail(pen, x, y, pose, P):
    if pose.get('lie'):
        pen.line(x, y + 3, x + 6, y + 5, 'B1'); pen.put(x + 7, y + 5, 'B0'); return
    c = [0, 1, 1, 0][pose.get('tail', 0) % 4]
    pen.line(x, y, x - 1, y - 4, 'B1'); pen.line(x - 1, y - 4, x - c, y - 6, 'B1'); pen.put(x + 1 - c, y - 7, 'B0')


def cat_marks(pen, ctx):
    cx, cy, a, b, s = ctx['cx'], ctx['cy'], ctx['a'], ctx['b'], ctx['s']
    for ox in (-3, -1, 1, 3):
        pen.on(cx + ox, cy - b + 1, 'B0'); pen.on(cx + ox, cy - b + 2, 'B0')
    pen.blob(cx + 1, cy + b * 0.7, a * 0.6, 1.3, 'MZ', only=True)


CAT = dict(a=5, b=2.8, slope=0.1, leg=4, lw=1, lb=3, lf=4, far_dx=2, ox=-2, neck_r=1.5, p=2.2,
           head_up=(2, -3), head_down=(4, 4), head_rest=(4, 1), hoof='MZ', hoof_h=1,
           head=cat_head, tail=cat_tail, marks=cat_marks, zpos=lambda c: (c['hx'] + 1, c['hy'] - 7))
CAT_PAL = dict(B0='o1', B1='y0', B2='y1', MZ='k', NS='r2', EY='g3')


# ------------------------------------------------------------------ RABBIT
def rabbit_head(pen, x, y, pose, P):
    ef = 1 if pose.get('ear') else 0
    if pose.get('lie'):
        pen.line(x - 1, y - 2, x - 5, y - 3, 'B1'); pen.line(x - 1, y - 1, x - 5, y - 2, 'B0')
    else:
        pen.line(x - 1, y - 2, x - 2 - ef, y - 7, 'B0'); pen.line(x, y - 2, x - 1 - ef, y - 7, 'B1')
        pen.line(x - 1, y - 3, x - 1 - ef, y - 6, 'IN')
    pen.blob(x, y, 2.3, 2.1, ('B0', 'B1', 'B2'))
    pen.put(x + 2, y + 1, 'IN')
    pen.put(x + 2, y + 1 + (1 if pose.get('chew') else 0), 'IN')
    eye(pen, x + 1, y - 1, pose)
    if pose.get('head') == 'down':
        pen.put(x + 3, y + 2, 'GR'); pen.put(x + 3, y + 3, 'GR'); pen.put(x + 2, y + 3, 'GR')


def rabbit_tail(pen, x, y, pose, P):
    pen.blob(x + 0.5, y + 1.5, 1.4, 1.4, ('k', 'k', 'k'))


RABBIT = dict(a=4.5, b=3.4, slope=0.0, leg=2, lw=2, lb=2, lf=3, far_dx=1, ox=-1, neck_r=1.6, p=2.0,
              head_up=(1, -2), head_down=(3, 2), head_rest=(2, 0), hoof='B2', hoof_h=1, tail_behind=False,
              head=rabbit_head, tail=rabbit_tail, zpos=lambda c: (c['hx'] + 2, c['hy'] - 8))
RABBIT_PAL = dict(B0='w2', B1='w3', B2='w4', IN='p1', GR='g3')


def hop_poses():
    seq = [(0, 0, 0, 0), (-1, 0, 1, 0), (-1, -2, 2, 2), (1, -3, 3, 3), (1, -1, 1, 1), (0, 0, 0, 0)]
    out = []
    for i, (dx, bdy, lift, _) in enumerate(seq):
        out.append(dict(legs=[(dx, lift), (-dx, lift), (dx, lift), (-dx, lift)], bdy=bdy, tail=i, eye='o',
                        hop=bdy))
    return out


def nibble_poses():
    return [dict(head='down', chew=i % 2, hdy=[0, 1, 0, 1][i], ear=1 if i == 2 else 0, eye='o') for i in range(4)]


# ------------------------------------------------------------------ MOUSE
def mouse_head(pen, x, y, pose, P):
    pen.blob(x - 1, y - 2, 1.4, 1.4, ('IN', 'IN', 'IN'))  # round ear
    pen.blob(x, y, 1.6, 1.4, ('B0', 'B1', 'B2'))
    pen.put(x + 2, y + 1, 'B1'); pen.put(x + 3, y + 1, 'IN')
    pen.put(x + 1, y, 'ol') if pose.get('eye') != 'c' else pen.put(x + 1, y, 'B0')
    if pose.get('chew'):
        pen.put(x + 3, y + 2, 'y1')


def mouse_tail(pen, x, y, pose, P):
    c = [0, 1, 0, -1][pose.get('tail', 0) % 4]
    if pose.get('lie'):
        pen.line(x, y + 2, x + 3, y + 4, 'IN'); pen.line(x + 3, y + 4, x + 6, y + 4, 'IN'); return
    pen.line(x, y + 1, x - 3, y + 2 + c, 'IN'); pen.line(x - 3, y + 2 + c, x - 5, y + 1, 'IN')


MOUSE = dict(a=3.2, b=2.2, slope=0.0, leg=1, lw=1, lb=2, lf=2, far_dx=1, ox=0, neck_r=1.0, p=2.0,
             head_up=(1, 0), head_down=(1, 1), head_rest=(1, 1), hoof='IN', hoof_h=1,
             head=mouse_head, tail=mouse_tail, zpos=lambda c: (c['hx'] + 1, c['hy'] - 6))
MOUSE_PAL = dict(B0='s0', B1='s1', B2='s2', IN='p1')


# ------------------------------------------------------------------ builders
def std(eat=True, sleep=True, walk=(4, 1, 1), eatp=None, idle_extra=None):
    an = dict(idle=idle_poses(idle_extra), walk=walk_poses(*walk))
    if eat:
        an['eat'] = eatp or graze_poses()
    if sleep:
        an['sleep'] = sleep_poses()
    return an


def pig():
    return quad_set('pig', W, H, PIG, PIG_PAL, std(), 8)


def sheep():
    b = quad_set('sheep', W, H, SHEEP, SHEEP_PAL, std(), 8)
    b += quad_set('sheep_sheared', W, H, SHEEP_SHORN, SHEEP_SHORN_PAL, std(), 7)
    return b


def goat():
    return quad_set('goat', W, H, GOAT, GOAT_PAL, std(), 7)


def dog():
    an = std(eat=False, idle_extra=lambda i: dict(pant=i % 2 == 0, eye='o' if i != 3 else 'c'))
    b = quad_set('dog', W, H, DOG, DOG_PAL, an, 7, walk_ms=110)
    return b


def cat():
    return quad_set('cat', W, H, CAT, CAT_PAL, std(eat=False), 6, walk_ms=120)


def rabbit():
    an = dict(idle=idle_poses(), walk=hop_poses(), eat=nibble_poses(), sleep=sleep_poses())
    return quad_set('rabbit', W, H, RABBIT, RABBIT_PAL, an, 5, walk_ms=90)


def mouse():
    an = dict(idle=idle_poses(lambda i: dict(hdx=[0, 1, 0, 1][i], hdy=0)), walk=walk_poses(4, 1, 0),
              eat=nibble_poses(), sleep=sleep_poses())
    return quad_set('mouse', W, H, MOUSE, MOUSE_PAL, an, 4, walk_ms=70)


ALL = dict(pig=pig, sheep=sheep, goat=goat, dog=dog, cat=cat, rabbit=rabbit, mouse=mouse)

if __name__ == '__main__':
    names = sys.argv[1:] or list(ALL)
    for n in names:
        b = ALL[n]()
        review(b, f'{SCR}/rv_{n}.png')
        print(n, len(b))

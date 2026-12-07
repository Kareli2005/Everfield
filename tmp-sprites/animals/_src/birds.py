"""Birds (32x32): chicken, rooster, chick, duck, goose, turkey, crow.
Run: python3 birds.py [names...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

W, H = 32, 32
SCR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_review')


def bird(sp, d, P, pose, pal):
    pen = Pen(sp, d, pal)
    gy = H - 5
    a, b = P['a'], P['b']
    cx = W / 2 + P.get('ox', 0) + pose.get('bdx', 0)
    sit = pose.get('sit', False)
    L = P['leg']
    bcy = (gy - b + 1.5) if sit else (gy - L - b + 1.5)
    bcy += pose.get('bdy', 0)
    ctx = dict(pen=pen, cx=cx, cy=bcy, a=a, b=b, gy=gy, pose=pose, P=P)
    # tail (behind)
    tx, ty = cx - a * 0.8, bcy - b * 0.3
    P['tail'](pen, tx, ty, pose, P)
    # legs
    if not sit:
        legs = pose.get('legs', [(0, 0), (0, 0)])
        for j, (lx, (dx, lift)) in enumerate(zip((cx + P.get('lfar', 1), cx + P.get('lnear', -1)), legs)):
            col = 'LG0' if j == 0 else 'LG'
            top = int(bcy + b * 0.6)
            foot = gy - (1 if j == 0 else 0) - lift
            pen.line(lx, top, lx + dx, foot, col)
            if P.get('web'):
                pen.rect(lx + dx - 1, foot, 3, 1, col)
            else:
                pen.put(lx + dx + 1, foot, col); pen.put(lx + dx - 1, foot, col)
    # body
    pen.blob(cx, bcy, a, b, ('B0', 'B1', 'B2'), slope=P.get('slope', -0.15))
    # wing
    wf = pose.get('flap', 0)
    wx, wy = cx - a * 0.15, bcy - b * 0.05 - wf
    pen.blob(wx, wy, a * 0.62, b * 0.55, ('WG0', 'WG', 'WG1'), slope=P.get('slope', -0.15) - 0.2)
    if P.get('marks'):
        P['marks'](pen, ctx)
    # neck + head
    hp = pose.get('head', 'up')
    hv = P.get('head_' + hp, P['head_up'])
    nax, nay = cx + a * 0.55, bcy - b * 0.45
    hx = nax + hv[0] + pose.get('hdx', 0)
    hy = nay + hv[1] + pose.get('hdy', 0)
    ctx.update(hx=hx, hy=hy)
    nr = P.get('neck_r', 1.6)
    n = int(max(abs(hx - nax), abs(hy - nay))) + 1
    for i in range(n + 1):
        t = i / n
        pen.blob(nax + (hx - nax) * t, nay + (hy - nay) * t, nr, nr, ('N0', 'N1', 'N2'))
    P['head'](pen, hx, hy, pose, P)
    return ctx


def beak_head(pen, x, y, pose, P):
    r = P.get('head_r', 2.0)
    down = pose.get('head') in ('down', 'peck')
    if P.get('comb'):
        cmb = P['comb']
        for i in range(cmb):
            pen.put(x - 1 + i, y - r - 1 - (i % 2 == 0 and cmb > 2), 'CM')
            pen.put(x - 1 + i, y - r, 'CM')
    pen.blob(x, y, r, r, ('N0', 'N1', 'N2'))
    # beak
    bl = P.get('beak', 2)
    if P.get('bill'):  # flat duck bill
        pen.rect(x + r - 0.5, y, bl, 2, 'BK'); pen.put(x + r - 0.5 + bl - 1, y + 1, 'BK0')
    else:
        for i in range(bl):
            pen.put(x + r + i, y + (1 if down else 0) * 0, 'BK')
        pen.put(x + r, y + 1, 'BK0')
    if P.get('wattle'):
        pen.put(x + r - 1, y + r - 0, 'CM'); pen.put(x + r - 1, y + r + 1, 'CM')
        if P['wattle'] > 1:
            pen.put(x + r - 2, y + r, 'CM')
    if P.get('snood'):
        pen.put(x + r, y - 1, 'CM'); pen.put(x + r + 1, y + 1, 'CM'); pen.put(x + r + 1, y + 2, 'CM')
    if pose.get('eye') == 'c':
        pen.put(x, y - 0.5, 'ol')
        pen.put(x - 1, y - 0.5, 'ol')
    else:
        pen.put(x + 0.5, y - 0.7, 'EY')
    if pose.get('head') == 'down' and P.get('crumbs', True):
        pen.put(x + r + bl, y + 2, 'GR')


def fan_tail(pen, x, y, pose, P):
    k = P.get('tail_k', 'tail')
    up = [0, 0, 1, 0][pose.get('tail', 0) % 4]
    if k == 'cock':  # rooster sickle feathers
        pen.line(x, y, x - 3, y - 6 - up, 'TL0'); pen.line(x - 1, y, x - 4, y - 5 - up, 'TL')
        pen.line(x - 3, y - 6 - up, x - 5, y - 3, 'TL'); pen.line(x - 4, y - 5, x - 6, y - 1, 'TL2')
        pen.line(x + 1, y, x - 1, y - 6, 'TL0'); pen.line(x - 2, y + 1, x - 5, y + 2, 'TL')
    elif k == 'hen':
        pen.blob(x - 1, y - 2 - up, 2.0, 2.6, ('B0', 'B1', 'B2'), slope=-1.0)
    elif k == 'duck':
        pen.blob(x - 1, y - 1 - up, 2.0, 1.4, ('B0', 'B1', 'B2'), slope=-0.6)
        if P.get('curl'):
            pen.put(x - 1, y - 3 - up, 'TL'); pen.put(x - 2, y - 3 - up, 'TL')
    elif k == 'turkey' and pose.get('sit'):  # fan folded while roosting
        pen.blob(x - 1, y - 1, 3.2, 2.2, ('TL0', 'TL', 'TL2'), slope=-0.5)
        pen.line(x - 4, y - 2, x - 2, y - 3, 'TL3')
    elif k == 'turkey':
        cx, cy = x + 1, y - 2
        for rr, kk in ((8.2, 'TL2'), (7.0, 'TL'), (5.4, 'TL0'), (4.2, 'TL')):
            for yy in range(int(cy - rr) - 1, int(cy + 2)):
                for xx in range(int(cx - rr) - 1, int(cx + rr) + 2):
                    dd = math.hypot((xx + .5 - cx) * 0.95, yy + .5 - cy)
                    if dd <= rr - up * 0.5:
                        pen.put(xx, yy, kk)
        for i in range(-3, 4):  # feather separators
            ang = math.pi / 2 + i * 0.38
            pen.line(cx, cy, cx + math.cos(ang) * -7.5, cy - math.sin(ang) * 7.5, 'TL0')
        # band tips
        for xx in range(int(cx - 9), int(cx + 10)):
            for yy in range(int(cy - 9), int(cy + 2)):
                dd = math.hypot((xx + .5 - cx) * 0.95, yy + .5 - cy)
                if 7.4 < dd <= 8.2 - up * 0.5:
                    pen.put(xx, yy, 'TL3')
    elif k == 'crow':
        pen.line(x, y, x - 4, y - 1 - up, 'B0'); pen.line(x, y + 1, x - 4, y - up, 'B0'); pen.line(x, y - 1, x - 3, y - 2 - up, 'B1')
    elif k == 'chick':
        pen.put(x, y - 1, 'B0')


# ----------------------------------------------------------------- definitions
CHICKEN = dict(a=4.2, b=3.4, leg=4, ox=-1, slope=-0.2, head_up=(1, -3), head_down=(4, 5), head_mid=(3, 1),
               head_rest=(0, -1), neck_r=1.6, head_r=1.9, beak=1, comb=3, wattle=1, tail=fan_tail, tail_k='hen',
               head=beak_head)
CHICKEN_PAL = dict(B0='s2', B1='k', B2='k', WG0='s1', WG='s2', WG1='k', N0='s2', N1='k', N2='k', BK='y1', BK0='y0',
                   LG='y0', LG0='o1', CM='r1', EY='ol', GR='y1')
ROOSTER = dict(CHICKEN, a=4.4, b=3.5, leg=5, head_up=(1, -4), comb=4, wattle=2, tail_k='cock', neck_r=1.8)
ROOSTER_PAL = dict(B0='r0', B1='o1', B2='y0', WG0='r0', WG='r1', WG1='o1', N0='o1', N1='y0', N2='y1', BK='y1',
                   BK0='y0', LG='y0', LG0='o1', CM='r1', EY='ol', TL0='g0', TL='g1', TL2='b0', GR='y1')
CHICK = dict(a=2.4, b=2.1, leg=2, ox=0, slope=0, head_up=(0, -1), head_down=(2, 3), head_mid=(1, 1),
             head_rest=(0, 0), neck_r=1.0, head_r=1.6, beak=1, tail=fan_tail, tail_k='chick', head=beak_head)
CHICK_PAL = dict(B0='y0', B1='y1', B2='y2', WG0='y0', WG='y1', WG1='y1', N0='y0', N1='y1', N2='y2', BK='o1',
                 BK0='o1', LG='o1', LG0='y0', EY='ol', GR='g3')
DUCK = dict(a=5, b=3, leg=2, ox=-1, slope=-0.1, head_up=(1, -4), head_down=(4, 4), head_mid=(3, 0),
            head_rest=(-1, 0), neck_r=1.5, head_r=2.0, beak=2, bill=True, web=True, tail=fan_tail, tail_k='duck',
            head=beak_head, curl=True)
DUCK_PAL = dict(B0='w2', B1='w3', B2='w4', WG0='w1', WG='w2', WG1='w3', N0='g0', N1='g1', N2='g2', BK='y1',
                BK0='y0', LG='o1', LG0='y0', EY='ol', TL='g0', GR='g3')


def duck_marks(pen, ctx):  # white neck ring of a mallard drake
    x, y = ctx['cx'] + ctx['a'] * 0.55, ctx['cy'] - ctx['b'] * 0.45
    pen.put(x, y - 1, 'k'); pen.put(x + 1, y - 1, 'k')


DUCK['marks'] = duck_marks
GOOSE = dict(DUCK, a=5.5, b=3.4, leg=3, head_up=(2, -8), head_down=(5, 5), head_mid=(4, -1), head_rest=(-1, 0),
             neck_r=1.2, head_r=1.7, curl=False, marks=None)
GOOSE_PAL = dict(B0='s1', B1='s2', B2='k', WG0='s0', WG='s1', WG1='s2', N0='s2', N1='k', N2='k', BK='o1',
                 BK0='r1', LG='o1', LG0='r1', EY='ol', GR='g3')
TURKEY = dict(a=5, b=4, leg=4, ox=0, slope=-0.1, head_up=(2, -5), head_down=(4, 5), head_mid=(3, 0),
              head_rest=(0, -2), neck_r=1.3, head_r=1.5, beak=1, snood=True, wattle=2, tail=fan_tail,
              tail_k='turkey', head=beak_head)
TURKEY_PAL = dict(B0='w0', B1='w1', B2='w2', WG0='w0', WG='w1', WG1='w3', N0='s1', N1='s2', N2='b2', BK='y1',
                  BK0='y0', LG='r2', LG0='p0', CM='r1', EY='ol', TL0='w1', TL='w2', TL2='w3', TL3='k', GR='y1')
CROW = dict(a=3.6, b=2.6, leg=3, ox=0, slope=-0.15, head_up=(1, -2), head_down=(3, 4), head_mid=(2, 1),
            head_rest=(0, 0), neck_r=1.4, head_r=1.8, beak=2, tail=fan_tail, tail_k='crow', head=beak_head)
CROW_PAL = dict(B0='ol', B1='s0', B2='b0', WG0='ol', WG='s0', WG1='b0', N0='ol', N1='s0', N2='b0', BK='s1',
                BK0='s0', LG='s0', LG0='ol', EY='y1', GR='y1')


def b_idle():
    return [dict(eye='c' if i == 2 else 'o', hdx=[0, 0, 1, 0][i], hdy=[0, 0, 0, 1][i] * 0, tail=i) for i in range(4)]


def b_walk(n=4, hop=False):
    out = []
    for i in range(n):
        if hop:  # crow/chick hop
            bdy = [0, -2, -3, -1][i]
            out.append(dict(legs=[(0, -bdy)] * 2 if False else [(1 if bdy else 0, 0), (1 if bdy else 0, 0)],
                            bdy=bdy, tail=i, eye='o', flap=1 if bdy < -1 else 0))
            continue
        A = [(1, 0), (0, 1), (-1, 0), (0, 0)][i]
        B = [(-1, 0), (0, 0), (1, 0), (0, 1)][i]
        out.append(dict(legs=[A, B], bdy=-1 if i in (1, 3) else 0, hdx=1 if i in (0, 2) else 0, tail=i, eye='o',
                        bdx=0))
    return out


def b_waddle():  # ducks & geese
    out = []
    for i in range(4):
        A = [(1, 0), (0, 1), (-1, 0), (0, 0)][i]
        B = [(-1, 0), (0, 0), (1, 0), (0, 1)][i]
        out.append(dict(legs=[A, B], bdy=-1 if i in (1, 3) else 0, bdx=[0, 1, 0, -1][i] * 0, tail=i, eye='o',
                        hdx=[0, 1, 0, -1][i] if i % 2 else 0))
    return out


def b_peck():
    hs = ['up', 'mid', 'down', 'mid']
    return [dict(head=hs[i], eye='o', tail=i, hdy=0) for i in range(4)]


def b_sleep():
    return [dict(sit=True, head='rest', eye='c', bdy=0, hdy=[0, 0, 1, 1][i], z=i) for i in range(4)]


def bird_set(name, P, pal, anims, srx):
    built = []
    for anim, poses in anims.items():
        n = len(poses)
        dur = DUR.get(anim) or [120] * n
        if anim == 'eat':
            dur = [160, 90, 260, 90]
        for fc in ('se', 'sw'):
            d = 1 if fc == 'se' else -1
            nm = f'{name}_{anim}_{fc}'

            def draw(sp, i, poses=poses, d=d):
                ctx = bird(sp, d, P, poses[i], pal)
                if poses[i].get('z') is not None:
                    zzz(ctx['pen'], ctx['hx'] + 2, ctx['hy'] - 6, poses[i]['z'])
            build(nm, W, H, n, dur, draw, srx)
            built.append(nm)
    return built


def std(walk=None, eat=True):
    an = dict(idle=b_idle(), walk=walk or b_walk())
    if eat:
        an['eat'] = b_peck()
    an['sleep'] = b_sleep()
    return an


ALL = dict(
    chicken=lambda: bird_set('chicken', CHICKEN, CHICKEN_PAL, std(), 5),
    rooster=lambda: bird_set('rooster', ROOSTER, ROOSTER_PAL, std(), 5),
    chick=lambda: bird_set('chick', CHICK, CHICK_PAL, std(b_walk(4, hop=True)), 3),
    duck=lambda: bird_set('duck', DUCK, DUCK_PAL, std(b_waddle()), 6),
    goose=lambda: bird_set('goose', GOOSE, GOOSE_PAL, std(b_waddle()), 6),
    turkey=lambda: bird_set('turkey', TURKEY, TURKEY_PAL, std(), 7),
    crow=lambda: bird_set('crow', CROW, CROW_PAL, std(b_walk(4, hop=True)), 4),
)

if __name__ == '__main__':
    names = sys.argv[1:] or list(ALL)
    for n in names:
        b = ALL[n]()
        review(b, f'{SCR}/rv_{n}.png')
        print(n, len(b))

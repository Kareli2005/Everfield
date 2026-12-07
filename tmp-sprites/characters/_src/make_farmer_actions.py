"""Everfield farmer action animations (male + female farmer, SE and SW).
hoe, plant, water, harvest, chop, fish, carry (walk), sit, wave.
Same charbase.Body as the walk cycles; tools hang off the hand anchors."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charbase import Body, Pose, build, walk_pose, rnd
from make_townsfolk import FARMER_M, FARMER_F

# slimmer ramps so tools/fx fit the 16-colour budget
SLIM = {
    'farmer_m': dict(FARMER_M, top=('r1', 'r1', 'r0'), bottom=('b1', 'b1', 'b0')),
    'farmer_f': dict(FARMER_F, top=('g2', 'g2', 'g1'), bottom=('g2', 'g2', 'g1')),
}
TOOL_RAMPS = dict(wood=('w3', 'w2', 'w1'), metal=('s2', 's2', 's1'), stump=('w2', 'w1', 'w0'), stumptop=('w3', 'w3', 'w2'), ring='y0',
                  log=('w3', 'w3', 'w2'), logend='y1', can=('s2', 's1', 's0'), rod=('w2', 'w1', 'w0'),
                  crop=('o1', 'o1', 'o1'), leaf=('g3', 'g2', 'g2'), pouch=('w3', 'w2', 'w1'),
                  basket=('w3', 'w2', 'w1'), apple='r1', bob='r1', bobw='k')


def P(**k):
    return Pose(**k)


def dirv(deg):
    a = math.radians(deg)
    return math.cos(a), math.sin(a)


# ------------------------------------------------------------- tool helpers
def long_tool(nh, deg, length, head, butt=3, layer='head'):
    """handle through near hand at angle deg; returns (items, far hand)."""
    ux, uy = dirv(deg)
    bx, by = nh[0] - ux * butt, nh[1] - uy * butt
    tx, ty = nh[0] + ux * length, nh[1] + uy * length
    fh = (rnd(nh[0] + ux * 4), rnd(nh[1] + uy * 4))

    def f(g, c):
        g.line(bx, by, tx, ty, 'wood.handle')
        px, py = -uy, ux  # perpendicular (rigid with handle)
        if head == 'hoe':
            for k in range(0, 4):
                g.put(tx + px * k, ty + py * k, 'metal.blade')
            g.put(tx + px * 3 + ux, ty + py * 3 + uy, 'metal.blade')
        elif head == 'axe':
            for k in range(-1, 3):
                for j in range(0, 3):
                    g.put(tx - ux * k + px * j, ty - uy * k + py * j, 'metal.axe')
    return [(layer, f)], fh


def stump(with_log=True, split=0):
    def f(g, c):
        G = c['G']
        cx, top = 25, G - 4
        g.rect(cx - 4, top, 9, 3, 'stump.side')
        g.ellipse(cx + .5, top + 3, 4.5, 1.4, 'stump.side')
        g.ellipse(cx + .5, top, 4.5, 1.6, 'stumptop.t')
        if with_log and not split:
            g.rect(cx - 1, top - 6, 3, 6, 'log.l')
            g.hl(cx - 1, cx + 1, top - 7, 'logend.e')
        elif split:
            o = split
            g.rect(cx - 2 - o, top - 4 + o * 2, 2, 5 - o * 2, 'log.a')
            g.put(cx - 2 - o, top - 5 + o * 2, 'logend.e')
            g.rect(cx + 2 + o, top - 4 + o * 2, 2, 5 - o * 2, 'log.b')
            g.put(cx + 3 + o, top - 5 + o * 2, 'logend.e')
        else:
            g.put(cx, top, 'ring.r'); g.put(cx + 1, top, 'ring.r')
    return f


def fx_dots(pts, key):
    def f(g, c):
        for x, y in pts:
            g.fxput(x, y, key)
    return f


def combine(*fns):
    def f(g, c):
        for fn in fns:
            fn(g, c)
    return f


# ------------------------------------------------------------------ actions
def act_hoe():
    frames = [  # near hand, angle, crouch, lean, tool layer, dirt fx
        ((17, 33), 50, 0, 0, 'head', []),
        ((19, 26), -50, 0, 0, 'head', []),
        ((17, 13), -160, 0, -1, 'farhand', []),
        ((19, 25), -5, 0, 1, 'head', []),
        ((17, 34), 52, 1, 1, 'head', [(26, 39), (28, 38), (23, 38), (29, 40), (24, 37)]),
        ((17, 33), 50, 0, 0, 'head', [(27, 41), (30, 41), (22, 41)]),
    ]
    out = []
    for nh, deg, cr, ln, lay, dirt in frames:
        items, fh = long_tool(nh, deg, 11, 'hoe', layer=lay)
        mound = [(23, 42), (24, 42), (25, 42), (26, 42), (24, 41), (25, 41)]
        items.append(('legs', fx_dots_lab(mound, 'stump.side')))
        out.append(P(NA=nh, FA=fh, crouch=cr, lean=ln, items=items, near_behind=(lay == 'farhand'),
                     fx=combine(fx_dots(dirt, 'w2'))))
    return out, [140, 110, 160, 80, 180, 140]


def fx_dots_lab(pts, lab):
    def f(g, c):
        for x, y in pts:
            g.put(x, y, lab)
    return f


def act_chop():
    frames = [
        ((18, 32), 35, 0, 0, 'head', 0, []),
        ((19, 26), -70, 0, 0, 'head', 0, []),
        ((17, 13), -165, 0, -1, 'farhand', 0, []),
        ((19, 25), -10, 0, 1, 'head', 0, []),
        ((19, 31), 30, 1, 1, 'head', 1, [(22, 31), (28, 30), (21, 33), (29, 33)]),
        ((18, 32), 35, 0, 0, 'head', 2, [(20, 41), (30, 41)]),
    ]
    out = []
    for nh, deg, cr, ln, lay, split, chips in frames:
        items, fh = long_tool(nh, deg, 8, 'axe', layer=lay)
        items.insert(0, ('legs', stump(True, split)))
        out.append(P(NA=nh, FA=fh, crouch=cr, lean=ln, items=items, near_behind=(lay == 'farhand'),
                     fx=fx_dots(chips, 'w3')))
    return out, [140, 110, 160, 80, 180, 160]


def act_water():
    out = []
    for t in range(4):
        nh = (19, 31 + (t % 2 == 1))

        def can(g, c, nh=nh):
            x, y = nh
            g.rect(x - 1, y + 1, 5, 4, 'can.body')
            g.line(x - 1, y, x + 3, y, 'can.handle')
            g.line(x + 4, y + 2, x + 7, y + 4, 'can.spout')
            g.put(x + 8, y + 5, 'can.spout')
        drops = []
        sx, sy = nh[0] + 8, nh[1] + 6
        for k in range(5):
            yy = sy + ((k * 3 + t * 2) % 10)
            drops.append((sx + (k % 2), yy))
        puddle = [(26 + i, 43) for i in range(5)] + [(27 + ((t + 1) % 3), 42)]
        out.append(P(NA=nh, FA=(nh[0] + 2, nh[1] + 4), lean=1, breath=t % 2,
                     items=[('head', can)], fx=combine(fx_dots(drops, 'b1'), fx_dots(puddle, 'b1'))))
    return out, [130] * 4


def act_plant():
    seq = [  # near hand, far hand, crouch, lean, seeds
        ((12, 34), None, 1, 0, []),
        ((13, 35), None, 1, 0, []),
        ((17, 30), None, 1, 1, []),
        ((22, 30), None, 1, 1, [(24, 31), (25, 30), (26, 32)]),
        ((21, 32), None, 1, 1, [(26, 35), (28, 34), (27, 36), (29, 37)]),
        ((15, 34), None, 1, 0, [(27, 41), (29, 41), (28, 42), (30, 42)]),
    ]
    out = []
    for nh, fh, cr, ln, seeds in seq:
        def pouch(g, c):
            x, y = c['A']['x0'], c['A']['hip']
            g.rect(x - 1, y - 1, 3, 3, 'pouch.p')
            g.put(x, y - 2, 'pouch.p')
        hand_seed = [(nh[0] + 1, nh[1])] if seq.index((nh, fh, cr, ln, seeds)) in (1, 2) else []
        out.append(P(NA=nh, fa=(1, 6), crouch=cr, lean=ln, items=[('front', pouch)],
                     fx=combine(fx_dots(seeds, 'y0'), fx_dots(hand_seed, 'y0'))))
    return out, [150, 150, 110, 110, 110, 180]


def act_harvest():
    seq = [  # NA, FA, crouch, lean, crop state
        ((18, 34), (21, 35), 1, 1, 'ground'),
        ((21, 37), (23, 38), 3, 2, 'grab'),
        ((19, 34), (21, 35), 2, 0, 'pull'),
        ((18, 30), (20, 31), 0, 0, 'chest'),
        ((19, 21), (22, 20), 0, -1, 'up'),
        ((18, 33), (20, 34), 1, 1, 'none'),
    ]
    out = []
    for na, fa, cr, ln, st in seq:
        def crop(g, c, st=st, na=na):
            G = c['G']
            if st in ('ground', 'grab'):
                bx, by = 24, G - 2
                g.rect(bx, by, 2, 1, 'crop.top')
                for (x, y) in ((bx - 1, by - 1), (bx, by - 2), (bx + 1, by - 3), (bx + 2, by - 2), (bx + 2, by - 1)):
                    g.put(x, y, 'leaf.l')
            elif st == 'none':
                g.rect(23, G - 1, 4, 1, 'stump.side')
            else:
                x, y = na[0] + 1, na[1] + 1
                if st == 'pull':
                    x, y = 23, c['G'] - 5
                    g.put(23, c['G'] - 1, 'stump.side'); g.put(24, c['G'] - 1, 'stump.side')
                g.rect(x, y, 2, 3, 'crop.c'); g.put(x, y + 3, 'crop.c'); g.put(x + 1, y + 4, 'crop.c')
                g.put(x, y - 1, 'leaf.l'); g.put(x + 1, y - 2, 'leaf.l'); g.put(x - 1, y - 2, 'leaf.l')
                g.put(x + 2, y - 1, 'leaf.l')
        lay = 'front' if st in ('chest', 'up', 'pull') else 'legs'
        out.append(P(NA=na, FA=fa, crouch=cr, lean=ln, items=[(lay, crop)]))
    return out, [160, 160, 120, 140, 260, 160]


def act_fish():
    seq = [  # near hand, rod angle, line mode
        ((18, 30), -50, 'hang'),
        ((17, 25), -95, 'hang'),
        ((16, 15), -160, 'back'),
        ((19, 25), -70, 'fly1'),
        ((20, 28), -30, 'fly2'),
        ((20, 29), -25, 'land'),
        ((20, 29), -28, 'wait0'),
        ((20, 30), -26, 'wait1'),
    ]
    out = []
    for i, (nh, deg, mode) in enumerate(seq):
        ux, uy = dirv(deg)
        L = 11
        tx, ty = nh[0] + ux * L, nh[1] + uy * L
        lay = 'farhand' if deg < -100 else 'head'

        def rod(g, c, nh=nh, tx=tx, ty=ty, ux=ux, uy=uy):
            g.line(nh[0] - ux * 2, nh[1] - uy * 2, tx, ty, 'rod.r')
        fx = []
        line = []
        bob = None
        if mode == 'hang':
            line = [(tx, ty + k) for k in range(1, 4)]; bob = (tx, ty + 4)
        elif mode == 'back':
            line = [(tx - 1, ty + k) for k in range(1, 3)]; bob = (tx - 1, ty + 3)
        elif mode == 'fly1':
            line = [(tx + k, ty - 1 + k // 3) for k in range(1, 5)]; bob = (tx + 5, ty + 1)
        elif mode == 'fly2':
            line = [(tx + k, ty + k // 2) for k in range(1, 4)]; bob = (min(30, tx + 4), ty + 5)
        else:
            bx, by = 28, 41
            n = 14
            line = []
            for k in range(1, n):
                f = k / n
                x = tx + (bx - tx) * f
                y = ty + (by - ty) * f + 4 * math.sin(f * math.pi) * (0.3 if mode == 'land' else 0.8)
                line.append((x, y))
            bob = (bx, by)
            if mode == 'wait0':
                fx += [(bx - 2, by + 1), (bx + 2, by + 1)]
            elif mode == 'wait1':
                fx += [(bx - 3, by + 1), (bx + 2, by + 2), (bx - 1, by + 2)]
            else:
                fx += [(bx - 1, by - 1), (bx + 1, by - 2)]
        fh = (rnd(nh[0] + ux * 3), rnd(nh[1] + uy * 3))

        def lfx(g, c, line=line, bob=bob, fx=fx):
            for x, y in line:
                g.fxput(x, y, 'ol')
            for x, y in fx:
                g.fxput(x, y, 'b1')
            if bob:
                g.fxput(bob[0], bob[1], 'r1'); g.fxput(bob[0], bob[1] - 1, 'k')
        out.append(P(NA=nh, FA=fh, items=[(lay, rod)], fx=lfx, lean=(-1 if mode == 'back' else 0), near_behind=(mode == 'back')))
    return out, [200, 120, 160, 80, 80, 140, 300, 300]


def basket(g, c):
    A = c['A']
    x0, y0 = 13, A['sh'] + 5
    g.rect(x0, y0 + 1, 9, 4, 'basket.b')
    g.hl(x0 + 1, x0 + 7, y0 + 5, 'basket.b')
    g.hl(x0, x0 + 8, y0, 'basket.rim')
    for i, k in enumerate(('apple.a', 'apple.b', 'apple.c')):
        g.rect(x0 + 1 + i * 3, y0 - 2, 2, 2, k)
    g.put(x0 + 5, y0 - 3, 'leaf.l')
    for x in range(x0 + 1, x0 + 8, 2):
        g.put(x, y0 + 2, 'basket.weave')


def act_carry():
    out = []
    for t in range(6):
        p = walk_pose(t)
        p['t'] = t
        sh = 26 + p.bob
        p['NA'] = (12, sh + 7)
        p['FA'] = (21, sh + 6)
        p['items'] = [('head', basket)]
        out.append(p)
    return out, [120] * 6


def act_sit():
    out = []
    for t in range(4):
        br = [0, 0, 1, 1][t]

        def seat(g, c):
            top = 38
            g.rect(8, top, 12, 4, 'stump.side')
            g.ellipse(14, top + 4, 6, 1.6, 'stump.side')
            g.ellipse(14, top, 6, 2.0, 'stumptop.t')
            g.put(10, top, 'ring.r'); g.put(11, top, 'ring.r')
        out.append(P(sit=1, sitdrop=3, breath=br, blink=(t == 3), NA=(10, 37), FA=(20, 37),
                     items=[('back', seat)]))
    return out, [450, 250, 450, 250]


def act_wave():
    out = []
    for t, hx in enumerate([23, 25, 23, 25]):
        out.append(P(FA=(hx, 18 + (t % 2)), na=(0, 7), breath=0))
    return out, [160] * 4


ACTIONS = dict(hoe=act_hoe, chop=act_chop, water=act_water, plant=act_plant,
               harvest=act_harvest, fish=act_fish, carry=act_carry, sit=act_sit, wave=act_wave)

if __name__ == '__main__':
    only = sys.argv[1:]
    for who, spec in SLIM.items():
        sp = dict(spec)
        sp['ramps'] = dict(TOOL_RAMPS, **spec.get('ramps', {}))
        body = Body(sp)
        for name, fn in ACTIONS.items():
            if only and name not in only:
                continue
            poses, dur = fn()
            for d, flip in (('se', False), ('sw', True)):
                tag = f'{who}_{name}_{d}' if name != 'carry' else f'{who}_carry_walk_{d}'
                build(tag, body, poses, dur, flip=flip)
        print('built actions for', who)

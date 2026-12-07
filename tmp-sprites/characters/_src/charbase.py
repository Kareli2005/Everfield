"""Everfield CHARACTERS - shared parametric body base.

Every character is drawn by ONE body model (Body) driven by a Pose, so idle /
walk / action cycles share identical proportions, hip/shoulder anchors and leg
timing.  Drawing happens in *local* space facing SE; SW is produced by mirroring
the label grid and then re-shading in screen space, so the light always comes
from the top-left (no mirrored shading) and layering (near arm / near leg in
front) stays correct.

Pipeline per frame:  draw labels (material.part) -> optional mirror -> shade
(ramp per material, edge rules) -> Sprite pixels -> gv outline -> dithered iso
shadow -> fx pixels (seeds, water, dirt; no outline).
"""
import sys, os, math
GV = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, GV + '/tools')
from gv import Sprite, MASTER  # noqa

W, H = 32, 48
OUT = GV + '/characters'
VIEW = os.environ.get('GV_VIEW')  # optional folder for big review sheets


def rnd(v):
    return int(math.floor(v + 0.5))


# ----------------------------------------------------------------- label grid
class Grid:
    def __init__(s):
        s.g = [[None] * W for _ in range(H)]
        s.fx = []

    def put(s, x, y, lab):
        x, y = rnd(x), rnd(y)
        if 0 <= x < W and 0 <= y < H:
            s.g[y][x] = lab

    def get(s, x, y):
        return s.g[y][x] if 0 <= x < W and 0 <= y < H else None

    def rect(s, x, y, w, h, lab):
        for j in range(h):
            for i in range(w):
                s.put(x + i, y + j, lab)

    def hl(s, x0, x1, y, lab):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            s.put(x, y, lab)

    @staticmethod
    def pts(x0, y0, x1, y1):
        x0, y0, x1, y1 = rnd(x0), rnd(y0), rnd(x1), rnd(y1)
        out = []
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        e = dx + dy
        while True:
            out.append((x0, y0))
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * e
            if e2 >= dy:
                e += dy; x0 += sx
            if e2 <= dx:
                e += dx; y0 += sy
        return out

    def line(s, x0, y0, x1, y1, lab, w=1):
        horiz = abs(x1 - x0) > abs(y1 - y0)
        for x, y in s.pts(x0, y0, x1, y1):
            s.put(x, y, lab)
            if w == 2:
                if horiz: s.put(x, y + 1, lab)
                else: s.put(x + 1, y, lab)

    def ellipse(s, cx, cy, rx, ry, lab):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1:
                    s.put(x, y, lab)

    def fxput(s, x, y, key):
        s.fx.append((rnd(x), rnd(y), key))

    def flipped(s):
        n = Grid()
        n.g = [row[::-1] for row in s.g]
        n.fx = [(W - 1 - x, y, k) for x, y, k in s.fx]
        return n


# ------------------------------------------------------------------- shading
BASE_RAMPS = {
    'eye': 'ol', 'ink': 'ol', 'skindk': 'p0',
    'wood': ('w3', 'w2', 'w1'), 'dwood': ('w2', 'w1', 'w0'),
    'metal': ('s2', 's1', 's0'), 'straw': ('y2', 'y1', 'y0'),
    'cloth': ('w4', 'w3', 'w2'),
}


def shade(grid, ramps):
    out = [[None] * W for _ in range(H)]
    g = grid.get
    for y in range(H):
        for x in range(W):
            L = grid.g[y][x]
            if L is None:
                continue
            mat = L.split('.')[0]
            r = ramps[mat]
            if isinstance(r, str):
                out[y][x] = r; continue
            li, md, dk = r
            sR, sL, sU = g(x + 1, y) == L, g(x - 1, y) == L, g(x, y - 1) == L
            sD = g(x, y + 1) == L
            if not sR and sL:
                k = dk                                  # right (shadow) edge
            elif not sL and sR and g(x + 2, y) == L:
                k = li                                  # left (lit) edge
            elif not sU and sR and sL and sD:
                k = li                                  # top lit edge
            elif not sD and sL and sR and g(x, y - 1) == L and L.endswith('.hem'):
                k = dk
            else:
                k = md
            out[y][x] = k
    return out


SHADOW_C = (15.5, 43.5, 6.2, 2.2)


def compose(spr, fi, grid, ramps, flip=False, shadow=True, shadow_c=SHADOW_C):
    if flip:
        grid = grid.flipped()
    keys = shade(grid, ramps)
    spr.frame(fi)
    for y in range(H):
        for x in range(W):
            if keys[y][x]:
                spr.put(x, y, keys[y][x])
    spr.outline('ol')
    if shadow:
        for (cx, cy, rx, ry) in ([shadow_c] if isinstance(shadow_c[0], (int, float)) else shadow_c):
            if flip:
                cx = W - cx
            for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
                for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                    if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1:
                        if spr.get(x, y) == 0 and (x + y) % 2 == 0:
                            spr.put(x, y, 'ol')
    for x, y, k in grid.fx:
        spr.put(x, y, k)


# ---------------------------------------------------------------- body model
DIMS = {
    #          ankle  hip  shoulder headtop headH torsoW armLen
    'adult': dict(ank=41, hip=35, sh=26, ht=17, hh=9, tw=8, arm=8),
    'child': dict(ank=41, hip=37, sh=31, ht=23, hh=8, tw=6, arm=6),
}

SKIN = ('p1', 'p1', 'p0')


class Pose(dict):
    """Pose fields (all optional):
    nl/fl: near/far leg (stride, lift)   stride>0 = forward (SE in local space)
    na/fa: near/far hand offset from shoulder (dx,dy); fe/ne optional elbow
    bob: whole body down, breath: shoulders/head down, crouch: hip drop w/ bent knees
    lean: upper body forward px, headdy, blink, sit, items=[(layer, fn)], fx=fn
    """
    def __getattr__(s, k):
        return s.get(k, 0)


class Body:
    def __init__(s, spec):
        s.sp = dict(size='adult', skin=SKIN, hair=('w2', 'w1', 'w0'), hair_style='short',
                    top=('r2', 'r1', 'r0'), sleeve='long', bottom=('b2', 'b1', 'b0'),
                    legwear='pants', shoe=('w1', 'w1', 'w0'), hat=None,
                    hat_ramp=('y2', 'y1', 'y0'), hat2=('r1', 'r1', 'r0'),
                    over=None, over_ramp=('k', 'k', 's2'), acc=None,
                    acc_ramp=('y1', 'y1', 'y0'), beard=None, beard_ramp=None,
                    lean=0, eyes=True)
        s.sp.update(spec)
        s.d = dict(DIMS[s.sp['size']])
        if s.sp.get('tw'):
            s.d['tw'] = s.sp['tw']
        sp = s.sp
        s.ramps = dict(BASE_RAMPS)
        s.ramps.update(skin=sp['skin'], hair=sp['hair'], top=sp['top'],
                       sleeve=sp.get('sleeve_ramp') or sp['top'], bottom=sp['bottom'],
                       shoe=sp['shoe'], hat=sp['hat_ramp'], hat2=sp['hat2'],
                       over=sp['over_ramp'], acc=sp['acc_ramp'],
                       beard=sp['beard_ramp'] or sp['hair'])
        s.ramps.update(sp.get('ramps', {}))

    # -- geometry helpers ------------------------------------------------
    def anchors(s, P):
        d = s.d
        drop = P.bob + P.crouch + P.sitdrop
        lean = P.lean + s.sp['lean']
        hip = d['hip'] + drop
        sh = d['sh'] + drop + P.breath + abs(lean) // 2
        ht = d['ht'] + drop + P.breath + abs(lean) // 2 + P.headdy
        tw = d['tw']
        x0 = 16 - tw // 2
        x1 = x0 + tw - 1
        return dict(hip=hip, sh=sh, ht=ht, x0=x0, x1=x1, lean=lean, tw=tw)

    def rowshift(s, A, y):
        span = max(1, A['hip'] - A['sh'])
        return rnd(A['lean'] * (A['hip'] - y) / span)

    # -- parts --------------------------------------------------------------
    def leg(s, g, A, P, near):
        d = s.d
        stride, lift = (P.nl if near else P.fl) or (0, 0)
        hx = 13 if near else 16
        base_y = d['ank'] + (0 if near else -1)
        if P.sit:
            hip = A['hip']
            kx, ky = (19, hip + 1) if near else (21, hip)
            ax, ay = (kx, d['ank']) if near else (kx + 1, d['ank'] - 1)
            pts = [(hx, hip), (kx, ky), (ax, ay)]
        else:
            ax = hx + stride
            ay = base_y + rnd(stride * 0.5) - lift
            hip = A['hip']
            L0 = base_y - d['hip']
            span = ay - hip
            if span < L0 - 1:  # crouching -> bend knee forward
                k = (L0 - span + 1) // 2 + 1
                pts = [(hx, hip), (hx + k + stride // 2, hip + span // 2), (ax, ay)]
            else:
                pts = [(hx, hip), (ax, ay)]
        lw = s.sp['legwear']
        part = 'N' if near else 'F'
        mat = 'bottom' if lw in ('pants', 'coatpants') else 'skin'
        if lw == 'shorts':
            mat = 'skin'
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            g.line(xa, ya, xb, yb, f'{mat}.leg{part}', 2)
        if lw == 'shorts':
            g.rect(hx, hip, 2, 2 if s.sp['size'] == 'child' else 3, f'bottom.leg{part}')
        ax, ay = pts[-1]
        # shoe: 2 rows, toe forward (+x)
        lab = f'shoe.{part}'
        g.rect(ax, ay + 1, 2, 1, lab)
        g.rect(ax, ay + 2, 3, 1, lab) if not lift else g.rect(ax + 1, ay + 1, 2, 1, lab)
        if s.sp.get('boots'):
            g.rect(ax, ay - 1, 2, 2, lab)

    def arm(s, g, A, P, near, sleeve_lab):
        d = s.d
        sx = (A['x0'] - 1 if near else A['x1']) + s.rowshift(A, A['sh'] + 1)
        sy = A['sh'] + 1
        hx, hy = s.hand_pos(A, P, near)
        elbow = P.ne if near else P.fe
        dist = math.hypot(hx - sx, hy - sy)
        L = d['arm'] - 1
        if not elbow and dist < L - 1.5:
            b = math.sqrt(max(0.0, (L / 2) ** 2 - (dist / 2) ** 2))
            ux, uy = (hx - sx) / max(dist, .01), (hy - sy) / max(dist, .01)
            p1, p2 = (-uy, ux), (uy, -ux)
            if hy < sy - 1:   # raised: elbow points outward
                pp = min((p1, p2), key=lambda p: p[0]) if near else max((p1, p2), key=lambda p: p[0])
            else:             # lowered: elbow points down/back
                pp = max((p1, p2), key=lambda p: p[1] - (0.3 * p[0]))
            elbow = (rnd((hx - sx) / 2 + pp[0] * b), rnd((hy - sy) / 2 + pp[1] * b))
        path = []
        if elbow:
            ex, ey = sx + elbow[0], sy + elbow[1]
            path = Grid.pts(sx, sy, ex, ey) + Grid.pts(ex, ey, hx, hy)[1:]
            segs = [((sx, sy), (ex, ey)), ((ex, ey), (hx, hy))]
        else:
            path = Grid.pts(sx, sy, hx, hy)
            segs = [((sx, sy), (hx, hy))]
        n = len(path)
        sl = s.sp['sleeve']
        nsl = {'long': n - 2, 'short': min(3, n - 2), 'none': 0}[sl]
        part = 'N' if near else 'F'
        # thickness direction per point from its segment
        idx = 0
        for (a, b) in segs:
            sp = Grid.pts(*a, *b)
            if idx:
                sp = sp[1:]
            horiz = abs(b[0] - a[0]) > abs(b[1] - a[1])
            for (x, y) in sp:
                lab = f'{sleeve_lab}.arm{part}' if idx < nsl else f'skin.hand{part}'
                g.put(x, y, lab)
                g.put(x, y + 1, lab) if horiz else g.put(x + 1, y, lab)
                idx += 1
        return (hx, hy)

    def hand_pos(s, A, P, near):
        ab = P.get('NA') if near else P.get('FA')
        if ab:
            return ab
        sx = (A['x0'] - 1 if near else A['x1']) + s.rowshift(A, A['sh'] + 1)
        off = (P.na if near else P.fa) or (0, s.d['arm'] - 1)
        return (sx + off[0], A['sh'] + 1 + off[1])

    def torso(s, g, A, P):
        sp = s.sp
        x0, x1, sh, hip = A['x0'], A['x1'], A['sh'], A['hip']
        over = sp['over']
        lab = 'top.torso'
        for y in range(sh, hip):
            o = s.rowshift(A, y)
            a, b = x0 + o, x1 + o
            if y == sh:
                a, b = a + 1, b - 1
            g.hl(a, b, y, lab)
        # belt/hip row
        o = s.rowshift(A, hip)
        if sp['legwear'] in ('pants', 'shorts') and over not in ('coat', 'poncho', 'dress'):
            g.hl(x0 + o, x1 + o, hip, 'bottom.hip')
        if over == 'overalls':
            for y in range(sh + 3, hip + 1):
                o = s.rowshift(A, y)
                g.hl(x0 + 2 + o, x1 - 1 + o, y, 'bottom.bib')
            g.hl(x0 + o, x1 + o, hip, 'bottom.bib')
            o = s.rowshift(A, sh + 1)
            g.line(x0 + 2 + o, sh + 3, x0 + 1 + o, sh, 'bottom.strapN')
            g.line(x1 - 1 + o, sh + 3, x1 - 1 + o, sh, 'bottom.strapF')
            o = s.rowshift(A, sh + 4)
            g.put(x0 + 3 + o, sh + 4, 'acc.btn'); g.put(x1 - 2 + o, sh + 4, 'acc.btn')
        elif over == 'apron':
            for y in range(sh + 3, hip + 4):
                o = s.rowshift(A, min(y, hip))
                g.hl(x0 + 2 + o, x1 + o, y, 'over.apron')
            o = s.rowshift(A, sh + 1)
            g.line(x0 + 2 + o, sh + 3, x0 + 3 + o, sh, 'over.strap')
        elif over == 'vest':
            for y in range(sh, hip):
                o = s.rowshift(A, y)
                g.hl(x0 + o + (1 if y == sh else 0), x0 + 3 + o, y, 'over.vestN')
                g.hl(x1 - 1 + o, x1 + o - (1 if y == sh else 0), y, 'over.vestF')
            for y in (sh + 3, sh + 5):
                g.put(x0 + 3 + s.rowshift(A, y), y, 'acc.btn')
        elif over in ('coat', 'jacket'):
            ln = 3 if over == 'coat' else 1
            for y in range(sh, hip + ln):
                o = s.rowshift(A, min(y, hip))
                a, b = x0 + o, x1 + o
                if y == sh: a, b = a + 1, b - 1
                if y >= hip: a, b = a - (y - hip + 1) // 2, b + (y - hip + 1) // 2
                g.hl(a, b, y, 'over.coat' if y < hip + ln - 1 else 'over.hem')
            # open front shows shirt stripe for jacket, buttons for coat
            for y in range(sh + 1, hip):
                o = s.rowshift(A, y)
                if over == 'jacket':
                    g.put(x0 + 4 + o, y, 'top.torso')
                elif (y - sh) % 3 == 1:
                    g.put(x0 + 4 + o, y, 'acc.btn')
            o = s.rowshift(A, sh)
            g.put(x0 + 3 + o, sh, 'over.collar'); g.put(x0 + 5 + o, sh, 'over.collar')
        elif over == 'dress':
            for y in range(hip, hip + 4):
                spread = (y - hip + 1) // 2
                g.hl(x0 - spread, x1 + spread, y, 'top.skirt' if y < hip + 3 else 'top.hem')
        if sp['legwear'] == 'skirt':
            sl = 4 if sp['size'] == 'adult' else 2
            for y in range(hip, hip + sl):
                spread = (y - hip + 1) // 2
                g.hl(x0 - spread, x1 + spread, y, 'bottom.skirt' if y < hip + sl - 1 else 'bottom.hem')
            if over == 'apron':
                for y in range(hip, hip + 3):
                    g.hl(x0 + 2, x1, y, 'over.apron')
        acc = sp['acc']
        if acc == 'sash':
            o0, o1 = s.rowshift(A, sh), s.rowshift(A, hip)
            g.line(x0 + 1 + o0, sh, x1 + o1 - 1, hip - 1, 'acc.sash', 2)
        if acc == 'chain':
            for i, y in enumerate(range(sh + 1, sh + 4)):
                o = s.rowshift(A, y)
                g.put(x0 + 2 + i + o, y, 'acc.chain'); g.put(x1 - 1 - i + o + 1, y, 'acc.chain')
        if acc == 'belt':
            o = s.rowshift(A, hip - 1)
            g.hl(x0 + o, x1 + o, hip - 1, 'acc.belt')

    def poncho(s, g, A, P):
        x0, x1, sh, hip = A['x0'], A['x1'], A['sh'], A['hip']
        sw = P.sway
        for y in range(sh - 1, hip + 3):
            t = y - sh
            spread = min(3, max(0, (t + 2) // 2))
            o = s.rowshift(A, min(y, hip)) + (sw if y > hip else 0)
            g.hl(x0 - spread + o + (1 if y < sh else 0), x1 + spread + o - (1 if y < sh else 0), y,
                 'over.poncho' if y < hip + 2 else 'over.hem')
        # front seam + toggles, and hands peeking under the hem
        for y in range(sh + 1, hip + 2):
            g.put(x0 + 5 + s.rowshift(A, min(y, hip)), y, 'over.seam')
        g.put(x0 + 4 + s.rowshift(A, sh + 2), sh + 2, 'acc.btn')
        g.put(x0 + 4 + s.rowshift(A, sh + 5), sh + 5, 'acc.btn')

    def head(s, g, A, P):
        sp, d = s.sp, s.d
        t = A['ht']
        x0 = 12 + A['lean']
        hh = d['hh']
        lab = 'skin.head'
        for r in range(hh):
            y = t + r
            if r == 0: g.hl(x0 + 2, x0 + 5, y, lab)
            elif r == 1 or r == hh - 1: g.hl(x0 + 1, x0 + 6, y, lab)
            else: g.hl(x0, x0 + 7, y, lab)
        ey = t + hh - 4
        adult = sp['size'] == 'adult'
        if adult:
            g.put(x0 + 8, ey + 1, lab)  # nose bump (3/4 view)
        hs = sp['hair_style']
        H_ = 'hair.top'
        if hs != 'bald' and hs != 'none':
            for r in range(3 if adult else 2):
                y = t + r
                for x in range(x0, x0 + 8):
                    if g.get(x, y) == lab: g.put(x, y, H_)
            g.hl(x0, x0 + 3, t + (3 if adult else 2), H_)
            g.put(x0 + 7, t + (3 if adult else 2), H_)   # fringe tip
            g.rect(x0, ey - 1, 2, 3 if adult else 2, H_)
        if hs == 'bald':
            g.rect(x0, ey - 1, 2, 3, H_)
            g.put(x0 + 2, ey - 1, H_)
        if hs in ('long', 'braid'):
            g.rect(x0 - 1, t + 2, 2, hh + 1, 'hair.long')
            g.rect(x0 + 1, ey + 1, 1, 3, 'hair.long')
            if hs == 'braid':
                for i in range(4):
                    g.put(x0 - 1 + (i % 2), t + hh + 2 + i, 'hair.braid')
                g.put(x0, t + hh + 6, 'hat2.tie')
        if hs == 'ponytail':
            g.rect(x0 - 2, t + 3, 2, 4, 'hair.tail')
            g.put(x0 - 1, t + 2, 'hat2.tie')
        if hs == 'pigtails':
            g.rect(x0 - 2, t + 3, 2, 3, 'hair.tailN')
            g.rect(x0 + 6, t + 1, 2, 2, 'hair.tailF')
        if hs == 'bun':
            g.ellipse(x0 + 2, t - 0.5, 2.2, 1.7, 'hair.bun')
        # ear
        g.put(x0 + 2, ey, 'skindk')
        # beard
        bd = sp['beard']
        if bd == 'full':
            for y in range(ey + 1, t + hh + 1):
                g.hl(x0 + 2, x0 + 7 - (1 if y == t + hh else 0), y, 'beard.b')
            g.put(x0 + 8, ey + 1, lab)
        elif bd == 'mustache':
            g.hl(x0 + 5, x0 + 8, ey + 2, 'beard.m')
        # eyes
        if sp['eyes']:
            if P.blink:
                g.put(x0 + 4, ey, 'skindk'); g.put(x0 + 6, ey, 'skindk')
            else:
                g.put(x0 + 4, ey, 'eye'); g.put(x0 + 6, ey, 'eye')
                if not adult:
                    g.put(x0 + 4, ey + 1, 'eye'); g.put(x0 + 6, ey + 1, 'eye')
        s.hat(g, A, x0, t)

    def hat(s, g, A, x0, t):
        h = s.sp['hat']
        if not h:
            return
        if h in ('straw', 'felt', 'veil'):
            g.ellipse(x0 + 4, t + 2, 7.2, 2.2, 'hat.brim')
            g.rect(x0 + 1, t - 2, 6, 4, 'hat.crown')
            g.hl(x0 + 2, x0 + 5, t - 3, 'hat.crown')
            g.hl(x0 + 1, x0 + 6, t + 1, 'hat2.band')
            if h == 'veil':
                for y in range(t + 4, t + s.d['hh'] + 1):
                    for x in range(x0 - 1, x0 + 10):
                        cur = g.get(x, y)
                        if cur and (cur.startswith('skin') or cur.startswith('hair') or cur == 'eye' or cur == 'skindk') and (x + y) % 2 == 0:
                            g.put(x, y, 'acc.net')
        elif h == 'cap':
            g.rect(x0, t - 1, 8, 3, 'hat.crown')
            g.hl(x0 + 1, x0 + 6, t - 2, 'hat.crown')
            g.hl(x0 + 5, x0 + 10, t + 2, 'hat2.bill')
        elif h == 'beanie':
            g.rect(x0, t, 8, 2, 'hat.crown')
            g.hl(x0 + 1, x0 + 6, t - 1, 'hat.crown')
            g.hl(x0, x0 + 7, t + 2, 'hat2.fold')
            g.hl(x0 + 3, x0 + 4, t - 2, 'hat2.pom')
        elif h == 'top':
            g.rect(x0 + 1, t - 6, 6, 8, 'hat.crown')
            g.hl(x0 + 1, x0 + 6, t, 'hat2.band')
            g.hl(x0 - 1, x0 + 8, t + 2, 'hat.brim')
            g.hl(x0, x0 + 7, t + 1, 'hat.crown')
        elif h == 'chef':
            g.ellipse(x0 + 4, t - 2.5, 4.6, 3.2, 'hat.puff')
            g.rect(x0 + 1, t - 1, 6, 3, 'hat.band')
        elif h == 'souwester':
            g.rect(x0, t - 1, 8, 3, 'hat.crown')
            g.hl(x0 + 1, x0 + 6, t - 2, 'hat.crown')
            g.hl(x0 - 2, x0 + 9, t + 2, 'hat.brim')
            g.rect(x0 - 2, t + 3, 3, 2, 'hat.brim')
        elif h == 'hood':
            g.rect(x0 - 1, t - 1, 9, 3, 'over.hood')
            g.hl(x0, x0 + 6, t - 2, 'over.hood')
            g.rect(x0 - 1, t + 2, 3, s.d['hh'] - 1, 'over.hood')
            g.put(x0 + 7, t + 2, 'over.hood')
        elif h == 'bandana':
            g.rect(x0, t, 8, 2, 'hat.crown')
            g.hl(x0 + 1, x0 + 6, t - 1, 'hat.crown')
            g.rect(x0 - 2, t + 2, 2, 2, 'hat.knot')
        elif h == 'miller':
            g.ellipse(x0 + 4, t, 5, 2.3, 'hat.crown')
            g.hl(x0 + 2, x0 + 9, t + 2, 'hat2.bill')

    def scarf(s, g, A, P):
        x0, x1, sh = A['x0'], A['x1'], A['sh']
        o = s.rowshift(A, sh)
        g.hl(x0 + 1 + o, x1 - 1 + o, sh - 1, 'acc.scarf')
        g.hl(x0 + o, x1 + o, sh, 'acc.scarf')
        tail = P.scarf or 0
        g.rect(x1 - 2 + o, sh + 1, 2, 3, 'acc.tail')
        g.put(x1 - 2 + o + tail, sh + 4, 'acc.tail')

    # -- main ------------------------------------------------------------
    def draw(s, g, P):
        A = s.anchors(P)
        sp = s.sp
        # hand positions first so items can hook in at any layer
        d = s.d
        def hand(near):
            return s.hand_pos(A, P, near)
        ctx = dict(A=A, nh=hand(True), fh=hand(False), P=P, body=s, G=d['ank'] + 2)
        items = list(P.get('items', [])) + list(sp.get('items', []))
        def layer(name):
            for lay, fn in items:
                if lay == name:
                    fn(g, ctx)
        layer('back')
        poncho = sp['over'] == 'poncho'
        sleeve = 'over' if sp['over'] in ('coat', 'jacket') else 'sleeve'
        if not (poncho and not P.arms_out):
            s.arm(g, A, P, False, sleeve)
        layer('farhand')
        s.leg(g, A, P, False)
        s.leg(g, A, P, True)
        layer('legs')
        s.torso(g, A, P)
        if poncho:
            if P.arms_out:
                pass
            s.poncho(g, A, P)
        if sp['acc'] == 'scarf':
            s.scarf(g, A, P)
        layer('body')
        if P.near_behind:
            s.arm(g, A, P, True, sleeve)
        s.head(g, A, P)
        if sp['acc'] == 'scarf' and sp['hat'] != 'hood':
            pass
        layer('head')
        if (not poncho or P.arms_out) and not P.near_behind:
            s.arm(g, A, P, True, sleeve)
        layer('front')
        if P.get('fx'):
            P['fx'](g, ctx)
        return ctx


# ------------------------------------------------------------------- poses
WALK_S = [2, 1, -1, -2, -1, 1]
WALK_L = [0, 0, 0, 0, 1, 1]
WALK_BOB = [1, 0, 0, 1, 0, 0]


def idle_pose(t):
    br = [0, 0, 1, 1][t]
    return Pose(breath=br, na=(0, 7 - br), fa=(0, 7 - br), blink=(t == 3))


def walk_pose(t, arm=8):
    n, f = t, (t + 3) % 6
    sn, sf = WALK_S[n], WALK_S[f]
    a = arm - 1
    return Pose(nl=(sn, WALK_L[n]), fl=(sf, WALK_L[f]), bob=WALK_BOB[t],
                na=(-sn, a - (1 if abs(sn) == 2 else 0)),
                fa=(-sf, a - (1 if abs(sf) == 2 else 0)), sway=(1 if t in (1, 2) else 0) - (1 if t in (4, 5) else 0),
                scarf=1 if t in (1, 2, 4, 5) else 0)


# ------------------------------------------------------------------ export
def build(name, body, poses, durations, flip=False, shadow=True, shadow_c=SHADOW_C):
    spr = Sprite(name, W, H, len(poses), durations=durations)
    for i, P in enumerate(poses):
        g = Grid()
        body.draw(g, P)
        compose(spr, i, g, body.ramps, flip=flip, shadow=shadow, shadow_c=shadow_c)
    spr.save(OUT)
    if VIEW:
        review(spr)
    return spr


def review(spr, scale=4):
    from PIL import Image
    os.makedirs(VIEW, exist_ok=True)
    cols, _ = spr.rgba(0)
    n = len(spr.frames)
    im = Image.new('RGBA', (W * n * scale + (n - 1) * 4, H * scale), (60, 60, 60, 255))
    for i in range(n):
        f = Image.new('RGBA', (W, H), (176, 206, 150, 255))
        fr = Image.new('RGBA', (W, H)); fr.putdata([cols[v] for r in spr.frames[i] for v in r])
        f.alpha_composite(fr)
        im.paste(f.resize((W * scale, H * scale), Image.NEAREST), (i * (W * scale + 4), 0))
    im.save(os.path.join(VIEW, spr.name + '.png'))


def standard_set(prefix, body):
    """idle (SE+SW, 4f) + walk_se + walk_sw (6f) for one body."""
    arm = body.d['arm']
    idle = [idle_pose(t) for t in range(4)]
    for P in idle:
        P['na'] = (0, arm - 1 - P.breath); P['fa'] = (0, arm - 1 - P.breath)
    walk = [walk_pose(t, arm) for t in range(6)]
    for seq in (idle, walk):
        for t, P in enumerate(seq):
            P['t'] = t
            P.update(body.sp.get('hold', {}))
    sc = body.sp.get('shadows', SHADOW_C)
    ii = body.sp.get('idle_items', [])
    wi = body.sp.get('walk_items', [])
    for P in idle: P['items'] = list(ii)
    for P in walk: P['items'] = list(wi)
    out = []
    out.append(build(prefix + '_idle_se', body, idle, [400, 200, 400, 200], shadow_c=sc))
    out.append(build(prefix + '_idle_sw', body, idle, [400, 200, 400, 200], flip=True, shadow_c=sc))
    out.append(build(prefix + '_walk_se', body, walk, [110] * 6, shadow_c=sc))
    out.append(build(prefix + '_walk_sw', body, walk, [110] * 6, flip=True, shadow_c=sc))
    return out

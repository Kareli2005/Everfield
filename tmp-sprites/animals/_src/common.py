"""Everfield ANIMALS shared rig helpers (built on tools/gv.py, which is not modified).

Conventions
- Every animal is drawn in *local* coordinates facing south-east (head to the right).
  A Pen with d=-1 mirrors the geometry for south-west, but shading is always computed
  in real screen space (light from top-left), so SW is a true redraw, not a flip_h.
- Colours are given as *roles* (e.g. 'B0','B1','B2' = body dark/mid/light) and resolved
  through a per-variant palette dict -> MASTER keys.
- After drawing: 1px 'ol' outline, then a small 2:1 iso shadow ellipse is filled into
  transparent pixels under the feet (key SHADOW), centred at the bottom-centre.
"""
import sys, os, math
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools')))
from gv import Sprite, MASTER, noise  # noqa
from PIL import Image

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SHADOW = 'gd'


class Pen:
    def __init__(self, sp, d=1, pal=None):
        self.sp, self.d, self.pal = sp, d, pal or {}

    def k(self, k):
        return self.pal.get(k, k)

    def mx(self, x):
        return x if self.d > 0 else self.sp.w - 1 - x

    def put(self, x, y, k):
        x, y = int(math.floor(x)), int(math.floor(y))
        if k is None:
            return
        k = self.k(k)
        if k is None:
            return
        self.sp.put(self.mx(x), y, k)

    def erase(self, x, y):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= self.mx(x) < self.sp.w and 0 <= y < self.sp.h:
            self.sp.frames[self.sp.f][y][self.mx(x)] = 0

    def get(self, x, y):
        return self.sp.get(self.mx(int(math.floor(x))), int(math.floor(y)))

    def on(self, x, y, k):
        """paint only over already-filled pixels (markings)"""
        if self.get(x, y) and self.k(k) is not None:
            self.put(x, y, k)

    def rect(self, x, y, w, h, k):
        for j in range(h):
            for i in range(w):
                self.put(x + i, y + j, k)

    def line(self, x0, y0, x1, y1, k):
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        e = dx + dy
        while True:
            self.put(x0, y0, k)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * e
            if e2 >= dy:
                e += dy; x0 += sx
            if e2 <= dx:
                e += dx; y0 += sy

    def blob(self, cx, cy, rx, ry, ramp, slope=0.0, hi=0.38, lo=-0.30, only=False, p=2.0):
        """filled (optionally tilted) ellipse; ramp = (dark, mid, light) or a single key.
        Shading uses real screen direction: light from upper-left."""
        if isinstance(ramp, str):
            ramp = (ramp, ramp, ramp)
        ang = math.atan(slope)
        c, s = math.cos(ang), math.sin(ang)
        R = int(max(rx, ry)) + 2
        for y in range(int(cy) - R, int(cy) + R + 1):
            for x in range(int(cx) - R, int(cx) + R + 1):
                px, py = x + .5 - cx, y + .5 - cy
                u = px * c + py * s
                v = -px * s + py * c
                if abs(u / rx) ** p + abs(v / ry) ** p <= 1:
                    nx = self.d * px / max(rx, 1)
                    ny = py / max(ry, 1)
                    l = -0.62 * nx - 0.78 * ny
                    k = ramp[2] if l > hi else ramp[0] if l < lo else ramp[1]
                    if only:
                        self.on(x, y, k)
                    else:
                        self.put(x, y, k)

    def leg(self, x, ytop, yfoot, w, col, hoof=None, hoof_h=1, dx=0, lift=0, hilite=None):
        """vertical leg from ytop to yfoot; foot displaced by dx (walk), raised by lift"""
        yfoot = yfoot - lift
        n = max(1, yfoot - ytop)
        for y in range(int(ytop), int(yfoot) + 1):
            t = (y - ytop) / n
            ox = int(round(dx * t))
            for i in range(w):
                k = col
                if hoof and y > yfoot - hoof_h:
                    k = hoof
                elif hilite and i == 0 and self.d > 0:
                    k = hilite
                elif hilite and i == w - 1 and self.d < 0:
                    k = hilite
                self.put(x + i + ox, y, k)


def shadow(sp, cx, cy, rx, ry, k=SHADOW):
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1 and sp.get(x, y) == 0:
                sp.put(x, y, k)


def build(name, w, h, nframes, durations, draw, shadow_rx, shadow_dy=0, shadow_ry=None,
          shadow_cx=None, folder=None, no_shadow=False, post=None):
    """draw(sp, i) draws frame i (no outline). Outline + shadow applied here."""
    sp = Sprite(name, w, h, frames=nframes, durations=durations, palette=['ol'])
    for i in range(nframes):
        sp.frame(i)
        draw(sp, i)
        sp.outline('ol')
        if post:
            post(sp, i)
        if not no_shadow:
            rx = shadow_rx(i) if callable(shadow_rx) else shadow_rx
            if rx:
                ry = shadow_ry if shadow_ry else max(1.5, rx / 2)
                scx = shadow_cx if shadow_cx is not None else w / 2
                shadow(sp, scx, h - 3 - ry + 1 + shadow_dy, rx, ry)
    sp.save(folder or OUT)
    return sp


# --------------------------------------------------------------------------------------
# review helper: all frames of several sprites in a grid, 4x, labelled by row order
def review(names, out, scale=4, folder=None):
    folder = folder or OUT
    rows = []
    for n in names:
        p = os.path.join(folder, n + '.png')
        if os.path.exists(p):
            rows.append(Image.open(p).convert('RGBA'))
    if not rows:
        return
    W = max(r.width for r in rows) * scale
    H = sum(r.height for r in rows) * scale + 2 * len(rows)
    im = Image.new('RGBA', (W, H), (200, 220, 200, 255))
    y = 0
    for r in rows:
        im.alpha_composite(r.resize((r.width * scale, r.height * scale), Image.NEAREST), (0, y))
        y += r.height * scale + 2
    im.save(out)


# --------------------------------------------------------------------------------------
# QUADRUPED RIG
#
# P (params): a,b body half length/height, slope (front lower), leg (length), lw (leg width),
#   lb/lf back/front leg offset along body from centre, far_dx, ox (body centre x shift),
#   neck_r, head_up (dx,dy from neck anchor), head_down, head(pen, x, y, pose, P),
#   tail(pen, x, y, pose, P), marks(pen, ctx), hoof, hoof_h
# pose: legs [(dx,lift)]*4 order (near-back, near-front, far-back, far-front), bdy, head
#   ('up'|'down'|'rest'), hdy, tail (phase int), eye ('o'|'c'), lie bool, ear int

def quad(sp, d, P, pose, pal):
    pen = Pen(sp, d, pal)
    W, H = sp.w, sp.h
    a, b, s = P['a'], P['b'], P['slope']
    cx = W / 2 + P.get('ox', 0)
    gy = H - 5
    L = P['leg']
    lie = pose.get('lie', False)
    if lie:
        bcy = gy - b + 2 + pose.get('bdy', 0)
    else:
        bcy = gy - L - b * 0.55 + pose.get('bdy', 0)
    lw = P.get('lw', 2)
    legs = pose.get('legs', [(0, 0)] * 4)
    fdx = P.get('far_dx', 2)
    hoof = P.get('hoof')
    ctx = dict(cx=cx, cy=bcy, a=a, b=b, s=s, gy=gy, pose=pose, pen=pen, P=P)

    def legxy(which):
        along = -P['lb'] if which == 'b' else P['lf']
        x = cx + along
        top = bcy + s * along + b * 0.25
        foot = gy + s * along * 0.35
        return x, top, foot

    # tail behind body (drawn first so body overlaps base)
    tx = cx - a * 0.92
    ty = bcy - s * a * 0.92 - b * 0.35
    if P.get('tail') and P.get('tail_behind', True):
        P['tail'](pen, tx, ty, pose, P)

    # far legs
    if not lie:
        for i, wh in ((2, 'b'), (3, 'f')):
            x, top, foot = legxy(wh)
            dx, lift = legs[i]
            pen.leg(x + fdx, top, foot - 1, lw, P.get('leg_far', 'B0'), hoof, P.get('hoof_h', 1), dx, lift)
    # neck anchor & head pos
    nax = cx + a * 0.62
    nay = bcy + s * a * 0.62 - b * 0.35
    hp = pose.get('head', 'up')
    hv = P['head_' + hp] if ('head_' + hp) in P else P['head_up']
    hx, hy = nax + hv[0], nay + hv[1] + pose.get('hdy', 0)
    hx += pose.get('hdx', 0)
    ctx.update(hx=hx, hy=hy, nax=nax, nay=nay)
    if P.get('neck_behind'):
        neck(pen, nax, nay, hx, hy, P)
    # body
    pen.blob(cx, bcy, a, b, ('B0', 'B1', 'B2'), slope=s, p=P.get('p', 2.0))
    if P.get('belly'):
        P['belly'](pen, ctx)
    if P.get('marks'):
        P['marks'](pen, ctx)
    if P.get('tail') and not P.get('tail_behind', True):
        P['tail'](pen, tx, ty, pose, P)
    # near legs
    if not lie:
        for i, wh in ((0, 'b'), (1, 'f')):
            x, top, foot = legxy(wh)
            dx, lift = legs[i]
            pen.leg(x - 1, top, foot, lw, P.get('leg_col', 'B1'), hoof, P.get('hoof_h', 1), dx, lift, hilite=P.get('leg_hi', 'B2'))
    else:
        # tucked front hooves peeking out
        x, top, foot = legxy('f')
        if hoof:
            pen.rect(x, gy - 1, 3, 1, hoof)
            pen.rect(x, gy - 2, 3, 1, 'B1')
    if not P.get('neck_behind'):
        neck(pen, nax, nay, hx, hy, P)
    P['head'](pen, hx, hy, pose, P)
    if P.get('after'):
        P['after'](pen, ctx)
    return ctx


def neck(pen, ax, ay, hx, hy, P):
    r = P.get('neck_r', 2.5)
    n = int(max(abs(hx - ax), abs(hy - ay))) + 1
    for i in range(n + 1):
        t = i / max(n, 1)
        rr = r * (1 - 0.25 * t)
        pen.blob(ax + (hx - ax) * t * 0.85, ay + (hy - ay) * t * 0.85, rr, rr, ('B0', 'B1', 'B2'))


# standard quad animation tables -------------------------------------------------------
def idle_poses(extra=None):
    """4 frames: breathe, tail swish, blink, ear flick"""
    P = []
    for i in range(4):
        p = dict(legs=[(0, 0)] * 4, bdy=(1 if i in (1, 2) else 0) * 0, tail=i, eye='c' if i == 2 else 'o',
                 ear=1 if i == 3 else 0, hdy=1 if i in (1, 2) else 0, breathe=i in (1, 2))
        if extra:
            p.update(extra(i))
        P.append(p)
    return P


def walk_poses(n=4, stride=1, lift=1):
    out = []
    if n == 4:
        seq = [(stride, 0), (0, lift), (-stride, 0), (0, 0)]
    else:  # 6
        seq = [(stride, 0), (stride // 2 if stride > 1 else 0, lift), (0, lift), (-stride, 0), (-(stride // 2), 0), (0, 0)]
    for i in range(n):
        A = seq[i]
        B = seq[(i + n // 2) % n]
        # pair A: near-back & far-front ; pair B: near-front & far-back
        legs = [A, B, B, A]
        bob = -1 if (i % (n // 2)) == (n // 4) else 0
        out.append(dict(legs=legs, bdy=bob, tail=i, eye='o', hdy=0 if bob else 0, walk=i))
    return out


def graze_poses():
    return [dict(head='down', hdy=[0, 1, 0, 1][i], tail=i, eye='o', chew=i % 2) for i in range(4)]


def sleep_poses():
    return [dict(lie=True, head='rest', bdy=[0, 0, 1, 1][i] * 0, eye='c', tail=0, breathe=i in (1, 2), z=i)
            for i in range(4)]


def zzz(pen, x, y, i, k='k'):
    """small floating 'z' over a sleeping animal (in real-left/right independent)"""
    zs = [(0, 0), (1, -1), (2, -2), (3, -3)]
    ox, oy = zs[i % 4]
    if i % 4 == 3:
        return
    X, Y = int(x + ox), int(y + oy)
    for dx in range(3):
        pen.put(X + dx, Y, k)
        pen.put(X + dx, Y + 2, k)
    pen.put(X + 1, Y + 1, k)


DUR = dict(idle=[400, 220, 160, 300], walk=None, eat=[220, 180, 220, 180], sleep=[600, 500, 600, 500])


def quad_set(name, W, H, P, pal, anims, shadow_rx, facings=('se', 'sw'), walk_ms=130):
    """build every animation x facing for a quadruped. anims: {anim: poses}"""
    built = []
    for anim, poses in anims.items():
        n = len(poses)
        dur = DUR.get(anim) or [walk_ms] * n
        if len(dur) != n:
            dur = [dur[0]] * n
        for fc in facings:
            d = 1 if fc == 'se' else -1
            nm = f'{name}_{anim}_{fc}'

            def draw(sp, i, poses=poses, d=d):
                ctx = quad(sp, d, P, poses[i], pal)
                if poses[i].get('z') is not None and P.get('zpos'):
                    zx, zy = P['zpos'](ctx)
                    zzz(ctx['pen'], zx, zy, poses[i]['z'])
            srx = shadow_rx + (1 if anim == 'sleep' else 0)
            build(nm, W, H, n, dur, draw, srx, shadow_ry=min(srx / 2, 4.5),
                  shadow_cx=W / 2 + d * P.get('shadow_dx', 0))
            built.append(nm)
    return built


def zoom(names, out, scale=8, folder=None, frame=0):
    """frame `frame` of several sprites side by side, big"""
    import json
    folder = folder or OUT
    mf = json.load(open(os.path.join(folder, 'manifest.json')))
    tiles = []
    for n in names:
        im = Image.open(os.path.join(folder, n + '.png')).convert('RGBA')
        fw = mf[n]['w']
        f = min(frame, mf[n]['frames'] - 1)
        tiles.append(im.crop((f * fw, 0, (f + 1) * fw, im.height)))
    Wt = sum(t.width for t in tiles) * scale + 4 * len(tiles)
    Ht = max(t.height for t in tiles) * scale
    o = Image.new('RGBA', (Wt, Ht), (200, 220, 200, 255))
    x = 0
    for t in tiles:
        o.alpha_composite(t.resize((t.width * scale, t.height * scale), Image.NEAREST), (x, 0))
        x += t.width * scale + 4
    o.save(out)

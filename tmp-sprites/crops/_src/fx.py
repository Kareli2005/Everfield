"""Crop FX: watering-can splash (64x56, tile-aligned overlay), 'ready' sparkle (16x24), weeds (64x56 on soil + overlay)."""
from cropkit import *

# ---------------------------------------------------------------- watering splash
# Overlay aligned to crop canvases (H=56): tile centre is (32, 38).
CX, CY = 32, 38


def drop(S, x, y, big=False):
    S.put(x, y, 'b2'); S.put(x, y + 1, 'b1')
    if big: S.put(x + 1, y + 1, 'b0'); S.put(x, y - 1, 'k')


def ring(S, rx, ry, k, gap=0):
    for a in range(0, 360, 4):
        if gap and (a // 30) % 2: continue
        t = math.radians(a)
        S.put(FL(CX + math.cos(t) * rx + .5), FL(CY + math.sin(t) * ry + .5), k)


def water_splash():
    N = 6
    S = Sprite('fx_water_splash', 64, 56, frames=N, durations=[70, 70, 80, 90, 100, 110],
               palette=['ol', 'b0', 'b1', 'b2', 'k'])
    # a stream of drops arcs in from the upper-left (the can's spout, off-sprite)
    for f in range(N):
        S.frame(f)
        for j in range(5):                                   # falling stream, scrolls each frame
            t = ((j * 4 + f * 3) % 18) / 18
            if f >= 4 and t < .5: continue                   # stream ends: tail clears
            x = FL(8 + t * 22); y = FL(4 + t * t * 32)
            drop(S, x, y, big=j % 2 == 0)
            S.put(x - 1, y - 1, 'b2')
        if f >= 1:                                           # impact rings widen on the soil
            r = 3 + (f - 1) * 3
            ring(S, r, r / 2, 'b2' if f < 4 else 'b1', gap=f >= 4)
            if f < 5: ring(S, max(1, r - 3), max(.5, (r - 3) / 2), 'b1', gap=f >= 3)
        if 1 <= f <= 4:                                      # crown of droplets thrown up then falling
            for k, ang in enumerate((200, 235, 270, 305, 340)):
                t = math.radians(ang)
                sp = f * 3
                x = CX + math.cos(t) * sp * 1.4
                y = CY + math.sin(t) * sp * .5 - (6 * f - 1.6 * f * f) + 2
                drop(S, FL(x), FL(y), big=(k % 2 == 0 and f < 4))
        if f in (1, 2):                                      # wet splat in the centre
            S.ellipse(CX, CY, 3 + f, 1.5 + f / 2, 'b1'); S.put(CX - 2, CY - 1, 'k')
        if f >= 3:                                           # damp patch lingers
            S.ellipse(CX, CY, 4, 2, 'b0')
    S.save(OUT)


# ---------------------------------------------------------------- ready sparkle
def star(S, cx, cy, r, core='k', arm='y2', tip='y1'):
    S.put(cx, cy, core)
    for d in range(1, r + 1):
        k = arm if d < r else tip
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): S.put(cx + dx * d, cy + dy * d, k)
    if r >= 2:
        for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)): S.put(cx + dx, cy + dy, arm if r > 2 else tip)


def sparkle():
    N = 6
    S = Sprite('fx_ready_sparkle', 16, 24, frames=N, durations=[90, 90, 90, 90, 90, 160],
               palette=['ol', 'y0', 'y1', 'y2', 'k'])
    big = [1, 2, 4, 3, 2, 0]                  # main star grows/shrinks
    for f in range(N):
        S.frame(f)
        bob = (0, -1, -1, -2, -1, 0)[f]       # gentle bob
        if big[f]: star(S, 8, 9 + bob, big[f])
        # two satellite twinkles, offset in phase
        a = [0, 0, 1, 2, 1, 0][(f + 3) % N]
        b = [0, 1, 2, 1, 0, 0][(f + 1) % N]
        if a: star(S, 3, 4 + bob, a, 'y2', 'y1', 'y0')
        if b: star(S, 13, 15 + bob, b, 'y2', 'y1', 'y0')
        if f in (2, 3): S.put(5, 14 + bob, 'y2'); S.put(12, 3 + bob, 'y1')
        # tiny down-arrow under the star pointing at the crop
        S.put(7, 20, 'y1'); S.put(8, 20, 'y1'); S.put(9, 20, 'y1'); S.put(8, 21, 'y1')
        S.put(6, 20, 'ol'); S.put(10, 20, 'ol'); S.put(7, 21, 'ol'); S.put(9, 21, 'ol'); S.put(8, 22, 'ol')
        S.put(7, 19, 'ol'); S.put(8, 19, 'ol'); S.put(9, 19, 'ol')
    S.save(OUT)


# ---------------------------------------------------------------- weeds
def weed(c, r, kind):
    if kind == 0:                                       # grass tuft
        for dx in (-2, -1, 0, 1, 2):
            c.curve(0, 0, dx * 1.5 + r.uniform(-.5, .5), -4 - (2 - abs(dx)) - r.randint(0, 1), dx * .4,
                    'g3' if dx % 2 else 'g2')
    elif kind == 1:                                     # dandelion
        for dx, dy in ((-3, -1), (3, -1), (-2, -2), (2, -2)):
            c.line(0, 0, dx, dy, 'g2'); c.put(dx, dy - 1, 'g3')
        c.line(0, 0, 0, -6, 'g1'); c.put(0, -7, 'y1'); c.put(-1, -7, 'y1'); c.put(1, -7, 'y0'); c.put(0, -8, 'y2')
    else:                                               # broadleaf clump
        c.blob(-2, -2, 2.5, 1.8, ('g3', 'g2', 'g1')); c.blob(2, -2, 2.5, 1.8, ('g3', 'g2', 'g1'))
        c.blob(0, -4, 2, 1.5, ('g4', 'g3', 'g2'))


def weeds():
    spots = [(.2, .25, 0), (.55, .2, 1), (.8, .4, 2), (.3, .55, 2), (.6, .6, 0), (.15, .8, 1), (.45, .85, 0),
             (.85, .8, 0), (.4, .35, 0), (.75, .15, 0)]
    for name, with_soil in (('weeds', True), ('weeds_overlay', False)):
        S = Sprite(name, 64, 56, frames=4, durations=[260, 200, 260, 200])
        for f, s in enumerate((0, .5, 1, .5)):
            S.frame(f)
            if with_soil: soil(S, 56)
            pl = []
            for j, (u, v, kind) in enumerate(spots):
                c = Canvas(); weed(c, rnd('weed', j), kind)
                bx, by = iso(u, v, 56)
                pl.append((bx, by, c))
            compose(S, pl, amp=s * 1.5)
        S.save(OUT)


if __name__ == '__main__':
    water_splash(); sparkle(); weeds()

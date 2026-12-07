"""Drifting clouds."""
from wx import *

TAU = 2 * math.pi


# ---------------------------------------------------------------- clouds
def puffs_field(s, puffs, shade, ox=0, oy=0, wrap=False):
    """union of ellipses -> cloud mass. shade(x,y,inside_lit,depth) picks colour.
    lit side = top-left; bottom rows get the shadow tone."""
    w, h = s.w, s.h
    mask = [[None] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            best = None
            for cx, cy, rx, ry in puffs:
                dx = x + .5 - (cx + ox); dy = y + .5 - (cy + oy)
                if wrap:
                    dx = (dx + w / 2) % w - w / 2; dy = (dy + h / 2) % h - h / 2
                q = (dx / rx) ** 2 + (dy / ry) ** 2
                if q <= 1:
                    # light from top-left: lit term from offset within puff
                    lit = -(dx / rx) * 0.5 - (dy / ry)
                    best = lit if best is None else max(best, lit)
            mask[y][x] = best
    for y in range(h):
        for x in range(w):
            if mask[y][x] is not None:
                s.put(x, y, shade(x, y, mask[y][x]))
    return mask


def cloud(name, W, H, puffs, n=4):
    """white cumulus; puffs breathe (radius +-0.6) so the silhouette softly churns, loops in n frames."""
    def draw(s, t):
        ps = []
        for i, (cx, cy, rx, ry) in enumerate(puffs):
            k = 0.6 * math.sin(TAU * (t / n + i * 0.37))
            ps.append((cx, cy, rx + k, ry + k * 0.6))
        def shade(x, y, lit):
            if lit > -0.25:
                return 'k'
            if lit > -0.55:
                return 'k' if (x + y) % 2 else 's2'
            if lit > -0.95:
                return 's2'
            return 'b2'
        puffs_field(s, ps, shade)
        despeckle(s)
        s.outline('s1')
    build(name, W, H, n, 220, ['k', 's2', 'b2', 's1'], draw)


if __name__ == '__main__':
    cloud('cloud_small', 32, 16, [(10, 10, 6, 4), (17, 7, 7, 5.5), (24, 10, 5, 3.5)])
    cloud('cloud_medium', 48, 24, [(10, 15, 7, 5), (19, 10, 9, 7), (30, 9, 8, 6.5), (38, 15, 7, 5), (24, 16, 12, 5)])
    cloud('cloud_large', 64, 32, [(10, 21, 8, 6), (20, 14, 10, 8), (33, 11, 12, 9.5), (46, 15, 9, 7.5),
                                  (55, 22, 7, 5.5), (32, 22, 18, 7)])

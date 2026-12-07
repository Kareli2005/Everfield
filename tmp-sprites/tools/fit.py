"""Shrinks finished art from the 64x32 tile it is designed on to the 48x24 tile of the game.
Characters, animals, weather and 16 px icons are not tile art and keep their size."""
import os
from collections import Counter

SCALE = .75
TILE_ART = {'buildings', 'props', 'crops'}
ICON_SIZE = 24
PADDING = 4                      # quarter of a tile, in building units (16 per tile)
UNPADDED = {'bridge', 'dock'}    # these have to meet the tile edges
SIDES = ((1, 0), (-1, 0), (0, 1), (0, -1))


def fit(sprite, folder):
    category = os.path.basename(os.path.abspath(folder))
    if category == 'terrain':
        _fit_tile(sprite)
    elif category in TILE_ART and max(sprite.w, sprite.h) > ICON_SIZE:
        _fit_object(sprite)


def _even(n):
    return int(round(n / 2)) * 2


def _fit_tile(s):
    w, h = _even(s.w * SCALE), int(round(s.h * SCALE))
    half_w, half_h = w / 2, w / 4

    def inside(x, y):
        return abs(x + .5 - half_w) / half_w + abs(y + .5 - half_h) / half_h <= 1

    frames = []
    for frame in s.frames:
        out = [[0] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                if y < half_h and not inside(x, y):
                    continue
                sx, sy = int((x + .5) / SCALE), min(s.h - 1, int((y + .5) / SCALE))
                value = frame[sy][sx]
                if not value and inside(x, y):
                    # edge pixels must stay filled or seams open between tiles
                    near = [(sx + dx, sy + dy) for dx, dy in SIDES]
                    value = next((frame[b][a] for a, b in near if 0 <= a < s.w and 0 <= b < s.h and frame[b][a]), 0)
                out[y][x] = value
        frames.append(out)
    s.w, s.h, s.frames = w, h, frames


def _padding_factor(s, units):
    """how much further a building must shrink to leave a gap around its footprint"""
    centre_x, centre_y, room = s.w / 2, s.h - units, units - 2 * PADDING
    reach = 0
    for frame in s.frames:
        for y in range(max(0, int(centre_y)), s.h):
            for x in range(s.w):
                if frame[y][x]:
                    reach = max(reach, abs(x + .5 - centre_x) / 2 + (y + .5 - centre_y))
    return max(1, reach / room)


def _fit_object(s):
    units = getattr(s, 'footprint', None)
    w, h = _even(s.w * SCALE), int(round(s.h * SCALE))
    factor = SCALE
    source, target = (s.w / 2, s.h), (w / 2, h)
    if units and s.name not in UNPADDED:
        factor = SCALE / _padding_factor(s, units)
        source, target = (s.w / 2, s.h - units), (w / 2, h - units * SCALE)
    outline = s.keys.index('ol') if 'ol' in s.keys else None
    s.frames = [_shrink(s, frame, w, h, factor, source, target, outline) for frame in s.frames]
    s.w, s.h = w, h


# The outline is taken off before sampling and drawn again after, so it stays 1 px and unbroken
def _shrink(s, frame, w, h, factor, source, target, outline):
    def at(x, y):
        return frame[y][x] if 0 <= x < s.w and 0 <= y < s.h else 0

    rim = {(x, y) for y in range(s.h) for x in range(s.w)
           if outline and frame[y][x] == outline and any(not at(x + dx, y + dy) for dx, dy in SIDES)}
    out = [[0] * w for _ in range(h)]
    outlined = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            samples = []
            for i in (.2, .5, .8):
                for j in (.2, .5, .8):
                    sx = int((source[0] + (x + i - target[0]) / factor) // 1)
                    sy = int((source[1] + (y + j - target[1]) / factor) // 1)
                    if (sx, sy) in rim:
                        outlined[y][x] = True
                        samples.append(0)
                    else:
                        samples.append(at(sx, sy))
            solid = [v for v in samples if v]
            if len(solid) >= 4:
                out[y][x] = Counter(solid).most_common(1)[0][0]
    if not outline:
        return out
    edged = [row[:] for row in out]
    for y in range(h):
        for x in range(w):
            if out[y][x]:
                continue
            beside = [(x + dx, y + dy) for dx, dy in SIDES]
            beside = [(a, b) for a, b in beside if 0 <= a < w and 0 <= b < h and out[b][a]]
            if beside and (outlined[y][x] or any(outlined[b][a] for a, b in beside)):
                edged[y][x] = outline
    return edged

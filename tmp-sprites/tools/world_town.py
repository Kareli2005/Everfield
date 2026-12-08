"""Farm buildings, decorations, animals, people and their icons, in the farmhouse style."""
import math
import os
import random

from world_detail import dot, leaf, mix, save
from world_hd import OUTLINE, ROOT, ellipse, line, polygon

# 3x3 buildings share a 144x120 canvas; one-tile things use 48x66
LIFT = 15


def iso(u, v, z=0.0):
    return (72 + (u - v) * 24, 33 + LIFT + (u + v) * 12 - z)


def path(d, fill, stroke=OUTLINE, width=0.7):
    edge = f'stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"' if stroke else ''
    return f'<path d="{d}" fill="{fill}" {edge}/>'


def oval(x, y, rx, ry, fill, width=0.7):
    return ellipse(x, y, rx, ry, fill, f'stroke="{OUTLINE}" stroke-width="{width}"')


def shadow(x, y, rx, ry):
    return ellipse(x, y, rx, ry, '#17301a', 'fill-opacity="0.3"')


def front(u0, u1, z0, z1, v, fill, width=0.5):
    return polygon([iso(u0, v, z0), iso(u1, v, z0), iso(u1, v, z1), iso(u0, v, z1)], fill, OUTLINE, width)


def side(v0, v1, z0, z1, u, fill, width=0.5):
    return polygon([iso(u, v0, z0), iso(u, v1, z0), iso(u, v1, z1), iso(u, v0, z1)], fill, OUTLINE, width)


def window(u, z, v):
    return (front(u - 0.04, u + 0.3, z - 1, z + 9, v, '#fbf1da') + front(u, u + 0.26, z, z + 8, v, '#7fbbe6', 0.4)
            + line(iso(u + 0.13, v, z), iso(u + 0.13, v, z + 8), '#fbf1da', 0.7)
            + line(iso(u, v, z + 4), iso(u + 0.26, v, z + 4), '#fbf1da', 0.7))


def door(u0, u1, height, v, wood='#8a5330', cross=False):
    body = front(u0 - 0.05, u1 + 0.05, 0, height + 1.5, v, '#fbf1da') + front(u0, u1, 0, height, v, wood)
    if cross:
        body += (line(iso(u0, v, 0), iso(u1, v, height), '#fbf1da', 0.9)
                 + line(iso(u1, v, 0), iso(u0, v, height), '#fbf1da', 0.9))
    else:
        body += line(iso((u0 + u1) / 2, v, 1), iso((u0 + u1) / 2, v, height - 1), mix(wood, '#000000', 0.35), 0.5)
    return body


def house(wall, roof, left=0.45, right=2.5, back=0.65, rear=2.3, height=22, rise=16, boards=False, seed=3):
    """Gabled building: the long wall faces down-left, the gable down-right"""
    rng = random.Random(seed)
    middle, over = (back + rear) / 2, 0.22
    eave = height - 2.5
    ridge_a, ridge_b = iso(left - over, middle, height + rise), iso(right + over, middle, height + rise)
    body = polygon([iso(left - 0.15, back), iso(right + 0.25, back), iso(right + 0.25, rear + 0.3),
                    iso(left - 0.15, rear + 0.3)], '#1d3a1c', None, extra='fill-opacity="0.28"')
    body += polygon([iso(left - over, back - over, eave), iso(right + over, back - over, eave), ridge_b, ridge_a],
                    mix(roof, '#000000', 0.3))
    body += front(left, right, 0, height, rear, wall, 0.8)
    body += polygon([iso(right, rear), iso(right, back), iso(right, back, height), iso(right, middle, height + rise),
                     iso(right, rear, height)], mix(wall, '#000000', 0.18))
    if boards:
        at = left + 0.16
        while at < right:
            body += line(iso(at, rear, 0.5), iso(at, rear, height - 1), mix(wall, '#000000', 0.28), 0.45)
            at += 0.16
    else:
        for _ in range(70):
            x, y = iso(rng.uniform(left, right), rear, rng.uniform(2, height - 2))
            body += dot(x, y, rng.uniform(0.25, 0.6), rng.choice((mix(wall, '#000000', 0.12), mix(wall, '#ffffff', 0.35))), 0.8)
    body += front(left, right, 0, 3.2, rear, '#a8a299') + side(back, rear, 0, 3.2, right, '#8a847b')

    def slope(u, step):
        return iso(u, rear + over + (middle - rear - over) * step, eave + (height + rise - eave) * step)

    start, stop = left - over, right + over
    body += polygon([slope(start, 0), slope(stop, 0), slope(stop, 1), slope(start, 1)], roof)
    for row in range(7):
        low, high = row / 7, min((row + 1.25) / 7, 1)
        u = start - (0.1 if row % 2 else 0)
        while u < stop - 0.01:
            a, b = max(u, start), min(u + 0.2, stop)
            shade = mix(mix(roof, '#ffffff', 0.18 * row / 7), '#000000', rng.random() * 0.22)
            body += polygon([slope(a, low + 0.03), slope((a + b) / 2, low - 0.012), slope(b, low + 0.03),
                             slope(b, high), slope(a, high)], shade, mix(roof, '#000000', 0.5), 0.35)
            u += 0.2
    trim = [iso(right + over, rear + over, eave), ridge_b, iso(right + over, back - over, eave)]
    for a, b in zip(trim, trim[1:]):
        body += line(a, b, OUTLINE, 3.2) + line(a, b, '#fbf1da', 2)
    return body + line(ridge_a, ridge_b, OUTLINE, 3) + line(ridge_a, ridge_b, mix(roof, '#000000', 0.2), 1.8)


def sack(x, y, size=1.0):
    return (path(f'M{x - 5 * size} {y}Q{x - 6 * size} {y - 8 * size} {x - 1.5 * size} {y - 9 * size}'
                 f'L{x - 2.5 * size} {y - 12 * size}L{x + 2.5 * size} {y - 12 * size}L{x + 1.5 * size} {y - 9 * size}'
                 f'Q{x + 6 * size} {y - 8 * size} {x + 5 * size} {y}Z', '#e8d7ae')
            + line((x - 2 * size, y - 9 * size), (x + 2 * size, y - 9 * size), '#8a5330', 1))


def hay(x, y):
    body = (polygon([(x - 8, y - 4), (x, y), (x, y - 7), (x - 8, y - 11)], '#e2b23a')
            + polygon([(x, y), (x + 8, y - 4), (x + 8, y - 11), (x, y - 7)], '#bd8f24')
            + polygon([(x - 8, y - 11), (x, y - 7), (x + 8, y - 11), (x, y - 15)], '#f5d263'))
    rng = random.Random(int(x))
    for _ in range(22):
        px, py = x + rng.uniform(-6, 6), y - rng.uniform(3, 12)
        body += line((px, py), (px + rng.uniform(-2, 2), py + rng.uniform(-1, 1)), '#fbe595', 0.45)
    return body


def paddock(low, high, colour='#9a6a3e'):
    """Low rail along the two near edges of the footprint"""
    body = ''
    for z in (3.5, 7):
        body += line(iso(low, 2.95, z), iso(high, 2.95, z), OUTLINE, 2.2) + line(iso(low, 2.95, z), iso(high, 2.95, z), colour, 1.2)
    for i in range(6):
        u = low + (high - low) * i / 5
        body += line(iso(u, 2.95, 0), iso(u, 2.95, 9.5), OUTLINE, 2.8) + line(iso(u, 2.95, 0), iso(u, 2.95, 9.5), colour, 1.7)
    return body


def barn():
    body = house('#b5432f', '#6f6a72', height=27, rise=19, boards=True)
    body += door(1.05, 1.9, 19, 2.3, '#a23a28', cross=True)
    body += front(1.33, 1.63, 21, 26, 2.3, '#4a2a18') + window(0.6, 9, 2.3) + window(2.05, 9, 2.3)
    body += side(1.7, 1.25, 29, 37, 2.5, '#4a2a18')
    return body + hay(*iso(2.75, 2.5)) + paddock(0.2, 1.0)


def coop():
    body = house('#e7c488', '#c4562f', left=0.7, right=2.15, back=0.8, rear=2.0, height=17, rise=13, boards=True)
    body += door(1.2, 1.55, 10, 2.0, '#4a2a18') + window(1.75, 6, 2.0) + window(0.8, 6, 2.0)
    body += polygon([iso(1.25, 2.0, 0), iso(1.5, 2.0, 0), iso(1.5, 2.55, 0), iso(1.25, 2.55, 0)], '#9a6a3e')
    x, y = iso(2.55, 2.35)
    body += ellipse(x, y, 7, 3.4, '#d9a63a') + dot(x - 2, y - 1.4, 1.6, '#fff6e0') + dot(x + 2, y - 1, 1.6, '#f2e3c4')
    return body + paddock(0.2, 2.6)


def fold():
    body = house('#cfc6b4', '#4f7a56', left=0.65, right=2.3, back=0.75, rear=1.9, height=17, rise=12, seed=5)
    body += door(1.15, 1.85, 13, 1.9, '#5a3319') + window(0.78, 5, 1.9)
    return body + hay(*iso(2.6, 2.4)) + paddock(0.2, 2.2)


def sty():
    body = house('#c99b6c', '#8a5330', left=0.7, right=2.1, back=0.75, rear=1.75, height=13, rise=10, boards=True, seed=7)
    body += door(1.2, 1.65, 9, 1.75, '#4a2a18')
    x, y = iso(1.9, 2.4)
    body += ellipse(x, y, 15, 6.5, '#7a5233') + ellipse(x - 3, y - 1, 7, 2.6, '#936a45') + ellipse(x + 5, y + 1.5, 4, 1.6, '#5f3d24')
    return body + paddock(0.2, 2.8)


def silo():
    cx, base = iso(1.5, 1.5)
    base += 8
    body = shadow(cx + 5, base, 28, 12)
    body += path(f'M{cx - 20} {base - 62}L{cx - 20} {base - 6}Q{cx} {base + 8} {cx + 20} {base - 6}L{cx + 20} {base - 62}Z', '#c4553d', width=0.9)
    body += path(f'M{cx + 6} {base - 62}L{cx + 6} {base}Q{cx + 16} {base - 2} {cx + 20} {base - 6}L{cx + 20} {base - 62}Z', '#93392a', None)
    for h in (14, 28, 42, 56):
        body += path(f'M{cx - 20} {base - h - 6}Q{cx} {base - h + 7} {cx + 20} {base - h - 6}', 'none', '#6e2a20', 1.3)
    body += line((cx - 15, base - 58), (cx - 15, base - 7), '#e8856a', 2.2, 0.8)
    body += path(f'M{cx - 22} {base - 62}Q{cx - 20} {base - 84} {cx} {base - 86}Q{cx + 20} {base - 84} {cx + 22} {base - 62}Q{cx} {base - 52} {cx - 22} {base - 62}Z', '#c9cdd4', width=0.9)
    body += path(f'M{cx} {base - 86}Q{cx + 20} {base - 84} {cx + 22} {base - 62}Q{cx + 14} {base - 58} {cx + 8} {base - 57}Q{cx + 12} {base - 78} {cx} {base - 86}Z', '#9aa0aa', None)
    body += dot(cx, base - 86, 2.4, '#8a5330')
    body += path(f'M{cx - 6} {base + 1}L{cx - 6} {base - 12}Q{cx} {base - 18} {cx + 6} {base - 12}L{cx + 6} {base + 1}Z', '#5a3319')
    return body + sack(cx + 24, base + 2)


def mill():
    cx, base = iso(1.5, 1.5)
    base += 8
    body = shadow(cx + 4, base, 29, 12)
    body += path(f'M{cx - 22} {base - 6}Q{cx} {base + 8} {cx + 22} {base - 6}L{cx + 14} {base - 56}L{cx - 14} {base - 56}Z', '#d8d1c2', width=0.9)
    body += path(f'M{cx + 5} {base}Q{cx + 18} {base - 2} {cx + 22} {base - 6}L{cx + 14} {base - 56}L{cx + 4} {base - 56}Z', '#aaa394', None)
    rng = random.Random(9)
    for _ in range(46):
        x, y = cx + rng.uniform(-15, 13), base - rng.uniform(5, 52)
        body += line((x, y), (x + rng.uniform(2, 4), y), '#9d968a', 0.5, 0.8)
    body += path(f'M{cx - 7} {base + 1}L{cx - 7} {base - 12}Q{cx} {base - 20} {cx + 7} {base - 12}L{cx + 7} {base + 1}Z', '#8a5330')
    body += oval(cx, base - 30, 3.6, 4, '#7fbbe6')
    body += path(f'M{cx - 18} {base - 55}Q{cx} {base - 82} {cx + 18} {base - 55}Q{cx} {base - 48} {cx - 18} {base - 55}Z', '#a8452f', width=0.9)
    hx, hy = cx - 2, base - 58
    for angle in (25, 115, 205, 295):
        body += (f'<g transform="translate({hx} {hy}) rotate({angle})">'
                 + line((0, 0), (34, 0), OUTLINE, 2.6) + line((0, 0), (34, 0), '#8a5330', 1.4)
                 + polygon([(9, 1), (33, 1), (33, 9), (9, 7)], '#f6edd6', OUTLINE, 0.6)
                 + ''.join(line((x, 1), (x, 7.6), '#b9a885', 0.5) for x in (15, 21, 27)) + '</g>')
    return body + dot(hx, hy, 3, '#6b4226') + dot(hx, hy, 1.2, '#ffd75a') + sack(cx + 26, base + 1) + sack(cx - 27, base - 2, 0.85)


def can(x, y):
    return (path(f'M{x - 4} {y}L{x - 4} {y - 9}L{x - 2.2} {y - 11}L{x - 2.2} {y - 13}L{x + 2.2} {y - 13}L{x + 2.2} {y - 11}L{x + 4} {y - 9}L{x + 4} {y}Z', '#cfd6de')
            + line((x - 4, y - 7), (x + 4, y - 7), '#8d98a6', 0.8) + line((x - 2.4, y - 2), (x - 2.4, y - 8), '#ffffff', 0.9))


def dairy():
    body = house('#eef0ee', '#3f6fa8', height=21, rise=15, seed=13)
    body += door(1.25, 1.75, 15, 2.3, '#3f6fa8') + window(0.65, 8, 2.3) + window(2.05, 8, 2.3)
    x, y = iso(2.7, 2.35)
    return body + can(x, y) + can(x + 9, y - 4) + oval(*iso(0.4, 2.7, 5), 6, 4, '#f4c542')


def bakery():
    body = house('#f0cfa0', '#9c4a62', height=21, rise=15, seed=17)
    body += door(0.65, 1.05, 15, 2.3, '#6f4022') + front(1.3, 2.25, 5, 15, 2.3, '#fbf1da') + front(1.36, 2.19, 6, 14, 2.3, '#ffd98a', 0.4)
    for u in (1.52, 1.76, 2.0):
        x, y = iso(u, 2.3, 9)
        body += oval(x, y, 3.2, 2.2, '#c8802f', 0.5) + line((x - 1.2, y - 1.4), (x + 0.8, y + 0.4), '#f2c27a', 0.6)
    awning = [iso(1.2, 2.3, 19), iso(2.35, 2.3, 19), iso(2.35, 2.62, 15), iso(1.2, 2.62, 15)]
    body += polygon(awning, '#e8584a', width=0.6)
    for u in (1.43, 1.89):
        body += polygon([iso(u, 2.3, 19), iso(u + 0.23, 2.3, 19), iso(u + 0.23, 2.62, 15), iso(u, 2.62, 15)], '#fbf1da', None)
    x, y = iso(0.85, 1.3, 36)
    body += (polygon([(x - 4, y), (x + 4, y + 2), (x + 4, y - 13), (x - 4, y - 15)], '#b4563c', width=0.6)
             + oval(x, y - 14, 4.6, 2, '#8f8a83'))
    return body + dot(x + 5, y - 19, 2.2, '#eef1f4', 0.8) + dot(x + 10, y - 22, 3, '#eef1f4', 0.7)


def loom():
    body = house('#d9c0e0', '#5d4a7e', height=20, rise=15, seed=19)
    body += door(1.25, 1.7, 14, 2.3, '#6f4022') + window(0.65, 7, 2.3) + window(2.05, 7, 2.3)
    for i, colour in enumerate(('#e8584a', '#ffd75a', '#58a6d8')):
        x, y = iso(2.65 + 0.02 * i, 2.55 - 0.33 * i, 5)
        body += oval(x, y, 4.6, 4.2, colour) + path(f'M{x - 4} {y - 1}Q{x} {y + 3} {x + 4} {y - 2}', 'none', mix(colour, '#000000', 0.3), 0.8)
    return body


def post(x, y, height, colour='#9a6a3e', width=2.4):
    return line((x, y), (x, y - height), OUTLINE, width + 1.2) + line((x, y), (x, y - height), colour, width)


def fence():
    body = ''
    for z in (5, 10):
        body += line((9, 60 - z - 6), (39, 60 - z + 6), OUTLINE, 2.8) + line((9, 60 - z - 6), (39, 60 - z + 6), '#b9824c', 1.7)
    return body + post(10, 55, 14) + post(24, 62, 14) + post(38, 69 - 3, 12)


def flowerbed():
    rng = random.Random(23)
    body = polygon([(7, 54), (24, 45.5), (41, 54), (24, 62.5)], '#7a4a28')
    for _ in range(60):
        x, y = rng.uniform(11, 37), rng.uniform(47, 60)
        if abs(x - 24) / 15 + abs(y - 54) / 7.5 > 1:
            continue
        body += leaf(x, y, 2, rng.uniform(0, 180), rng.choice(('#4f8f35', '#7bc245')))
    for x, y, colour in ((15, 53, '#ff6f6f'), (22, 49, '#ffe05c'), (31, 52, '#ff9fd0'), (23, 56, '#fff6e0'), (29, 57, '#a98cff'), (18, 57, '#ffe05c')):
        body += line((x, y), (x, y - 4), '#3f8a30', 0.8) + ''.join(dot(x + dx, y - 5 + dy, 1.5, colour) for dx, dy in ((-1.4, 0), (1.4, 0), (0, -1.2), (0, 1.2))) + dot(x, y - 5, 1, '#e8962a')
    return body


def rock():
    return (shadow(26, 58, 16, 6)
            + path('M9 55L13 45L23 40L33 43L38 52L33 59L18 61Z', '#a8a49a')
            + path('M23 40L33 43L38 52L33 59L27 50Z', '#837f76', None)
            + path('M14 46L23 41L27 49L18 51Z', '#cfcbc0', None)
            + ellipse(17, 57, 5, 2.4, '#5e9f3e') + ellipse(32, 58, 4, 2, '#6fb046'))


def well():
    body = shadow(26, 59, 17, 6.5) + post(12, 52, 28) + post(36, 52, 28)
    body += path('M10 46L10 55Q24 66 38 55L38 46Z', '#a8a299') + oval(24, 46, 14, 6, '#c9c4ba') + ellipse(24, 46.5, 10, 4, '#2f74b5')
    for x in (16, 24, 32):
        body += line((x, 51 if x != 24 else 53), (x, 58 if x != 24 else 61), '#7d776e', 0.6)
    body += line((12, 30), (36, 30), '#6b4226', 1.6) + line((24, 30), (24, 40), '#5a4630', 0.7)
    body += path('M21 38L27 38L26 44L22 44Z', '#8a5330')
    return body + path('M5 27L24 12L43 27L24 33Z', '#c4442f', width=0.9) + path('M24 12L43 27L24 33Z', '#8f2c22', None)


def bench():
    body = shadow(25, 58, 18, 5.5)
    for x, y in ((11, 54), (17, 59), (33, 63), (39, 58)):
        body += post(x, y, 7, '#6b4226', 2)
    body += polygon([(8, 45), (14, 42), (42, 55), (36, 58)], '#c8915a') + polygon([(8, 45), (36, 58), (36, 61), (8, 48)], '#9a6a3e')
    body += line((14, 42), (14, 34), '#6b4226', 2) + line((42, 55), (42, 47), '#6b4226', 2)
    return body + polygon([(14, 34), (42, 47), (42, 51), (14, 38)], '#c8915a')


def scarecrow():
    body = shadow(25, 59, 11, 4) + post(24, 59, 30)
    body += line((10, 36), (38, 36), OUTLINE, 3.6) + line((10, 36), (38, 36), '#9a6a3e', 2.4)
    body += path('M17 33L31 33L33 47L28 45L24 49L20 45L15 47Z', '#3f6fa8') + line((24, 34), (24, 45), '#ffe05c', 0.8)
    for x in (10, 38):
        body += ''.join(line((x, 36), (x + dx, 41), '#e2b23a', 0.9) for dx in (-2.5, 0, 2.5))
    body += oval(24, 27, 6, 6, '#f2d9a0') + dot(21.8, 26, 0.9, OUTLINE) + dot(26.2, 26, 0.9, OUTLINE) + path('M22 29.5Q24 31 26 29.5', 'none', OUTLINE, 0.7)
    return body + oval(24, 22, 10, 2.8, '#d9a63a') + path('M18.5 21.5Q19 13 24 13Q29 13 29.5 21.5Z', '#e2b23a')


# Animals stand on (24, 38) of a 48x44 canvas; frame 1 lowers the head and shifts the legs
def legs(xs, top, colour, step, hoof='#3a2a1c'):
    body = ''
    for i, x in enumerate(xs):
        shift = (1.4 if i % 2 else -1.4) * step
        body += (line((x, top), (x + shift, 37), OUTLINE, 3.8) + line((x, top), (x + shift, 37), colour, 2.4)
                 + line((x + shift, 36), (x + shift, 37.4), hoof, 2.4))
    return body


def eye(x, y):
    return dot(x, y, 1.1, OUTLINE) + dot(x - 0.3, y - 0.4, 0.4, '#ffffff')


def chicken(step):
    body = shadow(24, 38, 9, 2.8)
    for x, shift in ((21, -step), (26, step)):
        body += line((x, 32), (x + shift * 1.5, 37.5), '#e8962a', 1.4) + line((x + shift * 1.5, 37.5), (x + shift * 1.5 + 2.4, 37.8), '#e8962a', 1.2)
    body += path('M12 22Q10 17 15 18Q17 22 20 23Q30 20 32 26Q32 34 23 34Q13 33 12 22Z', '#fbf7ee')
    body += path('M18 26Q24 24 28 28Q24 32 19 30Z', '#e6ddc8', None)
    hx, hy = 31, 20 + step * 5
    body += oval(hx, hy, 5, 5.2, '#fbf7ee')
    body += path(f'M{hx - 3} {hy - 4}Q{hx - 2} {hy - 9} {hx} {hy - 5}Q{hx + 1} {hy - 9} {hx + 3} {hy - 4}Z', '#e23f31', width=0.5)
    body += polygon([(hx + 4, hy - 1), (hx + 8.5, hy + 1), (hx + 4, hy + 2.5)], '#f2a82c', OUTLINE, 0.5)
    return body + dot(hx + 3.4, hy + 3.8, 1.4, '#e23f31') + eye(hx + 1.4, hy - 1)


def cow(step):
    body = shadow(24, 38, 17, 4) + legs((13, 18, 28, 33), 29, '#f6f1e6', step)
    body += path('M8 18Q4 24 6 31', 'none', OUTLINE, 1.2) + dot(6, 31.5, 1.6, '#3a2a1c')
    body += path('M9 18Q9 13 17 13L30 14Q37 16 36 25Q35 33 26 33L16 33Q9 32 9 18Z', '#f9f5ec', width=0.9)
    body += path('M13 15Q19 13 21 18Q18 24 13 22Z', '#3a2f2a', None) + path('M26 22Q31 20 34 25Q31 31 26 29Q23 25 26 22Z', '#3a2f2a', None)
    body += oval(22, 33.5, 4.4, 2.2, '#f2a6a6', 0.5)
    hx, hy = 37, 16 + step * 9
    body += path(f'M{hx - 4} {hy - 7}Q{hx - 8} {hy - 12} {hx - 4} {hy - 12}M{hx + 4} {hy - 7}Q{hx + 8} {hy - 12} {hx + 4} {hy - 12}', 'none', '#d9c9a0', 1.8)
    body += oval(hx - 6.5, hy - 4, 3.2, 1.8, '#3a2f2a', 0.6) + oval(hx + 6.5, hy - 4, 3.2, 1.8, '#3a2f2a', 0.6)
    body += path(f'M{hx - 5.5} {hy - 5}Q{hx} {hy - 10} {hx + 5.5} {hy - 5}L{hx + 4} {hy + 5}L{hx - 4} {hy + 5}Z', '#f9f5ec')
    body += oval(hx, hy + 5, 5.4, 3.8, '#f2a6a6') + dot(hx - 2, hy + 5, 0.8, '#7c3f3f') + dot(hx + 2, hy + 5, 0.8, '#7c3f3f')
    return body + eye(hx - 2.6, hy - 2) + eye(hx + 2.6, hy - 2)


def sheep(step):
    body = shadow(24, 38, 14, 3.5) + legs((16, 20, 27, 31), 29, '#4a3f38', step)
    puffs = ((14, 25, 6), (19, 20, 7), (27, 19, 7), (32, 24, 6.5), (27, 28, 7), (19, 29, 7), (23, 24, 9))
    body += ''.join(dot(x, y, r + 0.8, OUTLINE) for x, y, r in puffs)
    body += ''.join(dot(x, y, r, '#e9e4d8') for x, y, r in puffs) + ''.join(dot(x - 1.2, y - 1.4, r * 0.62, '#fbf8f0') for x, y, r in puffs)
    hx, hy = 36, 20 + step * 8
    body += oval(hx - 4.5, hy - 2, 3, 1.7, '#4a3f38', 0.6) + oval(hx + 1, hy + 1, 5, 6, '#574a42')
    return body + dot(hx - 1, hy - 5, 3.2, '#fbf8f0') + eye(hx + 3, hy) + dot(hx + 3.6, hy + 4, 0.7, '#2a1a0e')


def pig(step):
    body = shadow(24, 38, 15, 3.5) + legs((15, 20, 27, 31), 30, '#e89a9a', step, '#9c5a5a')
    body += path('M10 24Q5 22 7 19Q10 18 8 22', 'none', '#d77f86', 1.4)
    body += oval(21.5, 26, 13, 9, '#f5b0b0', 0.9) + ellipse(19, 22.5, 7, 3.4, '#fbcaca', '')
    hx, hy = 34, 23 + step * 6
    body += polygon([(hx - 5, hy - 5), (hx - 4, hy - 11), (hx, hy - 6)], '#e89a9a') + polygon([(hx + 2, hy - 6), (hx + 6, hy - 10), (hx + 6, hy - 3)], '#e89a9a')
    body += oval(hx, hy, 7.4, 7, '#f5b0b0') + oval(hx + 3.5, hy + 2.5, 4, 3.2, '#e88f96')
    return body + dot(hx + 2.4, hy + 2.5, 0.8, '#7c3f3f') + dot(hx + 5, hy + 2.5, 0.8, '#7c3f3f') + eye(hx - 1.5, hy - 2) + eye(hx + 3.8, hy - 2.4)


# People stand on (20, 52) of a 40x56 canvas
def person(step, shirt, legs_colour, hair, hat=None, beard=None, apron=None, height=0, skirt=False):
    body = shadow(20, 52, 10, 3)
    for x, shift in ((17, -step), (23, step)):
        body += (line((x, 40), (x + shift * 2.2, 50), OUTLINE, 5.2) + line((x, 40), (x + shift * 2.2, 50), legs_colour, 3.6)
                 + ellipse(x + shift * 2.2 + 0.8, 51, 3, 1.8, '#4a2f1c', f'stroke="{OUTLINE}" stroke-width="0.6"'))
    for x, tip, shift in ((13, 9.5, step), (27, 30.5, -step)):
        body += (line((x, 29 + height), (tip, 39 + height + shift * 1.5), OUTLINE, 4.6)
                 + line((x, 29 + height), (tip, 39 + height + shift * 1.5), shirt, 3)
                 + dot(tip, 40 + height + shift * 1.5, 2, '#f2c9a0'))
    hem = 46 if skirt else 43
    body += path(f'M13 {27 + height}Q20 {23 + height} 27 {27 + height}L{29 if skirt else 27} {hem}Q20 {hem + 3} {11 if skirt else 13} {hem}Z', shirt, width=0.9)
    if apron:
        body += path(f'M16 {31 + height}L24 {31 + height}L25.5 {hem}Q20 {hem + 2} 14.5 {hem}Z', apron, width=0.6)
    head = 17 + height
    body += oval(20, head, 8.4, 8.6, '#f7d2ab', 0.9)
    body += path(f'M11.6 {head}Q11 {head - 10} 20 {head - 10}Q29 {head - 10} 28.4 {head}Q27 {head - 4} 23 {head - 5}Q18 {head - 2} 13 {head - 3}Z', hair)
    body += eye(17, head + 1) + eye(23.4, head + 1)
    body += dot(14.6, head + 4, 1.4, '#f29a8a', 0.6) + dot(25.6, head + 4, 1.4, '#f29a8a', 0.6)
    if beard:
        body += path(f'M12.5 {head + 2}Q14 {head + 14} 20 {head + 14}Q26 {head + 14} 27.5 {head + 2}Q24 {head + 7} 20 {head + 5}Q16 {head + 7} 12.5 {head + 2}Z', beard)
    else:
        body += path(f'M18 {head + 4.6}Q20 {head + 6.4} 22 {head + 4.6}', 'none', OUTLINE, 0.7)
    if hat:
        body += (oval(20, head - 6, 12.5, 3.4, hat) + path(f'M13.5 {head - 6.5}Q14 {head - 15} 20 {head - 15}Q26 {head - 15} 26.5 {head - 6.5}Z', hat)
                 + line((14, head - 8), (26, head - 8), '#a8452f', 1.6))
    return body


PEOPLE = {
    'farmer': dict(shirt='#c4442f', legs_colour='#3f6fa8', hair='#6b4226', hat='#e8c25a', apron='#3f6fa8'),
    'mara': dict(shirt='#4f8f63', legs_colour='#6b4226', hair='#a8452f', apron='#fbf1da', skirt=True),
    'bren': dict(shirt='#8a6a45', legs_colour='#55606e', hair='#d8d5cd', beard='#e9e6de'),
    'pip': dict(shirt='#f2b22c', legs_colour='#3a8146', hair='#3a2a1c', hat='#58a6d8', height=3),
}


def icon(name, body, defs=''):
    folder = os.path.join(ROOT, 'ui', 'hd')
    with open(os.path.join(folder, name + '.svg'), 'w', newline='\n') as file:
        file.write('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">' + body + '</svg>\n')


def icons():
    icon('item_egg', path('M12 3C16.5 3 19 11 19 14.5C19 19 16 21.5 12 21.5C8 21.5 5 19 5 14.5C5 11 7.5 3 12 3Z', '#f6e8cc', width=1.2) + ellipse(9.4, 9.5, 1.8, 3, '#fffaf0'))
    icon('item_milk', path('M8 9L10 6L10 3L14 3L14 6L16 9L16 21L8 21Z', '#f9fbff', width=1.2) + polygon([(8, 13), (16, 13), (16, 18), (8, 18)], '#58a6d8', OUTLINE, 0.8) + polygon([(10, 3), (14, 3), (14, 5), (10, 5)], '#e23f31', OUTLINE, 0.8))
    icon('item_wool', ''.join(oval(x, y, 5, 5, '#eee9dd', 1.1) for x, y in ((8, 14), (16, 14), (12, 9), (12, 16))) + dot(12, 13, 4.6, '#fbf8f0') + path('M8 13Q12 17 16 12', 'none', '#b9b2a2', 1))
    icon('item_truffle', path('M5 15Q4 7 11 6Q20 4 20 13Q21 20 12 20Q6 21 5 15Z', '#6d4a34', width=1.2) + ''.join(dot(x, y, 1.1, '#a57a58') for x, y in ((9, 10), (14, 9), (16, 14), (11, 15), (8, 16))))
    icon('item_flour', sack(12, 21, 1.25) + path('M9 15Q12 12 15 15', 'none', '#c79a2e', 1.4))
    icon('item_cheese', polygon([(3, 12), (18, 6), (21, 11)], '#ffe27a', OUTLINE, 1.2) + polygon([(3, 12), (21, 11), (21, 18), (3, 19)], '#f4c542', OUTLINE, 1.2) + dot(8, 15.5, 1.8, '#c99a22') + dot(15, 14, 1.3, '#c99a22') + dot(17.5, 16.5, 1, '#c99a22'))
    icon('item_bread', path('M3 14Q3 7 12 7Q21 7 21 14L20 19L4 19Z', '#c8802f', width=1.2) + ''.join(line((x, 9.5), (x + 2.5, 13), '#f2c27a', 1.5) for x in (6.5, 11, 15.5)))
    icon('item_cloth', polygon([(4, 7), (18, 4), (21, 15), (7, 19)], '#8d6bc4', OUTLINE, 1.2) + polygon([(7, 19), (21, 15), (21, 18), (7, 22)], '#5d4a7e', OUTLINE, 1.2) + line((8, 10), (18, 8), '#c4aee8', 1.2) + line((9, 14), (19, 12), '#c4aee8', 1.2))
    icon('icon_build', polygon([(4, 12), (12, 5), (20, 12), (18, 12), (18, 20), (6, 20), (6, 12)], '#f4dcae', OUTLINE, 1.2) + path('M2.5 12.5L12 3.5L21.5 12.5', 'none', '#c4442f', 2.4) + polygon([(10, 14), (14, 14), (14, 20), (10, 20)], '#8a5330', OUTLINE, 0.9))


def main():
    buildings = {'barn': barn, 'coop': coop, 'fold': fold, 'sty': sty, 'silo': silo, 'mill': mill,
                 'dairy': dairy, 'bakery': bakery, 'loom': loom}
    for name, draw in buildings.items():
        save('buildings', name, 144, 120, draw())
    for name, draw in {'fence': fence, 'flowerbed': flowerbed, 'rock': rock, 'well': well, 'bench': bench, 'scarecrow': scarecrow}.items():
        save('props', name, 48, 66, draw())
    for name, draw in {'chicken': chicken, 'cow': cow, 'sheep': sheep, 'pig': pig}.items():
        for step in (0, 1):
            save('animals', f'{name}_{step}', 48, 44, draw(step))
    for name, look in PEOPLE.items():
        for step in (0, 1):
            save('characters', f'{name}_{step}', 40, 56, person(step, **look))
    icons()
    print('built town art')


if __name__ == '__main__':
    main()

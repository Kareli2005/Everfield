"""Farmer tool poses, path, gate and pond."""
import random

from world_detail import dot, leaf, save
from world_hd import OUTLINE, ellipse, line, polygon
from world_town import PEOPLE, iso, path, person, post, shadow


def handle(a, b):
    return line(a, b, OUTLINE, 3) + line(a, b, '#9a6a3e', 1.7)


def hoe(step):
    grip = (29, 39)
    tip = (33, 9) if step == 0 else (39, 47)
    head = path(f'M{tip[0] - 5} {tip[1] - 1}L{tip[0] + 3} {tip[1] - 2}L{tip[0] + 3} {tip[1] + 3}L{tip[0] - 3} {tip[1] + 2}Z', '#b9c2cc')
    dust = '' if step == 0 else ''.join(dot(34 + dx, 51 + dy, 1.3, '#9a7048') for dx, dy in ((-3, 0), (3, -2), (6, 1)))
    return handle(grip, tip) + head + dust


def water(step):
    x, y = 31, 37 + step * 2
    can = (path(f'M{x - 4} {y - 4}L{x + 4} {y - 4}L{x + 3} {y + 4}L{x - 3} {y + 4}Z', '#58a6d8')
           + path(f'M{x - 3} {y - 4}Q{x} {y - 10} {x + 3} {y - 4}', 'none', OUTLINE, 1.2)
           + line((x + 3, y - 1), (x + 8, y - 4 + step * 3), '#3f7fb0', 1.8))
    drops = ''.join(dot(x + 8 + dx, y + dy + step * 3, 0.9, '#8fd0f4') for dx, dy in ((0, 0), (1, 4), (-1, 8), (2, 11)))
    return can + drops


def sow(step):
    pouch = path('M28 36Q24 45 31 45Q37 45 34 36Z', '#e8d7ae')
    spread = ((2, 0), (4, 3), (6, 6)) if step == 0 else ((4, 5), (7, 8), (3, 10), (9, 11))
    return pouch + ''.join(dot(31 + dx, 38 + dy, 0.9, '#c79a2e') for dx, dy in spread)


def harvest(step):
    y = 40 - step * 6
    basket = (path(f'M25 {y}L38 {y}L36 {y + 8}L27 {y + 8}Z', '#c8915a') + line((26, y + 4), (37, y + 4), '#8a5330', 0.8))
    crops = dot(28.5, y - 1, 2.4, '#e23f31') + dot(33, y - 1.6, 2.4, '#f08a2c') + leaf(35, y - 3, 3, -40, '#58a63a')
    return crops + basket


def stone_path():
    rng = random.Random(41)
    body = polygon([(2, 54), (24, 43), (46, 54), (24, 65)], '#a98a5e', None)
    for u in range(3):
        for v in range(3):
            x = 24 + (u - v) * 7 + rng.uniform(-1, 1)
            y = 54 + (u + v - 2) * 3.5 + rng.uniform(-0.5, 0.5)
            body += ellipse(x, y, rng.uniform(4.2, 5.4), rng.uniform(2.1, 2.7), rng.choice(('#c9c4ba', '#b5afa3', '#d8d3c8')),
                            f'stroke="#6f6a60" stroke-width="0.5"')
    return body


def gate():
    body = shadow(25, 59, 17, 4)
    body += post(9, 52, 18, '#8a5330', 3.4) + post(39, 65, 18, '#8a5330', 3.4)
    for z in (4, 11):
        body += line((10, 52 - z), (38, 64 - z), OUTLINE, 3) + line((10, 52 - z), (38, 64 - z), '#c8915a', 1.9)
    body += line((11, 41), (37, 60), OUTLINE, 2.6) + line((11, 41), (37, 60), '#c8915a', 1.5)
    return body + dot(33, 55, 1.2, '#ffd75a')


def pond():
    rng = random.Random(43)
    cx, cy = iso(1.5, 1.5)
    body = ellipse(cx, cy, 58, 28, '#8f7a55', f'stroke="{OUTLINE}" stroke-width="0.8"')
    body += ellipse(cx, cy + 1, 50, 23, '#2f74b5') + ellipse(cx - 4, cy - 1, 40, 17, '#3f8fcc')
    for _ in range(14):
        x, y = cx + rng.uniform(-34, 30), cy + rng.uniform(-14, 14)
        body += line((x, y), (x + rng.uniform(4, 9), y), '#a8daf4', 0.9, 0.8)
    for dx, dy in ((-22, 6), (-12, 11), (18, -7)):
        body += ellipse(cx + dx, cy + dy, 6.5, 3.2, '#4f9a35', f'stroke="#1d3a1c" stroke-width="0.6"')
    body += dot(cx - 22, cy + 4, 2.2, '#ff9fd0') + dot(cx - 22, cy + 4, 0.8, '#ffe05c')
    for _ in range(26):
        side = rng.choice((-1, 1))
        x = cx + side * rng.uniform(38, 54)
        y = cy + rng.uniform(-10, 8)
        body += line((x, y), (x + rng.uniform(-2, 2), y - rng.uniform(5, 11)), rng.choice(('#4c8c35', '#7bc245')), 1.1)
    for dx, dy in ((-40, 17), (34, 18), (48, -9), (-46, -10), (6, -26)):
        body += ellipse(cx + dx, cy + dy, 6, 3.6, '#b5afa3', f'stroke="{OUTLINE}" stroke-width="0.6"')
    return body


def main():
    for action, tool in {'hoe': hoe, 'water': water, 'sow': sow, 'harvest': harvest}.items():
        for step in (0, 1):
            save('characters', f'farmer_{action}_{step}', 48, 56,
                 person(0, **PEOPLE['farmer']) + tool(step))
    save('props', 'path', 48, 66, stone_path())
    save('props', 'gate', 48, 66, gate())
    save('buildings', 'pond', 144, 120, pond())
    print('built extra art')


if __name__ == '__main__':
    main()

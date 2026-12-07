"""Farming art: tilled soil, six crops in their growth stages, and tool icons."""
import math
import os
import random

from world_detail import dot, inside_diamond, leaf, mix, save
from world_hd import OUTLINE, ROOT, ellipse, line, polygon

FACE = [(-0.8, 12), (24, -0.4), (48.8, 12), (24, 24.4)]
LEAF_DARK = '#2f6a26'
LEAF = '#58a63a'
LEAF_LIGHT = '#92d14e'


def soil(name, earth, ridge, furrow, wet=False):
    rng = random.Random(5)
    body = polygon(FACE, earth, None)
    body += polygon([(2, 12), (24, 1), (46, 12), (24, 23)], mix(earth, '#000000', 0.08), None)
    # Furrows run down-right, parallel to the tile's upper-right edge
    for step in range(4):
        v = (step + 0.5) / 4
        start = (24 - v * 24 + 2, v * 12 + 1)
        end = (48 - v * 24 - 2, 12 + v * 12 - 1)
        body += line(start, end, furrow, 2.2) + line((start[0], start[1] - 1.5), (end[0], end[1] - 1.5), ridge, 1.1)
    for _ in range(34):
        x, y = inside_diamond(rng, 2)
        body += dot(x, y, rng.uniform(0.25, 0.7), rng.choice((ridge, furrow)), 0.9)
    if wet:
        for _ in range(7):
            x, y = inside_diamond(rng, 5)
            body += ellipse(x, y, 1.6, 0.6, '#9fc6e8', 'fill-opacity="0.45"')
    save('terrain', name, 48, 30, body)


def blade(x, y, dx, height, colour, width=1.1):
    return (f'<path d="M{x:.2f} {y:.2f}Q{x + dx * 0.2:.2f} {y - height * 0.7:.2f} {x + dx:.2f} {y - height:.2f}" '
            f'fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round"/>')


def bush(rng, x, y, radius, count):
    body = ellipse(x, y - radius * 0.5, radius, radius * 0.7, LEAF_DARK)
    for _ in range(count):
        dx, dy = rng.uniform(-radius, radius), rng.uniform(-radius * 1.2, radius * 0.2)
        shade = mix(LEAF_LIGHT, LEAF_DARK, min(max((dy + radius * 1.2) / (radius * 1.4), 0), 1))
        body += leaf(x + dx, y + dy, 1.7, rng.uniform(-60, 60), shade)
    return body


def fruit(x, y, radius, dark, base, shine):
    return (dot(x, y, radius + 0.45, dark) + dot(x, y, radius, base)
            + dot(x - radius * 0.35, y - radius * 0.35, radius * 0.35, shine))


def sprout(rng, x, y, ripe):
    return (blade(x, y, -2.2, 3.4, '#4f9a35') + blade(x, y, 2.2, 3.8, '#79c248') + blade(x, y, 0.3, 4.4, '#63ae3c', 0.9))


def wheat(rng, x, y, ripe):
    stalk, head = ('#c79a2e', '#f2cc55') if ripe else ('#4f9a35', '#8cc84a')
    height = 13 if ripe else 8
    body = ''
    for dx in (-2.8, -1.1, 0.6, 2.4):
        tall = height + rng.uniform(-1.5, 1.5)
        body += blade(x + dx * 0.4, y, dx, tall, stalk, 0.8)
        if ripe:
            hx, hy = x + dx * 1.4, y - tall
            body += ''.join(leaf(hx + side * 0.8, hy + i * 1.4 - 1.4, 1.2, side * 55, head)
                            for i in range(3) for side in (-1, 1))
            body += line((hx, hy - 2), (hx, hy - 4), '#e8bd45', 0.4)
        else:
            body += leaf(x + dx * 1.4, y - tall, 1.3, dx * 18, head)
    return body


def carrot(rng, x, y, ripe):
    height = 8 if ripe else 6
    body = ''
    for dx in (-3.2, -1.2, 1.0, 3.0):
        body += blade(x, y - 1, dx, height + rng.uniform(-1, 1), '#3f8a30', 0.8)
        for i in range(1, 4):
            body += leaf(x + dx * i / 3.4, y - 1 - height * i / 3.4, 1.4, dx * 22, rng.choice(('#58a63a', '#7bc245')))
    if ripe:
        body += (f'<path d="M{x - 2.6:.2f} {y - 2:.2f}Q{x:.2f} {y - 4.2:.2f} {x + 2.6:.2f} {y - 2:.2f}'
                 f'Q{x + 1:.2f} {y + 1.8:.2f} {x:.2f} {y + 2.4:.2f}Q{x - 1:.2f} {y + 1.8:.2f} {x - 2.6:.2f} {y - 2:.2f}Z" '
                 f'fill="#f08a2c" stroke="{OUTLINE}" stroke-width="0.55"/>')
        body += line((x - 1.4, y - 1), (x + 0.2, y - 0.8), '#c96412', 0.45) + dot(x - 0.9, y - 2.3, 0.6, '#ffc27a')
    return body


def potato(rng, x, y, ripe):
    body = bush(rng, x, y, 4.6 if ripe else 3.4, 26 if ripe else 16)
    if ripe:
        body += ''.join(dot(x + dx, y - 6 + dy, 0.9, '#f4eefc') + dot(x + dx, y - 6 + dy, 0.35, '#f2c230')
                        for dx, dy in ((-2, 0), (1.6, -1.2)))
        for dx, dy, size in ((-3, 0.8, 2.1), (1.2, 1.6, 2.3), (3.8, 0.2, 1.6)):
            body += (ellipse(x + dx, y + dy, size, size * 0.75, '#c99352', f'stroke="{OUTLINE}" stroke-width="0.5"')
                     + dot(x + dx - 0.6, y + dy - 0.4, 0.45, '#e8bd80') + dot(x + dx + 0.6, y + dy + 0.3, 0.3, '#8a5c2c'))
    return body


def tomato(rng, x, y, ripe):
    stake = line((x + 1, y), (x + 1, y - 13), '#9a6a3e', 1)
    body = stake + bush(rng, x, y - 2, 4.8 if ripe else 3.6, 30 if ripe else 18) + bush(rng, x + 0.5, y - 7, 3.4, 16)
    spots = ((-2.8, -3), (2.4, -5), (-0.6, -9), (3, -1.5))
    for dx, dy in spots:
        if ripe:
            body += fruit(x + dx, y + dy, 1.9, '#7c1c18', '#e8402f', '#ffc2ae')
        else:
            body += dot(x + dx, y + dy, 0.8, '#fff070')
    return body


def corn(rng, x, y, ripe):
    height = 17 if ripe else 10
    body = line((x, y), (x, y - height), '#4a8a30', 1.5)
    for i, side in enumerate((-1, 1, -1, 1)):
        base = y - 2 - i * height / 5
        body += (f'<path d="M{x:.2f} {base:.2f}Q{x + side * 4.5:.2f} {base - 5:.2f} {x + side * 6.5:.2f} {base + 0.5:.2f}'
                 f'Q{x + side * 3:.2f} {base - 2.4:.2f} {x:.2f} {base - 1.8:.2f}Z" fill="{"#6cb83f" if side < 0 else "#4f9a35"}"/>')
    if ripe:
        for dx, dy in ((-2, -8), (2.2, -11)):
            body += ellipse(x + dx, y + dy, 1.5, 3.2, '#ffd23c', f'stroke="{OUTLINE}" stroke-width="0.5"')
            body += ''.join(dot(x + dx + (i % 2) * 0.7 - 0.35, y + dy - 2 + i, 0.35, '#e09a12') for i in range(5))
            body += blade(x + dx, y + dy + 3.4, dx * 0.5, 4, '#9ac84e', 1)
        body += ''.join(blade(x, y - height, dx, 3.5, '#e8cf6a', 0.6) for dx in (-1.8, 0, 1.8))
    return body


def pumpkin(rng, x, y, ripe):
    body = ''.join(leaf(x + dx, y + dy, 3.4, angle, colour) for dx, dy, angle, colour in
                   ((-4, -3, -20, '#3f8a30'), (4, -3.5, 25, '#58a63a'), (-1, -5.5, 5, '#6cb83f'), (2.5, 0.5, -35, '#3f8a30')))
    if ripe:
        for dx, rx in ((-2.8, 2.9), (2.8, 2.9), (0, 3.4)):
            body += ellipse(x + dx, y - 1.5, rx, 4.1, '#ee8420', 'stroke="#8a3f08" stroke-width="0.6"')
        body += ellipse(x - 1.1, y - 3, 0.8, 1.6, '#ffb35c') + blade(x, y - 5.4, 1.6, 2.8, '#5c7a22', 1.3)
    else:
        body += fruit(x, y - 1, 1.8, '#2f5a1e', '#8cc040', '#c8e878')
    return body


# Where the plants stand on the tile, back to front
SPOTS = {'small': ((24, 6.5), (13, 12), (35, 12), (24, 17.5)), 'large': ((24, 8), (14, 13), (34, 13), (24, 18))}
CROPS = {'wheat': (wheat, 'small'), 'carrot': (carrot, 'small'), 'potato': (potato, 'small'),
         'tomato': (tomato, 'large'), 'corn': (corn, 'large'), 'pumpkin': (pumpkin, 'large')}


def planted(name, draw, layout, ripe):
    """The 48x42 canvas holds the 48x24 tile in its bottom part"""
    rng = random.Random(sum(map(ord, name)))
    body = ''.join(ellipse(x, y + 18.6, 4.2, 1.5, '#2a1608', 'fill-opacity="0.3"') + draw(rng, x, y + 18, ripe)
                   for x, y in SPOTS[layout])
    save('crops', name, 48, 42, body)


def icon(name, body):
    folder = os.path.join(ROOT, 'ui', 'hd')
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name + '.svg'), 'w', newline='\n') as file:
        file.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14">{body}</svg>\n')


def shape(d, fill, width=1):
    return f'<path d="{d}" fill="{fill}" stroke="{OUTLINE}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>'


def icons():
    icon('icon_hand', shape('M4 13L2.2 8.6Q1.6 7 2.8 6.8Q3.6 6.7 4.4 8.2L4.6 8.4V2.8Q4.6 1.6 5.5 1.6Q6.4 1.6 6.4 2.8'
                            'V6V1.9Q6.4 .8 7.3 .8Q8.2 .8 8.2 1.9V6V2.6Q8.2 1.6 9.1 1.6Q10 1.6 10 2.6V6.6V4.2'
                            'Q10 3.3 10.9 3.3Q11.8 3.3 11.8 4.2V9Q11.8 11 10.6 13Z', '#ffd9a8'))
    icon('icon_hoe', line((3, 12.6), (10.4, 3), OUTLINE, 2.8) + line((3, 12.6), (10.4, 3), '#b07a45', 1.4)
         + shape('M7.6 1.2L11.6 2.2L13 6.8L10.6 7.2L9.8 4.4L7 3.2Z', '#c9d2dc'))
    icon('icon_seed', shape('M4.2 4.6Q2 8 2 10.4Q2 13 7 13Q12 13 12 10.4Q12 8 9.8 4.6Z', '#d9a866')
         + shape('M4.2 4.6L3.4 2.2L5.6 3L7 1.4L8.4 3L10.6 2.2L9.8 4.6Z', '#b98544')
         + ellipse(7, 9, 1.8, 2.4, '#6cb83f', f'stroke="{OUTLINE}" stroke-width="0.7" transform="rotate(25 7 9)"'))
    icon('icon_water', shape('M3 6H10V12.4Q10 13 9.4 13H3.6Q3 13 3 12.4Z', '#6fb7ea')
         + shape('M10 8L13 4.4L13.6 5.4L10 11Z', '#6fb7ea', 0.8)
         + '<path d="M3 7Q0.6 7 1 4.4Q1.6 2 5.4 2.6Q7.6 3 7.6 6" fill="none" stroke="#2a1a0e" stroke-width="2.4"/>'
         + '<path d="M3 7Q0.6 7 1 4.4Q1.6 2 5.4 2.6Q7.6 3 7.6 6" fill="none" stroke="#9fd2f4" stroke-width="1"/>')
    icon('icon_bag', shape('M2.4 5H11.6L12.6 12Q12.7 13 11.6 13H2.4Q1.3 13 1.4 12Z', '#c98d4e')
         + '<path d="M4.6 6.6V4Q4.6 1.4 7 1.4Q9.4 1.4 9.4 4V6.6" fill="none" stroke="#2a1a0e" stroke-width="1.3"/>')
    icon('icon_shop', shape('M2.6 6.4H11.4V13H2.6Z', '#f0dcb0') + shape('M5.6 13V9H8.4V13Z', '#8a5330', 0.8)
         + shape('M1.2 6.4L2.6 1.6H11.4L12.8 6.4Z', '#e8583f') + line((5.4, 2), (4.8, 6), '#fbf1da', 1.4)
         + line((8.6, 2), (9.2, 6), '#fbf1da', 1.4))


# One ripe plant standing at (12, 20), framed tightly for menus
ICON_VIEWS = {'wheat': '2 2 20 20', 'carrot': '4.5 9 15 15', 'potato': '4 10 16 16',
              'tomato': '4.5 6 16 16', 'corn': '1 -2 23 23', 'pumpkin': '3.5 9 17 17'}


def crop_icons():
    for name, (draw, _) in CROPS.items():
        body = draw(random.Random(3), 12, 20, True)
        with open(os.path.join(ROOT, 'ui', 'hd', f'crop_{name}.svg'), 'w', newline='\n') as file:
            file.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" '
                       f'viewBox="{ICON_VIEWS[name]}">{body}</svg>\n')


def main():
    soil('soil', '#8a5a34', '#ac7848', '#684022')
    soil('soil_wet', '#5e3d27', '#7d543a', '#432818', wet=True)
    planted('sprout', sprout, 'small', False)
    for name, (draw, layout) in CROPS.items():
        planted(name + '_growing', draw, layout, False)
        planted(name + '_ripe', draw, layout, True)
    icons()
    crop_icons()
    print('built soil, crops and icons')


if __name__ == '__main__':
    main()

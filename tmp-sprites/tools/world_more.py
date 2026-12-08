"""New crops, fruit trees, the kitchen, the orders board, the sprinkler and their icons.
Writes only new files: python world_more.py, then render_new.gd turns the SVGs into PNGs."""
import os
import random

from world_detail import dot, leaf, mix, save
from world_hd import OUTLINE, ROOT, canopy, ellipse, line, polygon, trunk
from world_farm import ICON_VIEWS, LEAF, LEAF_DARK, LEAF_LIGHT, blade, bush, fruit, planted
from world_town import door, front, house, iso, oval, path, post, sack, shadow, window

UI = os.path.join(ROOT, 'ui', 'hd')


def strawberry(rng, x, y, ripe):
    body = ''.join(leaf(x + dx, y + dy, 2.2, angle, colour) for dx, dy, angle, colour in
                   ((-3, -1.5, -25, LEAF_DARK), (3, -1.8, 25, LEAF), (0, -3.6, 90, LEAF_LIGHT),
                    (-1.6, -4, -60, LEAF), (1.8, -0.4, 10, LEAF_DARK)))
    for dx, dy in ((-3.4, 0.6), (3.2, 0.2), (0.4, -1.2)):
        if ripe:
            body += (path(f'M{x + dx - 1.6:.2f} {y + dy - 1:.2f}Q{x + dx:.2f} {y + dy - 2:.2f} {x + dx + 1.6:.2f} {y + dy - 1:.2f}'
                          f'Q{x + dx + 1.2:.2f} {y + dy + 1.6:.2f} {x + dx:.2f} {y + dy + 2.2:.2f}'
                          f'Q{x + dx - 1.2:.2f} {y + dy + 1.6:.2f} {x + dx - 1.6:.2f} {y + dy - 1:.2f}Z', '#e23a3a', width=0.45)
                     + dot(x + dx - 0.5, y + dy, 0.25, '#ffe9a0') + dot(x + dx + 0.5, y + dy + 0.6, 0.25, '#ffe9a0')
                     + leaf(x + dx, y + dy - 1.3, 1, 0, '#4f9a35'))
        else:
            body += ''.join(dot(x + dx + ox, y + dy - 1 + oy, 0.6, '#fffaf0') for ox, oy in ((-0.6, 0), (0.6, 0), (0, -0.6), (0, 0.6)))
            body += dot(x + dx, y + dy - 1, 0.4, '#f2c230')
    return body


def sunflower(rng, x, y, ripe):
    height = 18 if ripe else 11
    body = line((x, y), (x + 0.6, y - height), '#4a8a30', 1.4)
    for i, side in enumerate((-1, 1, -1)):
        base = y - 3 - i * height / 4.5
        body += leaf(x + side * 2.6, base, 2.8, side * 20, LEAF if side < 0 else LEAF_DARK)
    hx, hy = x + 0.6, y - height
    if ripe:
        body += ''.join(leaf(hx + 2.6 * dx, hy + 2.6 * dy, 1.7, angle, '#ffd23c')
                        for dx, dy, angle in ((1, 0, 0), (-1, 0, 0), (0, 1, 90), (0, -1, 90),
                                              (0.7, 0.7, 45), (-0.7, -0.7, 45), (0.7, -0.7, -45), (-0.7, 0.7, -45)))
        body += oval(hx, hy, 2.2, 2.2, '#6d4526', 0.45) + dot(hx - 0.6, hy - 0.6, 0.5, '#a5774a')
    else:
        body += oval(hx, hy, 1.6, 1.9, '#7cc04a', 0.45) + leaf(hx, hy - 1.6, 1, 90, '#a8d860')
    return body


def cabbage(rng, x, y, ripe):
    size = 4.4 if ripe else 3
    body = ''.join(ellipse(x + dx * size, y - 1.6 + dy * size * 0.6, size * 0.75, size * 0.55, colour,
                           f'stroke="{OUTLINE}" stroke-width="0.4"')
                   for dx, dy, colour in ((-0.6, 0.1, '#5e9f3e'), (0.6, 0.1, '#4f8f35'), (0, 0.35, '#6cae46')))
    body += oval(x, y - 2.4 - size * 0.3, size * 0.62, size * 0.55, '#b8e07a', 0.45)
    body += path(f'M{x - size * 0.4:.2f} {y - 2.6 - size * 0.3:.2f}Q{x:.2f} {y - 1.8 - size * 0.2:.2f} {x + size * 0.4:.2f} {y - 2.8 - size * 0.3:.2f}',
                 'none', '#7fb04a', 0.45)
    return body


CROPS = {'strawberry': (strawberry, 'small'), 'sunflower': (sunflower, 'large'), 'cabbage': (cabbage, 'small')}
VIEWS = {'strawberry': '4 10 16 16', 'sunflower': '4 -2 17 17', 'cabbage': '5 11 14 14'}


def svg(name, size, view, body, defs=''):
    with open(os.path.join(UI, name + '.svg'), 'w', newline='\n') as file:
        file.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="{view}">'
                   + (f'<defs>{defs}</defs>' if defs else '') + body + '</svg>\n')


def item(name, body):
    svg('item_' + name, 24, '0 0 24 24', body)


def fruit_shape(x, y, r, base, dark, shine, stem=True):
    body = oval(x, y, r, r * 0.92, base, 1.1) + ellipse(x - r * 0.4, y - r * 0.35, r * 0.28, r * 0.4, shine)
    body += path(f'M{x + r * 0.2:.2f} {y + r * 0.2:.2f}Q{x + r * 0.7:.2f} {y + r * 0.1:.2f} {x + r * 0.6:.2f} {y - r * 0.4:.2f}', 'none', dark, 0.8)
    if stem:
        body += line((x, y - r * 0.85), (x + 0.8, y - r * 1.35), '#6d4526', 1.3) + leaf(x + 2.4, y - r * 1.15, 2.2, -20, '#58a63a')
    return body


def bottle(x, colour, label):
    return (path(f'M{x - 4} 21L{x - 4} 11Q{x - 4} 8.5 {x - 1.6} 8L{x - 1.6} 4L{x + 1.6} 4L{x + 1.6} 8Q{x + 4} 8.5 {x + 4} 11L{x + 4} 21Z', '#e8f4f8', width=1.1)
            + path(f'M{x - 3.4} 20.5L{x - 3.4} 12L{x + 3.4} 12L{x + 3.4} 20.5Z', colour, None)
            + polygon([(x - 1.8, 2.6), (x + 1.8, 2.6), (x + 1.8, 4.6), (x - 1.8, 4.6)], '#8a5330', OUTLINE, 0.7)
            + oval(x, 16, 2.4, 2.4, '#fbf1da', 0.6) + dot(x, 16, 1.3, label) + line((x - 2.6, 13), (x - 2.6, 19), '#ffffff', 0.8, 0.6))


def items():
    item('cornmeal', sack(12, 21, 1.25) + ''.join(dot(x, y, 1.1, '#ffd23c') for x, y in ((10, 15), (12.5, 13.5), (14, 16))))
    item('butter', path('M3 17Q12 22 21 17L19 15L5 15Z', '#cfd6de', width=1)
         + polygon([(6, 11), (15, 8), (19, 10), (10, 13)], '#fff2a0', OUTLINE, 1)
         + polygon([(6, 11), (10, 13), (10, 16), (6, 14)], '#f2d860', OUTLINE, 1)
         + polygon([(10, 13), (19, 10), (19, 13), (10, 16)], '#e8c440', OUTLINE, 1))
    item('pie', path('M2 14Q2 9 12 9Q22 9 22 14L20.5 18Q12 21 3.5 18Z', '#d9a058', width=1.1)
         + ellipse(12, 13.2, 8.6, 3.2, '#ee8420') + path('M3.4 13.6Q12 18 20.6 13.6', 'none', '#b5732e', 1.2)
         + ''.join(dot(x, y, 0.9, '#fff6e0') for x, y in ((9, 12.5), (12, 11.6), (15, 12.6))))
    item('cake', path('M4 12L4 19Q12 23 20 19L20 12Z', '#fbe0e8', width=1.1) + oval(12, 12, 8, 3.2, '#fff6f8', 1.1)
         + path('M4 15.5Q12 19.5 20 15.5', 'none', '#e86a8a', 1.4)
         + ''.join(fruit(x, y, 1.5, '#7c1c18', '#e23a3a', '#ffc2ae') for x, y in ((9, 11), (12, 10), (15, 11.4))))
    item('sweater', path('M8 4L5 5L1.5 12L4.5 13.5L6 11L6 20L18 20L18 11L19.5 13.5L22.5 12L19 5L16 4Q12 7 8 4Z', '#c4442f', width=1.1)
         + line((6, 15), (18, 15), '#fbf1da', 1.2) + line((6, 17.5), (18, 17.5), '#fbf1da', 0.8)
         + path('M8 4Q12 8 16 4', 'none', '#8f2c22', 1.2))
    item('oil', bottle(12, '#f2c230', '#ffd23c'))
    item('juice', path('M6 6L18 6L16.5 21L7.5 21Z', '#e8f4f8', width=1.1) + path('M6.7 10L17.3 10L16.1 20.3L7.9 20.3Z', '#f6b13a', None)
         + line((13, 2.5), (11, 15), '#e8483a', 1.4) + line((7.8, 11), (8.6, 19), '#ffffff', 0.8, 0.6)
         + fruit_shape(17.5, 6.5, 3, '#e8483a', '#9c2a20', '#ffb9a8', False))
    item('apple', fruit_shape(12, 13.5, 6.5, '#e8483a', '#9c2a20', '#ffb9a8'))
    item('orange', fruit_shape(12, 13.5, 6.5, '#f59a22', '#b8640e', '#ffd9a0')
         + ''.join(dot(x, y, 0.35, '#c97412') for x, y in ((10, 15), (14, 12), (15, 16), (9, 12))))
    item('cherry', path('M8 15Q10 6 15 3Q14 8 16 14', 'none', '#4f7a22', 1.1) + leaf(15.5, 4.5, 2.6, -30, '#58a63a')
         + fruit_shape(8, 16.5, 4, '#c0182f', '#7c0f1f', '#ff9fa8', False)
         + fruit_shape(16, 16, 4, '#d42038', '#7c0f1f', '#ff9fa8', False))
    item('jam', path('M6 9L18 9L18.5 20Q12 22.5 5.5 20Z', '#e8f4f8', width=1.1) + path('M6.4 11L17.6 11L18 19.6Q12 21.8 6 19.6Z', '#b0182f', None)
         + path('M4.5 9Q12 5 19.5 9L18.5 10.5Q12 8 5.5 10.5Z', '#e8e0c8', width=0.9)
         + ''.join(dot(x, 8, 0.9, '#e8483a') for x in (8, 12, 16)) + oval(12, 15.5, 3, 2.2, '#fbf1da', 0.6))
    item('soup', path('M2.5 11Q3 20 12 20Q21 20 21.5 11Z', '#f0dcb0', width=1.1) + oval(12, 11, 9.5, 3, '#d9402f', 1)
         + dot(9, 10.5, 0.9, '#5e9f3e') + dot(14, 11.2, 0.8, '#5e9f3e') + ellipse(11, 10.4, 2.6, 0.6, '#ff8a6a')
         + path('M9 7Q8 5 9.5 3.5M13.5 7Q12.5 5 14 3.5', 'none', '#eef1f4', 0.9))


def icons():
    star = 'M7 0.9L8.8 4.7L13 5.2L9.9 8.1L10.7 12.3L7 10.2L3.3 12.3L4.1 8.1L1 5.2L5.2 4.7Z'
    svg('icon_xp', 14, '0 0 14 14', path(star, 'url(#star)', width=0.9) + path('M5.3 5.4L7 2.6L7.6 5', 'none', '#fff6c0', 0.8),
        '<linearGradient id="star" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe86a"/><stop offset="1" stop-color="#f29c12"/></linearGradient>')
    svg('icon_gem', 14, '0 0 14 14', path('M3.5 1.8H10.5L13 5.4L7 12.8L1 5.4Z', 'url(#gem)', width=0.9)
        + path('M1 5.4H13M3.5 1.8L5 5.4L7 12.8L9 5.4L10.5 1.8', 'none', '#2a6f4a', 0.6) + path('M3.6 4.4L4.6 2.6', 'none', '#e6fff0', 0.9),
        '<linearGradient id="gem" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8af0b4"/><stop offset="1" stop-color="#1fa860"/></linearGradient>')
    svg('icon_orders', 14, '0 0 14 14', path('M2.5 2.2H11.5V13H2.5Z', '#f0dcb0', width=0.9)
        + path('M4.8 1H9.2V3.2H4.8Z', '#9a6a3e', width=0.8)
        + ''.join(line((4.5, y), (9.5, y), '#8a5330', 0.8) for y in (5.4, 7.6, 9.8))
        + path('M8.2 10.6L9.4 11.8L11.8 8.6', 'none', '#3f9a35', 1.1))
    svg('icon_fertilizer', 14, '0 0 14 14', path('M2.5 4L11.5 4L12.4 12.4Q12.5 13 11.8 13L2.2 13Q1.5 13 1.6 12.4Z', '#7a5a3a', width=0.9)
        + path('M2.5 4L3.6 1.6L10.4 1.6L11.5 4Z', '#9a7a52', width=0.8)
        + leaf(7, 8.6, 3, -40, '#7bd14a') + line((5.4, 10.6), (7.6, 8), '#3f8a30', 0.6))
    for name, (draw, _) in CROPS.items():
        svg('crop_' + name, 24, VIEWS[name], draw(random.Random(3), 12, 20, True))


def orchard(name, colours, fruit_colour, ripe):
    """A young tree on a mulch ring, smaller than the wild ones"""
    base, dark, shine = fruit_colour
    circles = [(24, 22, 10), (16, 30, 8.5), (32, 30, 8.5), (24, 34, 9.5)]
    leaves, defs = canopy(circles, *colours)
    body = ellipse(24, 60, 13, 4.6, '#6d4526') + ellipse(24, 59.6, 11, 3.6, '#8a5a34')
    body += trunk('#9a6638', '#6d4526', top=36) + line((32, 61), (31, 44), '#c8a070', 1.1) + leaves
    if ripe:
        rng = random.Random(len(name))
        for x, y in ((17, 28), (29, 21), (33, 33), (21, 37), (25, 29), (14, 34), (27, 40)):
            body += fruit(x + rng.uniform(-0.6, 0.6), y, 2.1, dark, base, shine)
    else:
        body += ''.join(dot(x, y, 0.8, '#fff6e0') for x, y in ((18, 27), (29, 22), (31, 33), (22, 36)))
    save('props', name + ('_ripe' if ripe else ''), 48, 66, body, defs)


def board():
    body = shadow(25, 60, 16, 5) + post(12, 60, 34, '#8a5a32') + post(36, 60, 34, '#8a5a32')
    body += polygon([(8, 30), (40, 30), (40, 50), (8, 50)], '#c8915a', OUTLINE, 0.9)
    body += polygon([(10, 32), (38, 32), (38, 48), (10, 48)], '#a8763f', None)
    for x, y, w, h, colour in ((12, 33.5, 9, 7, '#fbf1da'), (23, 34, 7, 9, '#fff2a0'), (31.5, 33, 6, 6, '#d8ecff'), (14, 41.5, 8, 5.5, '#fbe0e8'), (30, 40.5, 7, 6.5, '#fbf1da')):
        body += polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], colour, OUTLINE, 0.5)
        body += ''.join(line((x + 1.2, y + 2 + i * 1.6), (x + w - 1.2, y + 2 + i * 1.6), '#8a7a6a', 0.4) for i in range(int(h / 2.4)))
        body += dot(x + w / 2, y + 0.6, 0.7, '#e8483a')
    return body + path('M5 31L24 21L43 31L40 32L24 24L8 32Z', '#c4442f', width=0.8)


def sprinkler():
    body = shadow(24, 59, 10, 3.6) + ellipse(24, 57, 6, 2.6, '#7d776e', f'stroke="{OUTLINE}" stroke-width="0.7"')
    body += line((24, 57), (24, 38), OUTLINE, 3.4) + line((24, 57), (24, 38), '#9aa6b2', 2)
    body += line((22.6, 56), (22.6, 40), '#d8e0e8', 0.6)
    body += oval(24, 37, 3.2, 1.8, '#cfd6de', 0.7) + line((19, 36), (29, 36), OUTLINE, 2.2) + line((19, 36), (29, 36), '#e8c440', 1.2)
    for side in (-1, 1):
        body += (f'<path d="M{24 + side * 5} 35Q{24 + side * 13} 28 {24 + side * 19} 44" fill="none" stroke="#7fc4f4" '
                 f'stroke-width="1.1" stroke-dasharray="1.6 1.6" stroke-linecap="round"/>')
        body += ''.join(dot(24 + side * dx, y, 0.9, '#9fd2f4') for dx, y in ((10, 30.5), (15, 34), (18, 40), (19.5, 47)))
    return body


def kitchen():
    body = house('#f6e6c8', '#3f8a5a', height=21, rise=15, seed=29)
    body += door(1.25, 1.7, 15, 2.3, '#6f4022') + window(0.6, 8, 2.3) + window(2.05, 8, 2.3)
    sign = [iso(1.05, 2.32, 19), iso(1.9, 2.32, 19), iso(1.9, 2.32, 24), iso(1.05, 2.32, 24)]
    body += polygon(sign, '#fbf1da', OUTLINE, 0.6)
    x, y = iso(1.48, 2.32, 21.5)
    body += oval(x, y, 1.5, 1.5, '#e23a3a', 0.4)
    x, y = iso(2.75, 2.45)
    body += (oval(x, y - 2, 6, 3, '#4a4a52') + path(f'M{x - 6} {y - 2}L{x - 5} {y - 9}L{x + 5} {y - 9}L{x + 6} {y - 2}Z', '#5c5c66')
             + oval(x, y - 9, 5, 2.2, '#e8584a', 0.6) + line((x - 7, y + 1), (x - 4, y - 1), '#e8962a', 1.6)
             + line((x + 7, y + 1), (x + 4, y - 1), '#ffd23c', 1.6) + dot(x - 2, y - 13, 1.8, '#eef1f4', 0.8) + dot(x + 1, y - 17, 2.4, '#eef1f4', 0.6))
    for i, colour in enumerate(('#b0182f', '#f2c230', '#e8483a')):
        jx, jy = iso(0.35 + 0.02 * i, 2.75 - 0.3 * i)
        body += (path(f'M{jx - 2.6} {jy}L{jx - 2.6} {jy - 6}L{jx + 2.6} {jy - 6}L{jx + 2.6} {jy}Z', colour)
                 + oval(jx, jy - 6.4, 2.8, 1.1, '#e8e0c8', 0.5))
    x, y = iso(0.85, 1.3, 36)
    body += (polygon([(x - 4, y), (x + 4, y + 2), (x + 4, y - 12), (x - 4, y - 14)], '#a8a299', width=0.6)
             + oval(x, y - 13, 4.6, 2, '#7d776e') + dot(x + 4, y - 18, 2, '#eef1f4', 0.8))
    return body


def main():
    for name, (draw, layout) in CROPS.items():
        planted(name + '_growing', draw, layout, False)
        planted(name + '_ripe', draw, layout, True)
    for name, leaves, colour in (
            ('orchard_apple', ('#7fbf4a', '#35702c', '#b4e276'), ('#e8483a', '#7c1c18', '#ffb9a8')),
            ('orchard_cherry', ('#8acb5a', '#3a7a34', '#c2ea80'), ('#c0182f', '#5c0a16', '#ff9fa8')),
            ('orchard_orange', ('#5fa848', '#2a6028', '#a4d874'), ('#f59a22', '#8a4a08', '#ffd9a0'))):
        orchard(name, leaves, colour, False)
        orchard(name, leaves, colour, True)
    save('props', 'board', 48, 66, board())
    save('props', 'sprinkler', 48, 66, sprinkler())
    save('buildings', 'kitchen', 144, 120, kitchen())
    items()
    icons()
    print('built new crops, trees, buildings and icons')


if __name__ == '__main__':
    main()

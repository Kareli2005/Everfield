"""Smooth SVG samples of the world art, matching the interface: grass tile, farmhouse and trees."""
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTLINE = '#2a1a0e'
LEAF_OUTLINE = '#1d3a1c'


def save(category, name, width, height, body, defs=''):
    folder = os.path.join(ROOT, category, 'hd')
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name + '.svg'), 'w', newline='\n') as file:
        file.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
                   f'viewBox="0 0 {width} {height}">' + (f'<defs>{defs}</defs>' if defs else '') + body + '</svg>\n')


def gradient(name, top, bottom, x2=0, y2=1):
    return (f'<linearGradient id="{name}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>')


def polygon(points, fill, stroke=OUTLINE, width=0.9, extra=''):
    text = ' '.join(f'{x:.2f},{y:.2f}' for x, y in points)
    edge = f'stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"' if stroke else ''
    return f'<polygon points="{text}" fill="{fill}" {edge} {extra}/>'


def line(a, b, colour, width, opacity=1.0):
    return (f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" stroke="{colour}" '
            f'stroke-width="{width}" stroke-linecap="round" stroke-opacity="{opacity}"/>')


def ellipse(x, y, rx, ry, fill, extra=''):
    return f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="{fill}" {extra}/>'


def grass():
    rng = random.Random(4)
    # The top face is slightly oversized so smoothed edges leave no seams between tiles
    body = (polygon([(0, 12), (24, 24), (24, 30), (0, 18)], '#6d4a2b', None)
            + polygon([(24, 24), (48, 12), (48, 18), (24, 30)], '#573a21', None)
            + polygon([(-0.8, 12), (24, -0.4), (48.8, 12), (24, 24.4)], '#63a843', None))
    for _ in range(7):
        x, y = rng.uniform(12, 36), rng.uniform(7, 17)
        body += ellipse(x, y, rng.uniform(3, 6), rng.uniform(1.5, 2.6),
                        rng.choice(('#6cb14a', '#5ca03e')), 'fill-opacity="0.55"')
    for _ in range(5):
        x, y = rng.uniform(13, 35), rng.uniform(8, 17)
        shade = rng.choice(('#7fc254', '#4c8c35'))
        body += line((x - 1.2, y - 1.4), (x, y), shade, 0.6) + line((x + 1.2, y - 1.6), (x, y), shade, 0.6)
    save('terrain', 'grass', 48, 30, body)


# Point on the 3x3 footprint: u runs down-right, v down-left, z up
def iso(u, v, z=0.0):
    return (72 + (u - v) * 24, 33 + (u + v) * 12 - z)


def farmhouse():
    left, right, back, front = 0.4, 2.6, 0.6, 2.4
    middle = (back + front) / 2
    wall, rise, over = 28, 21, 0.22
    eave = wall - 3

    def side(u0, u1, z0, z1, fill, stroke=OUTLINE, width=0.7, at=front):
        return polygon([iso(u0, at, z0), iso(u1, at, z0), iso(u1, at, z1), iso(u0, at, z1)], fill, stroke, width)

    def end(v0, v1, z0, z1, fill, stroke=OUTLINE, width=0.7):
        return polygon([iso(right, v0, z0), iso(right, v1, z0), iso(right, v1, z1), iso(right, v0, z1)],
                       fill, stroke, width)

    def window_front(u, z):
        return (side(u - 0.05, u + 0.37, z - 1, z + 10, '#fbf1da') + side(u, u + 0.32, z, z + 9, 'url(#glass)')
                + line(iso(u + 0.16, front, z), iso(u + 0.16, front, z + 9), '#fbf1da', 0.8)
                + line(iso(u, front, z + 4.5), iso(u + 0.32, front, z + 4.5), '#fbf1da', 0.8))

    def window_end(v, z):
        return (end(v - 0.05, v + 0.37, z - 1, z + 10, '#e8dcc0') + end(v, v + 0.32, z, z + 9, 'url(#glass)')
                + line(iso(right, v + 0.16, z), iso(right, v + 0.16, z + 9), '#e8dcc0', 0.8))

    body = polygon([iso(left - 0.15, back), iso(right + 0.2, back - 0.1), iso(right + 0.2, front + 0.25),
                    iso(left - 0.15, front + 0.25)], '#1d3a1c', None, extra='fill-opacity="0.28"')
    ridge_a, ridge_b = iso(left - over, middle, wall + rise), iso(right + over, middle, wall + rise)
    back_slope = [iso(left - over, back - over, eave), iso(right + over, back - over, eave), ridge_b, ridge_a]
    body += polygon(back_slope, '#9c3327')

    body += side(left, right, 0, wall, 'url(#front)', width=0.9)
    body += polygon([iso(right, front), iso(right, back), iso(right, back, wall), iso(right, middle, wall + rise),
                     iso(right, front, wall)], 'url(#end)')
    body += side(left, right, 0, 4, '#a9a39a') + end(front, back, 0, 4, '#8b857d')
    for z in (9, 14, 19, 24):
        body += line(iso(left, front, z), iso(right, front, z), '#c9a46f', 0.45, 0.7)
        body += line(iso(right, front, z), iso(right, back, z), '#a8845a', 0.45, 0.7)

    body += side(1.3, 1.78, 0, 18, '#fbf1da') + side(1.36, 1.72, 0, 16, '#8a5330')
    body += ellipse(*iso(1.65, front, 8), 0.9, 0.9, '#ffd75a')
    body += window_front(0.65, 9) + window_front(2.02, 9)
    body += window_end(2.0, 10) + window_end(1.1, 10) + window_end(1.55, 30)

    front_slope = [iso(left - over, front + over, eave), iso(right + over, front + over, eave), ridge_b, ridge_a]
    body += polygon(front_slope, 'url(#roof)')
    for step in (0.22, 0.42, 0.62, 0.82):
        v = front + over + (middle - front - over) * step
        z = eave + (wall + rise - eave) * step
        body += line(iso(left - over, v, z), iso(right + over, v, z), '#a8352a', 0.8, 0.75)
    body += polygon([iso(right + over, front + over, eave), ridge_b, ridge_b[:1] + (ridge_b[1] + 3.2,),
                     iso(right + over, front + over, eave - 2.6)], '#fbf1da', width=0.7)
    body += polygon([ridge_b, iso(right + over, back - over, eave), iso(right + over, back - over, eave - 2.6),
                     ridge_b[:1] + (ridge_b[1] + 3.2,)], '#e8dcc0', width=0.7)
    body += line(ridge_a, ridge_b, OUTLINE, 3) + line(ridge_a, ridge_b, '#e8705a', 1.6)

    x, y = iso(1.05, middle - 0.25, wall + rise - 6)
    body += (polygon([(x - 5, y - 2), (x, y + 0.5), (x, y - 12), (x - 5, y - 14.5)], '#b9b2a8')
             + polygon([(x, y + 0.5), (x + 5, y - 2), (x + 5, y - 14.5), (x, y - 12)], '#928b82')
             + polygon([(x - 6, y - 14.5), (x, y - 17.5), (x + 6, y - 14.5), (x, y - 11.5)], '#6f6961'))

    for u, v in ((0.5, 2.75), (0.9, 2.78), (2.25, 2.76), (2.82, 1.7)):
        bx, by = iso(u, v, 2)
        body += (ellipse(bx, by, 4.6, 3.6, 'url(#bush)', f'stroke="{LEAF_OUTLINE}" stroke-width="0.7"')
                 + ellipse(bx - 1.4, by - 1, 0.8, 0.8, '#ffe27a') + ellipse(bx + 1.6, by + 0.4, 0.8, 0.8, '#ff9db0'))

    save('buildings', 'farmhouse', 144, 105, body,
         gradient('front', '#f3d9a4', '#d9b57c') + gradient('end', '#d6b27c', '#b68f5e')
         + gradient('roof', '#ea6a50', '#b83b2c') + gradient('glass', '#bfe8ff', '#5a9fd0', 1, 1)
         + gradient('bush', '#7cc04a', '#3f7a30'))


def shadow():
    return ellipse(24, 62, 14, 3.6, '#1d3a1c', 'fill-opacity="0.3"')


def trunk(light, dark, top=38):
    return (f'<path d="M21 63Q22.5 58 22 {top}L26 {top}Q25.5 58 27 63Q24 64.5 21 63Z" fill="{light}" '
            f'stroke="{OUTLINE}" stroke-width="0.9" stroke-linejoin="round"/>'
            f'<path d="M24.6 {top}Q24.4 58 26.4 62.6" fill="none" stroke="{dark}" stroke-width="1.6"/>')


def canopy(circles, top, bottom, shine):
    """Overlapping circles outlined as one shape"""
    body = ''.join(f'<circle cx="{x}" cy="{y}" r="{r + 0.9}" fill="{LEAF_OUTLINE}"/>' for x, y, r in circles)
    body += ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#leaf)"/>' for x, y, r in circles)
    body += ''.join(f'<path d="M{x - r * 0.62:.1f} {y - r * 0.2:.1f}Q{x - r * 0.4:.1f} {y - r * 0.7:.1f} '
                    f'{x + r * 0.15:.1f} {y - r * 0.68:.1f}" fill="none" stroke="{shine}" stroke-width="1.3" '
                    'stroke-linecap="round"/>' for x, y, r in circles)
    defs = ('<linearGradient id="leaf" gradientUnits="userSpaceOnUse" x1="0" y1="6" x2="0" y2="48">'
            f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>')
    return body, defs


def broadleaf(name, circles, colours, bark=('#9a6638', '#6d4526'), fruit=()):
    leaves, defs = canopy(circles, *colours)
    body = shadow() + trunk(*bark) + leaves
    body += ''.join(f'<circle cx="{x}" cy="{y}" r="2.1" fill="#e8483a" stroke="{OUTLINE}" stroke-width="0.6"/>'
                    f'<circle cx="{x - 0.6}" cy="{y - 0.7}" r="0.6" fill="#ffb9a8"/>' for x, y in fruit)
    save('props', name, 48, 66, body, defs)
    return body, defs


def birch():
    leaves, defs = canopy([(24, 16, 10), (17, 27, 9), (31, 26, 9), (24, 35, 9.5)], '#c3e46a', '#6fa43a', '#e4f7a0')
    marks = ''.join(line((x, y), (x + 2, y + 0.4), '#3a332c', 0.9) for x, y in ((22, 49), (23.6, 54), (21.8, 59)))
    save('props', 'tree_birch', 48, 66, shadow() + trunk('#f1eee6', '#c9c4b8') + marks + leaves, defs)


def pine():
    body = shadow() + trunk('#8a5a32', '#5f3c20', top=50)
    for apex, base, half in ((24, 55, 17), (14, 43, 14.5), (5, 31, 11.5)):
        body += (f'<path d="M24 {apex}Q{24 + half * 0.45} {base - 9} {24 + half} {base - 2}'
                 f'Q24 {base + 5} {24 - half} {base - 2}Q{24 - half * 0.45} {base - 9} 24 {apex}Z" '
                 f'fill="url(#needle)" stroke="{LEAF_OUTLINE}" stroke-width="1" stroke-linejoin="round"/>'
                 + line((24 - half * 0.12, apex + 6), (24 - half * 0.5, base - 6), '#7fbf5a', 1.2))
    save('props', 'tree_pine', 48, 66, body, gradient('needle', '#4f9a45', '#24592c'))


def main():
    grass()
    farmhouse()
    oak = [(24, 17, 11.5), (14, 27, 10), (34, 27, 10), (24, 33, 11.5), (24, 26, 12)]
    broadleaf('tree_oak', oak, ('#8fcb4e', '#3f7d2e', '#c2ea80'))
    broadleaf('tree_apple', oak, ('#7fbf4a', '#35702c', '#b4e276'),
              fruit=((16, 24), (28, 18), (33, 31), (22, 35), (25, 27)))
    birch()
    pine()
    print('built 6 world samples')


if __name__ == '__main__':
    main()

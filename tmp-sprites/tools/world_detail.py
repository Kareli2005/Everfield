"""Detailed SVG samples of the world art: grass variants, timber farmhouse and leafy trees."""
import math
import os
import random

from world_hd import OUTLINE, ROOT, ellipse, gradient, iso, line, polygon

LEFT, RIGHT, BACK, FRONT = 0.4, 2.6, 0.6, 2.4
MIDDLE = (BACK + FRONT) / 2
WALL, RISE, OVER = 28, 21, 0.24
EAVE = WALL - 3
BEAM = '#6b4226'


def save(category, name, width, height, body, defs=''):
    folder = os.path.join(ROOT, category, 'detail')
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name + '.svg'), 'w', newline='\n') as file:
        file.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
                   f'viewBox="0 0 {width} {height}">' + (f'<defs>{defs}</defs>' if defs else '') + body + '</svg>\n')


def mix(first, second, amount):
    a = [int(first[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(second[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x + (y - x) * amount):02x}' for x, y in zip(a, b))


def dot(x, y, radius, fill, opacity=1.0):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius:.2f}" fill="{fill}" fill-opacity="{opacity}"/>'


def leaf(x, y, length, angle, fill):
    return (f'<path d="M{-length:.2f} 0Q0 {-length * 0.75:.2f} {length:.2f} 0Q0 {length * 0.75:.2f} {-length:.2f} 0Z" '
            f'fill="{fill}" transform="translate({x:.2f} {y:.2f}) rotate({angle:.0f})"/>')


def inside_diamond(rng, margin):
    while True:
        x, y = rng.uniform(0, 48), rng.uniform(0, 24)
        if abs(x - 24) / (24 - margin * 2) + abs(y - 12) / (12 - margin) <= 1:
            return x, y


def grass(variant):
    rng = random.Random(20 + variant)
    # No side walls: the grass meets the beach flat
    body = polygon([(-0.8, 12), (24, -0.4), (48.8, 12), (24, 24.4)], '#5e9f3e', None)
    for _ in range(14):
        x, y = inside_diamond(rng, 3)
        body += ellipse(x, y, rng.uniform(2, 5), rng.uniform(1, 2.4),
                        rng.choice(('#6fb046', '#549237', '#68a840')), 'fill-opacity="0.45"')
    for _ in range(46):
        x, y = inside_diamond(rng, 1.5)
        shade = rng.choice(('#7dbd4d', '#8ccb58', '#4a8531', '#427a2d', '#6aab43'))
        body += line((x, y), (x + rng.uniform(-0.9, 0.9), y - rng.uniform(0.9, 2.2)), shade, 0.42)
    for _ in range((0, 3, 1, 5)[variant]):
        x, y = inside_diamond(rng, 4)
        petal = rng.choice(('#fff6e0', '#ffe05c', '#f6a6c8'))
        body += ''.join(dot(x + dx, y + dy, 0.55, petal) for dx, dy in ((-0.6, 0), (0.6, 0), (0, -0.5), (0, 0.5)))
        body += dot(x, y, 0.4, '#e8962a')
    if variant == 2:
        x, y = inside_diamond(rng, 5)
        body += ellipse(x, y, 1.8, 1.2, '#a8a49a') + ellipse(x - 0.4, y - 0.4, 0.9, 0.5, '#d2cec2')
    save('terrain', f'grass_{variant}', 48, 30, body)


def front_quad(u0, u1, z0, z1, fill, stroke=OUTLINE, width=0.5):
    return polygon([iso(u0, FRONT, z0), iso(u1, FRONT, z0), iso(u1, FRONT, z1), iso(u0, FRONT, z1)], fill, stroke, width)


def end_quad(v0, v1, z0, z1, fill, stroke=OUTLINE, width=0.5):
    return polygon([iso(RIGHT, v0, z0), iso(RIGHT, v1, z0), iso(RIGHT, v1, z1), iso(RIGHT, v0, z1)], fill, stroke, width)


def stonework(rng, face, start, stop):
    body = ''
    for row, (low, high) in enumerate(((0, 3.4), (3.4, 6.8))):
        at = start
        while at < stop - 0.02:
            step = min(rng.uniform(0.16, 0.3) * (0.6 if row and at == start else 1), stop - at)
            shade = mix('#8f8a83', '#c4bfb4', rng.random())
            body += face(at, at + step, low, high, shade if face is front_quad else mix(shade, '#4a443d', 0.22), width=0.4)
            at += step
    return body


def planter(u, z):
    rng = random.Random(int(u * 100))
    body = front_quad(u - 0.08, u + 0.42, z - 4, z - 1, '#8a5330')
    for i in range(9):
        x, y = iso(u - 0.04 + i * 0.052, FRONT, z - 0.4 + rng.uniform(-0.4, 0.8))
        body += dot(x, y, 1.1, '#4f8f35') + dot(x, y - 0.7, 0.65, rng.choice(('#ff6f6f', '#ffe05c', '#ff9fd0')))
    return body


def window_front(u, z):
    return (front_quad(u - 0.17, u - 0.06, z - 0.5, z + 10.5, '#3f7f6a')
            + front_quad(u + 0.4, u + 0.51, z - 0.5, z + 10.5, '#3f7f6a')
            + front_quad(u - 0.05, u + 0.39, z - 1, z + 11, '#fbf1da')
            + front_quad(u, u + 0.34, z, z + 10, 'url(#glass)', width=0.4)
            + line(iso(u + 0.17, FRONT, z), iso(u + 0.17, FRONT, z + 10), '#fbf1da', 0.7)
            + line(iso(u, FRONT, z + 5), iso(u + 0.34, FRONT, z + 5), '#fbf1da', 0.7)
            + line(iso(u + 0.03, FRONT, z + 6), iso(u + 0.11, FRONT, z + 9), '#ffffff', 0.6, 0.8)
            + planter(u, z))


def window_end(v, z, height=10):
    return (end_quad(v - 0.05, v + 0.37, z - 1, z + height + 1, '#e8dcc0')
            + end_quad(v, v + 0.32, z, z + height, 'url(#glass)', width=0.4)
            + line(iso(RIGHT, v + 0.16, z), iso(RIGHT, v + 0.16, z + height), '#e8dcc0', 0.7)
            + line(iso(RIGHT, v, z + height / 2), iso(RIGHT, v + 0.32, z + height / 2), '#e8dcc0', 0.7)
            + end_quad(v - 0.09, v + 0.41, z - 2.4, z - 1, '#b9946a'))


def shingles(rng):
    """Rows of overlapping tiles on the front slope, laid from the eave up to the ridge"""
    def at(u, step):
        v = FRONT + OVER + (MIDDLE - FRONT - OVER) * step
        return iso(u, v, EAVE + (WALL + RISE - EAVE) * step)

    start, stop = LEFT - OVER, RIGHT + OVER
    rows, size = 9, 0.19
    body = polygon([at(start, 0), at(stop, 0), at(stop, 1), at(start, 1)], '#a93a2c')
    for row in range(rows):
        low, high = row / rows, min((row + 1.25) / rows, 1)
        u = start - (size / 2 if row % 2 else 0)
        while u < stop - 0.01:
            a, b = max(u, start), min(u + size, stop)
            shade = mix(mix('#c4442f', '#ee7a55', row / rows), '#8f2c22', rng.random() * 0.35)
            body += polygon([at(a, low + 0.03), at((a + b) / 2, low - 0.012), at(b, low + 0.03), at(b, high), at(a, high)],
                            shade, '#6e2019', 0.35)
            u += size
    return body


def farmhouse():
    rng = random.Random(11)
    ridge_a, ridge_b = iso(LEFT - OVER, MIDDLE, WALL + RISE), iso(RIGHT + OVER, MIDDLE, WALL + RISE)
    body = polygon([iso(LEFT - 0.2, BACK), iso(RIGHT + 0.25, BACK - 0.1), iso(RIGHT + 0.25, FRONT + 0.3),
                    iso(LEFT - 0.2, FRONT + 0.3)], '#1d3a1c', None, extra='fill-opacity="0.28"')
    body += polygon([iso(LEFT - OVER, BACK - OVER, EAVE), iso(RIGHT + OVER, BACK - OVER, EAVE), ridge_b, ridge_a],
                    '#8a2c22')
    body += front_quad(LEFT, RIGHT, 0, WALL, 'url(#front)', width=0.8)
    body += polygon([iso(RIGHT, FRONT), iso(RIGHT, BACK), iso(RIGHT, BACK, WALL), iso(RIGHT, MIDDLE, WALL + RISE),
                     iso(RIGHT, FRONT, WALL)], 'url(#end)')

    for _ in range(90):
        x, y = iso(rng.uniform(LEFT, RIGHT), FRONT, rng.uniform(7, WALL - 2))
        body += dot(x, y, rng.uniform(0.25, 0.6), rng.choice(('#d8b983', '#fbe8bc')), 0.8)
    for u in (LEFT, 1.15, 1.92, RIGHT - 0.08):
        body += front_quad(u, u + 0.08, 6.8, WALL, BEAM, width=0.35)
    for v in (FRONT, MIDDLE + 0.04, BACK + 0.08):
        body += end_quad(v, v - 0.08, 6.8, WALL, mix(BEAM, '#000000', 0.15), width=0.35)
    body += front_quad(LEFT, RIGHT, WALL - 3, WALL - 1, BEAM, width=0.35)
    body += end_quad(FRONT, BACK, WALL - 2, WALL + 0.5, mix(BEAM, '#000000', 0.15), width=0.35)
    for a, b in (((2.0, 7), (2.5, 24)), ((0.48, 24), (1.13, 7))):
        body += line(iso(a[0], FRONT, a[1]), iso(b[0], FRONT, b[1]), BEAM, 1.5, 0.9)

    body += stonework(rng, front_quad, LEFT, RIGHT) + stonework(rng, end_quad, BACK, FRONT)

    body += front_quad(1.27, 1.81, 0, 20, '#fbf1da') + front_quad(1.33, 1.75, 0, 18, 'url(#door)')
    for u in (1.43, 1.54, 1.65):
        body += line(iso(u, FRONT, 0.5), iso(u, FRONT, 17.5), '#5a3319', 0.45)
    body += front_quad(1.45, 1.63, 11, 15, 'url(#glass)', width=0.4)
    body += dot(*iso(1.68, FRONT, 8), 0.8, '#ffd75a')
    body += front_quad(1.22, 1.86, -1.5, 1, '#b8b2a7')
    body += window_front(0.65, 10) + window_front(2.08, 10)
    body += window_end(2.02, 11) + window_end(1.0, 11) + window_end(1.38, 31, 7)

    awning = [iso(1.18, FRONT, 24), iso(1.9, FRONT, 24), iso(1.9, FRONT + 0.34, 19.5), iso(1.18, FRONT + 0.34, 19.5)]
    body += polygon(awning, '#c4442f', width=0.6)
    for u in (1.3, 1.42, 1.54, 1.66, 1.78):
        body += line(iso(u, FRONT, 24), iso(u, FRONT + 0.34, 19.5), '#8f2c22', 0.5)

    body += shingles(rng)
    body += polygon([iso(RIGHT + OVER, FRONT + OVER, EAVE), ridge_b, (ridge_b[0], ridge_b[1] + 3.4),
                     iso(RIGHT + OVER, FRONT + OVER, EAVE - 2.8)], '#fbf1da', width=0.6)
    body += polygon([ridge_b, iso(RIGHT + OVER, BACK - OVER, EAVE), iso(RIGHT + OVER, BACK - OVER, EAVE - 2.8),
                     (ridge_b[0], ridge_b[1] + 3.4)], '#e0d2b4', width=0.6)
    body += line(ridge_a, ridge_b, OUTLINE, 3.4) + line(ridge_a, ridge_b, '#7a2a20', 2)
    for i in range(1, 14):
        u = LEFT - OVER + (RIGHT - LEFT + OVER * 2) * i / 14
        x, y = iso(u, MIDDLE, WALL + RISE)
        body += line((x - 0.7, y - 0.9), (x + 0.5, y + 0.9), '#d9684c', 0.7)

    x, y = iso(1.0, MIDDLE - 0.2, WALL + RISE - 7)
    body += (polygon([(x - 5, y - 2), (x, y + 0.5), (x, y - 12), (x - 5, y - 14.5)], '#b4563c', width=0.6)
             + polygon([(x, y + 0.5), (x + 5, y - 2), (x + 5, y - 14.5), (x, y - 12)], '#8d3f2c', width=0.6))
    for row in range(1, 5):
        h = row * 2.5
        body += line((x - 5, y - 2 - h), (x, y + 0.5 - h), '#e3b8a0', 0.35) + line((x, y + 0.5 - h), (x + 5, y - 2 - h), '#c99a83', 0.35)
    body += polygon([(x - 6, y - 14.5), (x, y - 17.5), (x + 6, y - 14.5), (x, y - 11.5)], '#8f8a83', width=0.6)
    body += ellipse(x, y - 14.6, 2.6, 1.2, '#2a221c')
    for dx, dy, r in ((8, -12, 1.8), (12.5, -13, 2.4), (18, -13.5, 1.8)):
        body += dot(x + dx, y + dy, r, '#eef1f4', 0.75) + dot(x + dx - 0.6, y + dy - 0.6, r * 0.6, '#ffffff', 0.85)

    for u, v in ((0.3, 2.72), (0.62, 2.8), (0.95, 2.76), (2.2, 2.78), (2.52, 2.72), (2.86, 2.2), (2.84, 1.15)):
        bx, by = iso(u, v, 2)
        body += ellipse(bx, by + 0.6, 4.4, 3.2, '#234a1e')
        for _ in range(34):
            dx, dy = rng.uniform(-3.8, 3.8), rng.uniform(-2.8, 2.4)
            body += leaf(bx + dx, by + dy, 1.2, rng.uniform(0, 180), mix('#8ecf55', '#33692a', (dy + 2.8) / 5.2))
        for _ in range(3):
            body += dot(bx + rng.uniform(-3, 3), by + rng.uniform(-2.4, 0.6), 0.7, rng.choice(('#ffe05c', '#ff9fd0', '#fff6e0')))

    for i in range(4):
        x, y = iso(1.54, FRONT + 0.2 + i * 0.17)
        body += ellipse(x + (i % 2) * 1.5 - 0.7, y + 1, 4 - i * 0.3, 1.9, '#bdb7a9', f'stroke="{OUTLINE}" stroke-width="0.35"')

    save('buildings', 'farmhouse', 144, 105, body,
         gradient('front', '#f8e4b4', '#e2bf86') + gradient('end', '#d9b581', '#b28b5b')
         + gradient('door', '#9c6236', '#6f4022') + gradient('glass', '#d4f1ff', '#4a8cc4', 1, 1))


def ground_shadow(rng, width=15):
    body = ellipse(24, 62, width, 3.8, '#17301a', 'fill-opacity="0.3"')
    for _ in range(26):
        x = 24 + rng.uniform(-9, 9)
        y = 63 + rng.uniform(-1.4, 1.6)
        body += line((x, y), (x + rng.uniform(-0.8, 0.8), y - rng.uniform(1.4, 3)), rng.choice(('#4c8c35', '#6aab43')), 0.5)
    return body


def bark(rng, light, dark, top=36, mark=None):
    body = (f'<path d="M18.5 63.5Q22 61 22 54L21.8 {top}L26.2 {top}L26 54Q26 61 29.5 63.5Q24 64.8 18.5 63.5Z" '
            f'fill="{light}" stroke="{OUTLINE}" stroke-width="0.8" stroke-linejoin="round"/>'
            f'<path d="M24.8 {top}L25 54Q25 60 28 63" fill="none" stroke="{dark}" stroke-width="1.7"/>')
    body += (line((23, 47), (16.5, 38), light, 1.8) + line((25, 44), (31.5, 36), dark, 1.8))
    for _ in range(18):
        x, y = rng.uniform(22.2, 25.6), rng.uniform(top + 2, 60)
        if mark:
            body += line((x - 0.4, y), (x + rng.uniform(0.6, 2), y + 0.3), mark, 0.55)
        else:
            body += line((x, y), (x + rng.uniform(-0.3, 0.3), y + rng.uniform(1.5, 4)), dark, 0.45)
    return body


def foliage(rng, clumps, colours, per_clump=75):
    """Leaf clumps painted back to front, each lit from the upper left"""
    deep, base, light, shine = colours
    body = ''.join(dot(x, y, r + 0.9, mix(deep, '#000000', 0.35)) for x, y, r in clumps)
    for x, y, r in sorted(clumps, key=lambda clump: clump[1]):
        body += dot(x, y, r, deep)
        for _ in range(int(per_clump * (r / 10) ** 2)):
            angle, distance = rng.uniform(0, math.tau), math.sqrt(rng.random()) * r
            dx, dy = math.cos(angle) * distance, math.sin(angle) * distance
            lit = (-dx - dy * 1.4) / (r * 1.7) + rng.uniform(-0.25, 0.25)
            fill = mix(base, light, min(lit * 1.5, 1)) if lit > 0 else mix(base, deep, min(-lit * 1.3, 1))
            if lit > 0.5 and rng.random() < 0.5:
                fill = shine
            body += leaf(x + dx, y + dy, rng.uniform(1.1, 1.9), rng.uniform(-70, 70), fill)
    return body


def broadleaf(name, seed, clumps, colours, fruit=0, trunk=('#9a6a3e', '#5f3b20'), mark=None):
    rng = random.Random(seed)
    body = ground_shadow(rng) + bark(rng, *trunk, mark=mark) + foliage(rng, clumps, colours)
    placed = []
    while len(placed) < fruit:
        x, y = rng.uniform(11, 37), rng.uniform(11, 39)
        if all(math.hypot(x - a, y - b) > 6 for a, b in placed):
            placed.append((x, y))
            body += (line((x, y - 1.6), (x + 0.6, y - 3), '#5f3b20', 0.5) + dot(x, y, 2.1, '#7c1c18')
                     + dot(x - 0.15, y - 0.2, 1.75, '#e23f31') + dot(x - 0.7, y - 0.8, 0.6, '#ffc2ae'))
    save('props', name, 48, 66, body)


def pine():
    rng = random.Random(31)
    body = ground_shadow(rng, 13) + bark(rng, '#8a5a34', '#52321b', top=46)
    for apex, base, half in ((28, 56, 18), (19, 47, 16), (11, 37, 13.5), (2, 27, 10)):
        body += (f'<path d="M24 {apex}L{24 + half} {base - 2}Q24 {base + 3} {24 - half} {base - 2}Z" '
                 f'fill="#215538" stroke="#0d2418" stroke-width="0.9" stroke-linejoin="round"/>')
        for _ in range(int(half * 13)):
            depth = math.sqrt(rng.random())
            y = apex + (base - apex) * depth
            side = rng.uniform(-1, 1)
            x = 24 + side * half * depth
            fill = mix('#4f9f52', '#b0e078', rng.random() * 0.6) if side < -0.15 else mix('#3a8146', '#215538', rng.random())
            body += line((x, y), (x + side * 2.4, y + rng.uniform(1.2, 2.8)), fill, 0.75)
    save('props', 'tree_pine', 48, 66, body)


def main():
    for variant in range(4):
        grass(variant)
    farmhouse()
    oak = [(24, 16, 11), (14, 24, 9.5), (34, 23, 9.5), (17, 33, 9), (31, 33, 9.5), (24, 27, 11)]
    broadleaf('tree_oak', 1, oak, ('#3f7a2e', '#62a63a', '#98cf4c', '#d2ee74'))
    broadleaf('tree_apple', 2, oak, ('#386f35', '#559a42', '#88c04e', '#c0e473'), fruit=9)
    broadleaf('tree_birch', 3, [(24, 13, 9), (18, 23, 8.5), (30, 22, 8.5), (23, 31, 9), (31, 33, 6.5), (16, 35, 5.5)],
              ('#628f32', '#94c240', '#c6e65c', '#eefa98'), trunk=('#f2efe8', '#bdb8ac'), mark='#37302a')
    pine()
    print('built 9 detailed samples')


if __name__ == '__main__':
    main()

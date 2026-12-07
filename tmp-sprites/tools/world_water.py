"""Detailed beach and sea tiles: two sand variants, and animated shoreline and open water."""
import math
import os
import random

from world_detail import dot, inside_diamond, save
from world_hd import ROOT, ellipse, line, polygon

FRAMES = 6
SAND = '#ecd391'
SEA = '#2f7fbf'
# The top face, slightly oversized so smoothed edges leave no seams
FACE = [(-0.8, 12), (24, -0.4), (48.8, 12), (24, 24.4)]


# Point on the tile: u runs down-right (towards the water on the shoreline), v down-left
def at(u, v):
    return (24 + (u - v) * 24, (u + v) * 12)


def sand_grain(rng, count):
    body = ''
    for _ in range(count):
        x, y = inside_diamond(rng, 1)
        body += dot(x, y, rng.uniform(0.2, 0.5), rng.choice(('#f8e6b0', '#d9b876', '#fff1c8', '#cfa968')), 0.9)
    return body


def sand(variant):
    rng = random.Random(40 + variant)
    body = polygon(FACE, SAND, None)
    for _ in range(9):
        x, y = inside_diamond(rng, 4)
        body += ellipse(x, y, rng.uniform(2, 5), rng.uniform(0.8, 1.8),
                        rng.choice(('#f4dfa2', '#e3c682')), 'fill-opacity="0.6"')
    body += sand_grain(rng, 55)
    if variant:
        x, y = inside_diamond(rng, 6)
        body += (f'<path d="M{x - 2:.1f} {y:.1f}Q{x:.1f} {y - 3:.1f} {x + 2:.1f} {y:.1f}Z" fill="#fbe2d2" '
                 'stroke="#b9805f" stroke-width="0.45"/>')
        body += line((x, y - 1.6), (x - 0.9, y - 0.1), '#c9906f', 0.35) + line((x, y - 1.6), (x + 0.9, y - 0.1), '#c9906f', 0.35)
        x, y = inside_diamond(rng, 5)
        body += ellipse(x, y, 1.4, 0.9, '#a89c86') + ellipse(x - 0.3, y - 0.3, 0.7, 0.4, '#d6cdb8')
    save('terrain', f'sand_{variant}', 48, 30, body)


def ripple(x, y, length, colour, width, opacity):
    return (f'<path d="M{x - length:.2f} {y:.2f}Q{x - length / 2:.2f} {y - 1.3:.2f} {x:.2f} {y:.2f}'
            f'Q{x + length / 2:.2f} {y + 1.3:.2f} {x + length:.2f} {y:.2f}" fill="none" stroke="{colour}" '
            f'stroke-width="{width}" stroke-linecap="round" stroke-opacity="{opacity}"/>')


def waves(frame):
    """Marks repeated on the neighbouring tiles' positions, so the water has no seams"""
    rng = random.Random(9)
    phase = math.tau * frame / FRAMES
    body = ''
    for index in range(11):
        u, v = rng.random(), rng.random()
        length, colour = rng.uniform(2, 4.5), rng.choice(('#5aa9dc', '#4a98d2', '#8fd0ef', '#246aa6'))
        drift = math.sin(phase + index) * 1.6
        glow = 0.45 + 0.45 * math.sin(phase + index * 2.1)
        for du in (-1, 0, 1):
            for dv in (-1, 0, 1):
                x, y = at(u + du, v + dv)
                body += ripple(x + drift, y, length, colour, 0.8, round(0.35 + glow * 0.6, 2))
                if index < 3:
                    body += dot(x + drift + 1, y - 1.6, 0.45, '#eafaff', round(max(glow - 0.2, 0), 2))
    return body


def save_frame(name, frame, body):
    folder = os.path.join(ROOT, 'terrain', 'detail', 'frames')
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, f'{name}_{frame}.svg'), 'w', newline='\n') as file:
        file.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="48" height="30" viewBox="0 0 48 30">{body}</svg>\n')


def edge(frame, reach):
    """The waterline across the tile; it repeats from tile to tile and washes in and out"""
    swell = 0.07 * math.sin(math.tau * frame / FRAMES)
    points = []
    for step in range(-2, 15):
        v = step / 12
        u = reach - swell + 0.055 * math.sin(math.tau * v) + 0.025 * math.sin(math.tau * 3 * v + 1)
        points.append(at(u, v))
    return points


def shoreline(frame):
    rng = random.Random(77)
    body = polygon(FACE, SAND, None) + sand_grain(rng, 30)

    def beyond(reach, fill, opacity=1.0):
        return polygon(edge(frame, reach) + [at(1.4, 1.2), at(1.4, -0.2)], fill, None, extra=f'fill-opacity="{opacity}"')

    body += beyond(0.24, '#cfae6e')
    body += beyond(0.4, '#8fd8dc', 0.9)
    body += beyond(0.56, '#58b8d6')
    body += beyond(0.74, '#3d9bcb')
    body += beyond(0.9, SEA)
    for reach, width, opacity in ((0.4, 1.4, 0.95), (0.62, 0.7, 0.55)):
        points = ' '.join(f'{x:.2f},{y:.2f}' for x, y in edge(frame, reach))
        body += (f'<polyline points="{points}" fill="none" stroke="#ffffff" stroke-width="{width}" '
                 f'stroke-opacity="{opacity}" stroke-linecap="round" stroke-linejoin="round"/>')
    for x, y in edge(frame, 0.36)[2:-2:2]:
        body += dot(x + rng.uniform(-1.5, 1.5), y + rng.uniform(-0.8, 0.8), rng.uniform(0.35, 0.8), '#ffffff', 0.85)
    save_frame('shoreline', frame, body)


def main():
    sand(0)
    sand(1)
    for frame in range(FRAMES):
        save_frame('sea', frame, polygon(FACE, SEA, None) + waves(frame))
        shoreline(frame)
    print('built sand, sea and shoreline')


if __name__ == '__main__':
    main()

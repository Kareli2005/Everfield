"""HUD sun icon, 16x16 with pulsing rays."""
from wx import *

TAU = 2 * math.pi


def hud_sun():
    def draw(s, t):
        long_orth = t % 2 == 0
        for i in range(8):
            a = TAU * i / 8
            orth = i % 2 == 0
            L = 6 if orth == long_orth else 5
            for rr in range(5, L + 1):
                s.put(round(7.5 + rr * math.cos(a) - .5), round(7.5 + rr * math.sin(a) - .5), 'y1' if rr < L else 'o1')
        s.ellipse(8, 8, 4, 4, None, fn=lambda x, y: 'y2' if (x - 6) ** 2 + (y - 6) ** 2 < 5 else ('y1' if x + y < 17 else 'y0'))
        s.outline('ol')
    build('hud_sun', 16, 16, 4, [250, 250, 250, 250], ['y2', 'y1', 'y0', 'o1', 'ol'], draw, check_loop=False)


if __name__ == '__main__':
    hud_sun()

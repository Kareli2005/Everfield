"""Resolution independent interface art: SVG panels, buttons, controls, icons and menu backdrop."""
import os
import random

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hd')
OUTLINE = '#2a1a0e'


def svg(name, width, height, body, defs=''):
    text = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">'
            + (f'<defs>{defs}</defs>' if defs else '') + body + '</svg>\n')
    with open(os.path.join(OUT, name + '.svg'), 'w', newline='\n') as file:
        file.write(text)


def gradient(name, top, bottom):
    return (f'<linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>')


def rect(x, y, width, height, radius, fill, extra=''):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" fill="{fill}" {extra}/>'


def path(d, fill='none', stroke=OUTLINE, width=1.2):
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" '
            'stroke-linecap="round" stroke-linejoin="round"/>')


def box(name, rim_top, rim_bottom, face_top, face_bottom, shine=0.35, size=32):
    """9-slice box: dark edge, bevelled rim, shaded face. Margins are 10 px."""
    body = (rect(0, 0, size, size, 8, OUTLINE)
            + rect(1, 1, size - 2, size - 2, 7, 'url(#rim)')
            + rect(3, 3, size - 6, size - 6, 5, OUTLINE, 'fill-opacity="0.55"')
            + rect(3.5, 3.8, size - 7, size - 7.3, 4.6, 'url(#face)')
            + rect(6, 2, size - 12, 0.8, 0.4, '#fff', f'fill-opacity="{shine}"')
            + rect(6, 4.6, size - 12, 0.8, 0.4, '#fff', f'fill-opacity="{shine / 2}"'))
    svg(name, size, size, body, gradient('rim', rim_top, rim_bottom) + gradient('face', face_top, face_bottom))


def bar(name, top, bottom):
    body = rect(0, 1, 16, 10, 5, OUTLINE) + rect(1, 2, 14, 8, 4, 'url(#face)')
    svg(name, 16, 12, body, gradient('face', top, bottom))


def grabber(name, top, bottom):
    body = (rect(0, 0, 12, 18, 4, OUTLINE) + rect(1, 1, 10, 16, 3, 'url(#face)')
            + path('M4.5 6v6M7.5 6v6', stroke='#7a5230', width=1.1))
    svg(name, 12, 18, body, gradient('face', top, bottom))


def toggle(name, on):
    track = ('#4f9136', '#7cc04a') if on else ('#34302c', '#565049')
    knob = 22 if on else 8
    body = (rect(0, 0, 30, 16, 8, OUTLINE) + rect(1, 1, 28, 14, 7, 'url(#track)')
            + f'<circle cx="{knob}" cy="8" r="7" fill="{OUTLINE}"/>'
            + f'<circle cx="{knob}" cy="8" r="5.9" fill="url(#knob)"/>')
    svg(name, 30, 16, body, gradient('track', *track) + gradient('knob', '#fff3d6', '#d8aa6e'))


def icons():
    svg('icon_coin', 14, 14,
        f'<circle cx="7" cy="7" r="6.4" fill="url(#gold)" stroke="{OUTLINE}" stroke-width="1.1"/>'
        '<circle cx="7" cy="7" r="4.3" fill="none" stroke="#b97f12" stroke-width="0.9"/>'
        + path('M7 4.6v4.8', stroke='#a56f0c', width=1.5)
        + path('M3.6 5.4C4.2 3.9 5.4 3.2 6.6 3', stroke='#fff6c4', width=0.9),
        gradient('gold', '#ffe579', '#e29f1c'))
    svg('icon_edit', 14, 14,
        path('M2 12L3 8.6L9.4 2.2L11.8 4.6L5.4 11Z', fill='#f4c33c')
        + path('M9.4 2.2L10.4 1.2Q11 0.8 11.6 1.2L12.8 2.4Q13.2 3 12.8 3.6L11.8 4.6Z', fill='#ef6a54')
        + path('M2 12L3 8.6L5.4 11Z', fill='#ecc997')
        + path('M4.6 9.4L10 4', stroke='#fbe08a', width=0.9))
    arrows = ('M11.2 5.2C10.4 3.2 8.8 2.2 7 2.2C5 2.2 3.4 3.4 2.8 5.2',
              'M2.8 8.8C3.6 10.8 5.2 11.8 7 11.8C9 11.8 10.6 10.6 11.2 8.8')
    heads = ('M12.4 1.8L11.8 6.2L7.8 5Z', 'M1.6 12.2L2.2 7.8L6.2 9Z')
    svg('icon_rotate', 14, 14,
        ''.join(path(d, width=3.6) for d in arrows)
        + ''.join(path(d, fill='#fdf3dc', width=1) for d in heads)
        + ''.join(path(d, stroke='#fdf3dc', width=1.8) for d in arrows))
    cross = 'M3.4 3.4L10.6 10.6M10.6 3.4L3.4 10.6'
    svg('icon_cancel', 14, 14, path(cross, width=4.6) + path(cross, stroke='#f4705a', width=2.4))
    tick = 'M2.6 7.6L5.6 10.6L11.4 3.6'
    svg('icon_done', 14, 14, path(tick, width=4.6) + path(tick, stroke='#9bd84c', width=2.4))
    svg('icon_goals', 14, 14,
        path('M3 1.5H11Q12.2 1.5 12.2 2.7V11.3Q12.2 12.5 11 12.5H3Q1.8 12.5 1.8 11.3V2.7Q1.8 1.5 3 1.5Z', fill='#fdf3dc')
        + path('M3.8 4.6L4.8 5.6L6.4 3.8M3.8 8.6L4.8 9.6L6.4 7.8', stroke='#4f9136', width=1.2)
        + path('M7.6 4.8H10.4M7.6 8.8H10.4', stroke='#8a6a44', width=1.1))
    svg('icon_awards', 14, 14,
        path('M4.6 8.2L3.4 13L5.4 12L6.6 13.4L7 9.2Z', fill='#e8574a')
        + path('M9.4 8.2L10.6 13L8.6 12L7.4 13.4L7 9.2Z', fill='#3d7fd1')
        + f'<circle cx="7" cy="5.4" r="4.4" fill="url(#gold)" stroke="{OUTLINE}" stroke-width="1.1"/>'
        + '<circle cx="7" cy="5.4" r="2.2" fill="#fff6c4"/>',
        gradient('gold', '#ffe579', '#e29f1c'))
    bars = 'M2.6 3.6H11.4M2.6 7H11.4M2.6 10.4H11.4'
    svg('icon_menu', 14, 14, path(bars, width=3.8) + path(bars, stroke='#fdf3dc', width=1.8))


def backdrop():
    """seamless soft grass behind the main menu"""
    size = 96
    rng = random.Random(7)
    body = rect(0, 0, size, size, 0, '#3d7432')
    # Shapes are repeated across each edge so the tile has no seams
    wrapped = [(dx, dy) for dx in (-size, 0, size) for dy in (-size, 0, size)]
    for _ in range(18):
        x, y, r = rng.uniform(0, size), rng.uniform(0, size), rng.uniform(5, 11)
        shade = rng.choice(('#46823a', '#366a2d'))
        body += ''.join(f'<ellipse cx="{x + dx:.1f}" cy="{y + dy:.1f}" rx="{r:.1f}" ry="{r / 2:.1f}" '
                        f'fill="{shade}" fill-opacity="0.6"/>' for dx, dy in wrapped)
    for _ in range(46):
        x, y = rng.uniform(0, size), rng.uniform(0, size)
        shade = rng.choice(('#5a9a42', '#6fae4a', '#2f5e28'))
        body += ''.join(path(f'M{x + dx - 2:.1f} {y + dy - 2.5:.1f}L{x + dx:.1f} {y + dy:.1f}'
                             f'L{x + dx:.1f} {y + dy - 3.6:.1f}M{x + dx:.1f} {y + dy:.1f}'
                             f'L{x + dx + 2:.1f} {y + dy - 2.8:.1f}', stroke=shade, width=0.8)
                        for dx, dy in wrapped)
    svg('backdrop', size, size, body)


def main():
    os.makedirs(OUT, exist_ok=True)
    # Cosy cream parchment panels with leafy green buttons
    box('panel', '#fffaf0', '#d8c08c', '#fbf2d8', '#efe0b8', shine=0.5)
    box('button', '#a9db72', '#4f8f35', '#80c253', '#5c9c3e')
    box('button_hover', '#cdf08e', '#62a744', '#97d466', '#6cae49', shine=0.5)
    box('button_pressed', '#4f8f35', '#3b6e29', '#4c8834', '#5f9a42', shine=0.15)
    box('button_disabled', '#e4dbc2', '#b3a682', '#d3c8aa', '#c1b593', shine=0.3)
    box('button_selected', '#fff0a8', '#d39a2a', '#f6cc5a', '#e3a83c', shine=0.55)
    bar('slider_track', '#bba779', '#d9c89c')
    bar('slider_fill', '#8fd055', '#4c8c33')
    svg('focus', 32, 32, rect(1, 1, 30, 30, 7, 'none', 'stroke="#ffe36b" stroke-width="1.6"'))
    toggle('toggle_off', False)
    toggle('toggle_on', True)
    grabber('grabber', '#fff0cf', '#cf9f63')
    grabber('grabber_hover', '#fffbe0', '#f1c64c')
    icons()
    backdrop()
    print('built', len([f for f in os.listdir(OUT) if f.endswith('.svg')]), 'interface images')


if __name__ == '__main__':
    main()

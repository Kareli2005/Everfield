"""Interface art: wooden panels and buttons, icons, controls, menu backdrop and a pixel font."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'tools')))
from gv import Sprite, noise  # noqa: E402

OUT = os.path.dirname(HERE)


def frame(name, body, light, shade, rim='w4', size=16):
    """9-slice box with cut corners; margins are 5 px"""
    s = Sprite(name, size, size)
    last = size - 1
    s.rect(0, 0, size, size, 'ol')
    s.rect(1, 1, size - 2, size - 2, rim)
    s.rect(2, 2, size - 4, size - 4, body)
    s.rect(2, 2, size - 4, 1, light)
    s.rect(2, size - 4, size - 4, 2, shade)
    for x, y in ((0, 0), (last, 0), (0, last), (last, last)):
        s.put(x, y, None)
    for x, y in ((1, 1), (last - 1, 1), (1, last - 1), (last - 1, last - 1)):
        s.put(x, y, 'ol')
    return s


def focus_ring():
    s = Sprite('focus', 16, 16)
    for i in range(1, 15):
        for x, y in ((i, 0), (i, 15), (0, i), (15, i)):
            s.put(x, y, 'y1')
    return s


def picture(name, rows, colours):
    s = Sprite(name, len(rows[0]), len(rows))
    for y, row in enumerate(rows):
        for x, mark in enumerate(row):
            if mark != '.':
                s.put(x, y, colours[mark])
    return s


ICONS = {
    'icon_coin': (['...oooooo...',
                   '..oyyyyyyo..',
                   '.oyllyyyydo.',
                   'oylyyddyyydo',
                   'oylyydyyyydo',
                   'oyyyydyyyydo',
                   'oyyyydyyyydo',
                   'oyyyydyyyydo',
                   'oyyyyddyyydo',
                   '.oyyyyyyydo.',
                   '..oddddddo..',
                   '...oooooo...'], {'o': 'ol', 'y': 'y1', 'l': 'y2', 'd': 'y0'}),
    'icon_edit': (['........oo..',
                   '.......orro.',
                   '......okrro.',
                   '.....oykko..',
                   '....oyyyo...',
                   '...oyyyo....',
                   '..oyyyo.....',
                   '.oyyyo......',
                   '.owyo.......',
                   '.owwo.......',
                   '.ooo........',
                   '............'], {'o': 'ol', 'y': 'y1', 'r': 'r2', 'k': 's2', 'w': 'w4'}),
    'icon_rotate': (['............',
                     '....kkkk.k..',
                     '..kk....kk..',
                     '..k....kkk..',
                     '.k..........',
                     '.k........k.',
                     '.k........k.',
                     '..........k.',
                     '..kkk....k..',
                     '..kk....kk..',
                     '..k.kkkk....',
                     '............'], {'k': 'k'}),
    'icon_cancel': (['............',
                     '.rr......rr.',
                     '.rrr....rrr.',
                     '..rrr..rrr..',
                     '...rrrrrr...',
                     '....rrrr....',
                     '....rrrr....',
                     '...rrrrrr...',
                     '..rrr..rrr..',
                     '.rrr....rrr.',
                     '.rr......rr.',
                     '............'], {'r': 'r2'}),
    'icon_done': (['............',
                   '..........gg',
                   '.........ggg',
                   '........ggg.',
                   '.......ggg..',
                   'gg....ggg...',
                   'ggg..ggg....',
                   '.gggggg.....',
                   '..gggg......',
                   '...gg.......',
                   '............',
                   '............'], {'g': 'g4'}),
}


def toggle(name, on):
    s = Sprite(name, 24, 12)
    s.rect(1, 1, 22, 10, 'ol')
    s.rect(2, 2, 20, 8, 'g2' if on else 's0')
    s.rect(2, 2, 20, 1, 'g3' if on else 's1')
    left = 12 if on else 1
    s.rect(left, 0, 11, 12, 'ol')
    s.rect(left + 1, 1, 9, 10, 'w4')
    s.rect(left + 1, 9, 9, 2, 'w3')
    return s


def slider_grabber(name, face):
    s = Sprite(name, 10, 14)
    s.rect(0, 0, 10, 14, 'ol')
    s.rect(1, 1, 8, 12, face)
    s.rect(1, 11, 8, 2, 'w2')
    for x in (3, 6):
        s.rect(x, 4, 1, 5, 'w1')
    return s


def backdrop():
    """seamless grass cloth behind the main menu"""
    s = Sprite('backdrop', 32, 32)
    s.rect(0, 0, 32, 32, 'g1')
    for y in range(32):
        for x in range(32):
            if noise(x, y, 5) < .07:
                s.put(x, y, 'g0')
    for x, y in ((4, 6), (21, 3), (12, 17), (27, 22), (7, 27)):
        for dx, dy in ((0, 0), (1, 1), (2, 0), (1, 2)):
            s.put(x + dx, y + dy, 'g2')
    return s


# 5x7 glyphs for ASCII 32..126, five column bytes each, lowest bit on top
GLYPHS = (
    '0000000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649552250 0005030000 001C224100 0041221C00 '
    '14083E0814 08083E0808 0050300000 0808080808 0060600000 2010080402 3E5149453E 00427F4000 4261514946 2141454B31 '
    '1814127F10 2745454539 3C4A494930 0171090503 3649494936 064949291E 0036360000 0056360000 0814224100 1414141414 '
    '0041221408 0201510906 324979413E 7E1111117E 7F49494936 3E41414122 7F4141221C 7F49494941 7F09090901 3E4149497A '
    '7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F020C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E '
    '7F09192946 4649494931 01017F0101 3F4040403F 1F2040201F 3F4038403F 6314081463 0708700807 6151494543 007F414100 '
    '0204081020 0041417F00 0402010204 4040404040 0001020400 2054545478 7F48444438 3844444420 384444487F 3854545418 '
    '087E090102 0C5252523E 7F08040478 00447D4000 2040443D00 7F10284400 00417F4000 7C04180478 7C08040478 3844444438 '
    '7C14141408 081414187C 7C08040408 4854545420 043F444020 3C4040207C 1C2040201C 3C4030403C 4428102844 0C5050503C '
    '4464544C44 0008364100 00007F0000 0041360800 0804081008'
).split()
CELL_W, CELL_H, PER_ROW = 6, 8, 16


def font():
    rows = (len(GLYPHS) + PER_ROW - 1) // PER_ROW
    s = Sprite('font', CELL_W * PER_ROW, CELL_H * rows)
    chars = []
    for i, code in enumerate(GLYPHS):
        columns = [int(code[j:j + 2], 16) for j in range(0, 10, 2)]
        used = [n for n, bits in enumerate(columns) if bits]
        first, last = (used[0], used[-1]) if used else (0, 1)
        x0, y0 = i % PER_ROW * CELL_W, i // PER_ROW * CELL_H
        for n in range(first, last + 1):
            for bit in range(7):
                if columns[n] >> bit & 1:
                    s.put(x0 + n - first, y0 + bit, 'k')
        width = last - first + 1
        chars.append(f'char id={i + 32} x={x0} y={y0} width={width} height={CELL_H} '
                     f'xoffset=0 yoffset=1 xadvance={width + 1} page=0 chnl=15')
    s.save(OUT)
    header = [
        'info face="Everfield" size=8 bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=0 padding=0,0,0,0 spacing=0,0',
        f'common lineHeight=10 base=8 scaleW={s.w} scaleH={s.h} pages=1 packed=0',
        'page id=0 file="font.png"',
        f'chars count={len(chars)}',
    ]
    with open(os.path.join(OUT, 'font.fnt'), 'w', newline='\n') as file:
        file.write('\n'.join(header + chars) + '\n')


def main():
    sprites = [
        frame('panel', 'w1', 'w2', 'w0'),
        frame('button', 'w2', 'w3', 'w1'),
        frame('button_hover', 'w3', 'w4', 'w2', rim='y2'),
        frame('button_pressed', 'w1', 'w0', 'w1', rim='w3'),
        frame('button_disabled', 's0', 's1', 's0', rim='s1'),
        frame('slider_track', 'w0', 'ol', 'w0', rim='w2', size=12),
        frame('slider_fill', 'g2', 'g3', 'g1', rim='w2', size=12),
        focus_ring(),
        toggle('toggle_off', False),
        toggle('toggle_on', True),
        slider_grabber('grabber', 'w4'),
        slider_grabber('grabber_hover', 'y2'),
        backdrop(),
    ]
    sprites += [picture(name, rows, colours) for name, (rows, colours) in ICONS.items()]
    for sprite in sprites:
        sprite.save(OUT)
    font()
    print('built', len(sprites) + 1, 'interface sprites')


if __name__ == '__main__':
    main()

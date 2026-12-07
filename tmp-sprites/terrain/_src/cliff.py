"""Cliff edge tile: grass top + 24px stratified rock face (canvas 64x56)."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tilekit import *  # noqa
from ground import grass_tile, GRASS

CH = 24          # cliff face height
HH = TH + CH     # 56


def cliff_tile(seed=91):
    top = grass_tile(seed=seed, top_only=True)
    g = Grid(HH)
    for y in range(TH):
        g.g[y] = top.g[y][:]
    vine, vine2 = 'g2', 'g1'
    for x in COLS:
        yb = BOT[x]
        side = 'L' if x < 32 else 'R'
        # distance along the face, measured from the outer corner, keeps vertical cracks aligned to the face
        fx = x if side == 'L' else 63 - x
        drip = 1 + (2 if hsh(x, 1, seed) < .45 else 0) + (2 if hsh(x, 2, seed) < .15 else 0)
        vlen = int(4 + hsh(x // 2, 5, seed) * 10) if hsh(x // 2, 6, seed) < .22 else 0
        for d in range(1, CH + 1):
            y = yb + d
            if y >= HH:
                break
            if d == CH:
                k = 'ol'
            elif d <= drip:
                k = GRASS['dark']
            else:
                jit = int(hsh(fx // 5, 11, seed) * 3)          # stepped, uneven ledges
                stratum = (d + 1 + jit) // 6
                rd = (d + 1 + jit) % 6
                off = int(hsh(stratum, 9, seed) * 13)
                bw = 9 + int(hsh(stratum, 10, seed) * 7)
                crack = (fx + off) % bw == 0 and hsh(stratum, fx, seed) < .8
                if side == 'L':
                    base, hi, sh = 's1', 's2', 's0'
                else:
                    base, hi, sh = 's0', 's1', 'ol'
                if rd == 5 or crack:
                    k = sh
                elif rd == 0 and hsh(fx // 3, stratum + 20, seed) < .7:
                    k = hi
                else:
                    k = base
                    if hsh(x, d, seed + 3) < .06:
                        k = sh if hsh(x, d, seed + 4) < .5 else hi
                if vlen and drip < d <= drip + vlen:
                    k = vine if (d + x) % 3 else vine2
            g.g[y][x] = k
    # small grass tufts / pebbles at the cliff foot are left to props; keep tile clean
    return g


if __name__ == '__main__':
    emit('cliff', cliff_tile())

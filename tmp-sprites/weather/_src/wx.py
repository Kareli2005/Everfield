"""Shared helpers for Everfield sky sprites (built on tools/gv.py)."""
import sys, os, math
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools')))
from gv import Sprite, MASTER, noise  # noqa: F401

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def build(name, w, h, n, dur, pal, draw, check_loop=True):
    """draw(s, t) is called for t in 0..n-1 on a fresh frame. If check_loop, the frame for t=n is
    rendered too and must equal frame 0 -> guarantees the animation loops seamlessly."""
    s = Sprite(name, w, h, frames=n + (1 if check_loop else 0), palette=pal,
               durations=(dur if isinstance(dur, list) else [dur] * n) + ([0] if check_loop else []))
    for t in range(len(s.frames)):
        s.frame(t)
        draw(s, t)
    if check_loop:
        assert s.frames[n] == s.frames[0], f"{name}: animation does not loop"
        s.frames.pop(); s.durations.pop()
    used = {v for fr in s.frames for r in fr for v in r if v}
    assert len(used) <= 16
    s.save(OUT)
    print(f"{name}: {w}x{h} x{n}  colors={len(used)}")
    return s


def despeckle(s, passes=1):
    """remove isolated single pixels inside a mass: a pixel whose 4 neighbours all share one other
    (non-transparent) colour takes that colour."""
    for _ in range(passes):
        fr = s.frames[s.f]; src = [r[:] for r in fr]
        for y in range(1, s.h - 1):
            for x in range(1, s.w - 1):
                n = {src[y][x - 1], src[y][x + 1], src[y - 1][x], src[y + 1][x]}
                if len(n) == 1 and 0 not in n and src[y][x] not in n:
                    fr[y][x] = n.pop()

# Everfield — isometric farm sprite set
Spec (all agents follow it):
- Isometric 2:1. Ground tile = 64x32 diamond. Objects sit on a tile footprint; feet/base centred at bottom-centre of the canvas.
- Indexed, transparent bg, max 16 colors per sprite taken from `tools/gv.py` MASTER palette, dark outline `ol`, no anti-aliasing, light from top-left.
- One base version per sprite: no season, weather or night variants.
- Each sprite -> `<category>/<name>.ase` (editable, multi-frame) + `.png` sheet (+ `.gif` if animated) + manifest.json entry.
- Animations: 2-8 frames, durations in ms, loops seamlessly.
- Build with `tools/gv.py` (`Sprite`, `iso_box`, `diamond`, `outline`, `save`). Scripts live in `<category>/_src/`.

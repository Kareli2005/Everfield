# Everfield — isometric farm sprite set
Spec (all agents follow it):
- Isometric 2:1. Art is designed on a 64x32 tile; `tools/fit.py` exports tile art for the 48x24 game tile, leaving buildings a quarter-tile gap.
- Ground tile = 64x32 diamond in design. Objects sit on a tile footprint; feet/base centred at bottom-centre of the canvas.
- Indexed, transparent bg, max 16 colors per sprite taken from `tools/gv.py` MASTER palette, dark outline `ol`, no anti-aliasing, light from top-left.
- One base version per sprite: no season, weather or night variants.
- Each sprite -> `<category>/<name>.ase` (editable, multi-frame) + `.png` sheet (+ `.gif` if animated) + manifest.json entry.
- Animations: 2-8 frames, durations in ms, loops seamlessly.
- Build with `tools/gv.py` (`Sprite`, `iso_box`, `diamond`, `outline`, `save`). Scripts live in `<category>/_src/`.
- The interface is smooth SVG, not pixel art: `ui/_src/ui_hd.py` writes `ui/hd/`, imported as DPITexture. `ui/_src/build_theme.gd` rebuilds the theme.
- Detailed world art (ground, sea, farmhouse, trees): `tools/world_detail.py` and `tools/world_water.py` write SVGs, `tools/build_world.gd` renders them at six times the in-game size.
- The game uses pixel art on a 64x32 tile. `tools/pixelize.gd` makes it from the smooth SVGs: it renders each one at 4/3 of its 48x24 design size (animals and people smaller, at the size they appear), then gives it hard edges, at most 16 colours (ground tiles share 40), darkened edge pixels and flat shadows. Output goes to `pixel/`, which is copied into `assets/`.
- To change a sprite: edit its SVG script, render it, run `pixelize.gd`, and copy the new PNG from `pixel/`.
- The older hand-made pixel sprites in the category folders are for reference only. The smooth art the game used before is in `art-backup/smooth/` and the git tag `smooth-art`.
- Farming art (soil, crops, tool and crop icons): `tools/world_farm.py`, rendered by `tools/build_world.gd`.

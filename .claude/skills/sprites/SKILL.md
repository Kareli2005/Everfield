---
name: sprites
description: Create or change Everfield sprites, tiles or UI art. Use for any new or edited image asset - it is built in tmp-sprites, approved by the user, then moved into assets.
---

# Sprite workflow

## 1. Create in tmp-sprites
- Follow the spec in `tmp-sprites/README.md`. The game's art is pixel art on a 64x32 tile, made by drawing the SVG with the scripts in `tmp-sprites/tools/` and running `tmp-sprites/tools/pixelize.gd`.
- Use relative paths only, resolved from `__file__`.
- Make one base version per sprite: no season, weather or night variants unless the user asks.
- Move to `assets/` only what the user names.
- Write nothing to `assets/` at this stage, including replacements for existing sprites.
- A full category rebuild (`build_all.py`) regenerates sprites that are already approved. Build only what was asked for where possible, and report any other sprite that changed.

## 2. Ask for approval
- List every new or changed sprite by name, and say whether it is new or replaces one in `assets/`.
- Show the images: read the `.preview.png` files or a contact sheet, and give the paths (`.gif` for animations).
- Stop and wait. Only an explicit approval from the user counts. If only some are approved, move only those and keep working on the rest.

## 3. Move into assets
| from `tmp-sprites/` | to |
|---|---|
| `animals`, `buildings`, `characters`, `crops`, `props`, `weather` | `assets/sprites/<category>/` |
| `terrain` | `assets/tiles/` |
| `ui` | `assets/ui/` |

- Move only the approved `<name>.png`. Leave `.ase`, `.gif`, `.preview.png`, contact sheets and scripts in `tmp-sprites`.
- Never move `.import` files. When replacing a sprite, keep the `.import` file already in `assets/` so Godot keeps its UID.
- Copy the approved entries into the destination `manifest.json`, leaving other entries unchanged. Do not overwrite the whole file.
- Check that each file is in place, then report what was moved.
- Do not commit unless asked.

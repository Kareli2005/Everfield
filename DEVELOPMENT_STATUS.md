# Development status

Godot 4.7, GDScript. Art direction: smooth vector art, no pixel art (see `ART_ASSET_CATALOG.md`).

## Done (covered by tests)

- Isometric world, camera, buyable land, moving and mirroring objects
- Farming: till, sow, water, grow while away, harvest, sell; six crops, four give double when watered
- Buildings: buy, place, move, upgrade, remove; 9 buildings and 9 decorations
- Animals: chickens, cows, sheep, pigs; buy, feed, pet, collect; happy animals give double
- Processing: flour, cheese, bread, cloth
- Storage limit raised by silos, stack limit per item, sell one or all
- Coins, XP, levels with coin rewards, 18 goals from three villagers, 9 awards, daily gift
- Farmer walks and uses tools; day, night and rain
- Sound effects, day and night music, three volume sliders
- Save version 2, with a backup of an older save
- A scripted playthrough finishes every goal from a new game (about 71 minutes of crop and production waits)

## Where things live

| Area | File |
|---|---|
| Buildings, animals, goods data | `scripts/defs.gd` |
| Building, animal and production rules | `scripts/ranch.gd` |
| Goals, awards and daily gift | `scripts/quests.gd`, `scripts/rewards.gd` |
| Sprites for buildings, animals, people | `scripts/town_view.gd` |
| Building shop, panels, villagers | `scripts/town_ui.gd` |
| Day, night and rain | `scripts/day_cycle.gd` |
| Audio | `autoload/sound.gd`, `autoload/music.gd` |

## Left out

- Drag-and-drop in the bag: it is a list with sell buttons, so there is nothing to drag
- Save slots: the game saves itself to one file
- Seasons and bridges
- Gems exist in the save and can be spent by code, but nothing awards or sells them
- Special-event music

## Not verified

- Nobody has played it by hand; whether prices and timers feel right is untested
- Sounds and music have not been listened to
- No web or mobile build: Godot export templates are not installed. Touch has not been tried on a device

## Waiting on you

- Play it and report what feels wrong
- Install export templates (Editor > Manage Export Templates) before a web or phone build
- Removing the unused pixel art in `tmp-sprites/`; afterwards update `tmp-sprites/README.md` and the `sprites` skill

# Development status

Godot 4.7, GDScript. Art direction: pixel art on a 64x32 tile, with nearest-pixel filtering and unsmoothed text (see `ART_ASSET_CATALOG.md`). The previous smooth art is kept in `art-backup/smooth/` and the git tag `smooth-art`.

## Done (covered by tests)

- Isometric world, camera, buyable land, moving and mirroring objects
- Farming: till, sow, water, fertilize, grow while away, harvest, sell; nine crops, six give double when watered
- Fertilizer (Shop, level 2, tool 5) adds one crop; every 8th harvested tile is a bumper crop, every 25th turns up a gem
- Harvest effects: crop icons fly into the Bag, a star into the XP bar, coins into the counter; floating labels; ripe crops glow; level-up banner with confetti
- Buildings: buy, place, move, upgrade, remove; 10 buildings, 3 fruit trees, a beehive, a sprinkler and 9 decorations
- Workshops have several recipes each and a job queue (one place per level, plus one); 17 made goods
- Fruit trees (apple, cherry, orange) and the beehive grow goods by themselves; click one that is ready to pick it. Flower beds within 2 tiles of a hive add honey
- Sprinkler waters every crop within 2 tiles
- Animals: chickens, cows, sheep, pigs; buy, feed, pet, collect; happy animals give double. Animals fed together finish one after another
- Ready goods pile up over their building one icon at a time (up to five); one click on the building collects them, the next opens its panel
- Orders board by the house: three requests that pay 1.5x the market, sometimes a gem; skip one for a new order in 90 seconds
- Market: from level 3 one known item a day sells for 50% more
- Fishing: click the sea, cast with bait, reel in when a fish bites; four fish, better ones at higher levels; fish stew in the kitchen
- Gems: from levels, some awards, orders, lucky harvests and golden fish; spend them to finish a crop, job, animal or tree at once
- Storage limit raised by silos, stack limit per item, sell one or all
- Coins, XP, levels with coin and gem rewards, 26 goals, one at a time, 14 awards, daily gift
- No people on the farm; the dog roams the yard in front of the house (click it for a pat); day, night and rain; butterflies by day, fireflies at night
- Interface: cream panels and green buttons; a top bar with coins, gems, level and XP; farming tools on the left, shops and menus on the right; shops slide in from the right as drawers so the farm stays in view
- Sound effects, day and night music, three volume sliders
- Save version 3; version 2 saves keep their running jobs and get a backup
- A scripted playthrough finishes every goal from a new game (about five to six hours of crop and production waits, as orders and fish are random)

## Where things live

| Area | File |
|---|---|
| Buildings, animals, goods, recipes | `scripts/defs.gd` |
| Building, animal, queue, fruit tree and gem rules | `scripts/ranch.gd` |
| Orders board | `scripts/orders.gd` |
| Daily market price | `scripts/market.gd` |
| Fishing | `scripts/fishing.gd` |
| Flying icons, floating text, level-up banner | `scripts/fx.gd` |
| Goals, awards and daily gift | `scripts/quests.gd`, `scripts/rewards.gd` |
| Sprites for buildings, animals, people | `scripts/town_view.gd` |
| Building shop, panels, orders, fishing | `scripts/town_ui.gd` |
| Day, night and rain | `scripts/day_cycle.gd` |
| Audio | `autoload/sound.gd`, `autoload/music.gd` |

## Left out

- Drag-and-drop in the bag: it is a list with sell buttons, so there is nothing to drag
- Save slots: the game saves itself to one file
- Seasons and bridges
- Buying gems: they are only earned in play
- Special-event music

## Not verified

- Nobody has played it by hand; whether prices and timers feel right is untested. Orders and fishing may make early coins come quickly
- Sounds and music have not been listened to
- No web or mobile build: Godot export templates are not installed. Touch has not been tried on a device

## Waiting on you

- Play it and report what feels wrong
- Install export templates (Editor > Manage Export Templates) before a web or phone build
- Removing the unused pixel art in `tmp-sprites/`; afterwards update `tmp-sprites/README.md` and the `sprites` skill

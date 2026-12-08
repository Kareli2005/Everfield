# Art asset catalog

## Art direction

Taken from the art the game currently uses (`assets/`).

- **Style:** smooth vector-drawn art with fine texture detail. Not pixel art.
- **Perspective:** 2:1 isometric. Game tile 48x24; world art is rendered at 6x (a tile is 288x144, plus a 36px edge).
- **Outlines:** thin dark outlines on objects and icons; none on ground tiles.
- **Lighting:** from the top-left, with a soft oval shadow under trees and plants.
- **Palette:** saturated leaf greens, warm browns, terracotta roofs, sand yellow, mid blue water. UI in wood browns with gold highlights.
- **Anchoring:** objects stand on the bottom-centre of their footprint; crops share one 288x252 canvas; large buildings 864x720.
- **UI:** rounded wooden panels and buttons, gold focus ring, large simple icons.
- **Sources:** SVGs in `tmp-sprites/*/detail`, `*/hd` and `ui/hd`, built by `tmp-sprites/tools/`.

## In the game (`assets/`)

All files below are loaded by the game.

### `assets/sprites/animals/`

| File | Size | Format | Description | Usage | Integrated |
|---|---|---|---|---|---|
| `chicken_0.png` | 288x264 | PNG | Chicken, frame 0 | Roams beside its building | Yes |
| `chicken_1.png` | 288x264 | PNG | Chicken, frame 1 | Roams beside its building | Yes |
| `cow_0.png` | 288x264 | PNG | Cow, frame 0 | Roams beside its building | Yes |
| `cow_1.png` | 288x264 | PNG | Cow, frame 1 | Roams beside its building | Yes |
| `pig_0.png` | 288x264 | PNG | Pig, frame 0 | Roams beside its building | Yes |
| `pig_1.png` | 288x264 | PNG | Pig, frame 1 | Roams beside its building | Yes |
| `sheep_0.png` | 288x264 | PNG | Sheep, frame 0 | Roams beside its building | Yes |
| `sheep_1.png` | 288x264 | PNG | Sheep, frame 1 | Roams beside its building | Yes |
| `dog_0.png` | 288x264 | PNG | Farm dog, frame 0 | Follows the farmer | Yes |
| `dog_1.png` | 288x264 | PNG | Farm dog, frame 1 | Follows the farmer | Yes |

### `assets/sprites/buildings/`

| File | Size | Format | Description | Usage | Integrated |
|---|---|---|---|---|---|
| `bakery.png` | 864x720 | PNG | Bakery | Placeable building | Yes |
| `barn.png` | 864x720 | PNG | Cow barn | Placeable building | Yes |
| `coop.png` | 864x720 | PNG | Chicken coop | Placeable building | Yes |
| `dairy.png` | 864x720 | PNG | Dairy | Placeable building | Yes |
| `farmhouse.png` | 864x630 | PNG | Home | Home, movable | Yes |
| `fold.png` | 864x720 | PNG | Sheep fold | Placeable building | Yes |
| `loom.png` | 864x720 | PNG | Weaving house | Placeable building | Yes |
| `mill.png` | 864x720 | PNG | Windmill | Placeable building | Yes |
| `silo.png` | 864x720 | PNG | Silo | Placeable building | Yes |
| `sty.png` | 864x720 | PNG | Pig sty | Placeable building | Yes |
| `pond.png` | 864x720 | PNG | Pond with lilies and reeds | Placeable decoration | Yes |
| `kitchen.png` | 864x720 | PNG | Kitchen | Placeable building | Yes |

### `assets/sprites/characters/`

| File | Size | Format | Description | Usage | Integrated |
|---|---|---|---|---|---|
| `bren_0.png` | 240x336 | PNG | Old Bren, frame 0 | Villager with goals | Yes |
| `bren_1.png` | 240x336 | PNG | Old Bren, frame 1 | Villager with goals | Yes |
| `farmer_0.png` | 240x336 | PNG | Farmer, frame 0 | Walks the farm | Yes |
| `farmer_1.png` | 240x336 | PNG | Farmer, frame 1 | Walks the farm | Yes |
| `mara_0.png` | 240x336 | PNG | Mara, market trader, frame 0 | Villager with goals | Yes |
| `mara_1.png` | 240x336 | PNG | Mara, market trader, frame 1 | Villager with goals | Yes |
| `pip_0.png` | 240x336 | PNG | Pip, frame 0 | Villager with goals | Yes |
| `pip_1.png` | 240x336 | PNG | Pip, frame 1 | Villager with goals | Yes |
| `farmer_harvest_0.png` | 288x336 | PNG | Farmer, harvest frame 0 | Tool animation | Yes |
| `farmer_harvest_1.png` | 288x336 | PNG | Farmer, harvest frame 1 | Tool animation | Yes |
| `farmer_hoe_0.png` | 288x336 | PNG | Farmer, hoe frame 0 | Tool animation | Yes |
| `farmer_hoe_1.png` | 288x336 | PNG | Farmer, hoe frame 1 | Tool animation | Yes |
| `farmer_sow_0.png` | 288x336 | PNG | Farmer, sow frame 0 | Tool animation | Yes |
| `farmer_sow_1.png` | 288x336 | PNG | Farmer, sow frame 1 | Tool animation | Yes |
| `farmer_water_0.png` | 288x336 | PNG | Farmer, water frame 0 | Tool animation | Yes |
| `farmer_water_1.png` | 288x336 | PNG | Farmer, water frame 1 | Tool animation | Yes |

### `assets/sprites/crops/`

| File | Size | Format | Description | Usage | Integrated |
|---|---|---|---|---|---|
| `carrot_growing.png` | 288x252 | PNG | Carrot growing | Crop stage | Yes |
| `carrot_ripe.png` | 288x252 | PNG | Carrot ripe | Crop stage | Yes |
| `corn_growing.png` | 288x252 | PNG | Corn growing | Crop stage | Yes |
| `corn_ripe.png` | 288x252 | PNG | Corn ripe | Crop stage | Yes |
| `potato_growing.png` | 288x252 | PNG | Potato growing | Crop stage | Yes |
| `potato_ripe.png` | 288x252 | PNG | Potato ripe | Crop stage | Yes |
| `pumpkin_growing.png` | 288x252 | PNG | Pumpkin growing | Crop stage | Yes |
| `pumpkin_ripe.png` | 288x252 | PNG | Pumpkin ripe | Crop stage | Yes |
| `sprout.png` | 288x252 | PNG | Young shoots | First crop stage | Yes |
| `tomato_growing.png` | 288x252 | PNG | Tomato growing | Crop stage | Yes |
| `tomato_ripe.png` | 288x252 | PNG | Tomato ripe | Crop stage | Yes |
| `wheat_growing.png` | 288x252 | PNG | Wheat growing | Crop stage | Yes |
| `wheat_ripe.png` | 288x252 | PNG | Wheat ripe | Crop stage | Yes |
| `strawberry_growing.png` | 288x252 | PNG | Strawberry growing | Crop stage | Yes |
| `strawberry_ripe.png` | 288x252 | PNG | Strawberry ripe | Crop stage | Yes |
| `sunflower_growing.png` | 288x252 | PNG | Sunflower growing | Crop stage | Yes |
| `sunflower_ripe.png` | 288x252 | PNG | Sunflower ripe | Crop stage | Yes |
| `cabbage_growing.png` | 288x252 | PNG | Cabbage growing | Crop stage | Yes |
| `cabbage_ripe.png` | 288x252 | PNG | Cabbage ripe | Crop stage | Yes |

### `assets/sprites/props/`

| File | Size | Format | Description | Usage | Integrated |
|---|---|---|---|---|---|
| `bench.png` | 288x396 | PNG | Bench | Placeable decoration | Yes |
| `fence.png` | 288x396 | PNG | Fence | Placeable decoration | Yes |
| `flowerbed.png` | 288x396 | PNG | Flowerbed | Placeable decoration | Yes |
| `rock.png` | 288x396 | PNG | Rock | Placeable decoration | Yes |
| `scarecrow.png` | 288x396 | PNG | Scarecrow | Placeable decoration | Yes |
| `tree_apple.png` | 288x396 | PNG | Tree apple | Forest and farm trees | Yes |
| `tree_birch.png` | 288x396 | PNG | Tree birch | Forest and farm trees | Yes |
| `tree_oak.png` | 288x396 | PNG | Tree oak | Forest and farm trees | Yes |
| `tree_pine.png` | 288x396 | PNG | Tree pine | Forest and farm trees | Yes |
| `well.png` | 288x396 | PNG | Well | Placeable decoration | Yes |
| `path.png` | 288x396 | PNG | Stone path | Placeable decoration | Yes |
| `gate.png` | 288x396 | PNG | Wooden gate | Placeable decoration | Yes |
| `orchard_apple.png` | 288x396 | PNG | Apple tree | Fruit tree | Yes |
| `orchard_apple_ripe.png` | 288x396 | PNG | Apple tree, with fruit | Fruit tree | Yes |
| `orchard_cherry.png` | 288x396 | PNG | Cherry tree | Fruit tree | Yes |
| `orchard_cherry_ripe.png` | 288x396 | PNG | Cherry tree, with fruit | Fruit tree | Yes |
| `orchard_orange.png` | 288x396 | PNG | Orange tree | Fruit tree | Yes |
| `orchard_orange_ripe.png` | 288x396 | PNG | Orange tree, with fruit | Fruit tree | Yes |
| `beehive.png` | 288x396 | PNG | Beehive | Placeable hive | Yes |
| `beehive_ripe.png` | 288x396 | PNG | Beehive with honey and bees | Hive ready to collect | Yes |
| `board.png` | 288x396 | PNG | Orders notice board | Opens the orders | Yes |
| `sprinkler.png` | 288x396 | PNG | Sprinkler | Waters crops nearby | Yes |

### `assets/tiles/`

| File | Size | Format | Description | Usage | Integrated |
|---|---|---|---|---|---|
| `grass_0.png` | 288x180 | PNG | Grass 0 | Ground tile | Yes |
| `grass_1.png` | 288x180 | PNG | Grass 1 | Ground tile | Yes |
| `grass_2.png` | 288x180 | PNG | Grass 2 | Ground tile | Yes |
| `grass_3.png` | 288x180 | PNG | Grass 3 | Ground tile | Yes |
| `sand_0.png` | 288x180 | PNG | Sand 0 | Ground tile | Yes |
| `sand_1.png` | 288x180 | PNG | Sand 1 | Ground tile | Yes |
| `sea.png` | 1728x180 | PNG | Sea | Ground tile | Yes |
| `shoreline.png` | 1728x180 | PNG | Shoreline | Ground tile | Yes |
| `soil.png` | 288x180 | PNG | Soil | Ground tile | Yes |
| `soil_wet.png` | 288x180 | PNG | Soil wet | Ground tile | Yes |

### `assets/ui/`

| File | Size | Format | Description | Usage | Integrated |
|---|---|---|---|---|---|
| `backdrop.svg` | 96x96 | SVG | Backdrop | Interface skin or backdrop | Yes |
| `button.svg` | 32x32 | SVG | Button | Interface skin or backdrop | Yes |
| `button_disabled.svg` | 32x32 | SVG | Button disabled | Interface skin or backdrop | Yes |
| `button_hover.svg` | 32x32 | SVG | Button hover | Interface skin or backdrop | Yes |
| `button_pressed.svg` | 32x32 | SVG | Button pressed | Interface skin or backdrop | Yes |
| `crop_carrot.svg` | 24x24 | SVG | Carrot icon | Shop, bag and ready markers | Yes |
| `crop_corn.svg` | 24x24 | SVG | Corn icon | Shop, bag and ready markers | Yes |
| `crop_potato.svg` | 24x24 | SVG | Potato icon | Shop, bag and ready markers | Yes |
| `crop_pumpkin.svg` | 24x24 | SVG | Pumpkin icon | Shop, bag and ready markers | Yes |
| `crop_tomato.svg` | 24x24 | SVG | Tomato icon | Shop, bag and ready markers | Yes |
| `crop_wheat.svg` | 24x24 | SVG | Wheat icon | Shop, bag and ready markers | Yes |
| `focus.svg` | 32x32 | SVG | Focus | Interface skin or backdrop | Yes |
| `grabber.svg` | 12x18 | SVG | Grabber | Interface skin or backdrop | Yes |
| `grabber_hover.svg` | 12x18 | SVG | Grabber hover | Interface skin or backdrop | Yes |
| `icon_bag.svg` | 14x14 | SVG | Bag icon | Toolbar, HUD or layout editor | Yes |
| `icon_build.svg` | 14x14 | SVG | Build icon | Toolbar, HUD or layout editor | Yes |
| `icon_cancel.svg` | 14x14 | SVG | Cancel icon | Toolbar, HUD or layout editor | Yes |
| `icon_coin.svg` | 14x14 | SVG | Coin icon | Toolbar, HUD or layout editor | Yes |
| `icon_done.svg` | 14x14 | SVG | Done icon | Toolbar, HUD or layout editor | Yes |
| `icon_edit.svg` | 14x14 | SVG | Edit icon | Toolbar, HUD or layout editor | Yes |
| `icon_hand.svg` | 14x14 | SVG | Hand icon | Toolbar, HUD or layout editor | Yes |
| `icon_hoe.svg` | 14x14 | SVG | Hoe icon | Toolbar, HUD or layout editor | Yes |
| `icon_rotate.svg` | 14x14 | SVG | Rotate icon | Toolbar, HUD or layout editor | Yes |
| `icon_seed.svg` | 14x14 | SVG | Seed icon | Toolbar, HUD or layout editor | Yes |
| `icon_shop.svg` | 14x14 | SVG | Shop icon | Toolbar, HUD or layout editor | Yes |
| `icon_water.svg` | 14x14 | SVG | Water icon | Toolbar, HUD or layout editor | Yes |
| `item_bread.svg` | 24x24 | SVG | Bread icon | Shop, bag and ready markers | Yes |
| `item_cheese.svg` | 24x24 | SVG | Cheese icon | Shop, bag and ready markers | Yes |
| `item_cloth.svg` | 24x24 | SVG | Cloth icon | Shop, bag and ready markers | Yes |
| `item_egg.svg` | 24x24 | SVG | Egg icon | Shop, bag and ready markers | Yes |
| `item_flour.svg` | 24x24 | SVG | Flour icon | Shop, bag and ready markers | Yes |
| `item_milk.svg` | 24x24 | SVG | Milk icon | Shop, bag and ready markers | Yes |
| `item_truffle.svg` | 24x24 | SVG | Truffle icon | Shop, bag and ready markers | Yes |
| `item_wool.svg` | 24x24 | SVG | Wool icon | Shop, bag and ready markers | Yes |
| `panel.svg` | 32x32 | SVG | Panel | Interface skin or backdrop | Yes |
| `slider_fill.svg` | 16x12 | SVG | Slider fill | Interface skin or backdrop | Yes |
| `slider_track.svg` | 16x12 | SVG | Slider track | Interface skin or backdrop | Yes |
| `toggle_off.svg` | 30x16 | SVG | Toggle off | Interface skin or backdrop | Yes |
| `toggle_on.svg` | 30x16 | SVG | Toggle on | Interface skin or backdrop | Yes |
| `crop_strawberry.svg` | 24x24 | SVG | Strawberry icon | Shop, bag and ready markers | Yes |
| `crop_sunflower.svg` | 24x24 | SVG | Sunflower icon | Shop, bag and ready markers | Yes |
| `crop_cabbage.svg` | 24x24 | SVG | Cabbage icon | Shop, bag and ready markers | Yes |
| `item_cornmeal.svg` | 24x24 | SVG | Cornmeal icon | Shop, bag, orders and ready markers | Yes |
| `item_butter.svg` | 24x24 | SVG | Butter icon | Shop, bag, orders and ready markers | Yes |
| `item_pie.svg` | 24x24 | SVG | Pie icon | Shop, bag, orders and ready markers | Yes |
| `item_cake.svg` | 24x24 | SVG | Cake icon | Shop, bag, orders and ready markers | Yes |
| `item_sweater.svg` | 24x24 | SVG | Sweater icon | Shop, bag, orders and ready markers | Yes |
| `item_oil.svg` | 24x24 | SVG | Oil icon | Shop, bag, orders and ready markers | Yes |
| `item_juice.svg` | 24x24 | SVG | Juice icon | Shop, bag, orders and ready markers | Yes |
| `item_apple.svg` | 24x24 | SVG | Apple icon | Shop, bag, orders and ready markers | Yes |
| `item_orange.svg` | 24x24 | SVG | Orange icon | Shop, bag, orders and ready markers | Yes |
| `item_cherry.svg` | 24x24 | SVG | Cherry icon | Shop, bag, orders and ready markers | Yes |
| `item_jam.svg` | 24x24 | SVG | Jam icon | Shop, bag, orders and ready markers | Yes |
| `item_soup.svg` | 24x24 | SVG | Soup icon | Shop, bag, orders and ready markers | Yes |
| `item_honey.svg` | 24x24 | SVG | Honey icon | Shop, bag, orders and ready markers | Yes |
| `item_sardine.svg` | 24x24 | SVG | Sardine icon | Shop, bag, orders and ready markers | Yes |
| `item_bass.svg` | 24x24 | SVG | Bass icon | Shop, bag, orders and ready markers | Yes |
| `item_salmon.svg` | 24x24 | SVG | Salmon icon | Shop, bag, orders and ready markers | Yes |
| `item_goldfish.svg` | 24x24 | SVG | Goldfish icon | Shop, bag, orders and ready markers | Yes |
| `item_stew.svg` | 24x24 | SVG | Stew icon | Shop, bag, orders and ready markers | Yes |
| `item_bait.svg` | 24x24 | SVG | Bait icon | Shop, bag, orders and ready markers | Yes |
| `icon_xp.svg` | 14x14 | SVG | XP star icon | Toolbar, HUD and effects | Yes |
| `icon_gem.svg` | 14x14 | SVG | Gem icon | Toolbar, HUD and effects | Yes |
| `icon_orders.svg` | 14x14 | SVG | Orders icon | Toolbar, HUD and effects | Yes |
| `icon_fertilizer.svg` | 14x14 | SVG | Fertilizer icon | Toolbar, HUD and effects | Yes |
| `icon_heart.svg` | 14x14 | SVG | Heart icon | Toolbar, HUD and effects | Yes |

## Pixel art library (`tmp-sprites/`)

An earlier set, not used by the game. `tmp-sprites/README.md` marks it as reference only.
Each sprite is a PNG sheet (frames left to right) with `.ase`, preview and, if animated, GIF files.
Integrating any of it needs approval, a nearest-neighbour import and a manifest entry in `assets/`.

### animals — 168 sprites

Idle, walk, eat and sleep, facing SE and SW.

| Name | Frame size | Sheets | Integrated |
|---|---|---|---|
| `bee` | 32x32 | 4 | No |
| `butterfly` | 32x32 | 4 | No |
| `cat` | 32x32 | 6 | No |
| `chick` | 32x32 | 8 | No |
| `chicken` | 32x32 | 8 | No |
| `cow` | 48x40 | 8 | No |
| `crow` | 32x32 | 8 | No |
| `dog` | 32x32 | 6 | No |
| `donkey` | 48x40 | 8 | No |
| `duck` | 32x32 | 8 | No |
| `fish` | 32x32 | 6 | No |
| `frog` | 32x32 | 6 | No |
| `goat` | 32x32 | 8 | No |
| `goose` | 32x32 | 8 | No |
| `horse` | 48x40 | 8 | No |
| `llama` | 48x40 | 8 | No |
| `mouse` | 32x32 | 8 | No |
| `pig` | 32x32 | 8 | No |
| `rabbit` | 32x32 | 8 | No |
| `rooster` | 32x32 | 8 | No |
| `sheep` | 32x32 | 8 | No |
| `sheep_sheared` | 32x32 | 8 | No |
| `turkey` | 32x32 | 8 | No |

### characters — 88 sprites

Farmers (with tool actions) and townsfolk.

| Name | Frame size | Sheets | Integrated |
|---|---|---|---|
| `baker` | 32x48 | 4 | No |
| `beekeeper` | 32x48 | 4 | No |
| `blacksmith` | 32x48 | 4 | No |
| `child` | 32x48 | 4 | No |
| `elder` | 32x48 | 4 | No |
| `farmer_f` | 32x48 | 22 | No |
| `farmer_m` | 32x48 | 22 | No |
| `fisher` | 32x48 | 4 | No |
| `kid_with_dog` | 32x48 | 4 | No |
| `mayor` | 32x48 | 4 | No |
| `merchant` | 32x48 | 4 | No |
| `miller` | 32x48 | 4 | No |
| `shepherd` | 32x48 | 4 | No |

### buildings — 26 sprites

Village and farm buildings, several with smoke or moving parts.

| Name | Frame size | Sheets | Integrated |
|---|---|---|---|
| `bakery` | 96x62 | 1 | No |
| `barn` | 144x90 | 1 | No |
| `beehives` | 96x57 | 1 | No |
| `blacksmith` | 96x87 | 1 | No |
| `bridge` | 144x70 | 1 | No |
| `chicken_coop` | 96x62 | 1 | No |
| `compost_bin` | 48x33 | 1 | No |
| `cottage` | 96x81 | 1 | No |
| `dock` | 96x50 | 1 | No |
| `farmhouse` | 144x105 | 1 | No (smooth version in `assets/`) |
| `fisher_hut` | 96x87 | 1 | No |
| `general_store` | 144x108 | 1 | No |
| `greenhouse` | 96x56 | 1 | No |
| `inn` | 144x116 | 1 | No |
| `market_stall` | 96x64 | 1 | No |
| `mill_house` | 96x81 | 1 | No |
| `pig_sty` | 96x60 | 1 | No |
| `silo` | 96x102 | 1 | No |
| `stable` | 144x84 | 1 | No |
| `storage_shed` | 96x62 | 1 | No |
| `tool_shed` | 96x62 | 1 | No |
| `town_hall` | 144x122 | 1 | No |
| `water_mill` | 144x86 | 1 | No |
| `water_tower` | 96x100 | 1 | No |
| `well` | 48x56 | 1 | No |
| `windmill` | 96x105 | 1 | No |

### crops — 139 sprites

16 crops with five growth stages, sway and withered; icons, seed bags, effects.

| Name | Frame size | Sheets | Integrated |
|---|---|---|---|
| `cabbage` | 48x42 | 7 | No |
| `carrot` | 48x42 | 7 | No (smooth version in `assets/`) |
| `corn` | 48x60 | 7 | No (smooth version in `assets/`) |
| `cotton` | 48x45 | 7 | No |
| `fx_ready_sparkle` | 16x24 | 1 | No |
| `fx_water_splash` | 48x42 | 1 | No |
| `grapes` | 48x54 | 7 | No |
| `icon_cabbage` | 16x16 | 1 | No |
| `icon_carrot` | 16x16 | 1 | No |
| `icon_corn` | 16x16 | 1 | No |
| `icon_cotton` | 16x16 | 1 | No |
| `icon_grapes` | 16x16 | 1 | No |
| `icon_lettuce` | 16x16 | 1 | No |
| `icon_onion` | 16x16 | 1 | No |
| `icon_pepper` | 16x16 | 1 | No |
| `icon_potato` | 16x16 | 1 | No |
| `icon_pumpkin` | 16x16 | 1 | No |
| `icon_rice` | 16x16 | 1 | No |
| `icon_strawberry` | 16x16 | 1 | No |
| `icon_sunflower` | 16x16 | 1 | No |
| `icon_tomato` | 16x16 | 1 | No |
| `icon_wheat` | 16x16 | 1 | No |
| `lettuce` | 48x42 | 7 | No |
| `onion` | 48x42 | 7 | No |
| `pepper` | 48x42 | 7 | No |
| `potato` | 48x42 | 7 | No (smooth version in `assets/`) |
| `pumpkin` | 48x42 | 7 | No (smooth version in `assets/`) |
| `rice` | 48x42 | 7 | No |
| `seeds_cabbage` | 16x16 | 1 | No |
| `seeds_carrot` | 16x16 | 1 | No |
| `seeds_corn` | 16x16 | 1 | No |
| `seeds_cotton` | 16x16 | 1 | No |
| `seeds_grapes` | 16x16 | 1 | No |
| `seeds_lettuce` | 16x16 | 1 | No |
| `seeds_onion` | 16x16 | 1 | No |
| `seeds_pepper` | 16x16 | 1 | No |
| `seeds_potato` | 16x16 | 1 | No |
| `seeds_pumpkin` | 16x16 | 1 | No |
| `seeds_rice` | 16x16 | 1 | No |
| `seeds_strawberry` | 16x16 | 1 | No |
| `seeds_sunflower` | 16x16 | 1 | No |
| `seeds_tomato` | 16x16 | 1 | No |
| `seeds_wheat` | 16x16 | 1 | No |
| `strawberry` | 48x42 | 7 | No |
| `sunflower` | 48x63 | 7 | No |
| `tomato` | 48x45 | 7 | No (smooth version in `assets/`) |
| `weeds` | 48x42 | 1 | No |
| `weeds_overlay` | 48x42 | 1 | No |
| `wheat` | 48x42 | 7 | No (smooth version in `assets/`) |

### props — 116 sprites

Trees, plants, rocks, fences, gates, furniture, vehicles, tools.

| Name | Frame size | Sheets | Integrated |
|---|---|---|---|
| `barrel` | 20x24 | 1 | No |
| `barrel_water` | 20x24 | 1 | No |
| `beehive_box` | 20x26 | 1 | No |
| `beehive_skep` | 20x26 | 1 | No |
| `bench_a` | 26x22 | 1 | No |
| `bench_b` | 26x22 | 1 | No |
| `berry_bush_blue` | 24x21 | 1 | No |
| `berry_bush_empty` | 24x21 | 1 | No |
| `berry_bush_red` | 24x21 | 1 | No |
| `boulder` | 36x30 | 1 | No |
| `boulder_mossy` | 36x30 | 1 | No |
| `bush` | 24x21 | 1 | No |
| `bush_large` | 36x27 | 1 | No |
| `campfire` | 26x26 | 1 | No |
| `campfire_out` | 26x26 | 1 | No |
| `cart` | 62x31 | 1 | No |
| `cart_hay` | 62x31 | 1 | No |
| `cart_pumpkins` | 62x31 | 1 | No |
| `chair_a` | 14x19 | 1 | No |
| `chair_a_back` | 18x21 | 1 | No |
| `chair_b` | 14x19 | 1 | No |
| `chair_b_back` | 18x21 | 1 | No |
| `crate` | 28x25 | 1 | No |
| `crate_apples` | 28x25 | 1 | No |
| `crate_stack` | 28x33 | 1 | No |
| `fence_picket_a` | 48x36 | 1 | No |
| `fence_picket_b` | 48x36 | 1 | No |
| `fence_picket_corner_ne_se` | 48x36 | 1 | No |
| `fence_picket_corner_nw_ne` | 48x36 | 1 | No |
| `fence_picket_corner_se_sw` | 48x36 | 1 | No |
| `fence_picket_corner_sw_nw` | 48x36 | 1 | No |
| `fence_stone_a` | 48x36 | 1 | No |
| `fence_stone_b` | 48x36 | 1 | No |
| `fence_stone_corner_ne_se` | 48x36 | 1 | No |
| `fence_stone_corner_nw_ne` | 48x36 | 1 | No |
| `fence_stone_corner_se_sw` | 48x36 | 1 | No |
| `fence_stone_corner_sw_nw` | 48x36 | 1 | No |
| `fence_stone_pillar` | 48x36 | 1 | No |
| `fence_wood_a` | 48x36 | 1 | No |
| `fence_wood_b` | 48x36 | 1 | No |
| `fence_wood_corner_ne_se` | 48x36 | 1 | No |
| `fence_wood_corner_nw_ne` | 48x36 | 1 | No |
| `fence_wood_corner_se_sw` | 48x36 | 1 | No |
| `fence_wood_corner_sw_nw` | 48x36 | 1 | No |
| `fence_wood_post` | 48x36 | 1 | No |
| `fishing_boat` | 60x43 | 1 | No |
| `flower_bluebell` | 24x22 | 1 | No |
| `flower_daisy` | 24x22 | 1 | No |
| `flower_poppy` | 24x22 | 1 | No |
| `flower_sunflower` | 18x30 | 1 | No |
| `flower_tulip_red` | 24x22 | 1 | No |
| `flower_tulip_yellow` | 24x22 | 1 | No |
| `flower_wildflowers` | 24x22 | 1 | No |
| `gate_stone_a` | 48x36 | 1 | No |
| `gate_stone_b` | 48x36 | 1 | No |
| `gate_wood_a` | 48x36 | 1 | No |
| `gate_wood_b` | 48x36 | 1 | No |
| `grass_tall` | 24x21 | 1 | No |
| `hay_bale` | 30x24 | 1 | No |
| `hay_bale_round` | 32x27 | 1 | No |
| `haystack` | 38x33 | 1 | No |
| `lamp_post` | 16x40 | 1 | No |
| `lamp_post_off` | 16x40 | 1 | No |
| `log_a` | 36x24 | 1 | No |
| `log_b` | 36x24 | 1 | No |
| `log_pile` | 36x27 | 1 | No |
| `mailbox` | 16x21 | 1 | No |
| `mailbox_flag` | 16x21 | 1 | No |
| `mushroom_brown` | 24x20 | 1 | No |
| `mushroom_red` | 24x20 | 1 | No |
| `notice_board` | 28x33 | 1 | No |
| `picnic_table_a` | 36x26 | 1 | No |
| `picnic_table_b` | 36x26 | 1 | No |
| `plow` | 56x25 | 1 | No |
| `pumpkin` | 20x16 | 1 | No (smooth version in `assets/`) |
| `pumpkin_large` | 20x16 | 1 | No |
| `pumpkin_pile` | 30x20 | 1 | No |
| `rock_cluster` | 30x18 | 1 | No |
| `rock_medium` | 24x18 | 1 | No |
| `rock_small` | 20x14 | 1 | No |
| `rowboat` | 44x26 | 1 | No |
| `sack` | 22x24 | 1 | No |
| `sack_flour` | 22x24 | 1 | No |
| `sack_pile` | 30x22 | 1 | No |
| `scarecrow` | 26x38 | 1 | No |
| `signpost` | 28x33 | 1 | No |
| `signpost_arrows` | 28x33 | 1 | No |
| `stool` | 14x16 | 1 | No |
| `stump` | 24x21 | 1 | No |
| `stump_axe` | 24x21 | 1 | No |
| `table_cloth` | 30x24 | 1 | No |
| `table_round` | 22x20 | 1 | No |
| `table_square` | 28x24 | 1 | No |
| `tent` | 50x31 | 1 | No |
| `tent_canvas` | 50x31 | 1 | No |
| `tool_axe` | 16x16 | 1 | No |
| `tool_fishing_rod` | 16x16 | 1 | No |
| `tool_hammer` | 16x16 | 1 | No |
| `tool_hoe` | 16x16 | 1 | No |
| `tool_pickaxe` | 16x16 | 1 | No |
| `tool_pitchfork` | 16x16 | 1 | No |
| `tool_scythe` | 16x16 | 1 | No |
| `tool_shovel` | 16x16 | 1 | No |
| `tool_sickle` | 16x16 | 1 | No |
| `tool_watering_can` | 16x16 | 1 | No |
| `tractor` | 40x41 | 1 | No |
| `tree_apple` | 48x66 | 1 | No (smooth version in `assets/`) |
| `tree_birch` | 48x66 | 1 | No (smooth version in `assets/`) |
| `tree_cherry` | 48x66 | 1 | No |
| `tree_oak` | 48x66 | 1 | No (smooth version in `assets/`) |
| `tree_palm` | 48x66 | 1 | No |
| `tree_pine` | 48x66 | 1 | No (smooth version in `assets/`) |
| `tree_willow` | 48x66 | 1 | No |
| `wheelbarrow` | 36x22 | 1 | No |
| `wheelbarrow_hay` | 36x22 | 1 | No |
| `wheelbarrow_soil` | 36x22 | 1 | No |

### terrain — 18 sprites

Ground, path, pond, cliff and water tiles.

| Name | Frame size | Sheets | Integrated |
|---|---|---|---|
| `cliff` | 48x42 | 1 | No |
| `cobble` | 48x30 | 1 | No |
| `dirt` | 48x30 | 1 | No |
| `farmpath` | 48x30 | 1 | No |
| `farmpath_ne` | 48x30 | 1 | No |
| `grass` | 48x30 | 1 | No (smooth version in `assets/`) |
| `meadow` | 48x30 | 1 | No |
| `pond_corner` | 48x30 | 1 | No |
| `pond_inner` | 48x30 | 1 | No |
| `pond_se` | 48x30 | 1 | No |
| `pond_sw` | 48x30 | 1 | No |
| `sand` | 48x30 | 1 | No (smooth version in `assets/`) |
| `sea` | 48x30 | 1 | No (smooth version in `assets/`) |
| `shoreline` | 48x30 | 1 | No (smooth version in `assets/`) |
| `stone` | 48x30 | 1 | No |
| `tilled` | 48x30 | 1 | No |
| `tilled_wet` | 48x30 | 1 | No |
| `water` | 48x30 | 1 | No (smooth version in `assets/`) |

### ui — 19 sprites

Superseded pixel interface.

| Name | Frame size | Sheets | Integrated |
|---|---|---|---|
| `backdrop` | 32x32 | 1 | No (smooth version in `assets/`) |
| `button` | 16x16 | 1 | No (smooth version in `assets/`) |
| `button_disabled` | 16x16 | 1 | No (smooth version in `assets/`) |
| `button_hover` | 16x16 | 1 | No (smooth version in `assets/`) |
| `button_pressed` | 16x16 | 1 | No (smooth version in `assets/`) |
| `focus` | 16x16 | 1 | No (smooth version in `assets/`) |
| `font` | 96x48 | 1 | No |
| `grabber` | 10x14 | 1 | No (smooth version in `assets/`) |
| `grabber_hover` | 10x14 | 1 | No (smooth version in `assets/`) |
| `icon_cancel` | 12x12 | 1 | No (smooth version in `assets/`) |
| `icon_coin` | 12x12 | 1 | No (smooth version in `assets/`) |
| `icon_done` | 12x12 | 1 | No (smooth version in `assets/`) |
| `icon_edit` | 12x12 | 1 | No (smooth version in `assets/`) |
| `icon_rotate` | 12x12 | 1 | No (smooth version in `assets/`) |
| `panel` | 16x16 | 1 | No (smooth version in `assets/`) |
| `slider_fill` | 12x12 | 1 | No (smooth version in `assets/`) |
| `slider_track` | 12x12 | 1 | No (smooth version in `assets/`) |
| `toggle_off` | 24x12 | 1 | No (smooth version in `assets/`) |
| `toggle_on` | 24x12 | 1 | No (smooth version in `assets/`) |

### weather — 4 sprites

Clouds and a sun icon.

| Name | Frame size | Sheets | Integrated |
|---|---|---|---|
| `cloud_large` | 64x32 | 1 | No |
| `cloud_medium` | 48x24 | 1 | No |
| `cloud_small` | 32x16 | 1 | No |
| `hud_sun` | 16x16 | 1 | No |

## Still missing

- Bridges, tree growth stages and seasonal variants (the sprite rules rule out season variants unless asked)

## Known flaw

- `fence.png` and `gate.png`: the end of the right-hand post is clipped by a few pixels.

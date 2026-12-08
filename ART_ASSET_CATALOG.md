# Art asset catalog

## Art direction

Taken from the art the game currently uses (`assets/`).

- **Style:** pixel art, made from the vector drawings by `tmp-sprites/tools/pixelize.gd`: hard edges, up to 16 colours per sprite, darkened edge pixels, flat shadows.
- **Perspective:** 2:1 isometric. Tile 64x32 (texture 64x40 with the edge), one texture pixel per world unit.
- **Outlines:** thin dark outlines on objects and icons; none on ground tiles.
- **Lighting:** from the top-left, with a soft oval shadow under trees and plants.
- **Palette:** saturated leaf greens, warm browns, terracotta roofs, sand yellow, mid blue water. UI in wood browns with gold highlights.
- **Anchoring:** objects stand on the bottom-centre of their footprint; crops share one 64x56 canvas; props and trees 64x88; large buildings 192x160.
- **UI:** rounded wooden panels and buttons, gold focus ring, large simple icons.
- **Sources:** SVGs in `tmp-sprites/*/detail`, `*/hd` and `ui/hd`, built by `tmp-sprites/tools/`.

## In the game (`assets/`)

All files below are loaded by the game.

### `assets/sprites/animals/`

| File | Size | Format | Description | Usage | Integrated |
|---|---|---|---|---|---|
| `chicken_0.png` | 26x23 | PNG | Chicken, frame 0 | Roams beside its building | Yes |
| `chicken_1.png` | 26x23 | PNG | Chicken, frame 1 | Roams beside its building | Yes |
| `cow_0.png` | 42x38 | PNG | Cow, frame 0 | Roams beside its building | Yes |
| `cow_1.png` | 42x38 | PNG | Cow, frame 1 | Roams beside its building | Yes |
| `pig_0.png` | 33x31 | PNG | Pig, frame 0 | Roams beside its building | Yes |
| `pig_1.png` | 33x31 | PNG | Pig, frame 1 | Roams beside its building | Yes |
| `sheep_0.png` | 35x32 | PNG | Sheep, frame 0 | Roams beside its building | Yes |
| `sheep_1.png` | 35x32 | PNG | Sheep, frame 1 | Roams beside its building | Yes |
| `dog_0.png` | 27x25 | PNG | Farm dog, frame 0 | Follows the farmer | Yes |
| `dog_1.png` | 27x25 | PNG | Farm dog, frame 1 | Follows the farmer | Yes |

### `assets/sprites/buildings/`

| File | Size | Format | Description | Usage | Integrated |
|---|---|---|---|---|---|
| `bakery.png` | 192x160 | PNG | Bakery | Placeable building | Yes |
| `barn.png` | 192x160 | PNG | Cow barn | Placeable building | Yes |
| `coop.png` | 192x160 | PNG | Chicken coop | Placeable building | Yes |
| `dairy.png` | 192x160 | PNG | Dairy | Placeable building | Yes |
| `farmhouse.png` | 192x140 | PNG | Home | Home, movable | Yes |
| `fold.png` | 192x160 | PNG | Sheep fold | Placeable building | Yes |
| `loom.png` | 192x160 | PNG | Weaving house | Placeable building | Yes |
| `mill.png` | 192x160 | PNG | Windmill | Placeable building | Yes |
| `silo.png` | 192x160 | PNG | Silo | Placeable building | Yes |
| `sty.png` | 192x160 | PNG | Pig sty | Placeable building | Yes |
| `pond.png` | 192x160 | PNG | Pond with lilies and reeds | Placeable decoration | Yes |
| `kitchen.png` | 192x160 | PNG | Kitchen | Placeable building | Yes |

### `assets/sprites/characters/`

| File | Size | Format | Description | Usage | Integrated |
|---|---|---|---|---|---|
| `bren_0.png` | 32x45 | PNG | Old Bren, frame 0 | Villager with goals | Yes |
| `bren_1.png` | 32x45 | PNG | Old Bren, frame 1 | Villager with goals | Yes |
| `farmer_0.png` | 32x45 | PNG | Farmer, frame 0 | Walks the farm | Yes |
| `farmer_1.png` | 32x45 | PNG | Farmer, frame 1 | Walks the farm | Yes |
| `mara_0.png` | 32x45 | PNG | Mara, market trader, frame 0 | Villager with goals | Yes |
| `mara_1.png` | 32x45 | PNG | Mara, market trader, frame 1 | Villager with goals | Yes |
| `pip_0.png` | 32x45 | PNG | Pip, frame 0 | Villager with goals | Yes |
| `pip_1.png` | 32x45 | PNG | Pip, frame 1 | Villager with goals | Yes |
| `farmer_harvest_0.png` | 38x45 | PNG | Farmer, harvest frame 0 | Tool animation | Yes |
| `farmer_harvest_1.png` | 38x45 | PNG | Farmer, harvest frame 1 | Tool animation | Yes |
| `farmer_hoe_0.png` | 38x45 | PNG | Farmer, hoe frame 0 | Tool animation | Yes |
| `farmer_hoe_1.png` | 38x45 | PNG | Farmer, hoe frame 1 | Tool animation | Yes |
| `farmer_sow_0.png` | 38x45 | PNG | Farmer, sow frame 0 | Tool animation | Yes |
| `farmer_sow_1.png` | 38x45 | PNG | Farmer, sow frame 1 | Tool animation | Yes |
| `farmer_water_0.png` | 38x45 | PNG | Farmer, water frame 0 | Tool animation | Yes |
| `farmer_water_1.png` | 38x45 | PNG | Farmer, water frame 1 | Tool animation | Yes |

### `assets/sprites/crops/`

| File | Size | Format | Description | Usage | Integrated |
|---|---|---|---|---|---|
| `carrot_growing.png` | 64x56 | PNG | Carrot growing | Crop stage | Yes |
| `carrot_ripe.png` | 64x56 | PNG | Carrot ripe | Crop stage | Yes |
| `corn_growing.png` | 64x56 | PNG | Corn growing | Crop stage | Yes |
| `corn_ripe.png` | 64x56 | PNG | Corn ripe | Crop stage | Yes |
| `potato_growing.png` | 64x56 | PNG | Potato growing | Crop stage | Yes |
| `potato_ripe.png` | 64x56 | PNG | Potato ripe | Crop stage | Yes |
| `pumpkin_growing.png` | 64x56 | PNG | Pumpkin growing | Crop stage | Yes |
| `pumpkin_ripe.png` | 64x56 | PNG | Pumpkin ripe | Crop stage | Yes |
| `sprout.png` | 64x56 | PNG | Young shoots | First crop stage | Yes |
| `tomato_growing.png` | 64x56 | PNG | Tomato growing | Crop stage | Yes |
| `tomato_ripe.png` | 64x56 | PNG | Tomato ripe | Crop stage | Yes |
| `wheat_growing.png` | 64x56 | PNG | Wheat growing | Crop stage | Yes |
| `wheat_ripe.png` | 64x56 | PNG | Wheat ripe | Crop stage | Yes |
| `strawberry_growing.png` | 64x56 | PNG | Strawberry growing | Crop stage | Yes |
| `strawberry_ripe.png` | 64x56 | PNG | Strawberry ripe | Crop stage | Yes |
| `sunflower_growing.png` | 64x56 | PNG | Sunflower growing | Crop stage | Yes |
| `sunflower_ripe.png` | 64x56 | PNG | Sunflower ripe | Crop stage | Yes |
| `cabbage_growing.png` | 64x56 | PNG | Cabbage growing | Crop stage | Yes |
| `cabbage_ripe.png` | 64x56 | PNG | Cabbage ripe | Crop stage | Yes |

### `assets/sprites/props/`

| File | Size | Format | Description | Usage | Integrated |
|---|---|---|---|---|---|
| `bench.png` | 64x88 | PNG | Bench | Placeable decoration | Yes |
| `fence.png` | 64x88 | PNG | Fence | Placeable decoration | Yes |
| `flowerbed.png` | 64x88 | PNG | Flowerbed | Placeable decoration | Yes |
| `rock.png` | 64x88 | PNG | Rock | Placeable decoration | Yes |
| `scarecrow.png` | 64x88 | PNG | Scarecrow | Placeable decoration | Yes |
| `tree_apple.png` | 64x88 | PNG | Tree apple | Forest and farm trees | Yes |
| `tree_birch.png` | 64x88 | PNG | Tree birch | Forest and farm trees | Yes |
| `tree_oak.png` | 64x88 | PNG | Tree oak | Forest and farm trees | Yes |
| `tree_pine.png` | 64x88 | PNG | Tree pine | Forest and farm trees | Yes |
| `well.png` | 64x88 | PNG | Well | Placeable decoration | Yes |
| `path.png` | 64x88 | PNG | Stone path | Placeable decoration | Yes |
| `gate.png` | 64x88 | PNG | Wooden gate | Placeable decoration | Yes |
| `orchard_apple.png` | 64x88 | PNG | Apple tree | Fruit tree | Yes |
| `orchard_apple_ripe.png` | 64x88 | PNG | Apple tree, with fruit | Fruit tree | Yes |
| `orchard_cherry.png` | 64x88 | PNG | Cherry tree | Fruit tree | Yes |
| `orchard_cherry_ripe.png` | 64x88 | PNG | Cherry tree, with fruit | Fruit tree | Yes |
| `orchard_orange.png` | 64x88 | PNG | Orange tree | Fruit tree | Yes |
| `orchard_orange_ripe.png` | 64x88 | PNG | Orange tree, with fruit | Fruit tree | Yes |
| `beehive.png` | 64x88 | PNG | Beehive | Placeable hive | Yes |
| `beehive_ripe.png` | 64x88 | PNG | Beehive with honey and bees | Hive ready to collect | Yes |
| `board.png` | 64x88 | PNG | Orders notice board | Opens the orders | Yes |
| `sprinkler.png` | 64x88 | PNG | Sprinkler | Waters crops nearby | Yes |

### `assets/tiles/`

| File | Size | Format | Description | Usage | Integrated |
|---|---|---|---|---|---|
| `grass_0.png` | 64x40 | PNG | Grass 0 | Ground tile | Yes |
| `grass_1.png` | 64x40 | PNG | Grass 1 | Ground tile | Yes |
| `grass_2.png` | 64x40 | PNG | Grass 2 | Ground tile | Yes |
| `grass_3.png` | 64x40 | PNG | Grass 3 | Ground tile | Yes |
| `sand_0.png` | 64x40 | PNG | Sand 0 | Ground tile | Yes |
| `sand_1.png` | 64x40 | PNG | Sand 1 | Ground tile | Yes |
| `sea.png` | 384x40 | PNG | Sea | Ground tile | Yes |
| `shoreline.png` | 384x40 | PNG | Shoreline | Ground tile | Yes |
| `soil.png` | 64x40 | PNG | Soil | Ground tile | Yes |
| `soil_wet.png` | 64x40 | PNG | Soil wet | Ground tile | Yes |

### `assets/ui/`

| File | Size | Format | Description | Usage | Integrated |
|---|---|---|---|---|---|
| `backdrop.png` | 96x96 | PNG | Backdrop | Interface skin or backdrop | Yes |
| `button.png` | 32x32 | PNG | Button | Interface skin or backdrop | Yes |
| `button_disabled.png` | 32x32 | PNG | Button disabled | Interface skin or backdrop | Yes |
| `button_hover.png` | 32x32 | PNG | Button hover | Interface skin or backdrop | Yes |
| `button_pressed.png` | 32x32 | PNG | Button pressed | Interface skin or backdrop | Yes |
| `crop_carrot.png` | 24x24 | PNG | Carrot icon | Shop, bag and ready markers | Yes |
| `crop_corn.png` | 24x24 | PNG | Corn icon | Shop, bag and ready markers | Yes |
| `crop_potato.png` | 24x24 | PNG | Potato icon | Shop, bag and ready markers | Yes |
| `crop_pumpkin.png` | 24x24 | PNG | Pumpkin icon | Shop, bag and ready markers | Yes |
| `crop_tomato.png` | 24x24 | PNG | Tomato icon | Shop, bag and ready markers | Yes |
| `crop_wheat.png` | 24x24 | PNG | Wheat icon | Shop, bag and ready markers | Yes |
| `focus.png` | 32x32 | PNG | Focus | Interface skin or backdrop | Yes |
| `grabber.png` | 12x18 | PNG | Grabber | Interface skin or backdrop | Yes |
| `grabber_hover.png` | 12x18 | PNG | Grabber hover | Interface skin or backdrop | Yes |
| `icon_bag.png` | 14x14 | PNG | Bag icon | Toolbar, HUD or layout editor | Yes |
| `icon_build.png` | 14x14 | PNG | Build icon | Toolbar, HUD or layout editor | Yes |
| `icon_cancel.png` | 14x14 | PNG | Cancel icon | Toolbar, HUD or layout editor | Yes |
| `icon_coin.png` | 14x14 | PNG | Coin icon | Toolbar, HUD or layout editor | Yes |
| `icon_done.png` | 14x14 | PNG | Done icon | Toolbar, HUD or layout editor | Yes |
| `icon_edit.png` | 14x14 | PNG | Edit icon | Toolbar, HUD or layout editor | Yes |
| `icon_hand.png` | 14x14 | PNG | Hand icon | Toolbar, HUD or layout editor | Yes |
| `icon_hoe.png` | 14x14 | PNG | Hoe icon | Toolbar, HUD or layout editor | Yes |
| `icon_rotate.png` | 14x14 | PNG | Rotate icon | Toolbar, HUD or layout editor | Yes |
| `icon_seed.png` | 14x14 | PNG | Seed icon | Toolbar, HUD or layout editor | Yes |
| `icon_shop.png` | 14x14 | PNG | Shop icon | Toolbar, HUD or layout editor | Yes |
| `icon_water.png` | 14x14 | PNG | Water icon | Toolbar, HUD or layout editor | Yes |
| `item_bread.png` | 24x24 | PNG | Bread icon | Shop, bag and ready markers | Yes |
| `item_cheese.png` | 24x24 | PNG | Cheese icon | Shop, bag and ready markers | Yes |
| `item_cloth.png` | 24x24 | PNG | Cloth icon | Shop, bag and ready markers | Yes |
| `item_egg.png` | 24x24 | PNG | Egg icon | Shop, bag and ready markers | Yes |
| `item_flour.png` | 24x24 | PNG | Flour icon | Shop, bag and ready markers | Yes |
| `item_milk.png` | 24x24 | PNG | Milk icon | Shop, bag and ready markers | Yes |
| `item_truffle.png` | 24x24 | PNG | Truffle icon | Shop, bag and ready markers | Yes |
| `item_wool.png` | 24x24 | PNG | Wool icon | Shop, bag and ready markers | Yes |
| `panel.png` | 32x32 | PNG | Panel | Interface skin or backdrop | Yes |
| `slider_fill.png` | 16x12 | PNG | Slider fill | Interface skin or backdrop | Yes |
| `slider_track.png` | 16x12 | PNG | Slider track | Interface skin or backdrop | Yes |
| `toggle_off.png` | 30x16 | PNG | Toggle off | Interface skin or backdrop | Yes |
| `toggle_on.png` | 30x16 | PNG | Toggle on | Interface skin or backdrop | Yes |
| `crop_strawberry.png` | 24x24 | PNG | Strawberry icon | Shop, bag and ready markers | Yes |
| `crop_sunflower.png` | 24x24 | PNG | Sunflower icon | Shop, bag and ready markers | Yes |
| `crop_cabbage.png` | 24x24 | PNG | Cabbage icon | Shop, bag and ready markers | Yes |
| `item_cornmeal.png` | 24x24 | PNG | Cornmeal icon | Shop, bag, orders and ready markers | Yes |
| `item_butter.png` | 24x24 | PNG | Butter icon | Shop, bag, orders and ready markers | Yes |
| `item_pie.png` | 24x24 | PNG | Pie icon | Shop, bag, orders and ready markers | Yes |
| `item_cake.png` | 24x24 | PNG | Cake icon | Shop, bag, orders and ready markers | Yes |
| `item_sweater.png` | 24x24 | PNG | Sweater icon | Shop, bag, orders and ready markers | Yes |
| `item_oil.png` | 24x24 | PNG | Oil icon | Shop, bag, orders and ready markers | Yes |
| `item_juice.png` | 24x24 | PNG | Juice icon | Shop, bag, orders and ready markers | Yes |
| `item_apple.png` | 24x24 | PNG | Apple icon | Shop, bag, orders and ready markers | Yes |
| `item_orange.png` | 24x24 | PNG | Orange icon | Shop, bag, orders and ready markers | Yes |
| `item_cherry.png` | 24x24 | PNG | Cherry icon | Shop, bag, orders and ready markers | Yes |
| `item_jam.png` | 24x24 | PNG | Jam icon | Shop, bag, orders and ready markers | Yes |
| `item_soup.png` | 24x24 | PNG | Soup icon | Shop, bag, orders and ready markers | Yes |
| `item_honey.png` | 24x24 | PNG | Honey icon | Shop, bag, orders and ready markers | Yes |
| `item_sardine.png` | 24x24 | PNG | Sardine icon | Shop, bag, orders and ready markers | Yes |
| `item_bass.png` | 24x24 | PNG | Bass icon | Shop, bag, orders and ready markers | Yes |
| `item_salmon.png` | 24x24 | PNG | Salmon icon | Shop, bag, orders and ready markers | Yes |
| `item_goldfish.png` | 24x24 | PNG | Goldfish icon | Shop, bag, orders and ready markers | Yes |
| `item_stew.png` | 24x24 | PNG | Stew icon | Shop, bag, orders and ready markers | Yes |
| `item_bait.png` | 24x24 | PNG | Bait icon | Shop, bag, orders and ready markers | Yes |
| `icon_xp.png` | 14x14 | PNG | XP star icon | Toolbar, HUD and effects | Yes |
| `icon_gem.png` | 14x14 | PNG | Gem icon | Toolbar, HUD and effects | Yes |
| `icon_orders.png` | 14x14 | PNG | Orders icon | Toolbar, HUD and effects | Yes |
| `icon_fertilizer.png` | 14x14 | PNG | Fertilizer icon | Toolbar, HUD and effects | Yes |
| `icon_heart.png` | 14x14 | PNG | Heart icon | Toolbar, HUD and effects | Yes |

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

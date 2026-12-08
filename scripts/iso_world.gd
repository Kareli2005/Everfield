extends Node2D

const HOVER_FILL := Color(1, 1, 1, 0.15)
const HOVER_OUTLINE := Color(1, 1, 1, 0.6)
const BEACH_WIDTH := 2
const SEA_WIDTH := 9
# Scenery past the camera limit, wide enough to fill the screen at the furthest zoom
const BORDER := 30
const BORDER_TREE_CHANCE := 40
const LOCKED_SHADE := Color(0.05, 0.07, 0.1, 0.35)
const LOCKED_TINT := Color(0.68, 0.7, 0.76)
const BORDER_COLOR := Color(1, 0.95, 0.75, 0.45)
const OWNED_BORDER_COLOR := Color(1, 0.85, 0.3, 0.95)
const CLICK_SLOP := 8.0
const GRID_COLOR := Color(0, 0, 0, 0.22)
const PLACE_FILL := Color(0.3, 1, 0.35, 0.4)
const BLOCKED_FILL := Color(1, 0.25, 0.2, 0.45)
const LAND_XP := 25

enum Ground { GRASS, GRASS_FLOWERS, GRASS_PEBBLE, GRASS_BLOOMS, SAND, SAND_SHELLS, SEA, SHORELINE, SOIL, SOIL_WET }
const GRASSES := [Ground.GRASS, Ground.GRASS_FLOWERS, Ground.GRASS_PEBBLE, Ground.GRASS_BLOOMS]

# World art is drawn this many times larger than it appears, so it stays sharp when zoomed
const ART_SCALE := 6

const HOUSE_ART := "res://assets/sprites/buildings/farmhouse.png"
const HOUSE_SIZE := Vector2i(144, 105)
const HOUSE_TILE := Vector2i(0, 0)
# The house covers 3x3 tiles, so its bottom corner is 36px below the middle tile
const HOUSE_FOOTPRINT := 3
const HOUSE_BASE := 36

const TREE_ART := "res://assets/sprites/props/tree_%s.png"
const TREE_SIZE := Vector2i(48, 66)
const TREE_KINDS := ["oak", "apple", "pine", "birch"]
const FOREST_DEPTH := 4
const TREE_OFFSET := Vector2(-24, -63)

var hovered_tile := Vector2i.ZERO

@onready var ground_layer: TileMapLayer = $GroundLayer
@onready var object_layer: TileMapLayer = $ObjectLayer
@onready var entities: Node2D = $Entities
@onready var camera: Camera2D = $Camera2D

var shop := LandShop.new()
var editor := LayoutEditor.new(self)
var pause_menu := PauseMenu.new()
var hud: Hud
var farm_view := FarmView.new(self)
var farm_ui: FarmUi
var town_view := TownView.new(self)
var town_ui: TownUi
var sky := DayCycle.new()
var fx := Fx.new()
var _hover_overlay := Node2D.new()
var _land_overlay := Node2D.new()
var _tree_frames := {}
var _plot_trees := {}
var _press_position := Vector2.INF
# A drag that started with a tool or on a ripe crop keeps working over new tiles
var _working := false
var _worked_tile := Vector2i.ZERO


func _ready() -> void:
	_paint_ground()
	_setup_land_overlay()
	_spawn_house()
	_spawn_trees()
	_spawn_border_trees()
	# Added first so it only gets Esc when nothing else has used it
	add_child(pause_menu)
	hud = Hud.new(camera, func() -> Vector2: return editor.home_position())
	add_child(hud)
	add_child(shop)
	shop.bought.connect(_unlock_plot)
	shop.bought.connect(func(_plot: Vector2i) -> void: hud.toast("New land unlocked!"))
	add_child(editor)
	editor.rejected.connect(func() -> void: hud.toast("No room there"))
	editor.changed.connect(_hover_overlay.queue_redraw)
	editor.changed.connect(_land_overlay.queue_redraw)
	add_child(farm_view)
	add_child(town_view)
	town_view.populate()
	add_child(sky)
	sky.watered.connect(func(tiles: Array) -> void:
		for tile: Vector2i in tiles:
			farm_view.refresh(tile))
	farm_ui = FarmUi.new(hud, editor, shop.refresh_coins)
	farm_ui.fx = fx
	farm_ui.coin_target = shop.coins_label
	farm_ui.gem_target = shop.gems_label
	add_child(farm_ui)
	add_child(fx)
	farm_ui.changed.connect(_hover_overlay.queue_redraw)
	town_ui = TownUi.new(farm_ui, town_view, editor, hud)
	add_child(town_ui)
	shop.bought.connect(func(_plot: Vector2i) -> void: farm_ui.gain_xp(LAND_XP))
	camera.limit_to(ground_layer, play_area())
	camera.focus(tile_to_world(HOUSE_TILE))
	# Overlay sits above all tiles and sprites so the highlight is never hidden
	_hover_overlay.z_index = 100
	_hover_overlay.draw.connect(_draw_hover)
	add_child(_hover_overlay)


func play_area() -> Rect2i:
	var first := Vector2i.ONE * Land.first_tile()
	var end := Vector2i(Land.last_tile(), Land.last_tile() + BEACH_WIDTH + SEA_WIDTH) + Vector2i.ONE
	return Rect2i(first, end - first)


# The sea lies past the +y edge, which is the bottom-left side on screen
func _paint_ground() -> void:
	var painted := play_area().grow(BORDER)
	for x in range(painted.position.x, painted.end.x):
		for y in range(painted.position.y, painted.end.y):
			var ground := _ground_at(y)
			if ground == Ground.GRASS or ground == Ground.SAND:
				ground = _variant_of(ground, Vector2i(x, y))
			# The shoreline art faces +x, so it is mirrored to face the sea at +y
			var flip := TileSetAtlasSource.TRANSFORM_FLIP_H if ground == Ground.SHORELINE else 0
			ground_layer.set_cell(Vector2i(x, y), ground, Vector2i.ZERO, flip)


func _ground_at(y: int) -> Ground:
	var past_land := y - Land.last_tile()
	if past_land > BEACH_WIDTH + 1:
		return Ground.SEA
	if past_land > BEACH_WIDTH:
		return Ground.SHORELINE
	if past_land > 0:
		return Ground.SAND
	return Ground.GRASS


# Mostly the plain tile, with details scattered so the repeats are less visible
func _variant_of(ground: Ground, cell: Vector2i) -> Ground:
	var roll := hash(cell * 7) % 100
	if ground == Ground.SAND:
		return Ground.SAND_SHELLS if roll < 8 else Ground.SAND
	if roll < 4:
		return Ground.GRASS_BLOOMS
	if roll < 10:
		return Ground.GRASS_FLOWERS
	if roll < 18:
		return Ground.GRASS_PEBBLE
	return Ground.GRASS


# The size of a tile in the world, as the layer shrinks its larger art
func tile_size() -> Vector2:
	return Vector2(ground_layer.tile_set.tile_size) * ground_layer.scale


func _setup_land_overlay() -> void:
	# Same z as the ground and added after it, so it covers tiles but not sprites
	_land_overlay.z_index = ground_layer.z_index
	_land_overlay.draw.connect(_draw_land)
	add_child(_land_overlay)
	move_child(_land_overlay, ground_layer.get_index() + 1)


func _draw_land() -> void:
	_shade_border()
	var owned: Array[PackedVector2Array] = []
	for x in range(-Land.PLOT_RADIUS, Land.PLOT_RADIUS + 1):
		for y in range(-Land.PLOT_RADIUS, Land.PLOT_RADIUS + 1):
			var plot := Vector2i(x, y)
			var outline := _plot_outline(plot)
			if Land.is_owned(plot):
				owned.append(outline)
			else:
				_land_overlay.draw_colored_polygon(outline.slice(0, 4), LOCKED_SHADE)
				_land_overlay.draw_polyline(outline, BORDER_COLOR, 1.0)
	if editor.active:
		_draw_grid()
	for outline in owned:
		_land_overlay.draw_polyline(outline, OWNED_BORDER_COLOR, 2.0)


# Tile borders on owned land, to line things up while editing
func _draw_grid() -> void:
	for x in range(-Land.PLOT_RADIUS, Land.PLOT_RADIUS + 1):
		for y in range(-Land.PLOT_RADIUS, Land.PLOT_RADIUS + 1):
			if not Land.is_owned(Vector2i(x, y)):
				continue
			var tiles := Land.tiles_of(Vector2i(x, y))
			for i in range(Land.PLOT_SIZE):
				_land_overlay.draw_polyline(_outline(Rect2i(tiles.position + Vector2i(i, 0), Vector2i(1, Land.PLOT_SIZE))), GRID_COLOR)
				_land_overlay.draw_polyline(_outline(Rect2i(tiles.position + Vector2i(0, i), Vector2i(Land.PLOT_SIZE, 1))), GRID_COLOR)


func _shade_border() -> void:
	var first := Land.first_tile()
	var end := Land.last_tile() + 1
	var side := Vector2i(BORDER, end - first + BORDER)
	for strip in [
		Rect2i(Vector2i(first - BORDER, first - BORDER), side),
		Rect2i(Vector2i(end, first - BORDER), side),
		Rect2i(first, first - BORDER, end - first, BORDER),
	]:
		_land_overlay.draw_colored_polygon(_outline(strip).slice(0, 4), LOCKED_SHADE)


func _plot_outline(plot: Vector2i) -> PackedVector2Array:
	return _outline(Land.tiles_of(plot))


func _outline(tiles: Rect2i) -> PackedVector2Array:
	var half := tile_size() / 2.0
	var top := _land_overlay.to_local(tile_to_world(tiles.position)) - Vector2(0, half.y)
	var along_x := Vector2(half.x, half.y) * tiles.size.x
	var along_y := Vector2(-half.x, half.y) * tiles.size.y
	return PackedVector2Array([top, top + along_x, top + along_x + along_y, top + along_y, top])


func _unlock_plot(plot: Vector2i) -> void:
	for tree in _plot_trees.get(plot, []):
		tree.modulate = Color.WHITE
	_land_overlay.queue_redraw()


func _spawn_house() -> void:
	var house := AnimatedSprite2D.new()
	house.sprite_frames = _still_frames(load(HOUSE_ART))
	fit_art(house, Vector2(-HOUSE_SIZE.x / 2.0, -HOUSE_SIZE.y + HOUSE_BASE))
	entities.add_child(house)
	editor.add(FarmObject.new("house", house, house, HOUSE_TILE, HOUSE_FOOTPRINT))


func _spawn_trees() -> void:
	var first := Land.first_tile()
	var last := Land.last_tile()
	for kind in TREE_KINDS:
		_tree_frames[kind] = _still_frames(load(TREE_ART % kind))
	for x in range(first, last + 1):
		for y in range(first, last + 1):
			var tile := Vector2i(x, y)
			if Land.plot_of(tile) == Land.HOME:
				continue
			var in_forest := x < first + FOREST_DEPTH or x > last - FOREST_DEPTH or y < first + FOREST_DEPTH
			var roll := hash(tile) % 100
			if roll < (65 if in_forest else 7):
				_add_tree(tile, TREE_KINDS[(roll + absi(x)) % TREE_KINDS.size()])


func _add_tree(tile: Vector2i, kind: String) -> void:
	var tree := AnimatedSprite2D.new()
	tree.sprite_frames = _tree_frames[kind]
	fit_art(tree, TREE_OFFSET)
	entities.add_child(tree)
	var object := FarmObject.new("tree:" + SaveManager.tile_key(tile), tree, tree, tile)
	editor.add(object)
	var plot := Land.plot_of(object.tile)
	if not Land.is_owned(plot):
		tree.modulate = LOCKED_TINT
	_plot_trees.get_or_add(plot, []).append(tree)


# Static sprites, since there are thousands and the player never gets close
func _spawn_border_trees() -> void:
	var painted := play_area().grow(BORDER)
	var land := Rect2i(Vector2i.ONE * Land.first_tile(), Vector2i.ONE * (Land.last_tile() * 2 + 1))
	for x in range(painted.position.x, painted.end.x):
		for y in range(painted.position.y, Land.last_tile() + 1):
			var tile := Vector2i(x, y)
			var roll := hash(tile) % 100
			if land.has_point(tile) or roll >= BORDER_TREE_CHANCE:
				continue
			var kind: String = TREE_KINDS[roll % TREE_KINDS.size()]
			var tree := Sprite2D.new()
			tree.texture = _tree_frames[kind].get_frame_texture("default", 0)
			fit_art(tree, TREE_OFFSET)
			tree.position = tile_to_world(tile)
			tree.modulate = LOCKED_TINT
			entities.add_child(tree)


func _still_frames(texture: Texture2D) -> SpriteFrames:
	var frames := SpriteFrames.new()
	frames.add_frame("default", texture)
	return frames


# Places large art by its in-game offset; takes either sprite type
func fit_art(sprite: Node2D, offset: Vector2) -> void:
	sprite.centered = false
	sprite.offset = offset * ART_SCALE
	sprite.scale = Vector2.ONE / ART_SCALE


# A click is a press and release in the same spot, so dragging never counts as one
func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch and event.index > 0:
		_working = false
		_press_position = Vector2.INF
	if event is InputEventMouseMotion and _working:
		var over := world_to_tile(get_global_mouse_position())
		if over != _worked_tile:
			work(over, true)
		return
	if not (event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT):
		return
	var tile := world_to_tile(get_global_mouse_position())
	if event.pressed:
		_press_position = event.position
		_working = not editor.active and (farm_ui.tool != FarmUi.Tool.HAND or (Farm.is_ripe(tile) and not editor.hit(get_global_mouse_position())))
		if _working:
			work(tile, false)
	elif _working:
		_working = false
	elif event.position.distance_to(_press_position) <= CLICK_SLOP:
		click(get_global_mouse_position())


func click(point: Vector2) -> void:
	var tile := world_to_tile(point)
	if editor.active:
		editor.click(point)
	elif town_view.dog_hit(point):
		_pet_dog()
	elif open_at(point):
		pass
	elif Farm.crop_at(tile):
		farm_ui.open_crop(tile, func() -> void: farm_view.refresh(tile))
	elif ground_layer.get_cell_source_id(tile) in GRASSES:
		shop.offer(Land.plot_of(tile))
	elif ground_layer.get_cell_source_id(tile) in [Ground.SEA, Ground.SHORELINE]:
		town_ui.open_fishing()


# Opens the building or villager under the point, if there is one
func open_at(point: Vector2) -> bool:
	var object := editor.hit(point)
	if not object:
		return false
	var parts := object.id.split(":")
	if parts[0] == "npc":
		town_ui.open_villager(parts[1])
	elif parts[0] == "board":
		town_ui.open_orders()
	else:
		town_ui.open_building(parts[1])
	return true


func _pet_dog() -> void:
	var xp := town_view.pet_dog()
	fx.float_text(town_view.dog.position, "Woof!" if not xp else "Woof!  +%d XP" % xp, load("res://assets/ui/icon_heart.svg"))
	Sound.play("pick_up")
	if xp:
		farm_ui.gain_xp(xp)


func work(tile: Vector2i, dragging: bool) -> void:
	_worked_tile = tile
	if play_area().has_point(tile):
		town_view.walk_to(tile)
	match farm_ui.tool:
		FarmUi.Tool.HAND:
			_harvest(tile)
		FarmUi.Tool.HOE:
			# Only a deliberate click turns soil back into grass, never a drag
			if not editor.is_occupied(tile) and Farm.till(tile):
				farm_view.refresh(tile)
				Sound.play("till")
				town_view.act("hoe")
			elif not dragging and Farm.restore_grass(tile):
				farm_view.refresh(tile)
				Sound.play("till")
		FarmUi.Tool.SEED:
			_sow(tile, dragging)
		FarmUi.Tool.WATER:
			if Farm.water(tile):
				farm_view.refresh(tile)
				fx.float_text(tile_to_world(tile), "Watered", load(FarmUi.ICON % "water"))
				Sound.play("water")
				town_view.act("water")
		FarmUi.Tool.FERTILIZE:
			if Farm.fertilize(tile):
				farm_view.refresh(tile)
				fx.float_text(tile_to_world(tile), "+1 crop", load(FarmUi.ICON % "fertilizer"))
				Sound.play("plant")
				town_view.act("sow")
				farm_ui.refresh()
			elif not dragging and Farm.fertilizer() == 0:
				Sound.play("error")
				hud.toast("No fertilizer. Buy some in the Shop")
	farm_ui.refresh_goal()
	_hover_overlay.queue_redraw()


func _harvest(tile: Vector2i) -> void:
	var held := Farm.produce_of(Farm.crop_at(tile)) if Farm.crop_at(tile) else 0
	var id := Farm.harvest(tile)
	if not id:
		if Farm.is_ripe(tile):
			Sound.play("error")
			hud.toast("No room in the bag. Sell something or build a silo")
		return
	Sound.play("harvest")
	town_view.act("harvest")
	farm_view.refresh(tile)
	var spot := tile_to_world(tile)
	var amount := Farm.produce_of(id) - held
	var label := "+%d %s" % [amount, Crops.ALL[id]["name"]]
	fx.float_text(spot, label + ("  Bumper crop!" if Farm.last_harvest.get("bumper", false) else ""), Defs.icon(id))
	fx.collect(spot, Defs.icon(id), amount, farm_ui.bag_button)
	fx.collect(spot, load(Fx.XP_ICON), 1, farm_ui.xp_bar)
	if Farm.last_harvest.get("gem", false):
		fx.collect(spot, load(Fx.GEM_ICON), 1, shop.gems_label)
		hud.toast("You found a gem in the soil!")
	farm_ui.gain_xp(Crops.ALL[id]["xp"])


func _sow(tile: Vector2i, dragging: bool) -> void:
	var id := farm_ui.seed_id
	if Farm.plant(tile, id):
		Sound.play("plant")
		town_view.act("sow")
		farm_view.refresh(tile)
		fx.float_text(tile_to_world(tile), "+%d XP" % Farm.PLANT_XP, load(Fx.XP_ICON))
		farm_ui.gain_xp(Farm.PLANT_XP)
	elif not dragging:
		if Farm.seeds_of(id) == 0:
			Sound.play("error")
			hud.toast("No %s seeds. Buy some in the Shop" % Crops.ALL[id]["name"])
		elif not Farm.is_tilled(tile):
			Sound.play("error")
			hud.toast("Use the hoe on the grass first")


# Shows a tile of owned land as grass, soil or watered soil
func paint_tile(tile: Vector2i) -> void:
	var ground := _variant_of(Ground.GRASS, tile)
	if Farm.is_tilled(tile):
		ground = Ground.SOIL_WET if Farm.is_watered(tile) else Ground.SOIL
	ground_layer.set_cell(tile, ground, Vector2i.ZERO)


func _can_work(tile: Vector2i) -> bool:
	match farm_ui.tool:
		FarmUi.Tool.HOE:
			return Farm.can_till(tile) and not editor.is_occupied(tile)
		FarmUi.Tool.SEED:
			return Farm.can_plant(tile, farm_ui.seed_id)
		FarmUi.Tool.WATER:
			return Farm.can_water(tile)
		FarmUi.Tool.FERTILIZE:
			return Farm.can_fertilize(tile)
	return Farm.is_ripe(tile)


func _process(_delta: float) -> void:
	# One finger drags the view only when it is not busy with a tool or a building
	camera.touch_pan = not _working and farm_ui.tool == FarmUi.Tool.HAND and not editor.selected
	var tile := world_to_tile(get_global_mouse_position())
	if tile != hovered_tile:
		hovered_tile = tile
		_hover_overlay.queue_redraw()
	farm_ui.status.text = "" if editor.active else farm_ui.describe(tile)


func world_to_tile(world_position: Vector2) -> Vector2i:
	return ground_layer.local_to_map(ground_layer.to_local(world_position))


func tile_to_world(tile: Vector2i) -> Vector2:
	return ground_layer.to_global(ground_layer.map_to_local(tile))


func _draw_hover() -> void:
	if editor.selected:
		var fill := PLACE_FILL if editor.can_place(editor.selected, editor.preview_tile) else BLOCKED_FILL
		for cell in editor.selected.footprint(editor.preview_tile):
			_draw_diamond(cell, fill)
	elif play_area().has_point(hovered_tile):
		_draw_diamond(hovered_tile, PLACE_FILL if _can_work(hovered_tile) else HOVER_FILL)


func _draw_diamond(tile: Vector2i, fill: Color) -> void:
	var center := _hover_overlay.to_local(tile_to_world(tile))
	var half := tile_size() / 2.0
	var diamond := PackedVector2Array([
		center + Vector2(0, -half.y),
		center + Vector2(half.x, 0),
		center + Vector2(0, half.y),
		center + Vector2(-half.x, 0),
	])
	_hover_overlay.draw_colored_polygon(diamond, fill)
	diamond.append(diamond[0])
	_hover_overlay.draw_polyline(diamond, HOVER_OUTLINE, 1.0)

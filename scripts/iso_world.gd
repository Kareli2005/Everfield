extends Node2D

const HOVER_FILL := Color(1, 1, 1, 0.15)
const HOVER_OUTLINE := Color(1, 1, 1, 0.6)
const MAP_RADIUS := 12

enum Ground { GRASS, MEADOW, DIRT, SAND, STONE, COBBLE, FARMPATH, FARMPATH_NE, TILLED, TILLED_WET }

const TREE_SHEET := "res://assets/sprites/props/tree_%s_summer.png"
const TREE_SIZE := Vector2i(64, 88)
const TREE_MS := [220, 180, 220, 180]
const TREE_KINDS := ["oak", "apple", "pine"]
const SPAWN_TILE := Vector2i(0, 0)

var hovered_tile := Vector2i.ZERO

@onready var ground_layer: TileMapLayer = $GroundLayer
@onready var object_layer: TileMapLayer = $ObjectLayer
@onready var entities: Node2D = $Entities
@onready var camera: Camera2D = $Camera2D

var player := Player.new()
var _hover_overlay := Node2D.new()
var _pathfinder := AStarGrid2D.new()


func _ready() -> void:
	_paint_test_map()
	_setup_pathfinder()
	_spawn_trees()
	_spawn_player()
	# Overlay sits above all tiles and sprites so the highlight is never hidden
	_hover_overlay.z_index = 100
	_hover_overlay.draw.connect(_draw_hover)
	add_child(_hover_overlay)


func _paint_test_map() -> void:
	for x in range(-MAP_RADIUS, MAP_RADIUS + 1):
		for y in range(-MAP_RADIUS, MAP_RADIUS + 1):
			var ground := Ground.MEADOW if (x * 7 + y * 13) % 5 == 0 else Ground.GRASS
			if absi(x) <= 1:
				ground = Ground.FARMPATH
			elif x >= 4 and x <= 8 and y >= 3 and y <= 6:
				ground = Ground.TILLED
			ground_layer.set_cell(Vector2i(x, y), ground, Vector2i.ZERO)


func _setup_pathfinder() -> void:
	_pathfinder.region = Rect2i(-MAP_RADIUS, -MAP_RADIUS, MAP_RADIUS * 2 + 1, MAP_RADIUS * 2 + 1)
	_pathfinder.cell_size = Vector2.ONE
	_pathfinder.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_NEVER
	_pathfinder.update()


func _spawn_trees() -> void:
	for x in range(-MAP_RADIUS, MAP_RADIUS + 1):
		for y in range(-MAP_RADIUS, MAP_RADIUS + 1):
			var tile := Vector2i(x, y)
			var on_edge := maxi(absi(x), absi(y)) >= MAP_RADIUS - 1
			var in_clearing := absi(x) <= 2 or tile.distance_to(SPAWN_TILE) < 4
			var roll := absi(x * 73 + y * 151 + x * y * 31) % 100
			if (on_edge and roll < 70) or (not in_clearing and roll < 6):
				_add_tree(tile, TREE_KINDS[roll % TREE_KINDS.size()])


func _add_tree(tile: Vector2i, kind: String) -> void:
	var frames := SpriteFrames.new()
	frames.remove_animation("default")
	SpriteSheet.add_animation(frames, "sway", load(TREE_SHEET % kind), TREE_SIZE, TREE_MS)
	var tree := AnimatedSprite2D.new()
	tree.sprite_frames = frames
	tree.centered = false
	tree.offset = Vector2(-TREE_SIZE.x / 2.0, -TREE_SIZE.y + 4)
	tree.position = tile_to_world(tile)
	tree.autoplay = "sway"
	entities.add_child(tree)
	_pathfinder.set_point_solid(tile)


func _spawn_player() -> void:
	var saved: Array = SaveManager.data.get("player_tile", [SPAWN_TILE.x, SPAWN_TILE.y])
	var start := Vector2i(int(saved[0]), int(saved[1]))
	if not _pathfinder.is_in_boundsv(start) or _pathfinder.is_point_solid(start):
		start = SPAWN_TILE
	entities.add_child(player)
	player.teleport(start, tile_to_world(start))
	player.reached_tile.connect(func(tile: Vector2i) -> void: SaveManager.data["player_tile"] = [tile.x, tile.y])
	camera.position = player.position
	camera.follow(player)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
		_walk_to(hovered_tile)


func _walk_to(target: Vector2i) -> void:
	if not _pathfinder.is_in_boundsv(target) or _pathfinder.is_point_solid(target):
		return
	var tile_path: Array[Vector2i] = []
	var world_path: Array[Vector2] = []
	for point in _pathfinder.get_id_path(player.tile, target):
		tile_path.append(Vector2i(point))
		world_path.append(tile_to_world(Vector2i(point)))
	if tile_path.size() > 1:
		tile_path.remove_at(0)
		world_path.remove_at(0)
		player.walk_along(world_path, tile_path)


func _process(_delta: float) -> void:
	var tile := world_to_tile(get_global_mouse_position())
	if tile != hovered_tile:
		hovered_tile = tile
		_hover_overlay.queue_redraw()


func world_to_tile(world_position: Vector2) -> Vector2i:
	return ground_layer.local_to_map(ground_layer.to_local(world_position))


func tile_to_world(tile: Vector2i) -> Vector2:
	return ground_layer.to_global(ground_layer.map_to_local(tile))


func _draw_hover() -> void:
	var center := _hover_overlay.to_local(tile_to_world(hovered_tile))
	var half := Vector2(ground_layer.tile_set.tile_size) / 2.0
	var diamond := PackedVector2Array([
		center + Vector2(0, -half.y),
		center + Vector2(half.x, 0),
		center + Vector2(0, half.y),
		center + Vector2(-half.x, 0),
	])
	_hover_overlay.draw_colored_polygon(diamond, HOVER_FILL)
	diamond.append(diamond[0])
	_hover_overlay.draw_polyline(diamond, HOVER_OUTLINE, 1.0)

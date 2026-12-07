extends "res://tests/test_case.gd"

const GAME_SCENE := "res://scenes/main.tscn"


func test_ground_runs_from_grass_to_beach_to_sea() -> void:
	var world := open_scene(GAME_SCENE)
	var first := Land.first_tile()
	var last := Land.last_tile()
	var shore: int = last + world.BEACH_WIDTH + 1
	for x in [first, 0, last]:
		check(_ground(world, Vector2i(x, first)) in world.GRASSES, "far side")
		check(_ground(world, Vector2i(x, last)) in world.GRASSES, "last land")
		check(_ground(world, Vector2i(x, last + 1)) in [world.Ground.SAND, world.Ground.SAND_SHELLS], "beach")
		check_equal(_ground(world, Vector2i(x, shore)), world.Ground.SHORELINE, "shoreline")
		check_equal(_ground(world, Vector2i(x, shore + 1)), world.Ground.SEA, "sea")
	check_equal(_ground(world, Vector2i(first - world.BORDER - 1, 0)), -1, "past the scenery")


func test_sea_is_at_the_bottom_left() -> void:
	var world := open_scene(GAME_SCENE)
	var sea: Vector2 = world.tile_to_world(Vector2i(0, Land.last_tile() + world.BEACH_WIDTH + 3))
	var home: Vector2 = world.tile_to_world(Vector2i.ZERO)
	check(sea.x < home.x and sea.y > home.y, "sea should be down and to the left of home")


func test_sea_and_shoreline_are_animated() -> void:
	var world := open_scene(GAME_SCENE)
	var tile_set: TileSet = world.ground_layer.tile_set
	for ground in [world.Ground.SEA, world.Ground.SHORELINE]:
		var source: TileSetAtlasSource = tile_set.get_source(ground)
		check_equal(source.get_tile_animation_frames_count(Vector2i.ZERO), 6, "water frames")


func test_tile_art_lines_up_with_its_cell() -> void:
	var tile_set: TileSet = open_scene(GAME_SCENE).ground_layer.tile_set
	for i in tile_set.get_source_count():
		var source: TileSetAtlasSource = tile_set.get_source(tile_set.get_source_id(i))
		# The art is taller than a cell by its side walls, which must hang below the top face
		var walls := source.texture_region_size.y - tile_set.tile_size.y
		var origin: Vector2i = source.get_tile_data(Vector2i.ZERO, 0).texture_origin
		check_equal(origin.y, -walls / 2, "texture origin of source %d" % i)
	var world := open_scene(GAME_SCENE)
	check(world.tile_size().is_equal_approx(Vector2(48, 24)), "tiles are %s in the world" % world.tile_size())


func test_trees_stay_on_grass_and_clear_of_the_house() -> void:
	var world := open_scene(GAME_SCENE)
	var trees := _trees(world)
	check(trees.size() > 300, "expected a forest, found %d trees" % trees.size())
	for tree_sprite in trees:
		var tile: Vector2i = world.world_to_tile(tree_sprite.position)
		check(_ground(world, tile) in world.GRASSES, "tree at %s" % tile)
		check(Land.plot_of(tile) != Land.HOME, "tree on the home plot at %s" % tile)


func test_trees_do_not_animate() -> void:
	var world := open_scene(GAME_SCENE)
	await wait_frames(30)
	for tree_sprite in _trees(world):
		check(not tree_sprite.is_playing() and tree_sprite.frame == 0, "a tree is animating")


func test_sprite_frame_sizes_match_the_manifests() -> void:
	var world := open_scene(GAME_SCENE)
	check_equal(world.HOUSE_SIZE * world.ART_SCALE, _manifest_size("buildings", "farmhouse"), "house")
	for kind in world.TREE_KINDS:
		check_equal(world.TREE_SIZE * world.ART_SCALE, _manifest_size("props", "tree_" + kind), kind)


func _manifest_size(category: String, sprite: String) -> Vector2i:
	var path := "res://assets/sprites/%s/manifest.json" % category
	var entry: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))[sprite]
	return Vector2i(int(entry["w"]), int(entry["h"]))


func test_only_the_house_and_trees_are_placed() -> void:
	var world := open_scene(GAME_SCENE)
	var houses: Array = world.entities.get_children().filter(
		func(node: Node) -> bool: return _sheet_of(node) == world.HOUSE_ART)
	check_equal(houses.size(), 1, "house count")
	var others: Array = world.entities.get_children().filter(
		func(node: Node) -> bool: return not node is Sprite2D and _sheet_of(node).is_empty())
	check(others.is_empty(), "unexpected objects: %s" % [others])


func test_camera_zoom_stays_in_range() -> void:
	var camera: Camera2D = open_scene(GAME_SCENE).camera
	for i in 20:
		camera._step_zoom(1)
	check_equal(camera._target_zoom, camera.MAX_ZOOM, "zoomed all the way in")
	for i in 20:
		camera._step_zoom(-1)
	check_equal(camera._target_zoom, camera.MIN_ZOOM, "zoomed all the way out")


func test_camera_stops_at_the_map_but_reaches_every_corner() -> void:
	var world := open_scene(GAME_SCENE)
	var camera: Camera2D = world.camera
	var cells: Rect2i = world.play_area()
	var half_tile: Vector2 = world.tile_size() / 2.0
	var last := cells.end - Vector2i.ONE
	# Each corner is the outer tip of a corner tile
	var corners := {
		"top": world.tile_to_world(cells.position) + Vector2(0, -half_tile.y),
		"bottom": world.tile_to_world(last) + Vector2(0, half_tile.y),
		"right": world.tile_to_world(Vector2i(last.x, cells.position.y)) + Vector2(half_tile.x, 0),
		"left": world.tile_to_world(Vector2i(cells.position.x, last.y)) + Vector2(-half_tile.x, 0),
	}
	for zoom_level in [camera.MIN_ZOOM, camera.MAX_ZOOM]:
		camera._target_zoom = zoom_level
		var view: Vector2 = camera.get_viewport_rect().size / zoom_level
		for corner in corners:
			var toward: Vector2 = (corners[corner] - world.tile_to_world(Vector2i.ZERO)).normalized()
			camera._target_position = corners[corner] + toward * 5000.0
			await wait_frames()
			var stopped: Vector2 = camera._target_position
			check(cells.has_point(world.world_to_tile(stopped)), "%s: camera left the map" % corner)
			var screen := Rect2(stopped - view / 2.0, view).grow(1.0)
			check(screen.has_point(corners[corner]), "%s corner is out of reach at zoom %s" % [corner, zoom_level])


func test_no_empty_space_shows_at_the_camera_limits() -> void:
	var world := open_scene(GAME_SCENE)
	var camera: Camera2D = world.camera
	camera._target_zoom = camera.MIN_ZOOM
	# A 21:9 screen, wider than the usual 640x360
	var view: Vector2 = Vector2(840, 360) / camera.MIN_ZOOM
	for x in [-1, 0, 1]:
		for y in [-1, 0, 1]:
			var stopped: Vector2 = camera._clamp_to_map(Vector2(x, y) * 100000.0)
			for screen_corner in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
				var point: Vector2 = stopped + view / 2.0 * screen_corner
				check(_ground(world, world.world_to_tile(point)) != -1, "empty space when dragged to %d,%d" % [x, y])


func _ground(world: Node, tile: Vector2i) -> int:
	return world.ground_layer.get_cell_source_id(tile)


func _trees(world: Node) -> Array:
	return world.entities.get_children().filter(
		func(node: Node) -> bool: return _sheet_of(node).get_file().begins_with("tree_"))


func _sheet_of(node: Node) -> String:
	if not node is AnimatedSprite2D:
		return ""
	var frames: SpriteFrames = node.sprite_frames
	return frames.get_frame_texture(frames.get_animation_names()[0], 0).resource_path

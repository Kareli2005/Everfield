extends Camera2D

const MIN_ZOOM := 0.5
const MAX_ZOOM := 4.0
const ZOOM_STEP := 0.5
const SMOOTHING := 12.0
const KEY_PAN_SPEED := 240.0

var touch_pan := true
var _target_position := Vector2.ZERO
var _target_zoom := 1.0
var _mouse_panning := false
var _touches := {}
var _last_pinch_distance := 0.0
var _ground: TileMapLayer
var _limits: Rect2i


func _ready() -> void:
	_target_position = position
	_target_zoom = clampf(zoom.x, MIN_ZOOM, MAX_ZOOM)


func limit_to(ground: TileMapLayer, cells: Rect2i) -> void:
	_ground = ground
	_limits = cells


func focus(world_position: Vector2) -> void:
	position = world_position
	_target_position = world_position


func glide_to(world_position: Vector2) -> void:
	_target_position = world_position


func _process(delta: float) -> void:
	var key_direction := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	_target_position += key_direction * KEY_PAN_SPEED * GameSettings.camera_speed * delta / zoom.x
	_target_position = _clamp_to_map(_target_position)

	var weight := 1.0 - exp(-SMOOTHING * delta)
	position = position.lerp(_target_position, weight)
	zoom = zoom.lerp(Vector2.ONE * _target_zoom, weight)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("zoom_in"):
		step_zoom(1)
	elif event.is_action_pressed("zoom_out"):
		step_zoom(-1)
	elif event is InputEventMouseButton:
		if event.button_index in [MOUSE_BUTTON_MIDDLE, MOUSE_BUTTON_RIGHT]:
			_mouse_panning = event.pressed
	elif event is InputEventMouseMotion:
		if _mouse_panning:
			_pan(event.relative)
	elif event is InputEventScreenTouch:
		_on_touch(event)
	elif event is InputEventScreenDrag:
		_on_drag(event)


# Clamps in tile space so the limit follows the diamond shape of the map, not its bounding box
func _clamp_to_map(world_position: Vector2) -> Vector2:
	if _ground == null:
		return world_position
	var tile_size := Vector2(_ground.tile_set.tile_size) * _ground.scale
	var half_tile := tile_size / 2.0
	var origin := _ground.to_global(_ground.map_to_local(Vector2i.ZERO))
	var offset := (world_position - origin) / half_tile
	var tile := Vector2(offset.y + offset.x, offset.y - offset.x) / 2.0

	var first := Vector2(_limits.position) - Vector2(0.5, 0.5)
	var last := Vector2(_limits.end) - Vector2(0.5, 0.5)
	# Stop short of the edge by about half a screen, keeping the corners reachable
	var half_view := get_viewport_rect().size / _target_zoom / 2.0
	var tiles_on_screen := half_view / tile_size
	var margin := maxf(minf(tiles_on_screen.x, tiles_on_screen.y) - 0.5, 0.0)
	tile = tile.clamp(first + Vector2(margin, margin), last - Vector2(margin, margin))

	return origin + Vector2(tile.x - tile.y, tile.x + tile.y) * half_tile


func _on_touch(event: InputEventScreenTouch) -> void:
	if event.pressed:
		_touches[event.index] = event.position
	else:
		_touches.erase(event.index)
	_last_pinch_distance = 0.0


func _on_drag(event: InputEventScreenDrag) -> void:
	_touches[event.index] = event.position
	if _touches.size() == 1 and touch_pan:
		_pan(event.relative)
	elif _touches.size() == 2:
		var points: Array = _touches.values()
		var distance: float = points[0].distance_to(points[1])
		if _last_pinch_distance > 0.0:
			_target_zoom = clampf(_target_zoom * distance / _last_pinch_distance, MIN_ZOOM, MAX_ZOOM)
		_last_pinch_distance = distance


func _pan(screen_delta: Vector2) -> void:
	_target_position -= screen_delta / zoom.x


func step_zoom(direction: int) -> void:
	_target_zoom = clampf(snappedf(_target_zoom + direction * ZOOM_STEP, ZOOM_STEP), MIN_ZOOM, MAX_ZOOM)

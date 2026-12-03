extends Camera2D

const MIN_ZOOM := 1.0
const MAX_ZOOM := 4.0
const ZOOM_STEP := 0.5
const SMOOTHING := 12.0
const KEY_PAN_SPEED := 240.0

var follow_target: Player
var _target_position := Vector2.ZERO
var _target_zoom := 1.0
var _mouse_panning := false
var _touches := {}
var _last_pinch_distance := 0.0


func _ready() -> void:
	_target_position = position
	_target_zoom = clampf(zoom.x, MIN_ZOOM, MAX_ZOOM)


func follow(target: Player) -> void:
	follow_target = target
	_target_position = target.position


func _process(delta: float) -> void:
	if follow_target and follow_target.is_walking():
		_target_position = follow_target.position

	var key_direction := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	_target_position += key_direction * KEY_PAN_SPEED * delta / zoom.x

	var weight := 1.0 - exp(-SMOOTHING * delta)
	position = position.lerp(_target_position, weight)
	zoom = zoom.lerp(Vector2.ONE * _target_zoom, weight)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("zoom_in"):
		_step_zoom(1)
	elif event.is_action_pressed("zoom_out"):
		_step_zoom(-1)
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


func _on_touch(event: InputEventScreenTouch) -> void:
	if event.pressed:
		_touches[event.index] = event.position
	else:
		_touches.erase(event.index)
	_last_pinch_distance = 0.0


func _on_drag(event: InputEventScreenDrag) -> void:
	_touches[event.index] = event.position
	if _touches.size() == 1:
		_pan(event.relative)
	elif _touches.size() == 2:
		var points: Array = _touches.values()
		var distance: float = points[0].distance_to(points[1])
		if _last_pinch_distance > 0.0:
			_target_zoom = clampf(_target_zoom * distance / _last_pinch_distance, MIN_ZOOM, MAX_ZOOM)
		_last_pinch_distance = distance


func _pan(screen_delta: Vector2) -> void:
	_target_position -= screen_delta / zoom.x


func _step_zoom(direction: int) -> void:
	_target_zoom = clampf(snappedf(_target_zoom + direction * ZOOM_STEP, ZOOM_STEP), MIN_ZOOM, MAX_ZOOM)

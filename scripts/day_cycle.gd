class_name DayCycle
extends Node

# Time of day and weather come from the clock, so they carry on while the game is closed
const DAY_SECONDS := 720.0
const WEATHER_SECONDS := 240
const RAIN_ONE_IN := 5
const DAY := Color.WHITE
const DUSK := Color(1.0, 0.82, 0.68)
const NIGHT := Color(0.56, 0.62, 0.88)
# Phase of the day at which each colour is reached
const TINTS := [[0.0, DUSK], [0.08, DAY], [0.6, DAY], [0.68, DUSK], [0.76, NIGHT], [0.94, NIGHT], [1.0, DUSK]]
const RAIN_TINT := Color(0.8, 0.84, 0.9)
const BUTTERFLY_COLORS := [Color(1, 0.85, 0.3), Color(1, 0.55, 0.75), Color(0.6, 0.8, 1), Color(1, 1, 1)]
const FIREFLY_COLOR := Color(0.85, 1, 0.45)

signal watered(tiles: Array)

var raining := false
var _tint := CanvasModulate.new()
var _rain := CPUParticles2D.new()
var butterflies: Array[CPUParticles2D] = []
var fireflies := CPUParticles2D.new()


static func phase() -> float:
	return fposmod(Farm.now(), DAY_SECONDS) / DAY_SECONDS


static func is_night() -> bool:
	return phase() >= 0.68 and phase() < 0.97


static func is_rain_at(time: float) -> bool:
	return hash(int(time) / WEATHER_SECONDS) % RAIN_ONE_IN == 0


static func tint_at(at: float) -> Color:
	for i in range(1, TINTS.size()):
		if at <= TINTS[i][0]:
			var span: float = TINTS[i][0] - TINTS[i - 1][0]
			return TINTS[i - 1][1].lerp(TINTS[i][1], (at - TINTS[i - 1][0]) / span)
	return DUSK


func _ready() -> void:
	add_child(_tint)
	var layer := CanvasLayer.new()
	layer.layer = 0
	add_child(layer)
	_rain.amount = 260
	_rain.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_rain.direction = Vector2(-0.2, 1)
	_rain.spread = 1.0
	_rain.gravity = Vector2.ZERO
	_rain.initial_velocity_min = 380.0
	_rain.initial_velocity_max = 460.0
	var streak := GradientTexture2D.new()
	streak.width = 1
	streak.height = 9
	streak.fill_to = Vector2(0, 1)
	streak.gradient = Gradient.new()
	streak.gradient.colors = PackedColorArray([Color(0.75, 0.85, 1, 0), Color(0.8, 0.9, 1, 0.7)])
	_rain.texture = streak
	_rain.emitting = false
	layer.add_child(_rain)
	for color: Color in BUTTERFLY_COLORS:
		var flock := _drifters(3, color, 1.6)
		flock.tangential_accel_min = -12.0
		flock.tangential_accel_max = 12.0
		butterflies.append(flock)
	fireflies = _drifters(26, FIREFLY_COLOR, 1.2)
	var glow := Gradient.new()
	glow.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 0)])
	glow.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
	fireflies.color_ramp = glow
	var timer := Timer.new()
	timer.autostart = true
	timer.timeout.connect(update)
	add_child(timer)
	_paint()


# Small bright specks drifting over the part of the world on screen
func _drifters(amount: int, color: Color, size: float) -> CPUParticles2D:
	var bits := CPUParticles2D.new()
	bits.amount = amount
	bits.lifetime = 6.0
	bits.preprocess = 6.0
	bits.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	bits.direction = Vector2(1, -0.3)
	bits.spread = 180.0
	bits.gravity = Vector2.ZERO
	bits.initial_velocity_min = 4.0
	bits.initial_velocity_max = 12.0
	bits.scale_amount_min = size
	bits.scale_amount_max = size * 1.4
	bits.color = color
	bits.z_index = 90
	bits.emitting = false
	add_child(bits)
	return bits


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_2d()
	if not camera:
		return
	var view := get_viewport().get_visible_rect().size / camera.zoom
	for bits: CPUParticles2D in butterflies + [fireflies]:
		bits.position = camera.get_screen_center_position()
		bits.emission_rect_extents = view / 2.0


func update() -> void:
	_paint()
	var tiles := Farm.rain() if raining else Farm.sprinkle()
	if not tiles.is_empty():
		watered.emit(tiles)


func _paint() -> void:
	raining = is_rain_at(Farm.now())
	_tint.color = tint_at(phase()) * (RAIN_TINT if raining else Color.WHITE)
	var view := get_viewport().get_visible_rect().size
	_rain.position = Vector2(view.x / 2.0, -20)
	_rain.emission_rect_extents = Vector2(view.x * 0.7, 10)
	var lifetime := (view.y + 60) / 400.0
	if not is_equal_approx(_rain.lifetime, lifetime):
		_rain.lifetime = lifetime
	if _rain.emitting != raining:
		_rain.emitting = raining
	for flock: CPUParticles2D in butterflies:
		flock.emitting = not raining and not is_night()
	fireflies.emitting = is_night() and not raining

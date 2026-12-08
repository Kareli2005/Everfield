class_name FarmView
extends Node

const CROP_ART := "res://assets/sprites/crops/%s.png"
# The art is a tile with room for tall plants above it
const CROP_OFFSET := Vector2(-32, -40)
const REFRESH_SECONDS := 0.5
# Ripe crops glow softly so they stand out from growing ones
const GLOW := Color(1.25, 1.2, 0.95)
const GLOW_SPEED := 3.0

var _world: Node2D
var _crops := {}
var _time := 0.0


func _init(world: Node2D) -> void:
	_world = world


func _ready() -> void:
	for key: String in SaveManager.data["tiles"]:
		var parts := key.split(",")
		refresh(Vector2i(int(parts[0]), int(parts[1])))
	var timer := Timer.new()
	timer.wait_time = REFRESH_SECONDS
	timer.autostart = true
	timer.timeout.connect(refresh_all)
	add_child(timer)


func refresh_all() -> void:
	for tile: Vector2i in _crops.keys():
		refresh(tile)


func refresh(tile: Vector2i) -> void:
	_world.paint_tile(tile)
	var stage := Farm.stage(tile)
	if not stage:
		if _crops.has(tile):
			_pluck(_crops[tile])
			_crops.erase(tile)
		return
	if not _crops.has(tile):
		var sprite := Sprite2D.new()
		_world.fit_art(sprite, CROP_OFFSET)
		sprite.position = _world.tile_to_world(tile)
		_world.entities.add_child(sprite)
		_crops[tile] = sprite
	var art := "sprout" if stage == "sprout" else "%s_%s" % [Farm.crop_at(tile), stage]
	_crops[tile].texture = load(CROP_ART % art)


func sprite_at(tile: Vector2i) -> Sprite2D:
	return _crops.get(tile)


func _process(delta: float) -> void:
	_time += delta
	var glow := Color.WHITE.lerp(GLOW, (sin(_time * GLOW_SPEED) + 1.0) / 2.0)
	for tile: Vector2i in _crops:
		_crops[tile].modulate = glow if Farm.is_ripe(tile) else Color.WHITE


# A picked crop lifts out of the ground and fades
func _pluck(sprite: Sprite2D) -> void:
	var tween := sprite.create_tween()
	tween.tween_property(sprite, "position:y", sprite.position.y - 8.0, 0.25).set_ease(Tween.EASE_OUT)
	tween.parallel().tween_property(sprite, "modulate:a", 0.0, 0.25)
	tween.tween_callback(sprite.queue_free)

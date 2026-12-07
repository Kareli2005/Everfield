class_name FarmView
extends Node

const CROP_ART := "res://assets/sprites/crops/%s.png"
# The art is a tile with room for tall plants above it
const CROP_OFFSET := Vector2(-24, -30)
const REFRESH_SECONDS := 0.5
const POPUP_COLOR := Color(1, 0.95, 0.6)

var _world: Node2D
var _crops := {}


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
			_crops[tile].queue_free()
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


# A short note that floats up from a tile
func popup(tile: Vector2i, text: String) -> void:
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", 9)
	label.add_theme_color_override("font_color", POPUP_COLOR)
	label.z_index = 101
	label.position = _world.tile_to_world(tile) + Vector2(-14, -34)
	_world.add_child(label)
	var tween := label.create_tween()
	tween.tween_property(label, "position:y", label.position.y - 16.0, 0.8)
	tween.parallel().tween_property(label, "modulate:a", 0.0, 0.8).set_ease(Tween.EASE_IN)
	tween.tween_callback(label.queue_free)

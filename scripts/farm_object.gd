class_name FarmObject
extends RefCounted

var id: String
var node: Node2D
var sprite: AnimatedSprite2D
var tile: Vector2i
# Side of the square footprint in tiles, always odd so it has a middle tile
var size := 1
var movable := true
# Rotating mirrors the sprite, as there is one drawing per object
var flipped := false:
	set(value):
		flipped = value
		node.scale.x = absf(node.scale.x) * (-1.0 if value else 1.0)


func _init(object_id: String, object_node: Node2D, object_sprite: AnimatedSprite2D, start_tile: Vector2i, footprint_size := 1) -> void:
	id = object_id
	node = object_node
	sprite = object_sprite
	tile = start_tile
	size = footprint_size


func footprint(at: Vector2i) -> Array[Vector2i]:
	var cells: Array[Vector2i] = []
	for x in range(-(size / 2), size / 2 + 1):
		for y in range(-(size / 2), size / 2 + 1):
			cells.append(at + Vector2i(x, y))
	return cells


# Tall sprites reach far above their tiles, so clicks are tested against the drawn pixels
func is_hit(point: Vector2) -> bool:
	var pixel := Vector2i((sprite.to_local(point) - sprite.offset).floor())
	var texture := sprite.sprite_frames.get_frame_texture(sprite.animation, sprite.frame)
	if not Rect2i(Vector2i.ZERO, Vector2i(texture.get_size())).has_point(pixel):
		return false
	return texture.get_image().get_pixelv(pixel).a > 0.5

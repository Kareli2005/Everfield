extends Node2D

const HOVER_FILL := Color(1, 1, 1, 0.15)
const HOVER_OUTLINE := Color(1, 1, 1, 0.6)

var hovered_tile := Vector2i.ZERO

@onready var ground_layer: TileMapLayer = $GroundLayer
@onready var object_layer: TileMapLayer = $ObjectLayer

var _hover_overlay := Node2D.new()


func _ready() -> void:
	# Overlay sits above all tiles and sprites so the highlight is never hidden
	_hover_overlay.z_index = 100
	_hover_overlay.draw.connect(_draw_hover)
	add_child(_hover_overlay)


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

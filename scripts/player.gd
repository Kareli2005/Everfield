class_name Player
extends Node2D

signal reached_tile(tile: Vector2i)

const SPEED := 80.0
const FRAME_SIZE := Vector2i(32, 48)
const SHEET := "res://assets/sprites/characters/farmer_m_%s_%s.png"
const IDLE_MS := [400, 200, 400, 200]
const WALK_MS := [110]

var tile := Vector2i.ZERO
var _path: Array[Vector2] = []
var _tiles: Array[Vector2i] = []
var _facing := "se"

@onready var _sprite := AnimatedSprite2D.new()


func _ready() -> void:
	var frames := SpriteFrames.new()
	frames.remove_animation("default")
	for facing in ["se", "sw"]:
		SpriteSheet.add_animation(frames, "idle_" + facing, load(SHEET % ["idle", facing]), FRAME_SIZE, IDLE_MS)
		SpriteSheet.add_animation(frames, "walk_" + facing, load(SHEET % ["walk", facing]), FRAME_SIZE, WALK_MS)
	_sprite.sprite_frames = frames
	_sprite.centered = false
	_sprite.offset = Vector2(-FRAME_SIZE.x / 2.0, -FRAME_SIZE.y + 4)
	add_child(_sprite)
	_sprite.play("idle_se")


func _process(delta: float) -> void:
	if _path.is_empty():
		return
	var step := SPEED * delta
	while step > 0.0 and not _path.is_empty():
		var to_next := _path[0] - position
		var distance := to_next.length()
		if distance > step:
			position += to_next / distance * step
			_face(to_next)
			break
		position = _path.pop_front()
		tile = _tiles.pop_front()
		step -= distance
		reached_tile.emit(tile)
	_sprite.play(("walk_" if not _path.is_empty() else "idle_") + _facing)


func walk_along(world_path: Array[Vector2], tile_path: Array[Vector2i]) -> void:
	_path = world_path
	_tiles = tile_path


func is_walking() -> bool:
	return not _path.is_empty()


func teleport(tile_position: Vector2i, world_position: Vector2) -> void:
	tile = tile_position
	position = world_position
	_path.clear()
	_tiles.clear()


func _face(direction: Vector2) -> void:
	if absf(direction.x) > 0.01:
		_facing = "se" if direction.x > 0.0 else "sw"

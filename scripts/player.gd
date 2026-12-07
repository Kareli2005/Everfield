class_name Player
extends Node2D

const FRAME_SIZE := Vector2i(32, 48)
const SHEET := "res://assets/sprites/characters/farmer_m_idle_%s.png"
const IDLE_MS := [400, 200, 400, 200]

var tile := Vector2i.ZERO
var facing := "se"

@onready var sprite := AnimatedSprite2D.new()


func _ready() -> void:
	var frames := SpriteFrames.new()
	frames.remove_animation("default")
	SpriteSheet.add_animation(frames, "idle", load(SHEET % facing), FRAME_SIZE, IDLE_MS)
	sprite.sprite_frames = frames
	sprite.centered = false
	sprite.offset = Vector2(-FRAME_SIZE.x / 2.0, -FRAME_SIZE.y + 4)
	add_child(sprite)
	sprite.play("idle")


func place(tile_position: Vector2i, world_position: Vector2) -> void:
	tile = tile_position
	position = world_position

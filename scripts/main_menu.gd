extends Control

const GAME_SCENE := "res://scenes/main.tscn"
const SETTINGS_SCENE := preload("res://scenes/settings_menu.tscn")

const ISLAND_RADIUS := 3
const BUTTONS_WIDTH := 176.0
const ISLAND_CENTER_Y := 0.62

enum Ground { GRASS, MEADOW, FARMPATH = 6 }

const ANIMAL_SHEET := "res://assets/sprites/animals/%s_%s_%s.png"
const ANIMAL_IDLE_MS := [400, 220, 160, 300]

const TREE_SHEET := "res://assets/sprites/props/tree_%s.png"
const TREE_SIZE := Vector2i(64, 88)
const TREE_MS := [220, 180, 220, 180]
const TREES := {
	Vector2i(-3, -3): "pine",
	Vector2i(3, -3): "oak",
	Vector2i(-3, 0): "apple",
	Vector2i(3, 1): "pine",
	Vector2i(-1, 3): "oak",
	Vector2i(2, 3): "apple",
}

const FLOWER_SHEET := "res://assets/sprites/props/flower_%s.png"
const FLOWER_WIDTH := 24
const FLOWER_MS := [200, 160, 200, 160]
const FLOWERS := {
	Vector2i(2, 2): "daisy",
	Vector2i(-2, 1): "poppy",
	Vector2i(3, -1): "sunflower",
	Vector2i(0, 3): "bluebell",
	Vector2i(1, 2): "tulip_red",
}

const COTTAGE_TILE := Vector2i(-1, -2)
const CAMPFIRE_TILE := Vector2i(1, -1)
const SLEEPING_CAT_TILE := Vector2i(2, -1)
const FARMER_TILE := Vector2i(0, 1)
const HAY_TILE := Vector2i(-2, -1)

const CLOUD_SHEET := "res://assets/sprites/weather/cloud_%s.png"
const CLOUDS := {"large": Vector2i(64, 32), "medium": Vector2i(48, 24), "small": Vector2i(32, 16)}
const CLOUD_COUNT := 7

var _occupied := {}
var _sun := AnimatedSprite2D.new()

@onready var ground: TileMapLayer = %Ground
@onready var entities: Node2D = %Entities
@onready var world: Node2D = %World
@onready var sky_decor: Node2D = %SkyDecor
@onready var continue_button: Button = %ContinueButton
@onready var new_game_button: Button = %NewGameButton
@onready var settings_button: Button = %SettingsButton
@onready var credits_button: Button = %CreditsButton
@onready var quit_button: Button = %QuitButton

var _confirm_dialog := ConfirmationDialog.new()
var _credits_dialog := AcceptDialog.new()


func _ready() -> void:
	_spawn_sky()
	_paint_island()
	_spawn_scenery()
	_spawn_animals()
	_setup_buttons()
	_setup_dialogs()
	_layout_world()
	resized.connect(_layout_world)


func _spawn_sky() -> void:
	var sun_frames := SpriteFrames.new()
	sun_frames.remove_animation("default")
	SpriteSheet.add_animation(sun_frames, "shine", load("res://assets/sprites/weather/hud_sun.png"), Vector2i(16, 16), [250])
	_sun.sprite_frames = sun_frames
	_sun.scale = Vector2(4, 4)
	sky_decor.add_child(_sun)
	_sun.play("shine")

	var view := get_viewport_rect().size
	var kinds := CLOUDS.keys()
	for i in CLOUD_COUNT:
		var kind: String = kinds[i % kinds.size()]
		var frames := SpriteFrames.new()
		frames.remove_animation("default")
		SpriteSheet.add_animation(frames, "drift", load(CLOUD_SHEET % kind), CLOUDS[kind], [350])
		var cloud := Cloud.new()
		cloud.sprite_frames = frames
		cloud.scale = Vector2(2, 2)
		cloud.speed = randf_range(3.0, 10.0)
		cloud.position = Vector2(randf_range(0, view.x), randf_range(20, 170))
		sky_decor.add_child(cloud)
		cloud.play("drift")


func _paint_island() -> void:
	for x in range(-ISLAND_RADIUS, ISLAND_RADIUS + 1):
		for y in range(-ISLAND_RADIUS, ISLAND_RADIUS + 1):
			var kind := Ground.MEADOW if (x * 7 + y * 13) % 5 == 0 else Ground.GRASS
			if x == 0 and y >= -2 and y <= 2:
				kind = Ground.FARMPATH
			ground.set_cell(Vector2i(x, y), kind, Vector2i.ZERO)


func _spawn_scenery() -> void:
	for tile in TREES:
		_loop_sprite(TREE_SHEET % TREES[tile], TREE_SIZE, TREE_MS, tile)
	for tile in FLOWERS:
		var sheet: String = FLOWER_SHEET % FLOWERS[tile]
		_loop_sprite(sheet, Vector2i(FLOWER_WIDTH, load(sheet).get_height()), FLOWER_MS, tile)
	_static_sprite("res://assets/sprites/props/hay_bale.png", HAY_TILE)
	_loop_sprite("res://assets/sprites/buildings/cottage.png", Vector2i(128, 108), [140], COTTAGE_TILE)
	_loop_sprite("res://assets/sprites/props/campfire.png", Vector2i(34, 34), [110, 100, 120, 100], CAMPFIRE_TILE)
	_loop_sprite(ANIMAL_SHEET % ["cat", "sleep", "se"], Vector2i(32, 32), [600, 500, 600, 500], SLEEPING_CAT_TILE)
	_loop_sprite("res://assets/sprites/characters/farmer_f_wave_se.png", Vector2i(32, 48), [160], FARMER_TILE)


func _spawn_animals() -> void:
	_add_wanderer("cow", Vector2i(48, 40), 130, Vector2i(-2, 2), 14.0)
	_add_wanderer("chicken", Vector2i(32, 32), 120, Vector2i(-1, 1), 18.0)
	_add_wanderer("chicken", Vector2i(32, 32), 120, Vector2i(1, 1), 18.0)
	_add_wanderer("dog", Vector2i(32, 32), 110, Vector2i(2, 0), 26.0)
	for i in 3:
		_add_butterfly(Vector2(randf_range(-60, 60), randf_range(-70, -20)))


func _loop_sprite(sheet: String, size: Vector2i, ms: Array, tile: Vector2i) -> void:
	var frames := SpriteFrames.new()
	frames.remove_animation("default")
	SpriteSheet.add_animation(frames, "loop", load(sheet), size, ms)
	var sprite := AnimatedSprite2D.new()
	_place(sprite, frames, size, tile)
	sprite.play("loop")


func _static_sprite(texture_path: String, tile: Vector2i) -> void:
	var texture: Texture2D = load(texture_path)
	var sprite := Sprite2D.new()
	sprite.texture = texture
	sprite.centered = false
	sprite.offset = Vector2(-texture.get_width() / 2.0, -texture.get_height() + 4)
	sprite.position = ground.map_to_local(tile)
	entities.add_child(sprite)
	_occupied[tile] = true


func _place(sprite: AnimatedSprite2D, frames: SpriteFrames, size: Vector2i, tile: Vector2i) -> void:
	sprite.sprite_frames = frames
	sprite.centered = false
	sprite.offset = Vector2(-size.x / 2.0, -size.y + 4)
	sprite.position = ground.map_to_local(tile)
	entities.add_child(sprite)
	_occupied[tile] = true


func _animal_frames(animal: String, size: Vector2i, walk_ms: int, actions: Array[String]) -> SpriteFrames:
	var frames := SpriteFrames.new()
	frames.remove_animation("default")
	for facing in ["se", "sw"]:
		for action in actions:
			var ms: Array = ANIMAL_IDLE_MS if action == "idle" else [walk_ms]
			SpriteSheet.add_animation(frames, "%s_%s" % [action, facing], load(ANIMAL_SHEET % [animal, action, facing]), size, ms)
	return frames


func _add_wanderer(animal: String, size: Vector2i, walk_ms: int, tile: Vector2i, speed: float) -> void:
	var wanderer := Wanderer.new()
	wanderer.tile = tile
	wanderer.speed = speed
	wanderer.claim_tile = _claim_tile
	wanderer.to_world = ground.map_to_local
	_place(wanderer, _animal_frames(animal, size, walk_ms, ["idle", "walk"]), size, tile)
	wanderer.play("idle_se")


func _add_butterfly(start: Vector2) -> void:
	var size := Vector2i(32, 32)
	var butterfly := Flutterer.new()
	butterfly.sprite_frames = _animal_frames("butterfly", size, 90, ["walk"])
	butterfly.centered = true
	butterfly.z_index = 50
	butterfly.position = start
	butterfly.center = Vector2(0, -40)
	butterfly.radius = Vector2(randf_range(70, 130), randf_range(25, 50))
	butterfly.rate = Vector2(randf_range(0.4, 0.8), randf_range(0.7, 1.2))
	world.add_child(butterfly)
	butterfly.play("walk_se")


func _claim_tile(from: Vector2i, to: Vector2i) -> bool:
	if maxi(absi(to.x), absi(to.y)) > ISLAND_RADIUS or _occupied.has(to):
		return false
	_occupied.erase(from)
	_occupied[to] = true
	return true


func _layout_world() -> void:
	var view := get_viewport_rect().size
	var island_center := Vector2(BUTTONS_WIDTH + (view.x - BUTTONS_WIDTH) / 2.0, view.y * ISLAND_CENTER_Y)
	# Tile (0, 0) is not at the layer origin, so offset to put it at the island center
	world.position = island_center - ground.map_to_local(Vector2i.ZERO)
	_sun.position = Vector2(view.x - 64, 56)


func _setup_buttons() -> void:
	var has_save := SaveManager.has_save()
	continue_button.visible = has_save
	quit_button.visible = not (OS.has_feature("web") or OS.has_feature("mobile"))
	continue_button.pressed.connect(_start_game)
	new_game_button.pressed.connect(_on_new_game_pressed)
	settings_button.pressed.connect(_open_settings)
	credits_button.pressed.connect(_credits_dialog.popup_centered)
	quit_button.pressed.connect(get_tree().quit)
	(continue_button if has_save else new_game_button).grab_focus()


func _setup_dialogs() -> void:
	_confirm_dialog.title = "New Game"
	_confirm_dialog.dialog_text = "Start over? Your current save will be erased."
	_confirm_dialog.ok_button_text = "Start over"
	_confirm_dialog.confirmed.connect(_start_new_game)
	_credits_dialog.title = "Credits"
	_credits_dialog.dialog_text = "%s\nVersion %s\nMade with Godot %s" % [
		ProjectSettings.get_setting("application/config/name"),
		ProjectSettings.get_setting("application/config/version", "dev"),
		Engine.get_version_info()["string"],
	]
	add_child(_confirm_dialog)
	add_child(_credits_dialog)


func _on_new_game_pressed() -> void:
	if SaveManager.has_save():
		_confirm_dialog.popup_centered()
	else:
		_start_new_game()


func _start_new_game() -> void:
	SaveManager.new_game()
	_start_game()


func _start_game() -> void:
	get_tree().change_scene_to_file(GAME_SCENE)


func _open_settings() -> void:
	var settings := SETTINGS_SCENE.instantiate()
	settings.closed.connect(func() -> void:
		settings.queue_free()
		settings_button.grab_focus())
	add_child(settings)


class Wanderer:
	extends AnimatedSprite2D

	const STEPS: Array[Vector2i] = [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]

	var tile := Vector2i.ZERO
	var speed := 16.0
	var claim_tile: Callable
	var to_world: Callable
	var _target := Vector2.ZERO
	var _moving := false
	var _facing := "se"
	var _wait := randf_range(0.5, 3.0)

	func _process(delta: float) -> void:
		if _moving:
			position = position.move_toward(_target, speed * delta)
			if position == _target:
				_moving = false
				_wait = randf_range(1.5, 4.0)
				play("idle_" + _facing)
			return
		_wait -= delta
		if _wait > 0.0:
			return
		var next: Vector2i = tile + STEPS.pick_random()
		if not claim_tile.call(tile, next):
			_wait = 0.5
			return
		tile = next
		_target = to_world.call(next)
		_facing = "se" if _target.x >= position.x else "sw"
		_moving = true
		play("walk_" + _facing)


class Cloud:
	extends AnimatedSprite2D

	var speed := 5.0

	func _process(delta: float) -> void:
		position.x += speed * delta
		var width := get_viewport_rect().size.x
		if position.x > width + 80.0:
			position.x = -80.0


class Flutterer:
	extends AnimatedSprite2D

	var center := Vector2.ZERO
	var radius := Vector2(100, 40)
	var rate := Vector2(0.6, 0.9)
	var _time := randf() * TAU

	func _process(delta: float) -> void:
		_time += delta
		var next := center + Vector2(sin(_time * rate.x) * radius.x, sin(_time * rate.y) * radius.y)
		play("walk_se" if next.x >= position.x else "walk_sw")
		position = next

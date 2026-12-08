class_name TownView
extends Node

const ANIMAL_ART := "res://assets/sprites/animals/%s_%d.png"
const PERSON_ART := "res://assets/sprites/characters/%s_%d.png"
const BUILDING_OFFSET := Vector2(-96, -112)
const DECOR_OFFSET := Vector2(-32, -72)
# Animals and people are drawn at the size they appear, so their offsets are already scaled down
const ANIMAL_OFFSET := Vector2(-32, -50.67)
const PERSON_OFFSET := Vector2(-26.67, -69.33)
const ANIMAL_SCALE := {"chicken": 0.4, "cow": 0.65, "sheep": 0.55, "pig": 0.52, "dog": 0.42}
const PERSON_SCALE := 0.6
const ANIMAL_SPEED := 12.0
const FARMER_SPEED := 120.0
const ACTIONS := ["hoe", "water", "sow", "harvest"]
const ACTION_SECONDS := 0.9
const REFRESH_SECONDS := 0.5
const VILLAGERS := {"bren": Vector2i(-4, -3), "mara": Vector2i(4, -3), "pip": Vector2i(4, 4)}
const BOARD_ART := "res://assets/sprites/props/board.png"
const BOARD_TILE := Vector2i(-1, 3)
const BOARD := "board"
const ORDERS_ICON := "res://assets/ui/icon_orders.png"
const BUBBLE_HEIGHT := {true: -80.0, false: -88.0}
const DOG_SPEED := 107.0
# The dog trots beside the farmer and only follows once left this far behind
const DOG_SIDE := Vector2(-21, 5)
const DOG_SLACK := 24.0
const PET_DOG_SECONDS := 600.0
const PET_DOG_XP := 2

var buildings := {}
var villagers := {}
var board: FarmObject
var farmer := AnimatedSprite2D.new()
var dog := AnimatedSprite2D.new()

var _world: Node2D
var _herds := {}
var _bubbles := {}
var _farmer_target := Vector2.ZERO
var _action := ""
var _acting := 0.0
var _time := 0.0


func _init(world: Node2D) -> void:
	_world = world


# Called once the layout editor is ready to take objects
func populate() -> void:
	for uid: String in Ranch.all():
		var object := make(Ranch.state(uid)["type"], "b:" + uid)
		_world.editor.add(object)
		buildings[uid] = object
	for who: String in VILLAGERS:
		_add_villager(who)
	_add_board()
	farmer.sprite_frames = _frames(PERSON_ART, "farmer", 5.0)
	for action: String in ACTIONS:
		farmer.sprite_frames.add_animation(action)
		farmer.sprite_frames.set_animation_speed(action, 4.0)
		for i in 2:
			farmer.sprite_frames.add_frame(action, load(PERSON_ART % ["farmer_" + action, i]))
	_world.fit_art(farmer, (PERSON_OFFSET * PERSON_SCALE).round())
	_world.entities.add_child(farmer)
	farmer.position = _world.tile_to_world(Vector2i(0, 3))
	_farmer_target = farmer.position
	dog.sprite_frames = _frames(ANIMAL_ART, "dog", 5.0)
	_world.fit_art(dog, (ANIMAL_OFFSET * ANIMAL_SCALE["dog"]).round())
	_world.entities.add_child(dog)
	dog.position = farmer.position + DOG_SIDE
	refresh()


func _ready() -> void:
	var timer := Timer.new()
	timer.wait_time = REFRESH_SECONDS
	timer.autostart = true
	timer.timeout.connect(refresh)
	add_child(timer)


# A building's sprite, not yet standing anywhere
func make(type: String, id: String) -> FarmObject:
	var size := Defs.building_size(type)
	var sprite := AnimatedSprite2D.new()
	var frames := SpriteFrames.new()
	frames.add_frame("default", load(Defs.building_art(type)))
	sprite.sprite_frames = frames
	_world.fit_art(sprite, DECOR_OFFSET if size == 1 else BUILDING_OFFSET)
	_world.entities.add_child(sprite)
	return FarmObject.new(id, sprite, sprite, Vector2i.ZERO, size)


func remove(uid: String) -> void:
	_world.editor.remove(buildings[uid])
	buildings.erase(uid)
	Ranch.remove(uid)
	refresh()


# Sends the farmer to stand beside a tile
func walk_to(tile: Vector2i) -> void:
	_farmer_target = _world.tile_to_world(tile) + Vector2(-15, 3)


func act(action: String) -> void:
	_action = action
	_acting = ACTION_SECONDS


func herd_size(uid: String) -> int:
	return _herds.get(uid, []).size()


func has_bubble(uid: String) -> bool:
	return _bubbles.has(uid)


func refresh() -> void:
	for uid: String in _herds.keys() + _bubbles.keys() + buildings.keys():
		if uid == BOARD:
			continue
		var kept := buildings.has(uid)
		_refresh_herd(uid, kept)
		_refresh_bubble(uid, kept)
		if kept and Ranch.info(uid)["kind"] == "orchard":
			var type: String = Ranch.state(uid)["type"]
			var art := Defs.ripe_art(type) if Ranch.orchard_ready(uid) else Defs.building_art(type)
			buildings[uid].sprite.sprite_frames.set_frame("default", 0, load(art))
	var wanted := range(Orders.SLOTS).any(Orders.can_deliver)
	_show_bubble(BOARD, board, load(ORDERS_ICON) if wanted else null)


func _process(delta: float) -> void:
	_time += delta
	_move_farmer(delta)
	_move_dog(delta)
	for uid: String in _herds:
		for animal: Dictionary in _herds[uid]:
			animal["rest"] -= delta
			if animal["rest"] <= 0.0:
				animal["rest"] = randf_range(2.0, 7.0)
				animal["target"] = _spot()
			var offset: Vector2 = animal["offset"].move_toward(animal["target"], ANIMAL_SPEED * delta)
			var sprite: AnimatedSprite2D = animal["sprite"]
			if not is_equal_approx(offset.x, animal["offset"].x):
				sprite.flip_h = offset.x < animal["offset"].x
			animal["offset"] = offset
			sprite.position = buildings[uid].node.position + offset
	for uid: String in _bubbles:
		var object: FarmObject = board if uid == BOARD else buildings[uid]
		_bubbles[uid].position = object.node.position + Vector2(0, BUBBLE_HEIGHT[object.size == 1] + sin(_time * 3.0) * 2.0)


func _move_farmer(delta: float) -> void:
	if not farmer.position.is_equal_approx(_farmer_target):
		farmer.flip_h = _farmer_target.x < farmer.position.x
		farmer.position = farmer.position.move_toward(_farmer_target, FARMER_SPEED * delta)
		farmer.play("default")
	elif _action:
		# Tools are drawn on the right, towards the tile
		farmer.flip_h = false
		farmer.play(_action)
		_acting -= delta
		if _acting <= 0.0:
			_action = ""
	else:
		farmer.animation = "default"
		farmer.stop()


func _move_dog(delta: float) -> void:
	var spot := farmer.position + DOG_SIDE
	if dog.position.distance_to(spot) > DOG_SLACK or (dog.is_playing() and dog.position.distance_to(spot) > 2.0):
		dog.flip_h = spot.x < dog.position.x
		dog.position = dog.position.move_toward(spot, DOG_SPEED * delta)
		dog.play("default")
	else:
		dog.stop()
		dog.frame = 0


func dog_hit(point: Vector2) -> bool:
	return point.distance_to(dog.position + Vector2(0, -8)) < 12.0


# Petting the dog now and then is worth a little XP
func pet_dog() -> int:
	var now := Farm.now()
	if now - float(SaveManager.data["dog_petted_at"]) < PET_DOG_SECONDS:
		return 0
	SaveManager.data["dog_petted_at"] = now
	SaveManager.save_game()
	return PET_DOG_XP


# Animals roam the yard in front of their building
func _spot() -> Vector2:
	return Vector2(randf_range(-45, 45), randf_range(19, 45))


func _refresh_herd(uid: String, kept: bool) -> void:
	var count: int = Ranch.state(uid)["animals"].size() if kept and Ranch.info(uid)["kind"] == "home" else 0
	var herd: Array = _herds.get(uid, [])
	while herd.size() > count:
		herd.pop_back()["sprite"].queue_free()
	while herd.size() < count:
		var sprite := AnimatedSprite2D.new()
		sprite.sprite_frames = _frames(ANIMAL_ART, Ranch.info(uid)["animal"], 1.2)
		_world.fit_art(sprite, (ANIMAL_OFFSET * ANIMAL_SCALE[Ranch.info(uid)["animal"]]).round())
		_world.entities.add_child(sprite)
		sprite.play()
		sprite.frame = herd.size() % 2
		var start := _spot()
		sprite.position = buildings[uid].node.position + start
		herd.append({"sprite": sprite, "offset": start, "target": start, "rest": randf_range(0.5, 3.0)})
	if count:
		_herds[uid] = herd
	else:
		_herds.erase(uid)


func _refresh_bubble(uid: String, kept: bool) -> void:
	var item := Ranch.ready_item(uid) if kept else ""
	_show_bubble(uid, buildings.get(uid), Defs.icon(item) if item else null)


# An icon bobbing over something that has goods waiting, or nothing when the art is null
func _show_bubble(key: String, object: FarmObject, art: Texture2D) -> void:
	if not art:
		if _bubbles.has(key):
			_bubbles[key].queue_free()
			_bubbles.erase(key)
		return
	if not _bubbles.has(key):
		var bubble := Sprite2D.new()
		bubble.z_index = 50
		bubble.position = object.node.position + Vector2(0, BUBBLE_HEIGHT[object.size == 1])
		_world.add_child(bubble)
		_bubbles[key] = bubble
	_bubbles[key].texture = art


func _add_villager(who: String) -> void:
	var sprite := AnimatedSprite2D.new()
	sprite.sprite_frames = _frames(PERSON_ART, who, 0.8)
	_world.fit_art(sprite, (PERSON_OFFSET * PERSON_SCALE).round())
	_world.entities.add_child(sprite)
	sprite.play()
	var object := FarmObject.new("npc:" + who, sprite, sprite, _free_tile(VILLAGERS[who]))
	object.movable = false
	_world.editor.add(object)
	villagers[who] = object


func _add_board() -> void:
	var sprite := AnimatedSprite2D.new()
	var frames := SpriteFrames.new()
	frames.add_frame("default", load(BOARD_ART))
	sprite.sprite_frames = frames
	_world.fit_art(sprite, DECOR_OFFSET)
	_world.entities.add_child(sprite)
	var tile := BOARD_TILE
	if not SaveManager.data["layout"].has("board:orders"):
		tile = _free_tile(BOARD_TILE)
	board = FarmObject.new("board:orders", sprite, sprite, tile)
	_world.editor.add(board)


# The nearest tile that is neither built on nor farmed
func _free_tile(wanted: Vector2i) -> Vector2i:
	for reach in range(6):
		for x in range(-reach, reach + 1):
			for y in range(-reach, reach + 1):
				var tile := wanted + Vector2i(x, y)
				if not _world.editor.is_occupied(tile) and not Farm.is_tilled(tile):
					return tile
	return wanted


func _frames(art: String, who: String, speed: float) -> SpriteFrames:
	var frames := SpriteFrames.new()
	frames.set_animation_speed("default", speed)
	for i in 2:
		frames.add_frame("default", load(art % [who, i]))
	return frames

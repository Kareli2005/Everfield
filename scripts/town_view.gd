class_name TownView
extends Node

const ANIMAL_ART := "res://assets/sprites/animals/%s_%d.png"
const BUILDING_OFFSET := Vector2(-96, -112)
const DECOR_OFFSET := Vector2(-32, -72)
# Animals are drawn at the size they appear, so their offsets are already scaled down
const ANIMAL_OFFSET := Vector2(-32, -50.67)
const ANIMAL_SCALE := {"chicken": 0.4, "cow": 0.65, "sheep": 0.55, "pig": 0.52, "dog": 0.42}
const ANIMAL_SPEED := 12.0
const REFRESH_SECONDS := 0.5
const BOARD_ART := "res://assets/sprites/props/board.png"
const BOARD_TILE := Vector2i(-1, 3)
const BOARD := "board"
const ORDERS_ICON := "res://assets/ui/icon_orders.png"
const BUBBLE_HEIGHT := {true: -80.0, false: -88.0}
const DOG_SPEED := 40.0
# The dog wanders the yard in front of the house
const DOG_YARD := Rect2(-70, 50, 140, 50)
# Goods waiting in a building stand above it in a row, each new one popping in after the last
const MAX_GOODS := 5
const GOODS_GAP := 13.0
const GOODS_POP_SECONDS := 0.3
const PET_DOG_SECONDS := 600.0
const PET_DOG_XP := 2

var buildings := {}
var board: FarmObject
var dog := AnimatedSprite2D.new()

var _world: Node2D
var _herds := {}
var _bubbles := {}
var _goods := {}
var _dog_target := Vector2.ZERO
var _dog_rest := 0.0
var _time := 0.0


func _init(world: Node2D) -> void:
	_world = world


# Called once the layout editor is ready to take objects
func populate() -> void:
	for uid: String in Ranch.all():
		var object := make(Ranch.state(uid)["type"], "b:" + uid)
		_world.editor.add(object)
		buildings[uid] = object
	_add_board()
	dog.sprite_frames = _frames(ANIMAL_ART, "dog", 5.0)
	_world.fit_art(dog, (ANIMAL_OFFSET * ANIMAL_SCALE["dog"]).round())
	_world.entities.add_child(dog)
	dog.position = _world.editor.home_position() + DOG_YARD.get_center()
	_dog_target = dog.position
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


func herd_size(uid: String) -> int:
	return _herds.get(uid, []).size()


func goods_shown(uid: String) -> int:
	return _goods[uid].get_child_count() if _goods.has(uid) else 0


func refresh() -> void:
	for uid: String in _herds.keys() + _goods.keys() + buildings.keys():
		var kept := buildings.has(uid)
		_refresh_herd(uid, kept)
		_refresh_goods(uid, kept)
		if kept and Ranch.info(uid)["kind"] == "orchard":
			var type: String = Ranch.state(uid)["type"]
			var art := Defs.ripe_art(type) if Ranch.orchard_ready(uid) else Defs.building_art(type)
			buildings[uid].sprite.sprite_frames.set_frame("default", 0, load(art))
	var wanted := range(Orders.SLOTS).any(Orders.can_deliver)
	_show_bubble(BOARD, board, load(ORDERS_ICON) if wanted else null)


func _process(delta: float) -> void:
	_time += delta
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
		_bubbles[uid].position = board.node.position + Vector2(0, BUBBLE_HEIGHT[true] + sin(_time * 3.0) * 2.0)
	for uid: String in _goods:
		var object: FarmObject = buildings[uid]
		_goods[uid].position = object.node.position + Vector2(0, BUBBLE_HEIGHT[object.size == 1] + sin(_time * 3.0) * 2.0)


func _move_dog(delta: float) -> void:
	if dog.position.is_equal_approx(_dog_target):
		dog.stop()
		dog.frame = 0
		_dog_rest -= delta
		if _dog_rest <= 0.0:
			_dog_rest = randf_range(2.0, 6.0)
			var yard := DOG_YARD
			yard.position += _world.editor.home_position()
			_dog_target = yard.position + Vector2(randf() * yard.size.x, randf() * yard.size.y)
		return
	dog.flip_h = _dog_target.x < dog.position.x
	dog.position = dog.position.move_toward(_dog_target, DOG_SPEED * delta)
	dog.play("default")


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


# One icon for each lot of goods; new ones pop in one after another
func _refresh_goods(uid: String, kept: bool) -> void:
	var item := Ranch.ready_item(uid) if kept else ""
	var count := mini(Ranch.ready_count(uid), MAX_GOODS) if item else 0
	if count == 0:
		if _goods.has(uid):
			_goods[uid].queue_free()
			_goods.erase(uid)
		return
	if not _goods.has(uid):
		var row := Node2D.new()
		row.z_index = 50
		row.position = buildings[uid].node.position + Vector2(0, BUBBLE_HEIGHT[buildings[uid].size == 1])
		_world.add_child(row)
		_goods[uid] = row
	var row: Node2D = _goods[uid]
	var shown := row.get_child_count()
	for i in range(shown - 1, count - 1, -1):
		row.get_child(i).free()
	for i in range(shown, count):
		var icon := Sprite2D.new()
		icon.scale = Vector2.ZERO
		row.add_child(icon)
		var tween := icon.create_tween()
		tween.tween_interval((i - shown) * GOODS_POP_SECONDS)
		tween.tween_property(icon, "scale", Vector2.ONE, GOODS_POP_SECONDS).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for i in count:
		var icon: Sprite2D = row.get_child(i)
		icon.texture = Defs.icon(item)
		var from_middle := i - (count - 1) / 2.0
		icon.position = Vector2(from_middle * GOODS_GAP, absf(from_middle) * 2.0)


# An icon bobbing over the orders board, or nothing when the art is null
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

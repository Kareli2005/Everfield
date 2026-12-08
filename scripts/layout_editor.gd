class_name LayoutEditor
extends CanvasLayer

signal changed
signal rejected

const CARRIED_ALPHA := 0.7
const ICON := "res://assets/ui/icon_%s.png"

var active := false
var selected: FarmObject
# A building being placed for the first time
var pending: FarmObject
var preview_tile := Vector2i.ZERO
var edit_button := Button.new()
var rotate_button := Button.new()
var cancel_button := Button.new()
var hint := Label.new()
var bar := HBoxContainer.new()

var _world: Node2D
var _objects: Array[FarmObject] = []
var _occupied := {}
var _was_flipped := false
var _confirm: Callable


func _init(world: Node2D) -> void:
	_world = world


func _ready() -> void:
	bar.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 6)
	bar.grow_horizontal = Control.GROW_DIRECTION_BOTH
	bar.grow_vertical = Control.GROW_DIRECTION_BEGIN
	add_child(bar)
	for button: Button in [rotate_button, cancel_button, edit_button]:
		button.focus_mode = Control.FOCUS_NONE
		bar.add_child(button)
	rotate_button.text = "Rotate"
	rotate_button.icon = load(ICON % "rotate")
	cancel_button.icon = load(ICON % "cancel")
	cancel_button.text = "Cancel"
	rotate_button.pressed.connect(rotate)
	cancel_button.pressed.connect(cancel)
	edit_button.pressed.connect(func() -> void: set_active(not active))
	hint.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	hint.offset_top = -58
	hint.offset_bottom = -40
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(hint)
	_refresh()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_E:
		set_active(not active)
		return
	if not active:
		return
	if event is InputEventMouseMotion and selected:
		move_preview(_world.world_to_tile(_world.get_global_mouse_position()))
	elif event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		if selected:
			cancel()
		else:
			set_active(false)
	elif event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_R:
		rotate()


# Registers an object and puts it where the player last left it
func add(object: FarmObject) -> void:
	var saved: Dictionary = SaveManager.data["layout"].get(object.id, {})
	if not saved.is_empty():
		object.tile = Vector2i(int(saved["x"]), int(saved["y"]))
		object.flipped = saved["flipped"]
	_settle(object)
	_objects.append(object)
	_occupy(object, object)


# Where the house stands now, wherever the player moved it
func home_position() -> Vector2:
	for object in _objects:
		if object.id == "house":
			return _world.tile_to_world(object.tile)
	return Vector2.ZERO


func is_occupied(tile: Vector2i) -> bool:
	return _occupied.has(tile)


func set_active(value: bool) -> void:
	cancel()
	active = value
	_refresh()


func begin_new(object: FarmObject, confirm: Callable) -> void:
	set_active(true)
	pending = object
	_confirm = confirm
	pick_up(object)
	move_preview(_world.world_to_tile(_world.camera.position))


func remove(object: FarmObject) -> void:
	if selected == object:
		cancel()
	_occupy(object, null)
	_objects.erase(object)
	object.node.queue_free()


# The front-most building or villager under the point
func hit(point: Vector2) -> FarmObject:
	var found: FarmObject = null
	for object in _objects:
		if (object.id.begins_with("b:") or object.id.begins_with("npc:") or object.id.begins_with("board:")) and object.is_hit(point):
			if not found or object.node.position.y > found.node.position.y:
				found = object
	return found


func click(point: Vector2) -> void:
	if not selected:
		var object := object_at(point)
		if object:
			pick_up(object)
	# Clicking an object again before moving it puts it back, wherever on the sprite
	elif preview_tile == selected.tile and selected.is_hit(point):
		place(preview_tile)
	else:
		place(_world.world_to_tile(point))


# The front-most object under the point, or the one standing on that tile
func object_at(point: Vector2) -> FarmObject:
	var found: FarmObject = null
	for object in _objects:
		if _is_movable(object) and object.is_hit(point):
			if not found or object.node.position.y > found.node.position.y:
				found = object
	if found:
		return found
	var standing: FarmObject = _occupied.get(_world.world_to_tile(point))
	return standing if standing and _is_movable(standing) else null


func pick_up(object: FarmObject) -> void:
	selected = object
	preview_tile = object.tile
	_was_flipped = object.flipped
	object.node.modulate.a = CARRIED_ALPHA
	object.node.z_index = 1
	Sound.play("pick_up")
	_refresh()


func move_preview(tile: Vector2i) -> void:
	preview_tile = tile
	selected.node.position = _world.tile_to_world(tile)
	changed.emit()


func can_place(object: FarmObject, tile: Vector2i) -> bool:
	return object.footprint(tile).all(func(cell: Vector2i) -> bool:
		return _is_owned_land(cell) and not Farm.is_tilled(cell) and _occupied.get(cell, object) == object)


func place(tile: Vector2i) -> bool:
	if not selected:
		return false
	move_preview(tile)
	if not can_place(selected, tile):
		Sound.play("error")
		rejected.emit()
		return false
	var placing_new := selected == pending
	if placing_new:
		selected.tile = tile
		if not _confirm.call():
			return false
		_objects.append(selected)
		pending = null
	else:
		_occupy(selected, null)
		selected.tile = tile
	_occupy(selected, selected)
	SaveManager.data["layout"][selected.id] = {"x": tile.x, "y": tile.y, "flipped": selected.flipped}
	SaveManager.save_game()
	if not placing_new:
		Sound.play("put_down")
	_drop()
	if placing_new:
		set_active(false)
	return true


func rotate() -> void:
	if selected:
		selected.flipped = not selected.flipped
		Sound.play("rotate")


func cancel() -> void:
	if selected and selected == pending:
		pending.node.queue_free()
		pending = null
		selected = null
		_refresh()
	elif selected:
		selected.flipped = _was_flipped
		_drop()


func _drop() -> void:
	_settle(selected)
	selected.node.modulate.a = 1.0
	selected.node.z_index = 0
	selected = null
	_refresh()


func _settle(object: FarmObject) -> void:
	object.node.position = _world.tile_to_world(object.tile)


func _occupy(object: FarmObject, owner_object: FarmObject) -> void:
	for cell in object.footprint(object.tile):
		if owner_object:
			_occupied[cell] = owner_object
		else:
			_occupied.erase(cell)


func _is_movable(object: FarmObject) -> bool:
	return object.movable and object.footprint(object.tile).all(_is_owned_land)


func _is_owned_land(cell: Vector2i) -> bool:
	var plot := Land.plot_of(cell)
	return Land.exists(plot) and Land.is_owned(plot)


func _refresh() -> void:
	edit_button.text = "Done" if active else "Edit layout"
	edit_button.icon = load(ICON % ("done" if active else "edit"))
	rotate_button.visible = selected != null
	cancel_button.visible = selected != null
	hint.visible = active
	hint.text = "Click an empty spot to place it" if selected else "Click an object to move it"
	changed.emit()

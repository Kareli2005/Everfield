extends "res://tests/test_case.gd"

const GAME_SCENE := "res://scenes/main.tscn"

var _heard: Array[String] = []


func test_every_sound_loads() -> void:
	var sound := _sound()
	for id: String in sound.NAMES:
		check(sound._streams[id] is AudioStreamWAV, id + " loads")


func test_farm_actions_are_heard() -> void:
	var world := open_scene(GAME_SCENE)
	_listen()
	var tile := Vector2i(3, 3)
	world.farm_ui.select_tool(FarmUi.Tool.HOE)
	world.work(tile, false)
	world.farm_ui.select_tool(FarmUi.Tool.SEED)
	world.work(tile + Vector2i(1, 0), false)
	check_equal(_heard, ["till", "error"] as Array[String], "hoe, then sowing on grass")


func test_a_button_clicks_once() -> void:
	var world := open_scene(GAME_SCENE)
	await wait_frames()
	_listen()
	world.farm_ui.tool_buttons[1].pressed.emit()
	await wait_frames()
	check_equal(_heard, ["click"] as Array[String], "plain button")


func test_a_button_with_its_own_sound_does_not_click() -> void:
	var world := open_scene(GAME_SCENE)
	world.editor.set_active(true)
	world.editor.pick_up(world.editor._objects[0])
	await wait_frames()
	_listen()
	world.editor.rotate_button.pressed.emit()
	await wait_frames()
	check_equal(_heard, ["rotate"] as Array[String], "rotate only")


func cleanup() -> void:
	if _sound().played.is_connected(_hear):
		_sound().played.disconnect(_hear)
	super()


func _sound() -> Node:
	return tree.root.get_node("Sound")


func _listen() -> void:
	_heard.clear()
	_sound().played.connect(_hear)


func _hear(id: String) -> void:
	_heard.append(id)

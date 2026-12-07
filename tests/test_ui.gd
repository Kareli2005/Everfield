extends "res://tests/test_case.gd"

const GAME_SCENE := "res://scenes/main.tscn"
const MENU_SCENE := "res://scenes/main_menu.tscn"
const SETTINGS_SCENE := "res://scenes/settings_menu.tscn"


func test_escape_pauses_and_resumes_the_game() -> void:
	var world := open_scene(GAME_SCENE)
	await wait_frames()
	await _press(KEY_ESCAPE)
	check(world.pause_menu.panel != null and tree.paused, "paused")
	await _press(KEY_ESCAPE)
	check(world.pause_menu.panel == null and not tree.paused, "resumed")


func test_escape_leaves_edit_layout_before_pausing() -> void:
	var world := open_scene(GAME_SCENE)
	await wait_frames()
	await _press(KEY_E)
	check(world.editor.active, "E starts editing")
	await _press(KEY_ESCAPE)
	check(not world.editor.active, "editing ended")
	check(not tree.paused, "not paused yet")


func test_menu_button_opens_the_pause_menu() -> void:
	var world := open_scene(GAME_SCENE)
	world.pause_menu.menu_button.pressed.emit()
	check(tree.paused, "paused")
	world.pause_menu.resume_button.pressed.emit()
	check(not tree.paused, "resumed")


func test_h_returns_to_the_house() -> void:
	var world := open_scene(GAME_SCENE)
	await wait_frames()
	world.camera.glide_to(Vector2(500, 300))
	await _press(KEY_H)
	var home: Vector2 = world.tile_to_world(world.HOUSE_TILE)
	check(world.camera._target_position.is_equal_approx(home), "back at the house")


func test_a_blocked_spot_is_explained() -> void:
	var world := open_scene(GAME_SCENE)
	world.editor.pick_up(world.editor._objects[0])
	world.editor.place(Vector2i(Land.PLOT_SIZE, 0))
	check(world.hud.toast_panel.visible, "message shown")
	world.pause_menu.open()
	check(not world.hud.toast_panel.visible, "message cleared by pausing")


func test_how_to_play_opens_and_closes() -> void:
	var menu := open_scene(MENU_SCENE)
	var count := menu.get_child_count()
	menu.help_button.pressed.emit()
	check_equal(menu.get_child_count(), count + 1, "opened")
	menu.get_child(-1).back_button.pressed.emit()
	await wait_frames()
	check_equal(menu.get_child_count(), count, "closed")


func test_reset_restores_the_default_settings() -> void:
	var settings := tree.root.get_node("GameSettings")
	var screen := open_scene(SETTINGS_SCENE)
	screen.speed_slider.value = 1.5
	check_equal(screen.speed_value.text, "150%", "speed shown")
	screen.reset_button.pressed.emit()
	check_equal(settings.camera_speed, 1.0, "speed")
	check_equal(screen.speed_value.text, "100%", "speed shown after reset")


func _press(key: Key) -> void:
	for pressed in [true, false]:
		var event := InputEventKey.new()
		event.keycode = key
		event.physical_keycode = key
		event.pressed = pressed
		tree.root.push_input(event)
	await wait_frames()

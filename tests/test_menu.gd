extends "res://tests/test_case.gd"

const MENU_SCENE := "res://scenes/main_menu.tscn"


func test_continue_is_hidden_without_a_save() -> void:
	var menu := open_scene(MENU_SCENE)
	check(not menu.continue_button.visible, "continue hidden")
	check(menu.new_game_button.visible, "new game shown")


func test_continue_is_shown_with_a_save() -> void:
	save_manager.save_game()
	check(open_scene(MENU_SCENE).continue_button.visible, "continue shown")


func test_settings_open_and_close() -> void:
	var menu := open_scene(MENU_SCENE)
	var count := menu.get_child_count()
	menu.settings_button.pressed.emit()
	check_equal(menu.get_child_count(), count + 1, "settings opened")
	menu.get_child(-1).back_button.pressed.emit()
	await wait_frames()
	check_equal(menu.get_child_count(), count, "settings closed")


func test_volume_stays_in_range() -> void:
	var settings := tree.root.get_node("GameSettings")
	var original: float = settings.master_volume
	settings.master_volume = 3.0
	check_equal(settings.master_volume, 1.0, "upper limit")
	settings.master_volume = -1.0
	check_equal(settings.master_volume, 0.0, "lower limit")
	settings.master_volume = original

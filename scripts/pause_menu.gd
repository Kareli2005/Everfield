class_name PauseMenu
extends CanvasLayer

const MENU_SCENE := "res://scenes/main_menu.tscn"
const SETTINGS_SCENE := preload("res://scenes/settings_menu.tscn")

var menu_button := Button.new()
var panel: MenuPanel
var resume_button: Button
var quit_dialog := ConfirmationDialog.new()


func _ready() -> void:
	layer = 10
	process_mode = Node.PROCESS_MODE_ALWAYS
	menu_button.text = "Menu"
	menu_button.icon = load("res://assets/ui/icon_menu.png")
	menu_button.add_theme_font_size_override("font_size", 10)
	menu_button.focus_mode = Control.FOCUS_NONE
	FarmUi.compact(menu_button)
	# Sits at the right end of the game's top bar
	menu_button.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 7)
	menu_button.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	menu_button.pressed.connect(open)
	add_child(menu_button)
	quit_dialog.title = "Quit"
	quit_dialog.dialog_text = "Quit the game?\nYour farm will be saved."
	quit_dialog.ok_button_text = "Quit"
	quit_dialog.confirmed.connect(_quit)
	add_child(quit_dialog)


func _unhandled_input(event: InputEvent) -> void:
	if not panel and event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		open()


func open() -> void:
	if panel:
		return
	get_tree().paused = true
	menu_button.hide()
	panel = MenuPanel.new("Paused")
	resume_button = panel.add_button("Resume", resume)
	panel.add_button("Settings", func() -> void: _show_over(SETTINGS_SCENE.instantiate()))
	panel.add_button("How to play", func() -> void: _show_over(HelpPanel.new()))
	panel.add_button("Main menu", _leave_to_menu)
	if can_quit():
		panel.add_button("Quit game", quit_dialog.popup_centered)
	panel.closed.connect(resume)
	add_child(panel)
	resume_button.grab_focus()


func resume() -> void:
	if not panel:
		return
	panel.queue_free()
	panel = null
	menu_button.show()
	get_tree().paused = false


# Browsers and phones close apps their own way
static func can_quit() -> bool:
	return not (OS.has_feature("web") or OS.has_feature("mobile"))


func _show_over(overlay: Control) -> void:
	panel.hide()
	overlay.closed.connect(func() -> void:
		overlay.queue_free()
		panel.show()
		resume_button.grab_focus())
	add_child(overlay)


func _leave_to_menu() -> void:
	SaveManager.save_game()
	get_tree().paused = false
	get_tree().change_scene_to_file(MENU_SCENE)


func _quit() -> void:
	SaveManager.save_game()
	get_tree().quit()

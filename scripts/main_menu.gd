extends Control

const GAME_SCENE := "res://scenes/main.tscn"
const SETTINGS_SCENE := preload("res://scenes/settings_menu.tscn")

@onready var continue_button: Button = %ContinueButton
@onready var new_game_button: Button = %NewGameButton
@onready var settings_button: Button = %SettingsButton
@onready var credits_button: Button = %CreditsButton
@onready var quit_button: Button = %QuitButton

var _confirm_dialog := ConfirmationDialog.new()
var _credits_dialog := AcceptDialog.new()


func _ready() -> void:
	_setup_buttons()
	_setup_dialogs()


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
	_confirm_dialog.dialog_text = "Start over?\nYour current save will be erased."
	_confirm_dialog.ok_button_text = "Start over"
	_confirm_dialog.confirmed.connect(_start_new_game)
	_credits_dialog.title = "Credits"
	_credits_dialog.dialog_text = "%s\nVersion %s\nMade with Godot %s" % [
		ProjectSettings.get_setting("application/config/name"),
		ProjectSettings.get_setting("application/config/version", "dev"),
		Engine.get_version_info()["string"],
	]
	for dialog in [_confirm_dialog, _credits_dialog]:
		dialog.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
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

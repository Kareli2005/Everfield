extends Control

signal closed

@onready var volume_slider: HSlider = %VolumeSlider
@onready var volume_value: Label = %VolumeValue
@onready var music_slider: HSlider = %MusicSlider
@onready var music_value: Label = %MusicValue
@onready var effects_slider: HSlider = %EffectsSlider
@onready var effects_value: Label = %EffectsValue
@onready var speed_slider: HSlider = %SpeedSlider
@onready var speed_value: Label = %SpeedValue
@onready var fullscreen_toggle: CheckButton = %FullscreenToggle
@onready var vsync_toggle: CheckButton = %VsyncToggle
@onready var reset_button: Button = %ResetButton
@onready var back_button: Button = %BackButton


func _ready() -> void:
	_show_settings()
	volume_slider.value_changed.connect(func(value: float) -> void:
		GameSettings.master_volume = value
		_show_values())
	music_slider.value_changed.connect(func(value: float) -> void:
		GameSettings.music_volume = value
		_show_values())
	effects_slider.value_changed.connect(func(value: float) -> void:
		GameSettings.effects_volume = value
		_show_values())
	speed_slider.value_changed.connect(func(value: float) -> void:
		GameSettings.camera_speed = value
		_show_values())
	fullscreen_toggle.toggled.connect(func(on: bool) -> void: GameSettings.fullscreen = on)
	vsync_toggle.toggled.connect(func(on: bool) -> void: GameSettings.vsync = on)
	reset_button.pressed.connect(func() -> void:
		GameSettings.reset()
		_show_settings())
	back_button.pressed.connect(close)
	back_button.grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()


func _show_settings() -> void:
	volume_slider.set_value_no_signal(GameSettings.master_volume)
	music_slider.set_value_no_signal(GameSettings.music_volume)
	effects_slider.set_value_no_signal(GameSettings.effects_volume)
	speed_slider.set_value_no_signal(GameSettings.camera_speed)
	fullscreen_toggle.set_pressed_no_signal(GameSettings.fullscreen)
	vsync_toggle.set_pressed_no_signal(GameSettings.vsync)
	_show_values()


func _show_values() -> void:
	volume_value.text = "%d%%" % roundi(GameSettings.master_volume * 100)
	music_value.text = "%d%%" % roundi(GameSettings.music_volume * 100)
	effects_value.text = "%d%%" % roundi(GameSettings.effects_volume * 100)
	speed_value.text = "%d%%" % roundi(GameSettings.camera_speed * 100)


func close() -> void:
	GameSettings.save()
	closed.emit()

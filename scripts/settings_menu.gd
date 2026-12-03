extends Control

signal closed

@onready var volume_slider: HSlider = %VolumeSlider
@onready var fullscreen_toggle: CheckButton = %FullscreenToggle
@onready var back_button: Button = %BackButton


func _ready() -> void:
	volume_slider.value = GameSettings.master_volume
	fullscreen_toggle.button_pressed = GameSettings.fullscreen
	volume_slider.value_changed.connect(func(value: float) -> void: GameSettings.master_volume = value)
	fullscreen_toggle.toggled.connect(func(on: bool) -> void: GameSettings.fullscreen = on)
	back_button.pressed.connect(close)
	back_button.grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()


func close() -> void:
	GameSettings.save()
	closed.emit()

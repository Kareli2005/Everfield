class_name Hud
extends CanvasLayer

const TOAST_SECONDS := 1.8

var toast_panel := PanelContainer.new()
var toast_label := Label.new()

var _camera: Camera2D
var _home: Callable
var _toast_tween: Tween


func _init(camera: Camera2D, home: Callable) -> void:
	_camera = camera
	_home = home


func _ready() -> void:
	toast_panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP, Control.PRESET_MODE_MINSIZE, 62)
	toast_panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	toast_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	toast_panel.add_child(toast_label)
	toast_panel.hide()
	add_child(toast_panel)


# A paused message would otherwise hang behind the pause menu
func _notification(what: int) -> void:
	if what == NOTIFICATION_PAUSED:
		toast_panel.hide()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_H:
		go_home()


func go_home() -> void:
	_camera.glide_to(_home.call())


func toast(message: String) -> void:
	if _toast_tween:
		_toast_tween.kill()
	toast_label.text = message
	toast_panel.reset_size()
	toast_panel.modulate.a = 1.0
	toast_panel.show()
	_toast_tween = create_tween()
	_toast_tween.tween_interval(TOAST_SECONDS)
	_toast_tween.tween_property(toast_panel, "modulate:a", 0.0, 0.4)
	_toast_tween.tween_callback(toast_panel.hide)

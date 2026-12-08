class_name MenuPanel
extends Control

signal closed

const DIM := Color(0, 0, 0, 0.55)
const DRAWER_DIM := Color(0.1, 0.12, 0.05, 0.18)
# Drawers hang below the top bar on the right of the screen
const DRAWER_TOP := 36.0
const DRAWER_MARGIN := 4
const SLIDE_SECONDS := 0.18

var rows := VBoxContainer.new()


func _init(title: String, width := 220.0, drawer := false) -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var dim := ColorRect.new()
	dim.color = DRAWER_DIM if drawer else DIM
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var panel := PanelContainer.new()
	panel.custom_minimum_size.x = width
	if drawer:
		dim.gui_input.connect(_close_on_click)
		var slide := Control.new()
		slide.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		slide.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(slide)
		panel.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, DRAWER_MARGIN)
		panel.offset_top = DRAWER_TOP
		panel.grow_horizontal = Control.GROW_DIRECTION_BEGIN
		slide.add_child(panel)
		slide.position.x = width
		slide.create_tween().tween_property(slide, "position:x", 0.0, SLIDE_SECONDS).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	else:
		var center := CenterContainer.new()
		center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		add_child(center)
		center.add_child(panel)
	rows.add_theme_constant_override("separation", 6)
	panel.add_child(rows)
	var heading := Label.new()
	heading.text = title
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	rows.add_child(heading)


func add_button(text: String, action: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.pressed.connect(action)
	rows.add_child(button)
	return button


# A scrolling area for long shops
func add_list(height: float) -> VBoxContainer:
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size.y = height
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	rows.add_child(scroll)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(list)
	return list


# Clicking the farm beside a drawer closes it
func _close_on_click(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		closed.emit()


func _unhandled_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		closed.emit()

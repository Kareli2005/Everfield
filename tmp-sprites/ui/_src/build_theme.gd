extends SceneTree

# Rebuilds resources/ui_theme.tres: godot --headless --script tmp-sprites/ui/_src/build_theme.gd

const ART := "res://assets/ui/%s.svg"
const TEXT := Color("#f3f1ea")
const SHADOW := Color("#2a1a0e")
const DIM := Color("#b3b8c4")
const SIZE := 14

var theme := Theme.new()

func _initialize() -> void:
	var font := FontVariation.new()
	font.variation_embolden = 0.7
	theme.default_font = font
	theme.default_font_size = SIZE

	for type in ["Label", "Button", "CheckButton"]:
		theme.set_color("font_shadow_color", type, SHADOW)
		theme.set_constant("shadow_offset_x", type, 1)
		theme.set_constant("shadow_offset_y", type, 1)
	theme.set_color("font_color", "Label", TEXT)

	for state in ["normal", "hover", "pressed", "disabled"]:
		var art: String = "button" if state == "normal" else "button_" + state
		theme.set_stylebox(state, "Button", _box(art, 10, 10, 6))
		theme.set_stylebox(state, "CheckButton", StyleBoxEmpty.new())
	theme.set_stylebox("focus", "Button", _box("focus", 10, 10, 6))
	theme.set_stylebox("focus", "CheckButton", _box("focus", 10, 4, 2))
	for color in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		theme.set_color(color, "Button", TEXT)
		theme.set_color(color, "CheckButton", TEXT)
	theme.set_color("font_disabled_color", "Button", DIM)
	theme.set_constant("h_separation", "Button", 6)

	for type in ["PanelContainer", "Panel"]:
		theme.set_stylebox("panel", type, _box("panel", 10, 10, 7))
	# Flat, so the window border is the only frame around a dialog
	var body := StyleBoxFlat.new()
	body.bg_color = Color("#614025")
	body.set_content_margin_all(12)
	theme.set_stylebox("panel", "AcceptDialog", body)

	# The title bar is drawn by stretching the frame above the window
	var border := _box("panel", 10, 6, 6)
	border.expand_margin_top = 28
	border.expand_margin_left = 3
	border.expand_margin_right = 3
	border.expand_margin_bottom = 3
	theme.set_stylebox("embedded_border", "Window", border)
	theme.set_stylebox("embedded_unfocused_border", "Window", border)
	theme.set_constant("title_height", "Window", 26)
	theme.set_constant("close_h_offset", "Window", 18)
	theme.set_constant("close_v_offset", "Window", 20)
	theme.set_icon("close", "Window", load(ART % "icon_cancel"))
	theme.set_icon("close_pressed", "Window", load(ART % "icon_cancel"))
	theme.set_color("title_color", "Window", Color("#f8e47a"))
	theme.set_font("title_font", "Window", theme.default_font)
	theme.set_font_size("title_font_size", "Window", SIZE)

	theme.set_stylebox("slider", "HSlider", _box("slider_track", 5, 0, 5))
	theme.set_stylebox("grabber_area", "HSlider", _box("slider_fill", 5, 0, 5))
	theme.set_stylebox("grabber_area_highlight", "HSlider", _box("slider_fill", 5, 0, 5))
	theme.set_icon("grabber", "HSlider", load(ART % "grabber"))
	theme.set_icon("grabber_highlight", "HSlider", load(ART % "grabber_hover"))
	theme.set_icon("grabber_disabled", "HSlider", load(ART % "grabber"))
	for suffix in ["", "_disabled", "_mirrored", "_disabled_mirrored"]:
		theme.set_icon("checked" + suffix, "CheckButton", load(ART % "toggle_on"))
		theme.set_icon("unchecked" + suffix, "CheckButton", load(ART % "toggle_off"))

	print("save ", ResourceSaver.save(theme, "res://resources/ui_theme.tres"))
	quit()

func _box(art: String, edge: int, pad_x: int, pad_y: int) -> StyleBoxTexture:
	var box := StyleBoxTexture.new()
	box.texture = load(ART % art)
	box.set_texture_margin_all(edge)
	box.content_margin_left = pad_x
	box.content_margin_right = pad_x
	box.content_margin_top = pad_y
	box.content_margin_bottom = pad_y
	return box

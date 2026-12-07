class_name FarmUi
extends CanvasLayer

enum Tool { HAND, HOE, SEED, WATER }

const ICON := "res://assets/ui/icon_%s.svg"
const CROP_ICON := "res://assets/ui/crop_%s.svg"
const BAR_ART := "res://assets/ui/slider_%s.svg"
const TOOL_NAMES := ["Hand", "Hoe", "Seeds", "Water"]
const TOOL_ICONS := ["hand", "hoe", "seed", "water"]
const SELECTED := Color(1.35, 1.25, 0.75)
const SMALL_TEXT := 9

signal changed

var tool := Tool.HAND
var seed_id := "wheat"
var tool_buttons: Array[Button] = []
var bag_button: Button
var shop_button: Button
var seed_buttons := {}
var seed_bar := HBoxContainer.new()
var level_label := Label.new()
var xp_bar := ProgressBar.new()
var status := Label.new()
var panel: MenuPanel

var _hud: Hud
var _editor: LayoutEditor
var _refresh_coins: Callable


func _init(hud: Hud, editor: LayoutEditor, refresh_coins: Callable) -> void:
	_hud = hud
	_editor = editor
	_refresh_coins = refresh_coins


func _ready() -> void:
	_build_level_panel()
	_build_toolbar()
	_build_seed_bar()
	status.set_anchors_preset(Control.PRESET_TOP_WIDE)
	status.offset_top = 66
	status.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(status)
	_editor.changed.connect(_follow_editor)
	if Farm.rescue():
		_hud.toast("A neighbour gave you some wheat seeds")
	refresh()


func _unhandled_input(event: InputEvent) -> void:
	if _editor.active:
		return
	if event.is_action_pressed("ui_cancel") and tool != Tool.HAND:
		get_viewport().set_input_as_handled()
		select_tool(Tool.HAND)
	elif event is InputEventKey and event.pressed and not event.echo:
		var number: int = event.keycode - KEY_1
		if number >= 0 and number < tool_buttons.size():
			select_tool(number as Tool)


func select_tool(next: Tool) -> void:
	tool = next
	refresh()


func select_seed(id: String) -> void:
	seed_id = id
	select_tool(Tool.SEED)


func gain_xp(amount: int) -> void:
	var levels := Progress.gain(amount)
	SaveManager.save_game()
	if levels > 0:
		var unlocked := Crops.unlocked_at(Progress.level()).map(func(id: String) -> String: return Crops.ALL[id]["name"])
		var news := "" if unlocked.is_empty() else "  New seeds: %s" % ", ".join(unlocked)
		_hud.toast("Level %d!%s" % [Progress.level(), news])
	refresh()


func refresh() -> void:
	var level := Progress.level()
	level_label.text = "Lv %d" % level
	xp_bar.max_value = Progress.xp_for_next(level)
	xp_bar.value = Progress.xp_into_level()
	xp_bar.tooltip_text = "%d / %d XP" % [xp_bar.value, xp_bar.max_value]
	for i in tool_buttons.size():
		tool_buttons[i].modulate = SELECTED if i == tool else Color.WHITE
	seed_bar.visible = tool == Tool.SEED and not _editor.active
	for id: String in seed_buttons:
		var button: Button = seed_buttons[id]
		button.visible = level >= Crops.ALL[id]["level"]
		button.text = "%s x%d" % [Crops.ALL[id]["name"], Farm.seeds_of(id)]
		button.modulate = SELECTED if id == seed_id else Color.WHITE
	_refresh_coins.call()
	changed.emit()


func open_shop() -> void:
	_open("Seed shop", 360.0)
	var level := Progress.level()
	for id: String in Crops.ALL:
		var crop: Dictionary = Crops.ALL[id]
		var locked: bool = level < crop["level"]
		var details := "Level %d" % crop["level"] if locked else "%s, sells %d" % [_time(crop["seconds"]), crop["sell"]]
		var row := _row(id, "%s\n%s" % [crop["name"], details])
		for count in [1, 5]:
			var price: int = crop["seed"] * count
			var button := _row_button(row, "x%d  %d" % [count, price], func() -> void: _buy(id, count))
			button.disabled = locked or not SaveManager.can_afford({"coins": price})
	panel.add_button("Close", close_panel)


func open_bag() -> void:
	_open("Bag", 320.0)
	var empty := true
	for id: String in Crops.ALL:
		var held := Farm.produce_of(id)
		if held == 0:
			continue
		empty = false
		var row := _row(id, "%s x%d" % [Crops.ALL[id]["name"], held])
		_row_button(row, "Sell  %d" % (held * Crops.ALL[id]["sell"]), func() -> void: _sell(id))
	if empty:
		var note := Label.new()
		note.text = "Nothing harvested yet"
		note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		panel.rows.add_child(note)
	panel.add_button("Close", close_panel)


func close_panel() -> void:
	if panel:
		panel.queue_free()
		panel = null


func _buy(id: String, count: int) -> void:
	if Farm.buy_seeds(id, count):
		seed_id = id
		refresh()
		open_shop()


func _sell(id: String) -> void:
	var earned := Farm.sell(id)
	_hud.toast("Sold for %s coins" % LandShop.format_amount(earned))
	refresh()
	open_bag()


func _open(title: String, width: float) -> void:
	close_panel()
	panel = MenuPanel.new(title, width)
	panel.rows.add_theme_constant_override("separation", 2)
	panel.closed.connect(close_panel)
	add_child(panel)


func _row(crop_id: String, text: String) -> HBoxContainer:
	var row := HBoxContainer.new()
	var icon := TextureRect.new()
	icon.texture = load(CROP_ICON % crop_id)
	icon.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	icon.custom_minimum_size = Vector2(28, 26)
	row.add_child(icon)
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", SMALL_TEXT + 1)
	label.add_theme_constant_override("line_spacing", -2)
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(label)
	panel.rows.add_child(row)
	return row


func _row_button(row: HBoxContainer, text: String, action: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.add_theme_font_size_override("font_size", SMALL_TEXT + 1)
	button.custom_minimum_size.x = 62
	button.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	button.pressed.connect(action)
	row.add_child(button)
	return button


func _build_level_panel() -> void:
	var holder := PanelContainer.new()
	holder.position = Vector2(6, 38)
	add_child(holder)
	var row := HBoxContainer.new()
	holder.add_child(row)
	level_label.add_theme_font_size_override("font_size", SMALL_TEXT + 1)
	row.add_child(level_label)
	xp_bar.show_percentage = false
	xp_bar.custom_minimum_size = Vector2(60, 10)
	xp_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	for part: Array in [["background", "track"], ["fill", "fill"]]:
		var box := StyleBoxTexture.new()
		box.texture = load(BAR_ART % part[1])
		box.set_texture_margin_all(5)
		xp_bar.add_theme_stylebox_override(part[0], box)
	row.add_child(xp_bar)


func _build_toolbar() -> void:
	for i in TOOL_NAMES.size():
		var button := _tool_button(TOOL_NAMES[i], TOOL_ICONS[i], func() -> void: select_tool(i as Tool))
		button.tooltip_text = "%s (%d)" % [TOOL_NAMES[i], i + 1]
		tool_buttons.append(button)
	bag_button = _tool_button("Bag", "bag", open_bag)
	shop_button = _tool_button("Shop", "shop", open_shop)
	for button: Button in [_editor.rotate_button, _editor.cancel_button, _editor.edit_button]:
		_stack(button)
	# The layout editor's own buttons follow the tools
	var order := tool_buttons + [bag_button, shop_button]
	for i in order.size():
		_editor.bar.move_child(order[i], i)


func _tool_button(text: String, icon: String, action: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.icon = load(ICON % icon)
	_stack(button)
	button.focus_mode = Control.FOCUS_NONE
	button.pressed.connect(action)
	_editor.bar.add_child(button)
	return button


# Icon over a small caption
func _stack(button: Button) -> void:
	button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	button.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
	button.add_theme_font_size_override("font_size", SMALL_TEXT)
	button.custom_minimum_size.x = 42


func _build_seed_bar() -> void:
	seed_bar.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 56)
	seed_bar.grow_horizontal = Control.GROW_DIRECTION_BOTH
	seed_bar.grow_vertical = Control.GROW_DIRECTION_BEGIN
	add_child(seed_bar)
	for id: String in Crops.ALL:
		var button := Button.new()
		button.icon = load(CROP_ICON % id)
		button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		button.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		button.add_theme_font_size_override("font_size", SMALL_TEXT)
		button.focus_mode = Control.FOCUS_NONE
		button.pressed.connect(func() -> void: select_seed(id))
		seed_bar.add_child(button)
		seed_buttons[id] = button


# Farming tools make way while the layout is being edited
func _follow_editor() -> void:
	var editing := _editor.active
	if editing:
		tool = Tool.HAND
	for button in tool_buttons + [bag_button, shop_button]:
		button.visible = not editing
	if editing:
		seed_bar.hide()
		status.text = ""


static func _time(seconds: float) -> String:
	var total := ceili(seconds)
	return "%ds" % total if total < 60 else "%dm %02ds" % [total / 60, total % 60]


func describe(tile: Vector2i) -> String:
	var id := Farm.crop_at(tile)
	if not id:
		return ""
	var crop_name: String = Crops.ALL[id]["name"]
	if Farm.is_ripe(tile):
		return "%s is ready" % crop_name
	var watered := ", watered" if Farm.is_watered(tile) else ""
	return "%s: %s left%s" % [crop_name, _time(Farm.seconds_left(tile)), watered]

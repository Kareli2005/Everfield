class_name FarmUi
extends CanvasLayer

enum Tool { HAND, HOE, SEED, WATER, FERTILIZE }

const ICON := "res://assets/ui/icon_%s.png"
const CROP_ICON := "res://assets/ui/crop_%s.png"
const BAR_ART := "res://assets/ui/slider_%s.png"
const SELECTED_ART := "res://assets/ui/button_selected.png"
const TOOL_NAMES := ["Hand", "Hoe", "Seeds", "Water", "Fertilize"]
const TOOL_ICONS := ["hand", "hoe", "seed", "water", "fertilizer"]
const SELECTED_TEXT := Color(0.31, 0.21, 0.12)
const GOOD_TEXT := Color(0.24, 0.5, 0.16)
const BAD_TEXT := Color(0.69, 0.25, 0.16)
const REWARD_TEXT := Color(0.62, 0.38, 0.05)
const SMALL_TEXT := 9
const EDGE := 4
# Room left at the right of the top bar for the menu button
const MENU_ROOM := 64
const THEME := "res://resources/ui_theme.tres"
const COMPACT_PADDING := Vector2(4, 3)
const SIDE_BUTTON := Vector2(74, 28)

static var _compact_styles := {}
const LEVEL_COINS := 50
const LEVEL_GEMS := 1

signal changed

var tool := Tool.HAND
var seed_id := "wheat"
var tool_buttons: Array[Button] = []
var bag_button: Button
var shop_button: Button
var build_button: Button
var orders_button: Button
var awards_button: Button
var goals_button: Button
var seed_buttons := {}
var seed_bar := HBoxContainer.new()
var level_label := Label.new()
var xp_bar := ProgressBar.new()
var status := Label.new()
var top_bar := PanelContainer.new()
var tool_rail := PanelContainer.new()
var menu_column := PanelContainer.new()
var status_box := PanelContainer.new()
var seed_box := PanelContainer.new()
var panel: MenuPanel
var fx: Fx
# Where flying coins and gems land
var coin_target: Control
var gem_target: Control

var _hud: Hud
var _editor: LayoutEditor
var _refresh_coins: Callable
var _counter: Control
var _goal_announced := false


func _init(hud: Hud, editor: LayoutEditor, refresh_coins: Callable, counter: Control) -> void:
	_hud = hud
	_editor = editor
	_refresh_coins = refresh_coins
	_counter = counter


func _ready() -> void:
	_build_top_bar()
	# A goal finished before this visit is not announced again
	_goal_announced = Quests.is_complete()
	_build_tool_rail()
	_build_menu_column()
	_build_seed_bar()
	status_box.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP, Control.PRESET_MODE_MINSIZE, 38)
	status_box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	status_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	status.add_theme_font_size_override("font_size", SMALL_TEXT + 1)
	status_box.add_child(status)
	status_box.hide()
	add_child(status_box)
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
		if number >= 0 and number < tool_buttons.size() and tool_buttons[number].visible:
			select_tool(number as Tool)
			Sound.play("click")


func _process(_delta: float) -> void:
	status_box.visible = status.text != ""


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
		Sound.play("level_up")
		var unlocked := Crops.unlocked_at(Progress.level()).map(func(id: String) -> String: return Crops.ALL[id]["name"])
		var news := "" if unlocked.is_empty() else "  New seeds: %s" % ", ".join(unlocked)
		var coins := 0
		for reached in range(Progress.level() - levels + 1, Progress.level() + 1):
			coins += LEVEL_COINS * reached
		SaveManager.add_coins(coins)
		SaveManager.data["gems"] = int(SaveManager.data["gems"]) + LEVEL_GEMS * levels
		SaveManager.save_game()
		var gems := LEVEL_GEMS * levels
		var prize := "+%d coins  +%d gem%s" % [coins, gems, "" if gems == 1 else "s"]
		_hud.toast("Level %d! %s%s" % [Progress.level(), prize, news])
		if fx:
			fx.celebrate("Level %d!" % Progress.level(), prize)
	refresh()


func refresh() -> void:
	var level := Progress.level()
	level_label.text = "Lv %d" % level
	xp_bar.max_value = Progress.xp_for_next(level)
	xp_bar.value = Progress.xp_into_level()
	xp_bar.tooltip_text = "%d / %d XP" % [xp_bar.value, xp_bar.max_value]
	for i in tool_buttons.size():
		highlight(tool_buttons[i], i == tool)
	tool_buttons[Tool.FERTILIZE].visible = level >= Farm.FERTILIZER_LEVEL and not _editor.active
	tool_buttons[Tool.FERTILIZE].text = "Fertilize %d" % Farm.fertilizer()
	highlight(orders_button, range(Orders.SLOTS).any(Orders.can_deliver))
	seed_bar.visible = tool == Tool.SEED and not _editor.active
	seed_box.visible = seed_bar.visible
	for id: String in seed_buttons:
		var button: Button = seed_buttons[id]
		button.visible = level >= Crops.ALL[id]["level"]
		button.text = "%s %d" % [Crops.ALL[id]["name"], Farm.seeds_of(id)]
		highlight(button, id == seed_id)
	_refresh_coins.call()
	refresh_goal()
	changed.emit()


func refresh_goal() -> void:
	var done := Quests.is_complete()
	highlight(goals_button, done)
	if done and not _goal_announced:
		_hud.toast("Goal complete! Claim your reward in Goals")
	_goal_announced = done


# Less padding than the theme gives, so the side columns fit the screen
static func compact(button: Button) -> void:
	for state: String in ["normal", "hover", "pressed", "disabled"]:
		button.add_theme_stylebox_override(state, _compact_style(state))


static func _compact_style(state: String) -> StyleBox:
	if not _compact_styles.has(state):
		var style: StyleBox
		if state == "selected":
			style = StyleBoxTexture.new()
			style.texture = load(SELECTED_ART)
			style.set_texture_margin_all(10)
		else:
			style = load(THEME).get_stylebox(state, "Button").duplicate()
		style.content_margin_left = COMPACT_PADDING.x
		style.content_margin_right = COMPACT_PADDING.x
		style.content_margin_top = COMPACT_PADDING.y
		style.content_margin_bottom = COMPACT_PADDING.y
		_compact_styles[state] = style
	return _compact_styles[state]


# Gold on the selected tool or on something that wants the player's attention
func highlight(button: Button, on: bool) -> void:
	for state: String in ["normal", "hover"]:
		button.add_theme_stylebox_override(state, _compact_style("selected" if on else state))
	for color: String in ["font_color", "font_hover_color"]:
		if on:
			button.add_theme_color_override(color, SELECTED_TEXT)
		else:
			button.remove_theme_color_override(color)
	if on:
		button.add_theme_color_override("font_shadow_color", Color.TRANSPARENT)
	else:
		button.remove_theme_color_override("font_shadow_color")


func open_goals() -> void:
	open_panel("Goals", 300.0)
	var quest := Quests.current()
	var note := Label.new()
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	note.add_theme_font_size_override("font_size", SMALL_TEXT + 1)
	if quest.is_empty():
		note.text = "All goals done. Well farmed!"
	else:
		note.text = "Goal %d of %d\n%s" % [Quests.ALL.find(quest) + 1, Quests.ALL.size(), quest["title"]]
	panel.rows.add_child(note)
	if not quest.is_empty():
		var bar := ProgressBar.new()
		bar.show_percentage = false
		bar.custom_minimum_size = Vector2(0, 10)
		bar.max_value = quest["count"]
		bar.value = Quests.progress()
		_style_bar(bar)
		panel.rows.add_child(bar)
		var reward := Label.new()
		reward.text = "%d / %d    Reward: %d coins, %d XP" % [Quests.progress(), quest["count"], quest["coins"], quest["xp"]]
		reward.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		reward.add_theme_font_size_override("font_size", SMALL_TEXT + 1)
		reward.add_theme_color_override("font_color", REWARD_TEXT)
		panel.rows.add_child(reward)
		panel.add_button("Claim reward", _claim_goal).disabled = not Quests.is_complete()
	panel.add_button("Close", close_panel)


func claim_goal() -> void:
	var quest := Quests.claim()
	if quest.is_empty():
		return
	Sound.play("quest")
	gain_xp(quest["xp"])


func _claim_goal() -> void:
	claim_goal()
	open_goals()


func open_shop() -> void:
	open_panel("Seed shop", 360.0)
	var level := Progress.level()
	var list := panel.add_list(250.0)
	for id: String in Crops.ALL:
		var crop: Dictionary = Crops.ALL[id]
		var locked: bool = level < crop["level"]
		var details := "Level %d" % crop["level"] if locked else "%s, sells %d%s" % [time_text(crop["seconds"]), crop["sell"], ", x2 watered" if crop.get("thirsty", false) else ""]
		var row := _row(id, "%s\n%s" % [crop["name"], details], list)
		for count in [1, 5]:
			var price: int = crop["seed"] * count
			var button := _row_button(row, "x%d  %d" % [count, price], func() -> void: _buy(id, count))
			button.disabled = locked or not SaveManager.can_afford({"coins": price})
	var locked := level < Farm.FERTILIZER_LEVEL
	var details := "Level %d" % Farm.FERTILIZER_LEVEL if locked else "One more from a crop. Have %d" % Farm.fertilizer()
	var row := _row(Farm.FERTILIZER, "Fertilizer\n%s" % details, list)
	for count in [1, 5]:
		var price: int = Farm.FERTILIZER_COST * count
		var button := _row_button(row, "x%d  %d" % [count, price], func() -> void: _buy_fertilizer(count))
		button.disabled = locked or not SaveManager.can_afford({"coins": price})
	panel.add_button("Close", close_panel)


func open_bag() -> void:
	open_panel("Bag  %d / %d" % [Ranch.storage_used(), Ranch.storage_size()], 360.0)
	var hot := Market.hot_item()
	if hot:
		var note := Label.new()
		note.text = "Market today: %s sells for %d%% more" % [Defs.item_name(hot), roundi((Market.HOT_BONUS - 1.0) * 100)]
		note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		note.add_theme_font_size_override("font_size", SMALL_TEXT + 1)
		note.add_theme_color_override("font_color", REWARD_TEXT)
		panel.rows.add_child(note)
	var held_ids := Defs.items().filter(func(id: String) -> bool: return Farm.produce_of(id) > 0)
	if held_ids.is_empty():
		var note := Label.new()
		note.text = "Nothing in the bag yet"
		note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		panel.rows.add_child(note)
	else:
		var list := panel.add_list(190.0)
		for id: String in held_ids:
			var held := Farm.produce_of(id)
			var text := "%s  %d / %d%s\n%s" % [Defs.item_name(id), held, Defs.stack_limit(id), "  Hot!" if id == hot else "", Defs.about(id)]
			var row := _row(id, text, list)
			_row_button(row, "1  %d" % Market.price(id), func() -> void: _sell(id, 1))
			_row_button(row, "All  %d" % (held * Market.price(id)), func() -> void: _sell(id))
	panel.add_button("Close", close_panel)


func close_panel() -> void:
	if panel:
		Sound.play("close")
		panel.queue_free()
		panel = null


func _buy(id: String, count: int) -> void:
	if Farm.buy_seeds(id, count):
		Sound.play("buy")
		seed_id = id
		refresh()
		open_shop()


func _buy_fertilizer(count: int) -> void:
	if Farm.buy_fertilizer(count):
		Sound.play("buy")
		refresh()
		open_shop()


func _sell(id: String, count := -1) -> void:
	var held := Farm.produce_of(id)
	var earned := Farm.sell(id, count)
	Sound.play("coins")
	var pressed := get_viewport().gui_get_hovered_control()
	var from := pressed.get_global_rect().get_center() if pressed else get_viewport().get_visible_rect().get_center()
	if fx:
		fx.fly(from, load(Fx.COIN_ICON), held - Farm.produce_of(id), coin_target)
	_hud.toast("Sold for %s coins" % LandShop.format_amount(earned))
	refresh()
	open_bag()


func open_panel(title: String, width: float) -> MenuPanel:
	# Redrawing an open panel is silent
	if panel:
		panel.queue_free()
	else:
		Sound.play("open")
	panel = MenuPanel.new(title, width, true)
	panel.rows.add_theme_constant_override("separation", 2)
	panel.closed.connect(close_panel)
	add_child(panel)
	return panel


func _row(item_id: String, text: String, list: Container = null) -> HBoxContainer:
	var row := HBoxContainer.new()
	var icon := TextureRect.new()
	icon.texture = Defs.icon(item_id)
	icon.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	icon.custom_minimum_size = Vector2(28, 26)
	row.add_child(icon)
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", SMALL_TEXT + 1)
	label.add_theme_constant_override("line_spacing", -2)
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(label)
	(list if list else panel.rows).add_child(row)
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


# Coins, gems, level and XP across the top; the pause menu's button sits at its right end
func _build_top_bar() -> void:
	top_bar.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE, Control.PRESET_MODE_MINSIZE, EDGE)
	add_child(top_bar)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	top_bar.add_child(row)
	row.add_child(_counter)
	level_label.add_theme_font_size_override("font_size", SMALL_TEXT + 1)
	row.add_child(level_label)
	xp_bar.show_percentage = false
	xp_bar.custom_minimum_size = Vector2(90, 10)
	xp_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_style_bar(xp_bar)
	row.add_child(xp_bar)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	gap.custom_minimum_size.x = MENU_ROOM
	row.add_child(gap)


func _style_bar(bar: ProgressBar) -> void:
	for part: Array in [["background", "track"], ["fill", "fill"]]:
		var box := StyleBoxTexture.new()
		box.texture = load(BAR_ART % part[1])
		box.set_texture_margin_all(5)
		bar.add_theme_stylebox_override(part[0], box)


# Farming tools down the left edge
func _build_tool_rail() -> void:
	tool_rail.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT, Control.PRESET_MODE_MINSIZE, EDGE)
	tool_rail.grow_vertical = Control.GROW_DIRECTION_BOTH
	add_child(tool_rail)
	var column := _column(tool_rail)
	for i in TOOL_NAMES.size():
		var button := _menu_button(column, TOOL_NAMES[i], TOOL_ICONS[i], func() -> void: select_tool(i as Tool))
		button.tooltip_text = "%s (%d)" % [TOOL_NAMES[i], i + 1]
		tool_buttons.append(button)


# Shops and menus down the right edge, ending with the layout editor's button
func _build_menu_column() -> void:
	menu_column.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT, Control.PRESET_MODE_MINSIZE, EDGE)
	menu_column.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	menu_column.grow_vertical = Control.GROW_DIRECTION_BOTH
	add_child(menu_column)
	var column := _column(menu_column)
	shop_button = _menu_button(column, "Shop", "shop", open_shop)
	build_button = _menu_button(column, "Build", "build", Callable())
	bag_button = _menu_button(column, "Bag", "bag", open_bag)
	orders_button = _menu_button(column, "Orders", "orders", Callable())
	goals_button = _menu_button(column, "Goals", "goals", open_goals)
	awards_button = _menu_button(column, "Awards", "awards", Callable())
	_editor.edit_button.reparent(column)
	for button: Button in [_editor.rotate_button, _editor.cancel_button, _editor.edit_button]:
		_stack(button)


func _column(holder: PanelContainer) -> VBoxContainer:
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 3)
	holder.add_child(column)
	return column


func _menu_button(column: VBoxContainer, text: String, icon: String, action: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.icon = load(ICON % icon)
	_stack(button)
	button.focus_mode = Control.FOCUS_NONE
	if action.is_valid():
		button.pressed.connect(action)
	column.add_child(button)
	return button


# A small icon beside its caption
func _stack(button: Button) -> void:
	button.icon_alignment = HORIZONTAL_ALIGNMENT_LEFT
	button.alignment = HORIZONTAL_ALIGNMENT_LEFT
	button.add_theme_font_size_override("font_size", SMALL_TEXT + 1)
	button.add_theme_constant_override("h_separation", 4)
	button.custom_minimum_size = SIDE_BUTTON
	compact(button)


func _build_seed_bar() -> void:
	seed_box.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, EDGE)
	seed_box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	seed_box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	seed_box.hide()
	add_child(seed_box)
	seed_bar.add_theme_constant_override("separation", 3)
	seed_box.add_child(seed_bar)
	for id: String in Crops.ALL:
		var button := Button.new()
		button.icon = load(CROP_ICON % id)
		button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		button.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		button.add_theme_font_size_override("font_size", SMALL_TEXT)
		button.focus_mode = Control.FOCUS_NONE
		button.add_theme_constant_override("h_separation", 1)
		compact(button)
		button.pressed.connect(func() -> void: select_seed(id))
		seed_bar.add_child(button)
		seed_buttons[id] = button


# Farming tools make way while the layout is being edited
func _follow_editor() -> void:
	var editing := _editor.active
	if editing:
		tool = Tool.HAND
		close_panel()
	tool_rail.visible = not editing
	for button in [bag_button, shop_button, build_button, orders_button, goals_button, awards_button]:
		button.visible = not editing
	if editing:
		seed_bar.hide()
		seed_box.hide()
		status.text = ""
	else:
		refresh()


static func time_text(seconds: float) -> String:
	var total := ceili(seconds)
	return "%ds" % total if total < 60 else "%dm %02ds" % [total / 60, total % 60]


func describe(tile: Vector2i) -> String:
	var id := Farm.crop_at(tile)
	if not id:
		return ""
	var crop_name: String = Crops.ALL[id]["name"]
	if Farm.is_ripe(tile):
		return "%s is ready" % crop_name
	var care := ", watered" if Farm.is_watered(tile) else ""
	care += ", fertilized" if Farm.is_fertilized(tile) else ""
	return "%s: %s left%s" % [crop_name, time_text(Farm.seconds_left(tile)), care]


# A growing crop can be finished with gems
func open_crop(tile: Vector2i, on_finish: Callable) -> void:
	var id := Farm.crop_at(tile)
	open_panel(Crops.ALL[id]["name"], 260.0)
	var note := Label.new()
	note.text = describe(tile)
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	note.add_theme_font_size_override("font_size", SMALL_TEXT + 1)
	panel.rows.add_child(note)
	var cost := Ranch.finish_cost(Farm.seconds_left(tile))
	var finish := panel.add_button("Finish now  %d gem%s" % [cost, "" if cost == 1 else "s"], func() -> void:
		if Farm.finish(tile):
			Sound.play("quest")
			close_panel()
			on_finish.call()
			refresh())
	finish.icon = load(Fx.GEM_ICON)
	finish.disabled = int(SaveManager.data["gems"]) < cost
	panel.add_button("Close", close_panel)

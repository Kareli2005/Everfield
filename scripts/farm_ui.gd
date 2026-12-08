class_name FarmUi
extends CanvasLayer

enum Tool { HAND, HOE, SEED, WATER, FERTILIZE }

const ICON := "res://assets/ui/icon_%s.svg"
const CROP_ICON := "res://assets/ui/crop_%s.svg"
const BAR_ART := "res://assets/ui/slider_%s.svg"
const TOOL_NAMES := ["Hand", "Hoe", "Seeds", "Water", "Fertilize"]
const TOOL_ICONS := ["hand", "hoe", "seed", "water", "fertilizer"]
const SELECTED := Color(1.35, 1.25, 0.75)
const SMALL_TEXT := 9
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
var awards_button := Button.new()
var seed_buttons := {}
var seed_bar := HBoxContainer.new()
var level_label := Label.new()
var xp_bar := ProgressBar.new()
var goals_button := Button.new()
var status := Label.new()
var panel: MenuPanel
var fx: Fx
# Where flying coins and gems land
var coin_target: Control
var gem_target: Control

var _hud: Hud
var _editor: LayoutEditor
var _refresh_coins: Callable
var _goal_announced := false


func _init(hud: Hud, editor: LayoutEditor, refresh_coins: Callable) -> void:
	_hud = hud
	_editor = editor
	_refresh_coins = refresh_coins


func _ready() -> void:
	_build_level_panel()
	# A goal finished before this visit is not announced again
	_goal_announced = Quests.is_complete()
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
		if number >= 0 and number < tool_buttons.size() and tool_buttons[number].visible:
			select_tool(number as Tool)
			Sound.play("click")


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
		tool_buttons[i].modulate = SELECTED if i == tool else Color.WHITE
	tool_buttons[Tool.FERTILIZE].visible = level >= Farm.FERTILIZER_LEVEL and not _editor.active
	tool_buttons[Tool.FERTILIZE].text = "Fertilize %d" % Farm.fertilizer()
	orders_button.modulate = SELECTED if range(Orders.SLOTS).any(Orders.can_deliver) else Color.WHITE
	seed_bar.visible = tool == Tool.SEED and not _editor.active
	for id: String in seed_buttons:
		var button: Button = seed_buttons[id]
		button.visible = level >= Crops.ALL[id]["level"]
		button.text = "%s x%d" % [Crops.ALL[id]["name"], Farm.seeds_of(id)]
		button.modulate = SELECTED if id == seed_id else Color.WHITE
	_refresh_coins.call()
	refresh_goal()
	changed.emit()


func refresh_goal() -> void:
	var done := Quests.is_complete()
	goals_button.modulate = SELECTED if done else Color.WHITE
	if done and not _goal_announced:
		_hud.toast("Goal complete! Claim your reward in Goals")
	_goal_announced = done


func open_goals() -> void:
	open_panel("Goals", 300.0)
	var quest := Quests.current()
	var note := Label.new()
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	note.add_theme_font_size_override("font_size", SMALL_TEXT + 1)
	if quest.is_empty():
		note.text = "All goals done. Well farmed!"
	else:
		note.text = "%s asks:\n%s  %d / %d\nReward: %d coins, %d XP" % [TownUi.PEOPLE[quest["who"]]["name"], quest["title"], Quests.progress(), quest["count"], quest["coins"], quest["xp"]]
	panel.rows.add_child(note)
	if not quest.is_empty():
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
		note.modulate = SELECTED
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
	panel = MenuPanel.new(title, width)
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


func _build_level_panel() -> void:
	var holder := PanelContainer.new()
	holder.position = Vector2(6, 43)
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
	goals_button.text = "Goals"
	goals_button.focus_mode = Control.FOCUS_NONE
	goals_button.add_theme_font_size_override("font_size", SMALL_TEXT + 1)
	goals_button.pressed.connect(open_goals)
	row.add_child(goals_button)
	awards_button.text = "Awards"
	awards_button.focus_mode = Control.FOCUS_NONE
	awards_button.add_theme_font_size_override("font_size", SMALL_TEXT + 1)
	row.add_child(awards_button)


func _build_toolbar() -> void:
	for i in TOOL_NAMES.size():
		var button := _tool_button(TOOL_NAMES[i], TOOL_ICONS[i], func() -> void: select_tool(i as Tool))
		button.tooltip_text = "%s (%d)" % [TOOL_NAMES[i], i + 1]
		tool_buttons.append(button)
	bag_button = _tool_button("Bag", "bag", open_bag)
	shop_button = _tool_button("Shop", "shop", open_shop)
	build_button = _tool_button("Build", "build", Callable())
	orders_button = _tool_button("Orders", "orders", Callable())
	for button: Button in [_editor.rotate_button, _editor.cancel_button, _editor.edit_button]:
		_stack(button)
	# The layout editor's own buttons follow the tools
	var order := tool_buttons + [bag_button, shop_button, build_button, orders_button]
	for i in order.size():
		_editor.bar.move_child(order[i], i)


func _tool_button(text: String, icon: String, action: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.icon = load(ICON % icon)
	_stack(button)
	button.focus_mode = Control.FOCUS_NONE
	if action.is_valid():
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
	if editing:
		close_panel()
	for button in tool_buttons + [bag_button, shop_button, build_button, orders_button]:
		button.visible = not editing
	if editing:
		seed_bar.hide()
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

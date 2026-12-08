class_name TownUi
extends Node

const PEOPLE := {
	"bren": {"name": "Old Bren", "about": "Farmed here fifty years", "chat": "Mind your soil and it will mind you."},
	"mara": {"name": "Mara", "about": "Runs the market stall", "chat": "Processed goods fetch the best prices."},
	"pip": {"name": "Pip", "about": "Knows every animal by name", "chat": "Rain waters your crops. I like rain."},
}

var remove_dialog := ConfirmationDialog.new()

var _farm_ui: FarmUi
var _view: TownView
var _editor: LayoutEditor
var _hud: Hud
var _removing := ""
# The building panel being shown, so its timers can be redrawn
var _building := ""
var _building_panel: MenuPanel


func _init(farm_ui: FarmUi, view: TownView, editor: LayoutEditor, hud: Hud) -> void:
	_farm_ui = farm_ui
	_view = view
	_editor = editor
	_hud = hud


func _ready() -> void:
	_farm_ui.build_button.pressed.connect(open_build_shop)
	_farm_ui.awards_button.pressed.connect(open_awards)
	remove_dialog.title = "Remove"
	remove_dialog.ok_button_text = "Remove"
	remove_dialog.confirmed.connect(_remove)
	add_child(remove_dialog)
	var timer := Timer.new()
	timer.autostart = true
	timer.timeout.connect(_tick)
	add_child(timer)


func open_build_shop() -> void:
	var panel := _farm_ui.open_panel("Build", 360.0)
	var list := panel.add_list(190.0)
	var level := Progress.level()
	for type: String in Defs.BUILDINGS:
		var item: Dictionary = Defs.BUILDINGS[type]
		var locked: bool = level < item["level"]
		var text := "%s\n%s" % [item["name"], "Level %d" % item["level"] if locked else _purpose(type)]
		var row := _row(list, load(Defs.building_art(type)), text)
		_button(row, "%d" % item["cost"], func() -> void: place_new(type)).disabled = not Ranch.can_build(type)
	panel.add_button("Close", _farm_ui.close_panel)


# The building follows the pointer until it is put down; coins are only taken then
func place_new(type: String) -> void:
	_farm_ui.close_panel()
	var object := _view.make(type, "b:new")
	_editor.begin_new(object, func() -> bool:
		var uid := Ranch.build(type)
		if not uid:
			return false
		object.id = "b:" + uid
		_view.buildings[uid] = object
		Sound.play("put_down")
		_farm_ui.refresh()
		_view.refresh.call_deferred()
		return true)


func open_building(uid: String) -> void:
	var item := Ranch.info(uid)
	var panel := _farm_ui.open_panel(item["name"], 280.0)
	_building = uid
	_building_panel = panel
	if item["kind"] != "decor":
		_note(panel, "Level %d of %d" % [Ranch.level_of(uid), Ranch.MAX_LEVEL])
	match item["kind"]:
		"home":
			_home_rows(panel, uid)
		"maker":
			_maker_rows(panel, uid)
		"storage":
			_note(panel, "Storage: %d of %d used" % [Ranch.storage_used(), Ranch.storage_size()])
	if Ranch.can_upgrade(uid):
		var cost := Ranch.upgrade_cost(uid)
		panel.add_button("Upgrade  %d" % cost, func() -> void: _upgrade(uid)).disabled = not SaveManager.can_afford({"coins": cost})
	panel.add_button("Remove", func() -> void: ask_remove(uid))
	panel.add_button("Close", _farm_ui.close_panel)


func ask_remove(uid: String) -> void:
	_removing = uid
	remove_dialog.dialog_text = "Remove this %s?\nYou get %d coins back." % [Ranch.info(uid)["name"].to_lower(), Ranch.refund_of(uid)]
	remove_dialog.popup_centered()


func open_villager(who: String) -> void:
	var person: Dictionary = PEOPLE[who]
	var panel := _farm_ui.open_panel(person["name"], 320.0)
	_note(panel, person["about"])
	var quest := Quests.current()
	if quest.is_empty() or quest["who"] != who:
		_note(panel, "\"%s\"" % person["chat"])
		if not quest.is_empty():
			_note(panel, "%s has a job for you." % PEOPLE[quest["who"]]["name"])
	else:
		_note(panel, "\"%s\"" % quest["say"])
		_note(panel, "%s  %d / %d\nReward: %d coins, %d XP" % [quest["title"], Quests.progress(), quest["count"], quest["coins"], quest["xp"]])
		panel.add_button("Claim reward", func() -> void:
			_farm_ui.claim_goal()
			open_villager(who)).disabled = not Quests.is_complete()
	panel.add_button("Close", _farm_ui.close_panel)


func open_awards() -> void:
	var panel := _farm_ui.open_panel("Awards", 360.0)
	var daily := panel.add_button("", _claim_daily)
	daily.disabled = not Rewards.can_claim_daily()
	daily.text = "Come back tomorrow" if daily.disabled else "Daily gift: %d coins (day %d)" % [Rewards.daily_coins(), Rewards.next_streak()]
	var list := panel.add_list(160.0)
	for award: Dictionary in Rewards.ACHIEVEMENTS:
		var text := "%s\n%d / %d" % [award["title"], Rewards.progress(award), award["count"]]
		var row := _row(list, load("res://assets/ui/icon_coin.svg"), text)
		var button := _button(row, "Done" if Rewards.is_claimed(award) else "%d" % award["coins"], func() -> void: _claim_award(award))
		button.disabled = not Rewards.can_claim(award)
	panel.add_button("Close", _farm_ui.close_panel)


func _home_rows(panel: MenuPanel, uid: String) -> void:
	var kind: Dictionary = Defs.ANIMALS[Ranch.info(uid)["animal"]]
	var count: int = Ranch.state(uid)["animals"].size()
	var room := Ranch.room_for_animals(uid)
	_note(panel, "%s: %d of %d\nHungry %d, ready %d" % [kind["plural"].capitalize(), count, count + room, Ranch.hungry(uid), Ranch.waiting(uid)])
	if count:
		_note(panel, "Happiness %d%%  (%d%% or more gives double)" % [Ranch.average_mood(uid), Ranch.HAPPY])
		panel.add_button("Pet them", func() -> void:
			if Ranch.pet(uid):
				Sound.play(kind["call"])
				_changed(uid)).disabled = Ranch.pettable(uid) == 0
	var buy := panel.add_button("Buy %s  %d" % [kind["name"].to_lower(), kind["cost"]], func() -> void:
		if Ranch.buy_animal(uid):
			Sound.play(kind["call"])
			_changed(uid))
	buy.disabled = room <= 0 or not SaveManager.can_afford({"coins": kind["cost"]})
	panel.add_button("Feed  (%s each)" % Defs.list(kind["feed"]), func() -> void: _feed(uid)).disabled = Ranch.hungry(uid) == 0
	panel.add_button("Collect %s" % Defs.item_name(kind["product"]).to_lower(), func() -> void: _collect(uid)).disabled = Ranch.waiting(uid) == 0


func _maker_rows(panel: MenuPanel, uid: String) -> void:
	var item := Ranch.info(uid)
	var product := Defs.item_name(item["output"]).to_lower()
	_note(panel, "%s makes 1 %s in %s" % [Defs.list(item["input"]), product, FarmUi.time_text(Ranch.job_seconds(uid))])
	if not Ranch.is_busy(uid):
		var start := panel.add_button("Make %s" % product, func() -> void:
			if Ranch.start_job(uid):
				Sound.play("plant")
				_changed(uid))
		start.disabled = not SaveManager.can_afford(item["input"])
		return
	var left := Ranch.seconds_left(uid)
	var text := "Collect %s" % product if left <= 0.0 else "%s left" % FarmUi.time_text(left)
	panel.add_button(text, func() -> void: _collect_job(uid)).disabled = left > 0.0


func _collect_job(uid: String) -> void:
	if not Ranch.collect_job(uid):
		_refuse("No room in the bag. Sell something or build a silo")
		return
	Sound.play("harvest")
	_farm_ui.gain_xp(Ranch.info(uid)["xp"])
	_changed(uid)


func _feed(uid: String) -> void:
	var kind: Dictionary = Defs.ANIMALS[Ranch.info(uid)["animal"]]
	if Ranch.feed(uid):
		Sound.play(kind["call"])
		_changed(uid)
	else:
		_refuse("You need %s to feed them" % Defs.list(kind["feed"]))


func _collect(uid: String) -> void:
	var taken := Ranch.collect(uid)
	if not taken:
		_refuse("No room in the bag. Sell something or build a silo")
		return
	Sound.play("harvest")
	_farm_ui.gain_xp(taken * Defs.ANIMALS[Ranch.info(uid)["animal"]]["xp"])
	_changed(uid)


func _upgrade(uid: String) -> void:
	if Ranch.upgrade(uid):
		Sound.play("buy")
		_changed(uid)


func _remove() -> void:
	if Ranch.state(_removing).is_empty():
		return
	_view.remove(_removing)
	Sound.play("coins")
	_farm_ui.close_panel()
	_farm_ui.refresh()


func _claim_daily() -> void:
	if Rewards.claim_daily():
		Sound.play("coins")
		_farm_ui.refresh()
		open_awards()


func _claim_award(award: Dictionary) -> void:
	if Rewards.claim(award):
		Sound.play("quest")
		_farm_ui.refresh()
		open_awards()


func _changed(uid: String) -> void:
	_view.refresh()
	_farm_ui.refresh()
	open_building(uid)


func _refuse(message: String) -> void:
	Sound.play("error")
	_hud.toast(message)


# Redraws an open building panel while something in it is counting down
func _tick() -> void:
	if not _building or _farm_ui.panel != _building_panel or remove_dialog.visible or Ranch.state(_building).is_empty():
		return
	var kind: String = Ranch.info(_building)["kind"]
	if kind == "home" or (kind == "maker" and Ranch.is_busy(_building)):
		open_building(_building)


func _purpose(type: String) -> String:
	var item: Dictionary = Defs.BUILDINGS[type]
	match item["kind"]:
		"home":
			return "Keeps %s" % Defs.ANIMALS[item["animal"]]["plural"]
		"maker":
			return "Makes %s" % Defs.item_name(item["output"]).to_lower()
		"storage":
			return "Holds %d more goods" % Ranch.STORAGE_PER_LEVEL
	return "Decoration"


func _note(panel: MenuPanel, text: String) -> void:
	var label := Label.new()
	label.text = text
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override("font_size", FarmUi.SMALL_TEXT + 1)
	panel.rows.add_child(label)


func _row(list: VBoxContainer, art: Texture2D, text: String) -> HBoxContainer:
	var row := HBoxContainer.new()
	var icon := TextureRect.new()
	icon.texture = art
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.custom_minimum_size = Vector2(32, 28)
	row.add_child(icon)
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", FarmUi.SMALL_TEXT + 1)
	label.add_theme_constant_override("line_spacing", -2)
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(label)
	list.add_child(row)
	return row


func _button(row: HBoxContainer, text: String, action: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.add_theme_font_size_override("font_size", FarmUi.SMALL_TEXT + 1)
	button.custom_minimum_size.x = 54
	button.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	button.pressed.connect(action)
	row.add_child(button)
	return button

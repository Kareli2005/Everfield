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
var _orders_panel: MenuPanel
# Fishing goes from casting to waiting for a bite to reeling in
var _fishing := ""
var _fish_panel: MenuPanel
var _fish_status := Label.new()
var _fish_button: Button
var _cast_id := 0


func _init(farm_ui: FarmUi, view: TownView, editor: LayoutEditor, hud: Hud) -> void:
	_farm_ui = farm_ui
	_view = view
	_editor = editor
	_hud = hud


func _ready() -> void:
	_farm_ui.build_button.pressed.connect(open_build_shop)
	_farm_ui.awards_button.pressed.connect(open_awards)
	_farm_ui.orders_button.pressed.connect(open_orders)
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
	# A tree full of fruit is picked with one click
	if item["kind"] == "orchard" and Ranch.orchard_ready(uid) and _farm_ui.panel == null:
		_pick(uid)
		return
	var panel := _farm_ui.open_panel(item["name"], 320.0 if item["kind"] == "maker" else 280.0)
	_building = uid
	_building_panel = panel
	if item["kind"] in Ranch.UPGRADABLE:
		_note(panel, "Level %d of %d" % [Ranch.level_of(uid), Ranch.MAX_LEVEL])
	match item["kind"]:
		"home":
			_home_rows(panel, uid)
		"maker":
			_maker_rows(panel, uid)
		"storage":
			_note(panel, "Storage: %d of %d used" % [Ranch.storage_used(), Ranch.storage_size()])
		"orchard":
			_orchard_rows(panel, uid)
		"sprinkler":
			_note(panel, "Waters every crop within %d tiles, rain or shine" % item["reach"])
	_finish_button(panel, uid)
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


func open_orders() -> void:
	var panel := _farm_ui.open_panel("Orders", 380.0)
	_orders_panel = panel
	_building = ""
	_note(panel, "Fill orders for more than the market pays")
	for index in Orders.SLOTS:
		var box := PanelContainer.new()
		panel.rows.add_child(box)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 4)
		box.add_child(row)
		if Orders.is_waiting(index):
			var wait := Label.new()
			wait.text = "A new order comes in %s" % FarmUi.time_text(Orders.seconds_until(index))
			wait.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			wait.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			wait.add_theme_font_size_override("font_size", FarmUi.SMALL_TEXT + 1)
			row.add_child(wait)
			continue
		var order := Orders.get_order(index)
		var wants := VBoxContainer.new()
		wants.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		wants.add_theme_constant_override("separation", 0)
		row.add_child(wants)
		var who := Label.new()
		who.text = "%s wants:" % PEOPLE[order["who"]]["name"]
		who.add_theme_font_size_override("font_size", FarmUi.SMALL_TEXT)
		wants.add_child(who)
		var goods := HBoxContainer.new()
		wants.add_child(goods)
		for id: String in order["items"]:
			var icon := TextureRect.new()
			icon.texture = Defs.icon(id)
			icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			icon.custom_minimum_size = Vector2(18, 18)
			icon.tooltip_text = Defs.item_name(id)
			goods.add_child(icon)
			var count := Label.new()
			var need := int(order["items"][id])
			count.text = "%d/%d" % [mini(Farm.produce_of(id), need), need]
			count.add_theme_font_size_override("font_size", FarmUi.SMALL_TEXT)
			count.modulate = Color(0.7, 1, 0.6) if Farm.produce_of(id) >= need else Color(1, 0.75, 0.7)
			goods.add_child(count)
		var reward := Label.new()
		reward.text = "%d coins, %d XP%s" % [order["coins"], order["xp"], ", 1 gem" if int(order["gems"]) > 0 else ""]
		reward.add_theme_font_size_override("font_size", FarmUi.SMALL_TEXT)
		reward.modulate = Color(1, 0.92, 0.6)
		wants.add_child(reward)
		var deliver := _button(row, "Deliver", func() -> void: _deliver(index))
		deliver.disabled = not Orders.can_deliver(index)
		_button(row, "Skip", func() -> void:
			Orders.skip(index)
			Sound.play("close")
			open_orders())
	panel.add_button("Close", _farm_ui.close_panel)


func _deliver(index: int) -> void:
	var from := get_viewport().get_visible_rect().get_center()
	var order := Orders.deliver(index)
	if order.is_empty():
		return
	Sound.play("coins")
	var fx := _farm_ui.fx
	fx.fly(from, load(Fx.COIN_ICON), 5, _farm_ui.coin_target)
	fx.fly(from, load(Fx.XP_ICON), 2, _farm_ui.xp_bar)
	if int(order["gems"]) > 0:
		fx.fly(from, load(Fx.GEM_ICON), 1, _farm_ui.gem_target)
	_hud.toast("%s thanks you! +%d coins" % [PEOPLE[order["who"]]["name"], order["coins"]])
	_farm_ui.gain_xp(order["xp"])
	_view.refresh()
	open_orders()


func open_fishing() -> void:
	var panel := _farm_ui.open_panel("Fishing", 280.0)
	_fish_panel = panel
	_building = ""
	_fishing = ""
	_cast_id += 1
	_note(panel, "Cast your line, wait for a bite, then reel in fast")
	_fish_status = Label.new()
	_fish_status.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_fish_status.add_theme_font_size_override("font_size", FarmUi.SMALL_TEXT + 3)
	_fish_status.text = "Bait: %d" % Fishing.bait()
	panel.rows.add_child(_fish_status)
	_fish_button = panel.add_button("Cast", _cast_or_reel)
	_fish_button.disabled = Fishing.bait() == 0
	var buy := panel.add_button("Buy 5 bait  %d" % (Fishing.BAIT_COST * 5), func() -> void:
		if Fishing.buy_bait(5):
			Sound.play("buy")
			_farm_ui.refresh()
			open_fishing())
	buy.icon = Defs.icon(Fishing.BAIT)
	buy.disabled = not SaveManager.can_afford({"coins": Fishing.BAIT_COST * 5})
	panel.add_button("Close", _farm_ui.close_panel)


func _cast_or_reel() -> void:
	if _fishing == "bite":
		_reel()
		return
	if _fishing or not Fishing.cast():
		return
	Sound.play("water")
	_fishing = "waiting"
	_cast_id += 1
	var cast := _cast_id
	_fish_status.text = "Waiting for a bite..."
	_fish_button.disabled = true
	await get_tree().create_timer(Fishing.bite_delay()).timeout
	if cast != _cast_id or _farm_ui.panel != _fish_panel:
		return
	_fishing = "bite"
	_fish_status.text = "A bite! Reel in!"
	_fish_button.text = "Reel in!"
	_fish_button.disabled = false
	Sound.play("pick_up")
	await get_tree().create_timer(Fishing.REEL_SECONDS).timeout
	if cast != _cast_id or _farm_ui.panel != _fish_panel:
		return
	_fishing = ""
	_refuse("It got away...")
	open_fishing()
	_fish_status.text = "It got away. Bait: %d" % Fishing.bait()


func _reel() -> void:
	_fishing = ""
	_cast_id += 1
	var fish := Fishing.land(Fishing.roll())
	if not fish:
		_refuse("No room in the bag. Sell something or build a silo")
		open_fishing()
		return
	Sound.play("harvest")
	var center := get_viewport().get_visible_rect().get_center()
	_farm_ui.fx.fly(center, Defs.icon(fish), 1, _farm_ui.bag_button)
	_farm_ui.fx.fly(center, load(Fx.XP_ICON), 1, _farm_ui.xp_bar)
	if fish == "goldfish":
		_hud.toast("A golden fish! What luck!")
	_farm_ui.gain_xp(Fishing.XP)
	open_fishing()
	_fish_status.text = "You caught a %s!" % Defs.item_name(fish).to_lower()


func open_awards() -> void:
	var panel := _farm_ui.open_panel("Awards", 360.0)
	var daily := panel.add_button("", _claim_daily)
	daily.disabled = not Rewards.can_claim_daily()
	daily.text = "Come back tomorrow" if daily.disabled else "Daily gift: %d coins (day %d)" % [Rewards.daily_coins(), Rewards.next_streak()]
	var list := panel.add_list(160.0)
	for award: Dictionary in Rewards.ACHIEVEMENTS:
		var text := "%s\n%d / %d" % [award["title"], Rewards.progress(award), award["count"]]
		var row := _row(list, load(Fx.GEM_ICON if award.get("gems", 0) else Fx.COIN_ICON), text)
		var prize := "%d" % award["coins"] + (" +%d gem" % award["gems"] if award.get("gems", 0) else "")
		var button := _button(row, "Done" if Rewards.is_claimed(award) else prize, func() -> void: _claim_award(award))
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
	var type: String = Ranch.state(uid)["type"]
	var list := panel.add_list(120.0)
	for job: Dictionary in Defs.recipes(type):
		var output: String = job["output"]
		var row := _row(list, Defs.icon(output), "%s  %s\n%s" % [Defs.item_name(output), FarmUi.time_text(Ranch.job_seconds(uid, output)), Defs.list(job["input"])])
		_button(row, "Make", func() -> void:
			if Ranch.start_job(uid, output):
				Sound.play("plant")
				_changed(uid)).disabled = not Ranch.can_start(uid, output)
	var queue := Ranch.queue(uid)
	var line := "Queue %d / %d" % [queue.size(), Ranch.queue_size(uid)]
	if not queue.is_empty():
		var first: String = Defs.item_name(queue[0]["output"])
		line += ":  %s %s" % [first, "ready" if Ranch.seconds_left(uid) <= 0.0 else FarmUi.time_text(Ranch.seconds_left(uid))]
		if queue.size() > 1:
			line += ", then %d more" % (queue.size() - 1)
	_note(panel, line)
	var done := Ranch.done_jobs(uid)
	if done:
		panel.add_button("Collect %d" % done, func() -> void: _collect_job(uid))


func _orchard_rows(panel: MenuPanel, uid: String) -> void:
	var item := Ranch.info(uid)
	var fruit := Defs.item_name(item["fruit"]).to_lower()
	_note(panel, "Grows %d %s every %s" % [Ranch.fruit_yield(uid), fruit, FarmUi.time_text(item["seconds"])])
	if item.get("flowers", false):
		_note(panel, "Flower beds nearby: %d of %d" % [Ranch.flowers_near(uid), Ranch.MAX_FLOWERS])
	if Ranch.orchard_ready(uid):
		panel.add_button("Pick %s" % fruit, func() -> void: _pick(uid))
	else:
		_note(panel, "Ripe in %s" % FarmUi.time_text(Ranch.seconds_left(uid)))


# Pays gems to skip whatever is being waited for here
func _finish_button(panel: MenuPanel, uid: String) -> void:
	var left := Ranch.wait_left(uid)
	if left <= 0.0:
		return
	var cost := Ranch.finish_cost(left)
	var button := panel.add_button("Finish now  %d gem%s" % [cost, "" if cost == 1 else "s"], func() -> void:
		if Ranch.finish(uid):
			Sound.play("quest")
			_changed(uid))
	button.icon = load(Fx.GEM_ICON)
	button.disabled = int(SaveManager.data["gems"]) < cost


func _pick(uid: String) -> void:
	var item := Ranch.info(uid)
	var picked := Ranch.pick(uid)
	if not picked:
		_refuse("No room in the bag. Sell something or build a silo")
		return
	Sound.play("harvest")
	_fly_from(uid, item["fruit"], picked)
	_farm_ui.gain_xp(item["xp"])
	_view.refresh()
	_farm_ui.refresh()
	if _farm_ui.panel == _building_panel and _building == uid:
		_farm_ui.close_panel()


func _collect_job(uid: String) -> void:
	var made := Ranch.collect_job(uid)
	if made.is_empty():
		_refuse("No room in the bag. Sell something or build a silo")
		return
	Sound.play("harvest")
	var xp := 0
	for output: String in made:
		xp += Defs.recipe(Ranch.state(uid)["type"], output)["xp"]
	_fly_from(uid, made[0], made.size())
	_farm_ui.gain_xp(xp)
	_changed(uid)


# Goods fly from the building into the bag, with a star for the XP
func _fly_from(uid: String, item: String, count: int) -> void:
	var fx := _farm_ui.fx
	if not fx or not _view.buildings.has(uid):
		return
	var at: Vector2 = _view.buildings[uid].node.position + Vector2(0, -30)
	fx.float_text(at, "+%d %s" % [count, Defs.item_name(item)], Defs.icon(item))
	fx.collect(at, Defs.icon(item), count, _farm_ui.bag_button)
	fx.collect(at, load(Fx.XP_ICON), 1, _farm_ui.xp_bar)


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
	_fly_from(uid, Defs.ANIMALS[Ranch.info(uid)["animal"]]["product"], taken)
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
	if _orders_panel and _farm_ui.panel == _orders_panel:
		if range(Orders.SLOTS).any(Orders.is_waiting):
			open_orders()
		return
	if not _building or _farm_ui.panel != _building_panel or remove_dialog.visible or Ranch.state(_building).is_empty():
		return
	var kind: String = Ranch.info(_building)["kind"]
	if kind == "home" or kind == "orchard" or (kind == "maker" and Ranch.is_busy(_building)):
		open_building(_building)


func _purpose(type: String) -> String:
	var item: Dictionary = Defs.BUILDINGS[type]
	match item["kind"]:
		"home":
			return "Keeps %s" % Defs.ANIMALS[item["animal"]]["plural"]
		"maker":
			return "Makes %s" % ", ".join(Defs.recipes(type).map(func(job: Dictionary) -> String: return Defs.item_name(job["output"]).to_lower()))
		"storage":
			return "Holds %d more goods" % Ranch.STORAGE_PER_LEVEL
		"orchard":
			return "Makes %s" % Defs.item_name(item["fruit"]).to_lower()
		"sprinkler":
			return "Waters crops nearby"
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

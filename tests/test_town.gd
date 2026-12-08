extends "res://tests/test_case.gd"

const GAME_SCENE := "res://scenes/main.tscn"
const SPOT := Vector2i(-3, 3)


func test_buildings_need_coins_and_level() -> void:
	check_equal(Ranch.build("coop"), "", "level too low")
	_rich()
	var coins: int = save_manager.data["coins"]
	var uid := Ranch.build("coop")
	check(uid != "", "built")
	check_equal(save_manager.data["coins"], coins - Defs.BUILDINGS["coop"]["cost"], "paid")
	save_manager.data["coins"] = 0
	check_equal(Ranch.build("fence"), "", "no coins")


func test_animals_are_fed_then_produce() -> void:
	_rich()
	var uid := Ranch.build("coop")
	check(Ranch.buy_animal(uid) and Ranch.buy_animal(uid), "two chickens")
	check(not Ranch.buy_animal(uid), "coop is full")
	check_equal(Ranch.feed(uid), 0, "no wheat")
	save_manager.add_item("wheat", 1)
	check_equal(Ranch.feed(uid), 1, "one fed")
	check_equal(Ranch.collect(uid), 0, "not ready")
	Farm.time_offset = 3600.0
	check_equal(Ranch.ready_item(uid), "egg", "egg waiting")
	check_equal(Ranch.collect(uid), 1, "collected")
	check_equal(Ranch.collect(uid), 0, "not twice")
	check_equal(Farm.produce_of("egg"), 1, "in the bag")
	Farm.time_offset = 0.0


func test_goods_turn_up_one_after_another() -> void:
	_rich()
	var world := open_scene(GAME_SCENE)
	world.town_ui.place_new("coop")
	world.editor.place(SPOT)
	var uid: String = Ranch.all().keys()[0]
	Ranch.upgrade(uid)
	for i in 3:
		Ranch.buy_animal(uid)
	save_manager.add_item("wheat", 3)
	check_equal(Ranch.feed(uid), 3, "all fed")
	var seconds: float = Defs.ANIMALS["chicken"]["seconds"]
	for count in [1, 2, 3]:
		Farm.time_offset = seconds * (1.0 + Ranch.FEED_STAGGER * (count - 1)) + 1.0
		world.town_view.refresh()
		check_equal(world.town_view.goods_shown(uid), count, "%d shown" % count)
	Farm.time_offset = 0.0


func test_a_maker_turns_goods_into_others() -> void:
	_rich()
	var uid := Ranch.build("mill")
	check(not Ranch.start_job(uid), "no wheat")
	save_manager.add_item("wheat", 3)
	check(Ranch.start_job(uid), "started")
	check_equal(Farm.produce_of("wheat"), 0, "wheat used")
	check(Ranch.collect_job(uid).is_empty(), "still milling")
	save_manager.save_game()
	save_manager.load_game()
	Farm.time_offset = 3600.0
	check_equal(Ranch.collect_job(uid), ["flour"], "done after a reload")
	check_equal(Farm.produce_of("flour"), 1, "flour")
	var coins: int = save_manager.data["coins"]
	check_equal(Farm.sell("flour"), Market.price("flour"), "sells")
	check_equal(save_manager.data["coins"], coins + Market.price("flour"), "paid")
	Farm.time_offset = 0.0


func test_upgrades_and_removal() -> void:
	_rich()
	var uid := Ranch.build("silo")
	check_equal(Ranch.storage_size(), Ranch.BASE_STORAGE + Ranch.STORAGE_PER_LEVEL, "silo adds room")
	check(Ranch.upgrade(uid) and Ranch.upgrade(uid), "to the top level")
	check(not Ranch.upgrade(uid), "no further")
	var coins: int = save_manager.data["coins"]
	var refund := Ranch.refund_of(uid)
	Ranch.remove(uid)
	Ranch.remove(uid)
	check_equal(save_manager.data["coins"], coins + refund, "refunded once")
	check_equal(Ranch.storage_size(), Ranch.BASE_STORAGE, "room gone")


func test_full_storage_keeps_the_crop_in_the_ground() -> void:
	Farm.time_offset = 0.0
	Farm.till(SPOT)
	Farm.plant(SPOT, "wheat")
	save_manager.add_item("carrot", Ranch.BASE_STORAGE)
	Farm.time_offset = 3600.0
	check_equal(Farm.harvest(SPOT), "", "no room")
	check(Farm.is_ripe(SPOT), "still there")
	Farm.time_offset = 0.0


func test_rain_waters_without_counting_for_goals() -> void:
	save_manager.data["quest"] = {"index": 2}
	Farm.till(SPOT)
	Farm.plant(SPOT, "wheat")
	check_equal(Farm.rain(), [SPOT], "watered")
	check_equal(Quests.progress(), 0, "not done by hand")
	check_equal(Farm.rain(), [], "only once")


func test_the_sky_changes_through_the_day() -> void:
	check_equal(DayCycle.tint_at(0.3), DayCycle.DAY, "noon")
	check_equal(DayCycle.tint_at(0.85), DayCycle.NIGHT, "night")


func test_daily_gift_once_a_day_with_a_streak() -> void:
	Farm.time_offset = 0.0
	check_equal(Rewards.claim_daily(), Rewards.DAILY_BASE, "first")
	check_equal(Rewards.claim_daily(), 0, "once")
	Farm.time_offset = 86400.0
	check_equal(Rewards.claim_daily(), Rewards.DAILY_BASE + Rewards.DAILY_STEP, "streak")
	Farm.time_offset = 86400.0 * 5
	check_equal(Rewards.claim_daily(), Rewards.DAILY_BASE, "streak broken")
	Farm.time_offset = 0.0


func test_awards_pay_once() -> void:
	var award: Dictionary = Rewards.ACHIEVEMENTS[0]
	check(not Rewards.claim(award), "not earned")
	Quests.record("plant", award["count"])
	check(Rewards.claim(award), "claimed")
	check(not Rewards.claim(award), "not twice")


func test_a_building_is_placed_paid_for_and_kept() -> void:
	_rich()
	var world := open_scene(GAME_SCENE)
	var coins: int = save_manager.data["coins"]
	world.town_ui.place_new("coop")
	check_equal(save_manager.data["coins"], coins, "nothing paid yet")
	check(not world.editor.place(world.HOUSE_TILE), "not on the house")
	check(world.editor.place(SPOT), "placed")
	check_equal(save_manager.data["coins"], coins - Defs.BUILDINGS["coop"]["cost"], "paid")
	check(world.editor.is_occupied(SPOT + Vector2i.ONE), "takes three by three")
	check(not world.editor.active, "editing ends")
	var uid: String = world.town_view.buildings.keys()[0]
	check(world.open_at(world.town_view.buildings[uid].node.position + Vector2(0, -8)), "clickable")
	world.queue_free()
	await wait_frames()
	var again := open_scene(GAME_SCENE)
	check_equal(again.town_view.buildings[uid].tile, SPOT, "stands where it was put")


func test_cancelling_placement_costs_nothing() -> void:
	_rich()
	var world := open_scene(GAME_SCENE)
	var coins: int = save_manager.data["coins"]
	world.town_ui.place_new("mill")
	world.editor.cancel()
	check_equal(save_manager.data["coins"], coins, "free")
	check(Ranch.all().is_empty(), "nothing built")


func test_a_building_is_used_and_removed_from_its_panel() -> void:
	_rich()
	var world := open_scene(GAME_SCENE)
	world.town_ui.place_new("coop")
	world.editor.place(SPOT)
	var uid: String = Ranch.all().keys()[0]
	Ranch.buy_animal(uid)
	save_manager.add_item("wheat", 1)
	Ranch.feed(uid)
	Farm.time_offset = 3600.0
	world.town_view.refresh()
	check_equal(world.town_view.herd_size(uid), 1, "chicken shown")
	check_equal(world.town_view.goods_shown(uid), 1, "egg shown as ready")
	world.town_ui.open_building(uid)
	check_equal(Farm.produce_of("egg"), 1, "collected with one click")
	check(world.farm_ui.panel == null, "no panel yet")
	check_equal(world.town_view.goods_shown(uid), 0, "egg taken")
	world.town_ui.open_building(uid)
	check(world.farm_ui.panel != null, "panel open")
	world.town_ui.ask_remove(uid)
	world.town_ui.remove_dialog.confirmed.emit()
	check(Ranch.all().is_empty(), "removed")
	check(not world.editor.is_occupied(SPOT), "ground freed")
	check_equal(world.town_view.herd_size(uid), 0, "chicken gone")
	Farm.time_offset = 0.0


func test_every_panel_opens() -> void:
	var world := open_scene(GAME_SCENE)
	world.farm_ui.goals_button.pressed.emit()
	world.farm_ui.orders_button.pressed.emit()
	world.farm_ui.build_button.pressed.emit()
	world.farm_ui.awards_button.pressed.emit()
	world.farm_ui.bag_button.pressed.emit()
	check(world.farm_ui.panel != null, "open")


func test_every_building_item_and_sound_has_its_art() -> void:
	for type: String in Defs.BUILDINGS:
		check(ResourceLoader.exists(Defs.building_art(type)), type)
	for id: String in Defs.items():
		check(Defs.icon(id) != null, id)
	for id: String in Defs.ANIMALS:
		check(ResourceLoader.exists(TownView.ANIMAL_ART % [id, 1]), id)
		check(tree.root.get_node("Sound").NAMES.has(Defs.ANIMALS[id]["call"]), id + " call")


func _rich() -> void:
	save_manager.data["coins"] = 100000
	save_manager.data["xp"] = 5000

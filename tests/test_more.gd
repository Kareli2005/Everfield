extends "res://tests/test_case.gd"

const GAME_SCENE := "res://scenes/main.tscn"
const FIELD := Vector2i(-3, 3)


func test_new_crops_unlock_with_level() -> void:
	check_equal(Crops.unlocked_at(3), ["strawberry", "tomato"], "level 3")
	check(Crops.unlocked_at(6).has("sunflower"), "sunflower at 6")
	check(Crops.unlocked_at(7).has("cabbage"), "cabbage at 7")
	for id: String in Crops.ALL:
		check(ResourceLoader.exists(FarmView.CROP_ART % (id + "_ripe")), id + " art")


func test_makers_queue_jobs_in_order() -> void:
	_rich()
	var uid := Ranch.build("mill")
	save_manager.add_item("wheat", 9)
	save_manager.add_item("corn", 2)
	check(Ranch.start_job(uid, "flour"), "first")
	check(Ranch.start_job(uid, "cornmeal"), "second waits behind it")
	check(not Ranch.start_job(uid, "flour"), "queue is full at level 1")
	check_equal(Ranch.queue_size(uid), 2, "two places")
	Farm.time_offset = Ranch.job_seconds(uid, "flour") + 1.0
	check_equal(Ranch.done_jobs(uid), 1, "flour done first")
	check_equal(Ranch.collect_job(uid), ["flour"], "collected")
	Farm.time_offset += Ranch.job_seconds(uid, "cornmeal")
	check_equal(Ranch.collect_job(uid), ["cornmeal"], "then cornmeal")
	check(Ranch.upgrade(uid), "upgraded")
	check_equal(Ranch.queue_size(uid), 3, "upgrade adds a place")
	Farm.time_offset = 0.0


func test_old_saves_keep_their_running_job() -> void:
	save_manager.data["buildings"] = {"1": {"type": "mill", "level": 1, "animals": [], "ready_at": 50.0}}
	save_manager.data["version"] = 2
	save_manager.save_game()
	var text := FileAccess.get_file_as_string(save_manager.SAVE_PATH).replace("\"version\":3", "\"version\":2")
	FileAccess.open(save_manager.SAVE_PATH, FileAccess.WRITE).store_string(text)
	save_manager.load_game()
	check_equal(Ranch.queue("1").size(), 1, "job queued")
	check_equal(Ranch.queue("1")[0]["output"], "flour", "first recipe")
	check(FileAccess.file_exists(save_manager.BACKUP_PATH % 2), "old file kept")
	DirAccess.remove_absolute(save_manager.BACKUP_PATH % 2)


func test_fruit_trees_grow_fruit_again_and_again() -> void:
	Farm.time_offset = 0.0
	_rich()
	var uid := Ranch.build("apple_tree")
	check_equal(Ranch.pick(uid), 0, "not ripe yet")
	check_equal(Ranch.ready_item(uid), "", "nothing to show")
	Farm.time_offset = Defs.BUILDINGS["apple_tree"]["seconds"] + 1.0
	check_equal(Ranch.ready_item(uid), "apple", "apples shown")
	check_equal(Ranch.pick(uid), 3, "picked")
	check_equal(Farm.produce_of("apple"), 3, "in the bag")
	check_equal(Ranch.pick(uid), 0, "growing again")
	check(not Ranch.can_upgrade(uid), "trees do not upgrade")
	Farm.time_offset = 0.0


func test_fertilizer_adds_a_crop() -> void:
	Farm.time_offset = 0.0
	save_manager.data["xp"] = 100
	check(Farm.buy_fertilizer(2), "bought")
	check_equal(Farm.fertilizer(), 2, "held")
	check(not Farm.fertilize(FIELD), "nothing planted")
	Farm.till(FIELD)
	Farm.plant(FIELD, "wheat")
	check(Farm.fertilize(FIELD), "fertilized")
	check(not Farm.fertilize(FIELD), "once per crop")
	check_equal(Farm.yield_of(FIELD), 2, "one more")
	Farm.time_offset = 3600.0
	Farm.harvest(FIELD)
	check_equal(Farm.produce_of("wheat"), 2, "two wheat")
	Farm.time_offset = 0.0


func test_fertilizer_needs_a_level() -> void:
	check(not Farm.buy_fertilizer(1), "level 1 cannot buy")


func test_every_eighth_harvest_is_a_bumper_and_gems_turn_up() -> void:
	Farm.time_offset = 0.0
	var bumpers := 0
	for i in Farm.GEM_EVERY:
		Farm.till(FIELD)
		save_manager.add_item("seed:wheat", 1)
		Farm.plant(FIELD, "wheat")
		Farm.time_offset += 3600.0
		Farm.harvest(FIELD)
		if Farm.last_harvest["bumper"]:
			bumpers += 1
		Farm.sell("wheat")
	check_equal(bumpers, Farm.GEM_EVERY / Farm.BUMPER_EVERY, "bumpers")
	check_equal(int(save_manager.data["gems"]), 1, "a gem")
	check(Farm.last_harvest["gem"], "found on the last one")
	Farm.time_offset = 0.0


func test_gems_finish_crops_and_buildings() -> void:
	Farm.time_offset = 0.0
	Farm.till(FIELD)
	Farm.plant(FIELD, "wheat")
	check(not Farm.finish(FIELD), "no gems")
	save_manager.data["gems"] = 5
	check(Farm.finish(FIELD), "finished")
	check(Farm.is_ripe(FIELD), "ripe now")
	check_equal(int(save_manager.data["gems"]), 4, "one gem for a short wait")
	_rich()
	var uid := Ranch.build("cherry_tree")
	var cost := Ranch.finish_cost(Ranch.wait_left(uid))
	check_equal(cost, 3, "fifteen minutes cost three")
	check(Ranch.finish(uid), "tree finished")
	check(Ranch.orchard_ready(uid), "cherries ready")
	check(not Ranch.finish(uid), "nothing left to wait for")


func test_finishing_a_queue_moves_every_job_forward() -> void:
	Farm.time_offset = 0.0
	_rich()
	save_manager.data["gems"] = 10
	var uid := Ranch.build("dairy")
	save_manager.add_item("milk", 5)
	Ranch.start_job(uid, "cheese")
	Ranch.start_job(uid, "butter")
	var second: float = Ranch.queue(uid)[1]["ready_at"]
	check(Ranch.finish(uid), "finished")
	check_equal(Ranch.done_jobs(uid), 1, "first done")
	check(Ranch.queue(uid)[1]["ready_at"] < second, "second sooner")


func test_orders_pay_more_than_selling() -> void:
	Farm.time_offset = 0.0
	var orders := Orders.all()
	check_equal(orders.size(), Orders.SLOTS, "three orders")
	for index in Orders.SLOTS:
		var order := Orders.get_order(index)
		var worth := 0
		for id: String in order["items"]:
			check(Market.known_items().has(id), id + " can be made")
			worth += Defs.price(id) * int(order["items"][id])
		check(order["coins"] > worth, "pays more")
	var order := Orders.get_order(0)
	check(not Orders.can_deliver(0), "nothing held")
	for id: String in order["items"]:
		save_manager.add_item(id, int(order["items"][id]))
	var coins: int = save_manager.data["coins"]
	check_equal(Orders.deliver(0), order, "delivered")
	check_equal(save_manager.data["coins"], coins + int(order["coins"]), "paid")
	check(not Orders.is_waiting(0), "a new order took its place")
	check_equal(int(save_manager.data["stats"]["order"]), 1, "counted")


func test_a_skipped_order_comes_back_later() -> void:
	Farm.time_offset = 0.0
	Orders.all()
	Orders.skip(1)
	check(Orders.is_waiting(1), "waiting")
	check(not Orders.can_deliver(1), "nothing to deliver")
	Farm.time_offset = Orders.SKIP_SECONDS + 1.0
	check(not Orders.is_waiting(1), "new order")
	Farm.time_offset = 0.0


func test_orders_survive_a_reload() -> void:
	var first := Orders.get_order(0).duplicate(true)
	save_manager.save_game()
	save_manager.load_game()
	check_equal(Orders.get_order(0)["items"].keys(), first["items"].keys(), "same goods")
	for id: String in first["items"]:
		save_manager.add_item(id, int(first["items"][id]))
	check(not Orders.deliver(0).is_empty(), "still deliverable")


func test_the_market_favours_one_known_item_a_day() -> void:
	check_equal(Market.hot_item(), "", "not before level 3")
	save_manager.data["xp"] = 200
	var hot := Market.hot_item()
	check(Market.known_items().has(hot), "something the player grows")
	check(Market.price(hot) > Defs.price(hot), "worth more")
	save_manager.add_item(hot, 2)
	check_equal(Farm.sell(hot), Market.price(hot) * 2, "sold at the market price")


func test_sprinklers_water_the_crops_around_them() -> void:
	Farm.time_offset = 0.0
	_rich()
	var uid := Ranch.build("sprinkler")
	save_manager.data["layout"]["b:" + uid] = {"x": FIELD.x, "y": FIELD.y - 3, "flipped": false}
	for tile: Vector2i in [FIELD, FIELD + Vector2i(0, -1)]:
		Farm.till(tile)
		save_manager.add_item("seed:wheat", 1)
		Farm.plant(tile, "wheat")
	check_equal(Farm.sprinkle(), [FIELD + Vector2i(0, -1)], "only within reach")
	check(not Farm.is_watered(FIELD), "too far")


func test_new_awards_pay_gems() -> void:
	var award: Dictionary = Rewards.ACHIEVEMENTS.filter(func(a: Dictionary) -> bool: return a["id"] == "merchant")[0]
	Quests.record("order", award["count"])
	check(Rewards.claim(award), "claimed")
	check_equal(int(save_manager.data["gems"]), award["gems"], "gems paid")


func test_harvest_sends_icons_to_the_bag() -> void:
	Farm.time_offset = 0.0
	var world := open_scene(GAME_SCENE)
	Farm.till(FIELD)
	Farm.plant(FIELD, "wheat")
	world.farm_view.refresh(FIELD)
	Farm.time_offset = 3600.0
	world.work(FIELD, false)
	check_equal(Farm.produce_of("wheat"), 1, "harvested")
	check(world.fx.flying >= 2, "crop and star fly")
	await tree.create_timer(1.5).timeout
	check_equal(world.fx.flying, 0, "icons arrive")
	Farm.time_offset = 0.0


func test_level_up_gives_a_gem_and_a_banner() -> void:
	var world := open_scene(GAME_SCENE)
	var children: int = world.fx.get_child_count()
	world.farm_ui.gain_xp(Progress.xp_for_next(1))
	check_equal(int(save_manager.data["gems"]), FarmUi.LEVEL_GEMS, "gem")
	check(world.fx.get_child_count() > children, "banner and confetti")


func test_the_board_opens_orders_and_trees_are_picked_by_click() -> void:
	Farm.time_offset = 0.0
	_rich()
	var world := open_scene(GAME_SCENE)
	var board: FarmObject = world.town_view.board
	check(world.open_at(board.node.position + Vector2(0, -20)), "board clickable")
	check(world.farm_ui.panel != null, "orders open")
	world.farm_ui.close_panel()
	world.town_ui.place_new("apple_tree")
	check(world.editor.place(FIELD), "tree planted")
	var uid: String = Ranch.all().keys()[0]
	Farm.time_offset = 3600.0
	world.town_view.refresh()
	check_equal(world.town_view.goods_shown(uid), 3, "fruit shown")
	world.town_ui.open_building(uid)
	check_equal(Farm.produce_of("apple"), 3, "picked with one click")
	check(world.farm_ui.panel == null, "no panel needed")
	world.town_ui.open_building(uid)
	check(world.farm_ui.panel != null, "growing tree shows its panel")
	Farm.time_offset = 0.0


func test_every_new_panel_opens() -> void:
	_rich()
	var world := open_scene(GAME_SCENE)
	for type: String in ["mill", "kitchen", "sprinkler", "orange_tree"]:
		var uid := Ranch.build(type)
		world.town_view.buildings[uid] = world.town_view.make(type, "b:" + uid)
		world.town_ui.open_building(uid)
		check(world.farm_ui.panel != null, type + " panel")
	world.farm_ui.orders_button.pressed.emit()
	check(world.farm_ui.panel != null, "orders panel")
	world.farm_ui.select_tool(FarmUi.Tool.FERTILIZE)
	check(world.farm_ui.tool_buttons[FarmUi.Tool.FERTILIZE].visible, "fertilizer tool shown")
	Farm.till(FIELD)
	Farm.plant(FIELD, "wheat")
	world.farm_ui.open_crop(FIELD, func() -> void: pass)
	check(world.farm_ui.panel != null, "crop panel")


func test_flower_beds_near_a_hive_bring_more_honey() -> void:
	Farm.time_offset = 0.0
	_rich()
	var hive := Ranch.build("beehive")
	save_manager.data["layout"]["b:" + hive] = {"x": 0, "y": 4, "flipped": false}
	check_equal(Ranch.fruit_yield(hive), 2, "bees alone")
	for x in [1, 2, 4]:
		var bed := Ranch.build("flowerbed")
		save_manager.data["layout"]["b:" + bed] = {"x": x, "y": 4, "flipped": false}
	check_equal(Ranch.flowers_near(hive), 2, "the far bed does not count")
	Farm.time_offset = 3600.0
	check_equal(Ranch.pick(hive), 4, "more honey")
	Farm.time_offset = 0.0


func test_the_dog_roams_the_yard_and_likes_a_pat() -> void:
	var world := open_scene(GAME_SCENE)
	var dog: AnimatedSprite2D = world.town_view.dog
	await tree.create_timer(1.0).timeout
	var yard := TownView.DOG_YARD.grow(2.0)
	yard.position += world.editor.home_position()
	check(yard.has_point(dog.position), "stays in the yard")
	check(world.town_view.dog_hit(dog.position + Vector2(0, -8)), "clickable")
	check_equal(world.town_view.pet_dog(), TownView.PET_DOG_XP, "xp")
	check_equal(world.town_view.pet_dog(), 0, "not again so soon")


func test_fishing_uses_bait_and_better_fish_need_levels() -> void:
	check(not Fishing.cast(), "no bait")
	check(Fishing.buy_bait(2), "bought")
	check(Fishing.cast(), "cast")
	check_equal(Fishing.bait(), 1, "one used")
	for i in 200:
		check(Fishing.roll() in ["sardine", "goldfish"], "only easy fish at level 1")
	_rich()
	var caught := {}
	for i in 400:
		caught[Fishing.roll()] = true
	check_equal(caught.size(), Fishing.FISH.size(), "every fish bites later")
	check_equal(Fishing.land("bass"), "bass", "landed")
	check_equal(Farm.produce_of("bass"), 1, "in the bag")
	check_equal(int(save_manager.data["stats"]["fish"]), 1, "counted")


func test_reeling_in_from_the_panel() -> void:
	var world := open_scene(GAME_SCENE)
	Fishing.buy_bait(1)
	world.town_ui.open_fishing()
	world.town_ui._fish_button.pressed.emit()
	check_equal(world.town_ui._fishing, "waiting", "line cast")
	var waited := 0.0
	while world.town_ui._fishing == "waiting" and waited < Fishing.BITE_AFTER.y + 1.0:
		waited += await _frame()
	check_equal(world.town_ui._fishing, "bite", "a bite")
	world.town_ui._fish_button.pressed.emit()
	var fish := 0
	for id: String in Fishing.FISH:
		fish += Farm.produce_of(id)
	check_equal(fish, 1, "caught")


func test_clicking_the_sea_opens_fishing() -> void:
	var world := open_scene(GAME_SCENE)
	var sea := Vector2i(0, Land.last_tile() + world.BEACH_WIDTH + 3)
	world.click(world.tile_to_world(sea))
	check(world.town_ui._fish_panel != null and world.farm_ui.panel == world.town_ui._fish_panel, "fishing open")


func _frame() -> float:
	await tree.process_frame
	return tree.root.get_process_delta_time()


func _rich() -> void:
	save_manager.data["coins"] = 100000
	save_manager.data["xp"] = 50000

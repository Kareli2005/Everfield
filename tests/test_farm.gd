extends "res://tests/test_case.gd"

const GAME_SCENE := "res://scenes/main.tscn"
const FIELD := Vector2i(-3, 3)


func test_only_owned_grass_can_be_tilled() -> void:
	Farm.time_offset = 0.0
	check(Farm.till(FIELD), "owned land")
	check(not Farm.till(FIELD), "already soil")
	check(not Farm.till(Vector2i(Land.PLOT_SIZE, 0)), "locked land")
	check(Farm.restore_grass(FIELD), "back to grass")
	check(not Farm.is_tilled(FIELD), "grass again")


func test_a_crop_grows_through_its_stages_and_is_harvested() -> void:
	Farm.time_offset = 0.0
	var seeds := Farm.seeds_of("wheat")
	check(not Farm.plant(FIELD, "wheat"), "grass cannot be sown")
	Farm.till(FIELD)
	check(Farm.plant(FIELD, "wheat"), "sown")
	check_equal(Farm.seeds_of("wheat"), seeds - 1, "seed used")
	check_equal(Farm.stage(FIELD), "sprout", "first stage")
	check_equal(Farm.harvest(FIELD), "", "not ready")
	Farm.time_offset = Crops.ALL["wheat"]["seconds"] * 0.5
	check_equal(Farm.stage(FIELD), "growing", "second stage")
	Farm.time_offset = Crops.ALL["wheat"]["seconds"] + 1.0
	check_equal(Farm.stage(FIELD), "ripe", "last stage")
	check_equal(Farm.harvest(FIELD), "wheat", "harvest")
	check_equal(Farm.produce_of("wheat"), 1, "in the bag")
	check(Farm.is_tilled(FIELD) and not Farm.crop_at(FIELD), "soil stays")
	Farm.time_offset = 0.0


func test_water_halves_the_wait_once() -> void:
	Farm.time_offset = 0.0
	Farm.till(FIELD)
	Farm.plant(FIELD, "wheat")
	var before := Farm.seconds_left(FIELD)
	check(Farm.water(FIELD), "watered")
	check(absf(Farm.seconds_left(FIELD) - before / 2.0) < 0.5, "half the time left")
	check(not Farm.water(FIELD), "only once")


func test_growth_survives_a_reload() -> void:
	Farm.time_offset = 0.0
	Farm.till(FIELD)
	Farm.plant(FIELD, "wheat")
	save_manager.load_game()
	Farm.time_offset = 3600.0
	check(Farm.is_ripe(FIELD), "ripe after being away")
	Farm.time_offset = 0.0


func test_seeds_need_coins_and_level() -> void:
	var coins: int = save_manager.data["coins"]
	check(Farm.buy_seeds("carrot", 5), "bought")
	check_equal(save_manager.data["coins"], coins - 5 * Crops.ALL["carrot"]["seed"], "paid")
	check(not Farm.buy_seeds("pumpkin", 1), "level too low")
	save_manager.data["coins"] = 0
	check(not Farm.buy_seeds("wheat", 1), "no coins")


func test_selling_pays_for_everything_held() -> void:
	save_manager.add_item("wheat", 3)
	var coins: int = save_manager.data["coins"]
	check_equal(Farm.sell("wheat"), 3 * Crops.ALL["wheat"]["sell"], "earned")
	check_equal(save_manager.data["coins"], coins + 3 * Crops.ALL["wheat"]["sell"], "coins")
	check_equal(Farm.produce_of("wheat"), 0, "bag emptied")


func test_xp_raises_the_level() -> void:
	check_equal(Progress.level(), 1, "start")
	check_equal(Progress.gain(Progress.xp_for_next(1) - 1), 0, "not yet")
	check_equal(Progress.gain(1), 1, "level up")
	check_equal(Progress.level(), 2, "level")
	check_equal(Progress.xp_into_level(), 0, "xp carried")


func test_a_broke_farmer_gets_seeds() -> void:
	check(not Farm.rescue(), "still has seeds")
	save_manager.data["inventory"] = {}
	save_manager.data["coins"] = 0
	check(Farm.rescue(), "stuck")
	check_equal(Farm.seeds_of("wheat"), Farm.GIFT_SEEDS, "gift")


func test_every_crop_has_art_and_pays_off() -> void:
	for id: String in Crops.ALL:
		for stage in ["growing", "ripe"]:
			check(ResourceLoader.exists(FarmView.CROP_ART % ("%s_%s" % [id, stage])), "%s %s art" % [id, stage])
		check(Crops.ALL[id]["sell"] > Crops.ALL[id]["seed"], id + " makes a profit")


func test_farming_with_the_tools() -> void:
	Farm.time_offset = 0.0
	var world := open_scene(GAME_SCENE)
	var ui: FarmUi = world.farm_ui
	ui.select_tool(FarmUi.Tool.HOE)
	world.work(FIELD, false)
	check_equal(world.ground_layer.get_cell_source_id(FIELD), world.Ground.SOIL, "soil shown")
	ui.select_seed("wheat")
	world.work(FIELD, false)
	check(world.farm_view.sprite_at(FIELD) != null, "crop shown")
	ui.select_tool(FarmUi.Tool.WATER)
	world.work(FIELD, false)
	check_equal(world.ground_layer.get_cell_source_id(FIELD), world.Ground.SOIL_WET, "wet soil shown")
	Farm.time_offset = 3600.0
	ui.select_tool(FarmUi.Tool.HAND)
	world.work(FIELD, false)
	check_equal(Farm.produce_of("wheat"), 1, "harvested")
	check(int(save_manager.data["xp"]) == Farm.PLANT_XP + Crops.ALL["wheat"]["xp"], "xp earned")
	Farm.time_offset = 0.0


func test_hoe_drag_never_removes_soil() -> void:
	var world := open_scene(GAME_SCENE)
	world.farm_ui.select_tool(FarmUi.Tool.HOE)
	world.work(FIELD, false)
	world.work(FIELD, true)
	check(Farm.is_tilled(FIELD), "kept while dragging")
	world.work(FIELD, false)
	check(not Farm.is_tilled(FIELD), "a click restores the grass")


func test_objects_and_fields_do_not_overlap() -> void:
	var world := open_scene(GAME_SCENE)
	world.farm_ui.select_tool(FarmUi.Tool.HOE)
	world.work(world.HOUSE_TILE, false)
	check(not Farm.is_tilled(world.HOUSE_TILE), "not under the house")
	world.work(FIELD, false)
	var house: FarmObject = world.editor._objects[0]
	check(not world.editor.can_place(house, FIELD), "house not onto a field")


func test_shop_and_bag_open() -> void:
	var world := open_scene(GAME_SCENE)
	var ui: FarmUi = world.farm_ui
	ui.shop_button.pressed.emit()
	check(ui.panel != null, "shop open")
	ui.bag_button.pressed.emit()
	check(ui.panel != null, "bag open")
	ui.close_panel()
	check(ui.panel == null, "closed")


func test_tools_hide_while_editing() -> void:
	var world := open_scene(GAME_SCENE)
	world.farm_ui.select_tool(FarmUi.Tool.HOE)
	world.editor.set_active(true)
	check(not world.farm_ui.tool_buttons[0].is_visible_in_tree(), "hidden")
	check_equal(world.farm_ui.tool, FarmUi.Tool.HAND, "tool put away")
	world.editor.set_active(false)
	check(world.farm_ui.tool_buttons[0].is_visible_in_tree(), "back")

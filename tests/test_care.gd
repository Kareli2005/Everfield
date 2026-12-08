extends "res://tests/test_case.gd"

const GAME_SCENE := "res://scenes/main.tscn"
const SPOT := Vector2i(-3, 3)


func test_a_happy_animal_gives_double() -> void:
	Farm.time_offset = 0.0
	var uid := _coop_with_a_chicken()
	check_equal(Ranch.pet(uid), 1, "petted")
	check_equal(Ranch.pet(uid), 0, "not again so soon")
	Farm.time_offset = Ranch.PET_SECONDS
	Ranch.pet(uid)
	save_manager.add_item("wheat", 1)
	Ranch.feed(uid)
	check(Ranch.average_mood(uid) >= Ranch.HAPPY, "happy")
	Farm.time_offset += 300.0
	check_equal(Ranch.collect(uid), 2, "two eggs")
	Farm.time_offset += 86400.0
	check(Ranch.average_mood(uid) < Ranch.HAPPY, "neglect shows")
	Farm.time_offset = 0.0


func test_watered_thirsty_crops_give_two() -> void:
	Farm.time_offset = 0.0
	save_manager.add_item(Crops.seed_item("potato"), 1)
	Farm.till(SPOT)
	Farm.plant(SPOT, "potato")
	Farm.water(SPOT)
	Farm.time_offset = 3600.0
	Farm.harvest(SPOT)
	check_equal(Farm.produce_of("potato"), 2, "extra potato")
	Farm.time_offset = 0.0


func test_a_stack_has_a_limit_and_sells_one_at_a_time() -> void:
	save_manager.add_item("egg", Defs.GOODS_STACK)
	check_equal(Ranch.room_for("egg"), 0, "stack full")
	check(Ranch.room_for("milk") > 0, "other items still fit")
	check_equal(Farm.sell("egg", 1), Defs.price("egg"), "one sold")
	check_equal(Farm.produce_of("egg"), Defs.GOODS_STACK - 1, "rest kept")


func test_gems_are_paid_like_coins() -> void:
	check(not save_manager.pay({"gems": 1}), "none yet")
	save_manager.data["gems"] = 2
	check(save_manager.pay({"gems": 1}), "paid")
	check_equal(save_manager.data["gems"], 1, "left")
	check(save_manager.data["inventory"].get("gems", 0) == 0, "not an item")


func test_the_farmer_uses_each_tool() -> void:
	var world := open_scene(GAME_SCENE)
	world.farm_ui.select_tool(FarmUi.Tool.HOE)
	world.work(SPOT, false)
	world.town_view.farmer.position = world.town_view._farmer_target
	await wait_frames()
	check_equal(world.town_view.farmer.animation, &"hoe", "hoeing")


func test_one_finger_does_not_pan_while_farming() -> void:
	var world := open_scene(GAME_SCENE)
	await wait_frames()
	check(world.camera.touch_pan, "hand pans")
	world.farm_ui.select_tool(FarmUi.Tool.HOE)
	await wait_frames()
	check(not world.camera.touch_pan, "hoe does not")


func test_levels_pay_coins() -> void:
	var world := open_scene(GAME_SCENE)
	var coins: int = save_manager.data["coins"]
	world.farm_ui.gain_xp(Progress.xp_for_next(1))
	check_equal(save_manager.data["coins"], coins + 2 * FarmUi.LEVEL_COINS, "level 2 reward")


func test_a_pond_takes_three_by_three() -> void:
	check_equal(Defs.building_size("pond"), 3, "pond")
	check_equal(Defs.building_size("path"), 1, "path")


func _coop_with_a_chicken() -> String:
	save_manager.data["coins"] = 100000
	save_manager.data["xp"] = 5000
	var uid := Ranch.build("coop")
	Ranch.buy_animal(uid)
	return uid

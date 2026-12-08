extends "res://tests/test_case.gd"

const GAME_SCENE := "res://scenes/main.tscn"
const EAST := Vector2i(1, 0)


func test_plots_tile_the_land_without_gaps() -> void:
	var counts := {}
	for x in range(Land.first_tile(), Land.last_tile() + 1):
		for y in range(Land.first_tile(), Land.last_tile() + 1):
			var plot := Land.plot_of(Vector2i(x, y))
			check(Land.tiles_of(plot).has_point(Vector2i(x, y)), "tile %d,%d outside its plot" % [x, y])
			counts[plot] = counts.get(plot, 0) + 1
	var side := Land.PLOT_RADIUS * 2 + 1
	check_equal(counts.size(), side * side, "plot count")
	check(counts.values().all(func(n: int) -> bool: return n == Land.PLOT_SIZE * Land.PLOT_SIZE), "all plots are full squares")


func test_only_home_is_owned_at_the_start() -> void:
	check(Land.is_owned(Land.HOME), "home owned")
	check(not Land.is_owned(EAST), "neighbour locked")


func test_buying_a_neighbour_takes_coins_and_is_saved() -> void:
	var coins: int = save_manager.data["coins"]
	check(Land.buy(EAST), "purchase succeeds")
	check_equal(save_manager.data["coins"], coins - Land.PRICE_PER_STEP, "coins after buying")
	save_manager.load_game()
	check(Land.is_owned(EAST), "still owned after reload")
	check(not Land.buy(EAST), "cannot buy twice")


func test_cannot_buy_without_enough_coins() -> void:
	save_manager.data["coins"] = Land.PRICE_PER_STEP - 1
	check(not Land.buy(EAST), "purchase refused")
	check_equal(save_manager.data["coins"], Land.PRICE_PER_STEP - 1, "coins untouched")


func test_cannot_buy_a_distant_or_missing_plot() -> void:
	save_manager.data["coins"] = 100000
	check(not Land.buy(Vector2i(2, 0)), "not next to owned land")
	check(not Land.buy(Vector2i(Land.PLOT_RADIUS + 1, 0)), "outside the map")
	check_equal(save_manager.data["coins"], 100000, "coins untouched")


func test_items_can_be_part_of_a_price() -> void:
	save_manager.add_item("wood", 3)
	check(not save_manager.pay({"coins": 10, "wood": 4}), "not enough wood")
	check(save_manager.pay({"coins": 10, "wood": 3}), "enough of both")
	check_equal(int(save_manager.data["inventory"]["wood"]), 0, "wood spent")


func test_shop_buys_the_offered_plot() -> void:
	save_manager.data["coins"] = Land.PRICE_PER_STEP
	var world := open_scene(GAME_SCENE)
	world.shop.offer(EAST)
	check(not world.shop.dialog.get_ok_button().disabled, "buy enabled")
	world.shop.dialog.confirmed.emit()
	check(Land.is_owned(EAST), "plot bought")
	# The XP for the land reaches level 2, which pays a reward
	check_equal(world.shop.coins_label.text, str(2 * FarmUi.LEVEL_COINS), "coin counter")
	world.shop.dialog.hide()
	world.shop.offer(Vector2i(2, 0))
	check(world.shop.dialog.get_ok_button().disabled, "buy disabled without coins")


func test_large_amounts_are_shortened() -> void:
	for entry: Array in [[0, "0"], [500, "500"], [12500, "12,500"], [999999, "999,999"],
			[1_250_000, "1.2M"], [3_000_000_000, "3B"], [50_000_000_000_000, "50T"]]:
		check_equal(LandShop.format_amount(entry[0]), entry[1], "amount %d" % entry[0])

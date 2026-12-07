extends "res://tests/test_case.gd"


func test_new_game_starts_empty() -> void:
	save_manager.add_coins(5)
	save_manager.new_game()
	check_equal(save_manager.data["coins"], save_manager.STARTING_COINS, "coins")
	check_equal(save_manager.data["inventory"], save_manager.STARTING_SEEDS, "inventory")
	check(save_manager.has_save(), "new game writes a save")


func test_progress_survives_reload() -> void:
	save_manager.add_coins(25)
	save_manager.add_item("wheat", 2)
	save_manager.add_item("wheat")
	save_manager.set_tile(Vector2i(3, -2), {"crop": "corn"})
	check(save_manager.save_game(), "save succeeds")
	save_manager.load_game()
	check_equal(save_manager.data["coins"], save_manager.STARTING_COINS + 25, "coins")
	check_equal(int(save_manager.data["inventory"]["wheat"]), 3, "wheat")
	check_equal(save_manager.get_tile(Vector2i(3, -2)), {"crop": "corn"}, "tile")
	check_equal(save_manager.get_tile(Vector2i(0, 0)), {}, "untouched tile")


func test_corrupt_save_starts_fresh() -> void:
	# Godot reports the bad JSON as an error, which is expected here
	allows_errors = true
	FileAccess.open(save_manager.SAVE_PATH, FileAccess.WRITE).store_string("{not json")
	save_manager.load_game()
	check_equal(save_manager.data["coins"], save_manager.STARTING_COINS, "coins")

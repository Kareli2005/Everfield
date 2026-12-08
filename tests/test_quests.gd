extends "res://tests/test_case.gd"

const GAME_SCENE := "res://scenes/main.tscn"


func test_only_the_active_goal_counts_and_pays_once() -> void:
	Quests.record("plant", 4)
	check_equal(Quests.progress(), 0, "other actions ignored")
	check(Quests.claim().is_empty(), "nothing to claim yet")
	for x in 4:
		Farm.till(Vector2i(-3, x))
	check(Quests.is_complete(), "tilled enough")
	var coins: int = save_manager.data["coins"]
	check(not Quests.claim().is_empty(), "claimed")
	check_equal(save_manager.data["coins"], coins + Quests.ALL[0]["coins"], "paid")
	check(Quests.claim().is_empty(), "not paid twice")
	check_equal(Quests.current(), Quests.ALL[1], "next goal")


func test_goal_progress_survives_a_reload() -> void:
	Farm.till(Vector2i(-3, 0))
	save_manager.load_game()
	check_equal(Quests.progress(), 1, "progress kept")


func test_crop_goals_need_the_right_crop() -> void:
	save_manager.data["quest"] = {"index": 3}
	Quests.record("harvest", 1, "carrot")
	check_equal(Quests.progress(), 0, "wrong crop")
	Quests.record("harvest", 20, "wheat")
	check_equal(Quests.progress(), Quests.ALL[3]["count"], "capped")


func test_every_goal_can_be_finished() -> void:
	for quest: Dictionary in Quests.ALL:
		check(quest["event"] in ["till", "plant", "water", "harvest", "sell", "land", "build", "animal", "collect", "make", "pick", "order", "fish"], quest["title"])
		var item: String = quest.get("item", "wheat")
		check(item in Defs.items() or Defs.BUILDINGS.has(item) or Defs.ANIMALS.has(item), quest["title"] + " item")
		check(TownUi.PEOPLE.has(quest["who"]), quest["title"] + " villager")


func test_the_goal_is_claimed_from_the_panel() -> void:
	var world := open_scene(GAME_SCENE)
	for x in 4:
		Farm.till(Vector2i(-3, x))
	world.farm_ui.refresh_goal()
	check(world.hud.toast_panel.visible, "announced")
	world.farm_ui.goals_button.pressed.emit()
	var xp := int(save_manager.data["xp"])
	world.farm_ui._claim_goal()
	check_equal(int(save_manager.data["xp"]), xp + Quests.ALL[0]["xp"], "xp")
	check(world.farm_ui.panel != null, "panel shows the next goal")

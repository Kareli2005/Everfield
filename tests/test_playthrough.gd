extends "res://tests/test_case.gd"

# Plays a new game to the last goal using only what a player can do
const FIELD_SIDE := 5
const ROUND_LIMIT := 2000

var _waited := 0.0
var _fields: Array[Vector2i] = []


func test_a_new_game_can_reach_the_last_goal() -> void:
	Farm.time_offset = 0.0
	for x in FIELD_SIDE:
		for y in FIELD_SIDE:
			_fields.append(Vector2i(x - 2, y + 1))
	var done := 0
	while not Quests.current().is_empty():
		var quest := Quests.current()
		_work_on(quest)
		if not Quests.is_complete():
			check(false, "stuck on: " + quest["title"])
			break
		var xp: int = Quests.claim()["xp"]
		Progress.gain(xp)
		done += 1
	check_equal(done, Quests.ALL.size(), "every goal finished")
	print("      played through: level %d, %d coins, about %d minutes of waiting" % [
		Progress.level(), save_manager.data["coins"], _waited / 60.0])
	Farm.time_offset = 0.0


func test_everything_made_is_worth_more_than_it_costs() -> void:
	for id: String in Defs.ANIMALS:
		var animal: Dictionary = Defs.ANIMALS[id]
		check(Defs.price(animal["product"]) > _worth(animal["feed"]), id + " pays for its feed")
	for type: String in Defs.BUILDINGS:
		for job: Dictionary in Defs.recipes(type):
			check(Defs.price(job["output"]) > _worth(job["input"]), job["output"] + " adds value")


func _worth(goods: Dictionary) -> int:
	return goods.keys().reduce(func(sum: int, id: String) -> int: return sum + Defs.price(id) * goods[id], 0)


func _work_on(quest: Dictionary) -> void:
	var count: int = quest["count"]
	var item: String = quest.get("item", "")
	for attempt in ROUND_LIMIT:
		if Quests.is_complete():
			return
		match quest["event"]:
			"till":
				for tile in _fields.slice(0, count):
					Farm.restore_grass(tile)
					Farm.till(tile)
			"plant", "water":
				_grow("wheat", count)
			"harvest":
				_need_level(Crops.ALL[item]["level"])
				_grow(item, count)
			"sell":
				_grow("wheat", count)
				Farm.sell("wheat")
			"land":
				var plot := Vector2i(1, 0)
				_need_coins(Land.cost_of(plot)["coins"])
				Land.buy(plot)
			"build":
				_need_building(item)
			"animal":
				var home := _need_building("coop")
				_need_coins(Defs.ANIMALS[item]["cost"])
				Ranch.buy_animal(home)
			"collect":
				var coop := _need_building("coop")
				_stock("wheat", Ranch.hungry(coop))
				Ranch.feed(coop)
				_wait(Defs.ANIMALS["chicken"]["seconds"])
				Ranch.collect(coop)
			"make":
				_make(item)
			"pick":
				_stock(item, Farm.produce_of(item) + 1)
			"fish":
				_need_coins(Fishing.BAIT_COST)
				Fishing.buy_bait(1)
				Fishing.cast()
				Fishing.land(Fishing.roll())
			"order":
				var order := Orders.get_order(0)
				_sell_all_but(order["items"].keys())
				for id: String in order["items"]:
					_stock(id, int(order["items"][id]))
				Orders.deliver(0)


func _grow(id: String, count: int) -> void:
	var tiles := _fields.slice(0, mini(count, _fields.size()))
	var cost: int = Crops.ALL[id]["seed"] * maxi(tiles.size() - Farm.seeds_of(id), 0)
	if cost > int(save_manager.data["coins"]):
		_earn()
		return
	if tiles.size() > Farm.seeds_of(id):
		Farm.buy_seeds(id, tiles.size() - Farm.seeds_of(id))
	for tile in tiles:
		Farm.till(tile)
		Farm.plant(tile, id)
		Farm.water(tile)
	_wait(Crops.ALL[id]["seconds"])
	for tile in tiles:
		Progress.gain(Crops.ALL[id]["xp"] if Farm.harvest(tile) else 0)


# A round of the best crop affordable, sold at once
func _earn() -> void:
	Farm.rescue()
	var best := "wheat"
	for id: String in Crops.ALL:
		if Progress.level() >= Crops.ALL[id]["level"] and Crops.ALL[id]["seed"] * 10 <= int(save_manager.data["coins"]):
			best = id
	var planted := 0
	for tile in _fields.slice(0, 10):
		Farm.till(tile)
		if Farm.seeds_of(best) == 0:
			Farm.buy_seeds(best, 1)
		if Farm.plant(tile, best):
			planted += 1
	_wait(Crops.ALL[best]["seconds"])
	for tile in _fields.slice(0, 10):
		Progress.gain(Crops.ALL[best]["xp"] if Farm.harvest(tile) else 0)
	Farm.sell(best)


# Makes room in the bag the way a player would, by selling what is not needed
func _sell_all_but(keep: Array) -> void:
	for id: String in Defs.items():
		if not keep.has(id) and Farm.produce_of(id) > 0:
			Farm.sell(id)


func _need_coins(amount: int) -> void:
	for attempt in ROUND_LIMIT:
		if int(save_manager.data["coins"]) >= amount:
			return
		_earn()


func _need_level(level: int) -> void:
	for attempt in ROUND_LIMIT:
		if Progress.level() >= level:
			return
		_earn()


func _need_building(type: String) -> String:
	for uid: String in Ranch.all():
		if Ranch.state(uid)["type"] == type:
			return uid
	_need_level(Defs.BUILDINGS[type]["level"])
	_need_coins(Defs.BUILDINGS[type]["cost"])
	return Ranch.build(type)


func _stock(id: String, amount: int) -> void:
	for attempt in ROUND_LIMIT:
		if Farm.produce_of(id) >= amount:
			return
		if Crops.ALL.has(id):
			_need_level(Crops.ALL[id]["level"])
			_grow(id, amount - Farm.produce_of(id))
			continue
		if Fishing.FISH.has(id):
			_need_level(Fishing.FISH[id]["level"])
			_need_coins(Fishing.BAIT_COST)
			Fishing.buy_bait(1)
			Fishing.cast()
			Fishing.land(Fishing.roll())
			continue
		var type := Defs.source_of(id)
		match Defs.BUILDINGS[type]["kind"]:
			"home":
				var home := _need_building(type)
				var kind: Dictionary = Defs.ANIMALS[Defs.BUILDINGS[type]["animal"]]
				while Ranch.state(home)["animals"].size() < 2:
					_need_coins(kind["cost"])
					Ranch.buy_animal(home)
				for feed: String in kind["feed"]:
					_stock(feed, kind["feed"][feed] * Ranch.hungry(home))
				Ranch.feed(home)
				_wait(Ranch.wait_left(home))
				Ranch.collect(home)
			"orchard":
				var orchard := _need_building(type)
				_wait(Ranch.seconds_left(orchard))
				Ranch.pick(orchard)
			"maker":
				_make(id)


func _make(output: String) -> void:
	var type := Defs.source_of(output)
	var uid := _need_building(type)
	var job := Defs.recipe(type, output)
	for input: String in job["input"]:
		_stock(input, job["input"][input])
	Ranch.start_job(uid, output)
	if Ranch.is_busy(uid):
		_wait(Ranch.queue(uid)[-1]["ready_at"] - Farm.now())
	Ranch.collect_job(uid)


func _wait(seconds: float) -> void:
	_waited += seconds
	Farm.time_offset += seconds + 1.0

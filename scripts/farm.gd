class_name Farm

# A saved tile is tilled soil; it may hold a crop
const PLANT_XP := 1
const WATER_SPEED := 2.0
const SPROUT_UNTIL := 0.34
const GIFT_SEEDS := 3

# Lets tests move time forward
static var time_offset := 0.0


static func now() -> float:
	return Time.get_unix_time_from_system() + time_offset


static func is_tilled(tile: Vector2i) -> bool:
	return not SaveManager.get_tile(tile).is_empty()


static func crop_at(tile: Vector2i) -> String:
	return SaveManager.get_tile(tile).get("crop", "")


static func can_till(tile: Vector2i) -> bool:
	var plot := Land.plot_of(tile)
	return Land.exists(plot) and Land.is_owned(plot) and not is_tilled(tile)


static func till(tile: Vector2i) -> bool:
	if not can_till(tile):
		return false
	SaveManager.set_tile(tile, {"crop": ""})
	Quests.record("till")
	SaveManager.save_game()
	return true


static func restore_grass(tile: Vector2i) -> bool:
	if not is_tilled(tile) or crop_at(tile):
		return false
	SaveManager.data["tiles"].erase(SaveManager.tile_key(tile))
	SaveManager.save_game()
	return true


static func can_plant(tile: Vector2i, id: String) -> bool:
	return is_tilled(tile) and not crop_at(tile) and seeds_of(id) > 0


static func plant(tile: Vector2i, id: String) -> bool:
	if not can_plant(tile, id):
		return false
	SaveManager.add_item(Crops.seed_item(id), -1)
	var start := now()
	SaveManager.set_tile(tile, {"crop": id, "planted_at": start, "ready_at": start + Crops.ALL[id]["seconds"], "watered": false})
	Quests.record("plant")
	SaveManager.save_game()
	return true


static func can_water(tile: Vector2i) -> bool:
	return crop_at(tile) != "" and not is_watered(tile) and not is_ripe(tile)


static func is_watered(tile: Vector2i) -> bool:
	return SaveManager.get_tile(tile).get("watered", false)


# Watering halves the time still to wait, once per crop
static func water(tile: Vector2i, by_hand := true) -> bool:
	if not can_water(tile):
		return false
	var data := SaveManager.get_tile(tile)
	data["ready_at"] = now() + seconds_left(tile) / WATER_SPEED
	data["watered"] = true
	if by_hand:
		Quests.record("water")
	SaveManager.save_game()
	return true


# Waters everything planted and returns the tiles it reached
static func rain() -> Array:
	var reached := []
	for key: String in SaveManager.data["tiles"]:
		var parts := key.split(",")
		var tile := Vector2i(int(parts[0]), int(parts[1]))
		if water(tile, false):
			reached.append(tile)
	return reached


static func seconds_left(tile: Vector2i) -> float:
	return maxf(SaveManager.get_tile(tile).get("ready_at", 0.0) - now(), 0.0)


static func is_ripe(tile: Vector2i) -> bool:
	return crop_at(tile) != "" and seconds_left(tile) <= 0.0


static func stage(tile: Vector2i) -> String:
	var id := crop_at(tile)
	if not id:
		return ""
	if is_ripe(tile):
		return "ripe"
	var data := SaveManager.get_tile(tile)
	var grown: float = (now() - data["planted_at"]) / (data["ready_at"] - data["planted_at"])
	return "sprout" if grown < SPROUT_UNTIL else "growing"


static func yield_of(tile: Vector2i) -> int:
	var id := crop_at(tile)
	if not id:
		return 0
	return 2 if Crops.ALL[id].get("thirsty", false) and is_watered(tile) else 1


# Returns the harvested crop, or an empty string if nothing was ready
static func harvest(tile: Vector2i) -> String:
	var id := crop_at(tile)
	if not is_ripe(tile) or Ranch.room_for(id) <= 0:
		return ""
	var amount := mini(yield_of(tile), Ranch.room_for(id))
	SaveManager.add_item(id, amount)
	Quests.record("harvest", amount, id)
	SaveManager.set_tile(tile, {"crop": ""})
	SaveManager.save_game()
	return id


static func seeds_of(id: String) -> int:
	return int(SaveManager.data["inventory"].get(Crops.seed_item(id), 0))


static func produce_of(id: String) -> int:
	return int(SaveManager.data["inventory"].get(id, 0))


static func buy_seeds(id: String, count: int) -> bool:
	if Progress.level() < Crops.ALL[id]["level"]:
		return false
	if not SaveManager.pay({"coins": Crops.ALL[id]["seed"] * count}):
		return false
	SaveManager.add_item(Crops.seed_item(id), count)
	SaveManager.save_game()
	return true


# Sells up to count, or everything held, and returns the coins earned
static func sell(id: String, count := -1) -> int:
	var sold := produce_of(id) if count < 0 else mini(count, produce_of(id))
	var earned: int = sold * Defs.price(id)
	Quests.record("sell", sold, id)
	SaveManager.add_item(id, -sold)
	SaveManager.add_coins(earned)
	SaveManager.save_game()
	return earned


# Free wheat seeds when there is no way left to earn anything
static func rescue() -> bool:
	var stuck: bool = int(SaveManager.data["coins"]) < Crops.ALL["wheat"]["seed"] \
		and Crops.ALL.keys().all(func(id: String) -> bool: return seeds_of(id) == 0) \
		and Ranch.storage_used() == 0 \
		and SaveManager.data["tiles"].values().all(func(data: Dictionary) -> bool: return data.get("crop", "") == "")
	if stuck:
		SaveManager.add_item(Crops.seed_item("wheat"), GIFT_SEEDS)
		SaveManager.save_game()
	return stuck

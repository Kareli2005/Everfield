class_name Ranch

# State of the player's buildings; positions are kept by the layout under "b:<uid>"
const MAX_LEVEL := 3
const ANIMALS_PER_LEVEL := 2
const BASE_STORAGE := 100
const STORAGE_PER_LEVEL := 100
const SPEED_PER_LEVEL := 0.2
const MOOD_START := 50.0
const FEED_MOOD := 10.0
const PET_MOOD := 15.0
const PET_SECONDS := 600.0
const MOOD_LOSS_PER_HOUR := 3.0
# A happy animal gives twice as much
const HAPPY := 80.0


static func all() -> Dictionary:
	return SaveManager.data["buildings"]


static func state(uid: String) -> Dictionary:
	return all().get(uid, {})


static func info(uid: String) -> Dictionary:
	return Defs.BUILDINGS[state(uid)["type"]]


static func level_of(uid: String) -> int:
	return int(state(uid).get("level", 1))


static func can_build(type: String) -> bool:
	var item: Dictionary = Defs.BUILDINGS[type]
	return Progress.level() >= item["level"] and SaveManager.can_afford({"coins": item["cost"]})


# Returns the new building's id, or an empty string if it cannot be bought
static func build(type: String) -> String:
	if not can_build(type) or not SaveManager.pay({"coins": Defs.BUILDINGS[type]["cost"]}):
		return ""
	var uid := str(int(SaveManager.data["next_uid"]))
	SaveManager.data["next_uid"] = int(uid) + 1
	all()[uid] = {"type": type, "level": 1, "animals": [], "ready_at": 0.0}
	Quests.record("build", 1, type)
	SaveManager.save_game()
	return uid


# Half of what was paid for the building and its animals comes back
static func refund_of(uid: String) -> int:
	var item := info(uid)
	var paid: int = item["cost"] * level_of(uid) * (level_of(uid) + 1) / 2
	if item["kind"] == "home":
		paid += Defs.ANIMALS[item["animal"]]["cost"] * state(uid)["animals"].size()
	return paid / 2


static func remove(uid: String) -> void:
	if not all().has(uid):
		return
	SaveManager.add_coins(refund_of(uid))
	all().erase(uid)
	SaveManager.data["layout"].erase("b:" + uid)
	SaveManager.save_game()


static func upgrade_cost(uid: String) -> int:
	return info(uid)["cost"] * (level_of(uid) + 1)


static func can_upgrade(uid: String) -> bool:
	return info(uid)["kind"] != "decor" and level_of(uid) < MAX_LEVEL


static func upgrade(uid: String) -> bool:
	if not can_upgrade(uid) or not SaveManager.pay({"coins": upgrade_cost(uid)}):
		return false
	state(uid)["level"] = level_of(uid) + 1
	SaveManager.save_game()
	return true


static func room_for_animals(uid: String) -> int:
	return level_of(uid) * ANIMALS_PER_LEVEL - state(uid)["animals"].size()


static func buy_animal(uid: String) -> bool:
	var kind: String = info(uid)["animal"]
	if room_for_animals(uid) <= 0 or not SaveManager.pay({"coins": Defs.ANIMALS[kind]["cost"]}):
		return false
	# A ready_at of zero means the animal is waiting to be fed
	state(uid)["animals"].append({"ready_at": 0.0, "mood": MOOD_START, "mood_at": Farm.now()})
	Quests.record("animal", 1, kind)
	SaveManager.save_game()
	return true


static func hungry(uid: String) -> int:
	return state(uid)["animals"].filter(func(animal: Dictionary) -> bool: return animal["ready_at"] <= 0.0).size()


static func waiting(uid: String) -> int:
	return state(uid)["animals"].filter(_is_done).size()


# Feeds as many hungry animals as the bag allows and returns how many
static func feed(uid: String) -> int:
	var kind: Dictionary = Defs.ANIMALS[info(uid)["animal"]]
	var fed := 0
	for animal: Dictionary in state(uid)["animals"]:
		if animal["ready_at"] <= 0.0 and SaveManager.pay(kind["feed"]):
			animal["ready_at"] = Farm.now() + kind["seconds"]
			_cheer(animal, FEED_MOOD)
			fed += 1
	if fed:
		SaveManager.save_game()
	return fed


static func collect(uid: String) -> int:
	var kind: Dictionary = Defs.ANIMALS[info(uid)["animal"]]
	var taken := 0
	for animal: Dictionary in state(uid)["animals"]:
		var room := room_for(kind["product"])
		if _is_done(animal) and room > 0:
			var amount := mini(2 if mood(animal) >= HAPPY else 1, room)
			animal["ready_at"] = 0.0
			SaveManager.add_item(kind["product"], amount)
			taken += amount
	if taken:
		Quests.record("collect", taken, kind["product"])
		SaveManager.save_game()
	return taken


# Mood slowly drifts down, so animals need looking after
static func mood(animal: Dictionary) -> float:
	var hours: float = (Farm.now() - animal.get("mood_at", Farm.now())) / 3600.0
	return clampf(animal.get("mood", MOOD_START) - hours * MOOD_LOSS_PER_HOUR, 0.0, 100.0)


static func average_mood(uid: String) -> int:
	var animals: Array = state(uid)["animals"]
	if animals.is_empty():
		return 0
	return roundi(animals.reduce(func(sum: float, animal: Dictionary) -> float: return sum + mood(animal), 0.0) / animals.size())


static func can_pet(animal: Dictionary) -> bool:
	return Farm.now() - animal.get("petted_at", 0.0) >= PET_SECONDS


static func pettable(uid: String) -> int:
	return state(uid)["animals"].filter(can_pet).size()


static func pet(uid: String) -> int:
	var petted := 0
	for animal: Dictionary in state(uid)["animals"]:
		if can_pet(animal):
			_cheer(animal, PET_MOOD)
			animal["petted_at"] = Farm.now()
			petted += 1
	if petted:
		SaveManager.save_game()
	return petted


static func job_seconds(uid: String) -> float:
	return info(uid)["seconds"] * (1.0 - SPEED_PER_LEVEL * (level_of(uid) - 1))


static func is_busy(uid: String) -> bool:
	return state(uid)["ready_at"] > 0.0


static func seconds_left(uid: String) -> float:
	return maxf(state(uid)["ready_at"] - Farm.now(), 0.0)


static func start_job(uid: String) -> bool:
	if is_busy(uid) or not SaveManager.pay(info(uid)["input"]):
		return false
	state(uid)["ready_at"] = Farm.now() + job_seconds(uid)
	SaveManager.save_game()
	return true


static func collect_job(uid: String) -> bool:
	if not is_busy(uid) or seconds_left(uid) > 0.0 or room_for(info(uid)["output"]) <= 0:
		return false
	state(uid)["ready_at"] = 0.0
	SaveManager.add_item(info(uid)["output"])
	Quests.record("make", 1, info(uid)["output"])
	SaveManager.save_game()
	return true


# Something to pick up, as an item id
static func ready_item(uid: String) -> String:
	var item := info(uid)
	if item["kind"] == "home" and waiting(uid) > 0:
		return Defs.ANIMALS[item["animal"]]["product"]
	if item["kind"] == "maker" and is_busy(uid) and seconds_left(uid) <= 0.0:
		return item["output"]
	return ""


static func storage_size() -> int:
	var size := BASE_STORAGE
	for uid: String in all():
		if info(uid)["kind"] == "storage":
			size += STORAGE_PER_LEVEL * level_of(uid)
	return size


# Seeds take no room
static func storage_used() -> int:
	var used := 0
	for id: String in Defs.items():
		used += Farm.produce_of(id)
	return used


static func storage_left() -> int:
	return maxi(storage_size() - storage_used(), 0)


# How many more of an item fit, by both total storage and its stack
static func room_for(id: String) -> int:
	return clampi(Defs.stack_limit(id) - Farm.produce_of(id), 0, storage_left())


static func _cheer(animal: Dictionary, amount: float) -> void:
	animal["mood"] = minf(mood(animal) + amount, 100.0)
	animal["mood_at"] = Farm.now()


static func _is_done(animal: Dictionary) -> bool:
	return animal["ready_at"] > 0.0 and Farm.now() >= animal["ready_at"]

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
# One gem skips this many seconds of waiting
const GEM_SECONDS := 300.0
const UPGRADABLE := ["home", "maker", "storage"]
# Bees bring more honey for each flower bed this close, up to the limit
const FLOWER_REACH := 2
const MAX_FLOWERS := 3
# Animals fed together finish one after another, so their goods turn up one at a time
const FEED_STAGGER := 0.15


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
	all()[uid] = {"type": type, "level": 1, "animals": [], "queue": [], "ready_at": 0.0}
	if Defs.BUILDINGS[type]["kind"] == "orchard":
		all()[uid]["ready_at"] = Farm.now() + Defs.BUILDINGS[type]["seconds"]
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
	return info(uid)["kind"] in UPGRADABLE and level_of(uid) < MAX_LEVEL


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
			animal["ready_at"] = Farm.now() + kind["seconds"] * (1.0 + FEED_STAGGER * fed)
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


# Jobs wait in a queue and run one after another; an upgrade adds a place in it
static func queue(uid: String) -> Array:
	return state(uid).get_or_add("queue", [])


static func queue_size(uid: String) -> int:
	return level_of(uid) + 1


static func job_seconds(uid: String, output := "") -> float:
	var job := Defs.recipe(state(uid)["type"], output if output else first_output(uid))
	return job["seconds"] * (1.0 - SPEED_PER_LEVEL * (level_of(uid) - 1))


static func first_output(uid: String) -> String:
	return Defs.recipes(state(uid)["type"])[0]["output"]


static func is_busy(uid: String) -> bool:
	return not queue(uid).is_empty()


# Time until the first job in the queue is done
static func seconds_left(uid: String) -> float:
	if info(uid)["kind"] == "orchard":
		return maxf(state(uid)["ready_at"] - Farm.now(), 0.0)
	return maxf(queue(uid)[0]["ready_at"] - Farm.now(), 0.0) if is_busy(uid) else 0.0


static func done_jobs(uid: String) -> int:
	return queue(uid).filter(func(job: Dictionary) -> bool: return job["ready_at"] <= Farm.now()).size()


static func can_start(uid: String, output: String) -> bool:
	var job := Defs.recipe(state(uid)["type"], output)
	return not job.is_empty() and queue(uid).size() < queue_size(uid) and SaveManager.can_afford(job["input"])


static func start_job(uid: String, output := "") -> bool:
	output = output if output else first_output(uid)
	if not can_start(uid, output):
		return false
	SaveManager.pay(Defs.recipe(state(uid)["type"], output)["input"])
	var start := Farm.now()
	if is_busy(uid):
		start = maxf(start, queue(uid)[-1]["ready_at"])
	queue(uid).append({"output": output, "ready_at": start + job_seconds(uid, output)})
	SaveManager.save_game()
	return true


# Takes every finished job that fits in the bag and returns what was made
static func collect_job(uid: String) -> Array:
	var made := []
	while is_busy(uid) and queue(uid)[0]["ready_at"] <= Farm.now() and room_for(queue(uid)[0]["output"]) > 0:
		var output: String = queue(uid).pop_front()["output"]
		SaveManager.add_item(output)
		Quests.record("make", 1, output)
		made.append(output)
	if made:
		SaveManager.save_game()
	return made


static func orchard_ready(uid: String) -> bool:
	return Farm.now() >= state(uid)["ready_at"]


# Picks the fruit of a tree and returns how many were picked
static func pick(uid: String) -> int:
	var item := info(uid)
	var room := room_for(item["fruit"])
	if not orchard_ready(uid) or room <= 0:
		return 0
	var amount := mini(fruit_yield(uid), room)
	SaveManager.add_item(item["fruit"], amount)
	state(uid)["ready_at"] = Farm.now() + item["seconds"]
	Quests.record("pick", amount, item["fruit"])
	SaveManager.save_game()
	return amount


static func fruit_yield(uid: String) -> int:
	return info(uid)["yield"] + (flowers_near(uid) if info(uid).get("flowers", false) else 0)


static func flowers_near(uid: String) -> int:
	var found := 0
	for other: String in all():
		if state(other)["type"] == "flowerbed" and SaveManager.data["layout"].has("b:" + other):
			var gap := (tile_of(other) - tile_of(uid)).abs()
			if maxi(gap.x, gap.y) <= FLOWER_REACH:
				found += 1
	return mini(found, MAX_FLOWERS)


# How long until something here can be picked up, or zero when there is nothing to wait for
static func wait_left(uid: String) -> float:
	match info(uid)["kind"]:
		"home":
			var longest := 0.0
			for animal: Dictionary in state(uid)["animals"]:
				if animal["ready_at"] > 0.0:
					longest = maxf(longest, animal["ready_at"] - Farm.now())
			return longest
		"maker", "orchard":
			return seconds_left(uid)
	return 0.0


static func finish_cost(seconds: float) -> int:
	return maxi(ceili(seconds / GEM_SECONDS), 1)


# Pays gems to end the wait at once
static func finish(uid: String) -> bool:
	var left := wait_left(uid)
	if left <= 0.0 or not SaveManager.pay({"gems": finish_cost(left)}):
		return false
	match info(uid)["kind"]:
		"home":
			for animal: Dictionary in state(uid)["animals"]:
				if animal["ready_at"] > Farm.now():
					animal["ready_at"] = Farm.now()
		"maker":
			for job: Dictionary in queue(uid):
				job["ready_at"] -= left
		"orchard":
			state(uid)["ready_at"] = Farm.now()
	SaveManager.save_game()
	return true


# Something to pick up, as an item id
# How many lots of goods are waiting to be collected here
static func ready_count(uid: String) -> int:
	match info(uid)["kind"]:
		"home":
			return waiting(uid)
		"maker":
			return done_jobs(uid)
		"orchard":
			return fruit_yield(uid) if orchard_ready(uid) else 0
	return 0


static func ready_item(uid: String) -> String:
	var item := info(uid)
	if item["kind"] == "home" and waiting(uid) > 0:
		return Defs.ANIMALS[item["animal"]]["product"]
	if item["kind"] == "maker" and is_busy(uid) and seconds_left(uid) <= 0.0:
		return queue(uid)[0]["output"]
	if item["kind"] == "orchard" and orchard_ready(uid):
		return item["fruit"]
	return ""


# Where a building stands, from the saved layout
static func tile_of(uid: String) -> Vector2i:
	var spot: Dictionary = SaveManager.data["layout"].get("b:" + uid, {})
	return Vector2i(int(spot.get("x", 0)), int(spot.get("y", 0)))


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

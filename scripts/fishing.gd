class_name Fishing

# Each cast uses one bait; better fish bite as the player levels up
const BAIT := "bait"
const BAIT_COST := 8
const BITE_AFTER := Vector2(1.5, 4.0)
const REEL_SECONDS := 1.1
const XP := 2
const FISH := {
	"sardine": {"level": 1, "weight": 60},
	"bass": {"level": 3, "weight": 30},
	"salmon": {"level": 6, "weight": 14},
	"goldfish": {"level": 1, "weight": 3},
}

static var rng := RandomNumberGenerator.new()


static func bait() -> int:
	return int(SaveManager.data["inventory"].get(BAIT, 0))


static func buy_bait(count: int) -> bool:
	if not SaveManager.pay({"coins": BAIT_COST * count}):
		return false
	SaveManager.add_item(BAIT, count)
	SaveManager.save_game()
	return true


static func cast() -> bool:
	if bait() <= 0:
		return false
	SaveManager.add_item(BAIT, -1)
	SaveManager.save_game()
	return true


static func bite_delay() -> float:
	return rng.randf_range(BITE_AFTER.x, BITE_AFTER.y)


# Picks a fish the player's level allows, weighted by how common it is
static func roll() -> String:
	var biting := FISH.keys().filter(func(id: String) -> bool: return Progress.level() >= FISH[id]["level"])
	var total := 0
	for id: String in biting:
		total += FISH[id]["weight"]
	var pick := rng.randi_range(1, total)
	for id: String in biting:
		pick -= FISH[id]["weight"]
		if pick <= 0:
			return id
	return biting[0]


# Lands a fish if there is room for it; returns the fish or an empty string
static func land(id: String) -> String:
	if Ranch.room_for(id) <= 0:
		return ""
	SaveManager.add_item(id)
	Quests.record("fish", 1, id)
	SaveManager.save_game()
	return id

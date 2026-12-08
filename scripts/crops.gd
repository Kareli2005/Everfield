class_name Crops

# seed and sell are coin prices; seconds is the growing time without water
# thirsty crops give one extra when watered
const ALL := {
	"wheat": {"name": "Wheat", "level": 1, "seed": 5, "sell": 10, "seconds": 30, "xp": 3},
	"carrot": {"name": "Carrot", "level": 1, "seed": 10, "sell": 22, "seconds": 90, "xp": 5},
	"potato": {"name": "Potato", "thirsty": true, "level": 2, "seed": 18, "sell": 42, "seconds": 180, "xp": 8},
	"tomato": {"name": "Tomato", "thirsty": true, "level": 3, "seed": 30, "sell": 75, "seconds": 360, "xp": 13},
	"corn": {"name": "Corn", "thirsty": true, "level": 4, "seed": 45, "sell": 118, "seconds": 600, "xp": 19},
	"pumpkin": {"name": "Pumpkin", "thirsty": true, "level": 5, "seed": 70, "sell": 195, "seconds": 900, "xp": 28},
}


static func seed_item(id: String) -> String:
	return "seed:" + id


static func unlocked_at(level: int) -> Array:
	return ALL.keys().filter(func(id: String) -> bool: return ALL[id]["level"] == level)

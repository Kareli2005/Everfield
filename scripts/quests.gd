class_name Quests

# Goals are done one at a time
const ALL := [
	{"title": "Till 4 tiles of soil", "event": "till", "count": 4, "coins": 30, "xp": 5},
	{"title": "Sow 4 seeds", "event": "plant", "count": 4, "coins": 30, "xp": 5},
	{"title": "Water 3 crops", "event": "water", "count": 3, "coins": 30, "xp": 5},
	{"title": "Harvest 6 wheat", "event": "harvest", "item": "wheat", "count": 6, "coins": 60, "xp": 10},
	{"title": "Sell 6 goods", "event": "sell", "count": 6, "coins": 60, "xp": 10},
	{"title": "Harvest 8 carrots", "event": "harvest", "item": "carrot", "count": 8, "coins": 120, "xp": 20},
	{"title": "Harvest 10 potatoes", "event": "harvest", "item": "potato", "count": 10, "coins": 200, "xp": 30},
	{"title": "Buy a plot of land", "event": "land", "count": 1, "coins": 250, "xp": 40},
	{"title": "Build a chicken coop", "event": "build", "item": "coop", "count": 1, "coins": 100, "xp": 25},
	{"title": "Own 2 chickens", "event": "animal", "item": "chicken", "count": 2, "coins": 100, "xp": 20},
	{"title": "Collect 6 eggs", "event": "collect", "item": "egg", "count": 6, "coins": 150, "xp": 30},
	{"title": "Build a mill", "event": "build", "item": "mill", "count": 1, "coins": 200, "xp": 30},
	{"title": "Mill 3 bags of flour", "event": "make", "item": "flour", "count": 3, "coins": 200, "xp": 35},
	{"title": "Harvest 12 tomatoes", "event": "harvest", "item": "tomato", "count": 12, "coins": 400, "xp": 60},
	{"title": "Build a bakery", "event": "build", "item": "bakery", "count": 1, "coins": 400, "xp": 60},
	{"title": "Bake 3 loaves", "event": "make", "item": "bread", "count": 3, "coins": 500, "xp": 80},
	{"title": "Harvest 12 corn", "event": "harvest", "item": "corn", "count": 12, "coins": 600, "xp": 80},
	{"title": "Harvest 10 pumpkins", "event": "harvest", "item": "pumpkin", "count": 10, "coins": 900, "xp": 120},
	{"title": "Fill 3 orders", "event": "order", "count": 3, "coins": 500, "xp": 70},
	{"title": "Catch 5 fish", "event": "fish", "count": 5, "coins": 300, "xp": 40},
	{"title": "Plant an apple tree", "event": "build", "item": "apple_tree", "count": 1, "coins": 300, "xp": 50},
	{"title": "Pick 6 apples", "event": "pick", "item": "apple", "count": 6, "coins": 400, "xp": 60},
	{"title": "Bake 2 pumpkin pies", "event": "make", "item": "pie", "count": 2, "coins": 900, "xp": 120},
	{"title": "Harvest 10 sunflowers", "event": "harvest", "item": "sunflower", "count": 10, "coins": 1000, "xp": 140},
	{"title": "Build a kitchen", "event": "build", "item": "kitchen", "count": 1, "coins": 800, "xp": 120},
	{"title": "Cook 3 bowls of soup", "event": "make", "item": "soup", "count": 3, "coins": 2000, "xp": 250},
]


static func current() -> Dictionary:
	var index := _index()
	return ALL[index] if index < ALL.size() else {}


static func progress() -> int:
	var quest := current()
	if quest.is_empty():
		return 0
	return mini(_done(quest), quest["count"])


static func is_complete() -> bool:
	return not current().is_empty() and progress() >= current()["count"]


# Every action is also tallied for the awards
static func record(event: String, amount := 1, item := "") -> void:
	var stats: Dictionary = SaveManager.data["stats"]
	stats[event] = int(stats.get(event, 0)) + amount
	var quest := current()
	if quest.is_empty() or quest["event"] != event or quest.get("item", item) != item:
		return
	SaveManager.data["quest"]["progress"] = int(SaveManager.data["quest"].get("progress", 0)) + amount


# Pays the coins and moves on; returns the finished goal, or nothing if it was not done
static func claim() -> Dictionary:
	if not is_complete():
		return {}
	var quest := current()
	SaveManager.add_coins(quest["coins"])
	SaveManager.data["quest"] = {"index": _index() + 1, "progress": 0}
	SaveManager.save_game()
	return quest


# Land, buildings and animals already owned count; everything else must be done while asked
static func _done(quest: Dictionary) -> int:
	match quest["event"]:
		"land":
			return SaveManager.data["plots"].size()
		"build":
			return Ranch.all().values().filter(func(b: Dictionary) -> bool: return b["type"] == quest["item"]).size()
		"animal":
			var owned := 0
			for uid: String in Ranch.all():
				if Ranch.info(uid).get("animal", "") == quest["item"]:
					owned += Ranch.state(uid)["animals"].size()
			return owned
	return int(SaveManager.data["quest"].get("progress", 0))


static func _index() -> int:
	return int(SaveManager.data["quest"].get("index", 0))

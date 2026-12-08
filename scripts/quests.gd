class_name Quests

# Goals are done one at a time, each asked for by a villager
const ALL := [
	{"title": "Till 4 tiles of soil", "who": "bren", "say": "Good ground starts with the hoe.", "event": "till", "count": 4, "coins": 30, "xp": 5},
	{"title": "Sow 4 seeds", "who": "bren", "say": "Soil is no use empty. Put something in it.", "event": "plant", "count": 4, "coins": 30, "xp": 5},
	{"title": "Water 3 crops", "who": "bren", "say": "A drink halves the wait.", "event": "water", "count": 3, "coins": 30, "xp": 5},
	{"title": "Harvest 6 wheat", "who": "bren", "say": "Bring in your first wheat.", "event": "harvest", "item": "wheat", "count": 6, "coins": 60, "xp": 10},
	{"title": "Sell 6 goods", "who": "mara", "say": "I buy whatever you grow. Try me.", "event": "sell", "count": 6, "coins": 60, "xp": 10},
	{"title": "Harvest 8 carrots", "who": "pip", "say": "Carrots! Please grow carrots!", "event": "harvest", "item": "carrot", "count": 8, "coins": 120, "xp": 20},
	{"title": "Harvest 10 potatoes", "who": "mara", "say": "The market is crying out for potatoes.", "event": "harvest", "item": "potato", "count": 10, "coins": 200, "xp": 30},
	{"title": "Buy a plot of land", "who": "mara", "say": "A bigger farm earns a bigger living.", "event": "land", "count": 1, "coins": 250, "xp": 40},
	{"title": "Build a chicken coop", "who": "pip", "say": "Can we have chickens? Build them a house!", "event": "build", "item": "coop", "count": 1, "coins": 100, "xp": 25},
	{"title": "Own 2 chickens", "who": "pip", "say": "One chicken would be lonely.", "event": "animal", "item": "chicken", "count": 2, "coins": 100, "xp": 20},
	{"title": "Collect 6 eggs", "who": "pip", "say": "Feed them and see what they leave you.", "event": "collect", "item": "egg", "count": 6, "coins": 150, "xp": 30},
	{"title": "Build a mill", "who": "bren", "say": "Flour is worth more than wheat.", "event": "build", "item": "mill", "count": 1, "coins": 200, "xp": 30},
	{"title": "Mill 3 bags of flour", "who": "bren", "say": "Let the sails earn their keep.", "event": "make", "item": "flour", "count": 3, "coins": 200, "xp": 35},
	{"title": "Harvest 12 tomatoes", "who": "mara", "say": "Red ones, plenty of them.", "event": "harvest", "item": "tomato", "count": 12, "coins": 400, "xp": 60},
	{"title": "Build a bakery", "who": "mara", "say": "This village needs bread.", "event": "build", "item": "bakery", "count": 1, "coins": 400, "xp": 60},
	{"title": "Bake 3 loaves", "who": "mara", "say": "Fresh bread, and I'll pay well.", "event": "make", "item": "bread", "count": 3, "coins": 500, "xp": 80},
	{"title": "Harvest 12 corn", "who": "bren", "say": "Tall corn is a fine sight.", "event": "harvest", "item": "corn", "count": 12, "coins": 600, "xp": 80},
	{"title": "Harvest 10 pumpkins", "who": "pip", "say": "The biggest pumpkins you can!", "event": "harvest", "item": "pumpkin", "count": 10, "coins": 900, "xp": 120},
	{"title": "Fill 3 orders", "who": "mara", "say": "Folk pin their wishes on the board by your house.", "event": "order", "count": 3, "coins": 500, "xp": 70},
	{"title": "Catch 5 fish", "who": "pip", "say": "Click the sea to fish. Bring bait!", "event": "fish", "count": 5, "coins": 300, "xp": 40},
	{"title": "Plant an apple tree", "who": "pip", "say": "Trees give fruit year after year!", "event": "build", "item": "apple_tree", "count": 1, "coins": 300, "xp": 50},
	{"title": "Pick 6 apples", "who": "pip", "say": "Shake the branches gently.", "event": "pick", "item": "apple", "count": 6, "coins": 400, "xp": 60},
	{"title": "Bake 2 pumpkin pies", "who": "bren", "say": "My late wife made the best pie. Try to beat it.", "event": "make", "item": "pie", "count": 2, "coins": 900, "xp": 120},
	{"title": "Harvest 10 sunflowers", "who": "mara", "say": "Sunflower oil sells for a fortune.", "event": "harvest", "item": "sunflower", "count": 10, "coins": 1000, "xp": 140},
	{"title": "Build a kitchen", "who": "mara", "say": "Juice, jam and soup. Everyone wants them.", "event": "build", "item": "kitchen", "count": 1, "coins": 800, "xp": 120},
	{"title": "Cook 3 bowls of soup", "who": "bren", "say": "Nothing warms old bones like tomato soup.", "event": "make", "item": "soup", "count": 3, "coins": 2000, "xp": 250},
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

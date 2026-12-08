class_name Market

# Each day one item the player can make sells for more
const HOT_BONUS := 1.5
const LEVEL := 3


# Crops the player can sow, and goods from buildings they own
static func known_items() -> Array:
	var known := Crops.ALL.keys().filter(func(id: String) -> bool: return Progress.level() >= Crops.ALL[id]["level"])
	for uid: String in Ranch.all():
		var type: String = Ranch.state(uid)["type"]
		var item: Dictionary = Defs.BUILDINGS[type]
		var made := []
		match item["kind"]:
			"home":
				made = [Defs.ANIMALS[item["animal"]]["product"]]
			"maker":
				made = Defs.recipes(type).map(func(job: Dictionary) -> String: return job["output"])
			"orchard":
				made = [item["fruit"]]
		for id: String in made:
			if not known.has(id):
				known.append(id)
	return known


static func hot_item() -> String:
	if Progress.level() < LEVEL:
		return ""
	var known := known_items()
	known.sort()
	return known[absi(hash(Rewards.today())) % known.size()]


static func price(id: String) -> int:
	return roundi(Defs.price(id) * HOT_BONUS) if id == hot_item() else Defs.price(id)

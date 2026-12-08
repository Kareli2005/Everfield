class_name Defs

# Goods that are not crops
const GOODS := {
	"egg": {"name": "Egg", "sell": 18, "about": "Laid by a fed chicken"},
	"milk": {"name": "Milk", "sell": 45, "about": "From a fed cow"},
	"wool": {"name": "Wool", "sell": 65, "about": "From a fed sheep"},
	"truffle": {"name": "Truffle", "sell": 110, "about": "Dug up by a fed pig"},
	"flour": {"name": "Flour", "sell": 45, "about": "Milled from wheat"},
	"cheese": {"name": "Cheese", "sell": 130, "about": "Made in the dairy"},
	"bread": {"name": "Bread", "sell": 140, "about": "Baked from flour and eggs"},
	"cloth": {"name": "Cloth", "sell": 190, "about": "Woven from wool"},
	"apple": {"name": "Apple", "sell": 30, "about": "Picked from an apple tree"},
	"cherry": {"name": "Cherry", "sell": 55, "about": "Picked from a cherry tree"},
	"orange": {"name": "Orange", "sell": 80, "about": "Picked from an orange tree"},
	"sardine": {"name": "Sardine", "sell": 14, "about": "Caught in the sea"},
	"bass": {"name": "Sea bass", "sell": 40, "about": "Caught in the sea"},
	"salmon": {"name": "Salmon", "sell": 90, "about": "A prize catch"},
	"goldfish": {"name": "Golden fish", "sell": 300, "about": "Very rare and very valuable"},
	"stew": {"name": "Fish stew", "sell": 320, "about": "Cooked from sea bass and potatoes"},
	"honey": {"name": "Honey", "sell": 70, "about": "Flower beds near the hive bring more"},
	"cornmeal": {"name": "Cornmeal", "sell": 300, "about": "Ground from corn"},
	"oil": {"name": "Sunflower oil", "sell": 880, "about": "Pressed from sunflowers"},
	"butter": {"name": "Butter", "sell": 190, "about": "Churned from milk"},
	"pie": {"name": "Pumpkin pie", "sell": 380, "about": "Baked with pumpkin and eggs"},
	"cake": {"name": "Strawberry cake", "sell": 320, "about": "Baked with strawberries"},
	"sweater": {"name": "Sweater", "sell": 360, "about": "Knitted from cloth and wool"},
	"juice": {"name": "Apple juice", "sell": 150, "about": "Pressed from apples"},
	"jam": {"name": "Cherry jam", "sell": 250, "about": "Cooked from cherries"},
	"soup": {"name": "Tomato soup", "sell": 620, "about": "Cooked from tomatoes and cabbage"},
}

const CROP_STACK := 99
const GOODS_STACK := 50

const ANIMALS := {
	"chicken": {"name": "Chicken", "plural": "chickens", "cost": 80, "product": "egg", "feed": {"wheat": 1}, "seconds": 120, "xp": 4, "call": "cluck"},
	"cow": {"name": "Cow", "plural": "cows", "cost": 300, "product": "milk", "feed": {"wheat": 2}, "seconds": 300, "xp": 9, "call": "moo"},
	"sheep": {"name": "Sheep", "plural": "sheep", "cost": 450, "product": "wool", "feed": {"carrot": 2}, "seconds": 420, "xp": 12, "call": "baa"},
	"pig": {"name": "Pig", "plural": "pigs", "cost": 700, "product": "truffle", "feed": {"potato": 2}, "seconds": 600, "xp": 18, "call": "oink"},
}

# "home" keeps animals, "maker" turns goods into others, "storage" holds more,
# "orchard" grows fruit by itself, "sprinkler" waters the crops around it
const BUILDINGS := {
	"coop": {"name": "Chicken coop", "kind": "home", "animal": "chicken", "level": 2, "cost": 200},
	"mill": {"name": "Mill", "kind": "maker", "level": 2, "cost": 400, "recipes": [
		{"output": "flour", "input": {"wheat": 3}, "seconds": 60, "xp": 6},
		{"output": "cornmeal", "input": {"corn": 2}, "seconds": 240, "xp": 16},
		{"output": "oil", "input": {"sunflower": 3}, "seconds": 600, "xp": 30},
	]},
	"silo": {"name": "Silo", "kind": "storage", "level": 2, "cost": 300},
	"barn": {"name": "Cow barn", "kind": "home", "animal": "cow", "level": 3, "cost": 600},
	"dairy": {"name": "Dairy", "kind": "maker", "level": 3, "cost": 800, "recipes": [
		{"output": "cheese", "input": {"milk": 2}, "seconds": 180, "xp": 14},
		{"output": "butter", "input": {"milk": 3}, "seconds": 240, "xp": 16},
	]},
	"apple_tree": {"name": "Apple tree", "kind": "orchard", "art": "orchard_apple", "fruit": "apple", "yield": 3, "seconds": 600, "xp": 5, "level": 3, "cost": 300},
	"beehive": {"name": "Beehive", "kind": "orchard", "art": "beehive", "fruit": "honey", "yield": 2, "seconds": 720, "xp": 7, "level": 4, "cost": 450, "flowers": true},
	"fold": {"name": "Sheep fold", "kind": "home", "animal": "sheep", "level": 4, "cost": 900},
	"bakery": {"name": "Bakery", "kind": "maker", "level": 4, "cost": 1200, "recipes": [
		{"output": "bread", "input": {"flour": 1, "egg": 2}, "seconds": 240, "xp": 22},
		{"output": "cake", "input": {"strawberry": 2, "flour": 1, "milk": 1}, "seconds": 360, "xp": 26},
		{"output": "pie", "input": {"pumpkin": 1, "flour": 1, "egg": 1}, "seconds": 420, "xp": 30},
	]},
	"loom": {"name": "Weaving house", "kind": "maker", "level": 4, "cost": 1100, "recipes": [
		{"output": "cloth", "input": {"wool": 2}, "seconds": 300, "xp": 24},
		{"output": "sweater", "input": {"cloth": 1, "wool": 1}, "seconds": 480, "xp": 32},
	]},
	"sty": {"name": "Pig sty", "kind": "home", "animal": "pig", "level": 5, "cost": 1500},
	"cherry_tree": {"name": "Cherry tree", "kind": "orchard", "art": "orchard_cherry", "fruit": "cherry", "yield": 3, "seconds": 900, "xp": 8, "level": 5, "cost": 600},
	"kitchen": {"name": "Kitchen", "kind": "maker", "level": 6, "cost": 2000, "recipes": [
		{"output": "juice", "input": {"apple": 3}, "seconds": 180, "xp": 12},
		{"output": "jam", "input": {"cherry": 3}, "seconds": 300, "xp": 20},
		{"output": "stew", "input": {"bass": 2, "potato": 2}, "seconds": 360, "xp": 28},
		{"output": "soup", "input": {"tomato": 2, "cabbage": 1}, "seconds": 480, "xp": 36},
	]},
	"sprinkler": {"name": "Sprinkler", "kind": "sprinkler", "reach": 2, "level": 6, "cost": 600},
	"orange_tree": {"name": "Orange tree", "kind": "orchard", "art": "orchard_orange", "fruit": "orange", "yield": 3, "seconds": 1200, "xp": 11, "level": 7, "cost": 900},
	"fence": {"name": "Fence", "kind": "decor", "level": 1, "cost": 15},
	"rock": {"name": "Rock", "kind": "decor", "level": 1, "cost": 20},
	"flowerbed": {"name": "Flower bed", "kind": "decor", "level": 1, "cost": 25},
	"bench": {"name": "Bench", "kind": "decor", "level": 1, "cost": 60},
	"scarecrow": {"name": "Scarecrow", "kind": "decor", "level": 1, "cost": 80},
	"well": {"name": "Well", "kind": "decor", "level": 1, "cost": 150},
	"path": {"name": "Stone path", "kind": "decor", "level": 1, "cost": 10},
	"gate": {"name": "Gate", "kind": "decor", "level": 1, "cost": 30},
	"pond": {"name": "Pond", "kind": "decor", "size": 3, "art": "buildings", "level": 2, "cost": 250},
}
# Kinds that stand on one tile and are drawn with the props
const SMALL_KINDS := ["decor", "orchard", "sprinkler"]


static func items() -> Array:
	return Crops.ALL.keys() + GOODS.keys()


static func item_name(id: String) -> String:
	return Crops.ALL[id]["name"] if Crops.ALL.has(id) else GOODS[id]["name"]


static func price(id: String) -> int:
	return Crops.ALL[id]["sell"] if Crops.ALL.has(id) else GOODS[id]["sell"]


static func about(id: String) -> String:
	return "A crop from your fields" if Crops.ALL.has(id) else GOODS[id]["about"]


static func icon(id: String) -> Texture2D:
	if id == Farm.FERTILIZER:
		return load("res://assets/ui/icon_fertilizer.svg")
	if id == Fishing.BAIT:
		return load("res://assets/ui/item_bait.svg")
	return load("res://assets/ui/%s_%s.svg" % ["crop" if Crops.ALL.has(id) else "item", id])


static func stack_limit(id: String) -> int:
	return CROP_STACK if Crops.ALL.has(id) else GOODS_STACK


# Side of the square footprint in tiles
static func building_size(type: String) -> int:
	return BUILDINGS[type].get("size", 1 if BUILDINGS[type]["kind"] in SMALL_KINDS else 3)


static func building_art(type: String) -> String:
	var item: Dictionary = BUILDINGS[type]
	if item["kind"] == "orchard":
		return "res://assets/sprites/props/%s.png" % item["art"]
	var folder: String = item.get("art", "props" if item["kind"] in SMALL_KINDS else "buildings")
	return "res://assets/sprites/%s/%s.png" % [folder, type]


static func ripe_art(type: String) -> String:
	return "res://assets/sprites/props/%s_ripe.png" % BUILDINGS[type]["art"]


static func recipes(type: String) -> Array:
	return BUILDINGS[type].get("recipes", [])


static func recipe(type: String, output: String) -> Dictionary:
	for found: Dictionary in recipes(type):
		if found["output"] == output:
			return found
	return {}


# The building that makes or grows an item, or an empty string for crops
static func source_of(id: String) -> String:
	for type: String in BUILDINGS:
		var item: Dictionary = BUILDINGS[type]
		if item.get("fruit", "") == id or not recipe(type, id).is_empty():
			return type
		if item["kind"] == "home" and ANIMALS[item["animal"]]["product"] == id:
			return type
	return ""


static func list(cost: Dictionary) -> String:
	return ", ".join(cost.keys().map(func(id: String) -> String: return "%d %s" % [cost[id], item_name(id).to_lower()]))

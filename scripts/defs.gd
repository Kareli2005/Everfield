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
}

const CROP_STACK := 99
const GOODS_STACK := 50

const ANIMALS := {
	"chicken": {"name": "Chicken", "plural": "chickens", "cost": 80, "product": "egg", "feed": {"wheat": 1}, "seconds": 120, "xp": 4, "call": "cluck"},
	"cow": {"name": "Cow", "plural": "cows", "cost": 300, "product": "milk", "feed": {"wheat": 2}, "seconds": 300, "xp": 9, "call": "moo"},
	"sheep": {"name": "Sheep", "plural": "sheep", "cost": 450, "product": "wool", "feed": {"carrot": 2}, "seconds": 420, "xp": 12, "call": "baa"},
	"pig": {"name": "Pig", "plural": "pigs", "cost": 700, "product": "truffle", "feed": {"potato": 2}, "seconds": 600, "xp": 18, "call": "oink"},
}

# "home" keeps animals, "maker" turns goods into others, "storage" holds more
const BUILDINGS := {
	"coop": {"name": "Chicken coop", "kind": "home", "animal": "chicken", "level": 2, "cost": 200},
	"mill": {"name": "Mill", "kind": "maker", "output": "flour", "input": {"wheat": 3}, "seconds": 60, "xp": 6, "level": 2, "cost": 400},
	"silo": {"name": "Silo", "kind": "storage", "level": 2, "cost": 300},
	"barn": {"name": "Cow barn", "kind": "home", "animal": "cow", "level": 3, "cost": 600},
	"dairy": {"name": "Dairy", "kind": "maker", "output": "cheese", "input": {"milk": 2}, "seconds": 180, "xp": 14, "level": 3, "cost": 800},
	"fold": {"name": "Sheep fold", "kind": "home", "animal": "sheep", "level": 4, "cost": 900},
	"bakery": {"name": "Bakery", "kind": "maker", "output": "bread", "input": {"flour": 1, "egg": 2}, "seconds": 240, "xp": 22, "level": 4, "cost": 1200},
	"loom": {"name": "Weaving house", "kind": "maker", "output": "cloth", "input": {"wool": 2}, "seconds": 300, "xp": 24, "level": 4, "cost": 1100},
	"sty": {"name": "Pig sty", "kind": "home", "animal": "pig", "level": 5, "cost": 1500},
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


static func items() -> Array:
	return Crops.ALL.keys() + GOODS.keys()


static func item_name(id: String) -> String:
	return Crops.ALL[id]["name"] if Crops.ALL.has(id) else GOODS[id]["name"]


static func price(id: String) -> int:
	return Crops.ALL[id]["sell"] if Crops.ALL.has(id) else GOODS[id]["sell"]


static func about(id: String) -> String:
	return "A crop from your fields" if Crops.ALL.has(id) else GOODS[id]["about"]


static func icon(id: String) -> Texture2D:
	return load("res://assets/ui/%s_%s.svg" % ["crop" if Crops.ALL.has(id) else "item", id])


static func stack_limit(id: String) -> int:
	return CROP_STACK if Crops.ALL.has(id) else GOODS_STACK


# Side of the square footprint in tiles
static func building_size(type: String) -> int:
	return BUILDINGS[type].get("size", 1 if BUILDINGS[type]["kind"] == "decor" else 3)


static func building_art(type: String) -> String:
	var folder: String = BUILDINGS[type].get("art", "props" if BUILDINGS[type]["kind"] == "decor" else "buildings")
	return "res://assets/sprites/%s/%s.png" % [folder, type]


static func list(cost: Dictionary) -> String:
	return ", ".join(cost.keys().map(func(id: String) -> String: return "%d %s" % [cost[id], item_name(id).to_lower()]))

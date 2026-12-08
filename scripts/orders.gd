class_name Orders

# Requests pinned to the board; each pays more than selling the same goods
const SLOTS := 3
const SKIP_SECONDS := 90.0
const MARKUP := 1.5
const XP_PER_COINS := 12
const GEM_CHANCE := 0.12
const MAX_COUNT := 8
const BUYERS := ["bren", "mara", "pip"]

static var rng := RandomNumberGenerator.new()


static func all() -> Array:
	var orders: Array = SaveManager.data["orders"]
	while orders.size() < SLOTS:
		orders.append(make())
	for i in orders.size():
		if orders[i]["items"].is_empty() and Farm.now() >= orders[i].get("at", 0.0):
			orders[i] = make()
	return orders


static func get_order(index: int) -> Dictionary:
	return all()[index]


static func is_waiting(index: int) -> bool:
	return get_order(index)["items"].is_empty()


static func seconds_until(index: int) -> float:
	return maxf(get_order(index).get("at", 0.0) - Farm.now(), 0.0)


# A new order for goods the player can already get, sized to their level
static func make() -> Dictionary:
	var known := Market.known_items()
	var kinds := mini(1 + Progress.level() / 3, 3)
	var wanted := {}
	var worth := 0
	for i in kinds:
		var id: String = known[rng.randi() % known.size()]
		if wanted.has(id):
			continue
		var budget := rng.randi_range(40, 90) + Progress.level() * 25
		var count := clampi(roundi(float(budget) / Defs.price(id)), 1, MAX_COUNT)
		wanted[id] = count
		worth += Defs.price(id) * count
	return {
		"items": wanted,
		"who": BUYERS[rng.randi() % BUYERS.size()],
		"coins": roundi(worth * MARKUP),
		"xp": maxi(worth / XP_PER_COINS, 2),
		"gems": 1 if rng.randf() < GEM_CHANCE else 0,
	}


static func can_deliver(index: int) -> bool:
	return not is_waiting(index) and SaveManager.can_afford(get_order(index)["items"])


# Hands over the goods and returns the order that was filled
static func deliver(index: int) -> Dictionary:
	if not can_deliver(index):
		return {}
	var order := get_order(index)
	SaveManager.pay(order["items"])
	SaveManager.add_coins(int(order["coins"]))
	SaveManager.data["gems"] = int(SaveManager.data["gems"]) + int(order["gems"])
	SaveManager.data["orders"][index] = make()
	Quests.record("order")
	SaveManager.save_game()
	return order


static func skip(index: int) -> void:
	if is_waiting(index):
		return
	SaveManager.data["orders"][index] = {"items": {}, "at": Farm.now() + SKIP_SECONDS}
	SaveManager.save_game()

class_name Progress

const FIRST_LEVEL_XP := 20
const XP_GROWTH := 30


static func xp_for_next(level: int) -> int:
	return FIRST_LEVEL_XP + (level - 1) * XP_GROWTH


static func level() -> int:
	return _split()[0]


static func xp_into_level() -> int:
	return _split()[1]


# Returns the number of levels gained
static func gain(amount: int) -> int:
	var before := level()
	SaveManager.data["xp"] = int(SaveManager.data["xp"]) + amount
	return level() - before


static func _split() -> Array:
	var current := 1
	var left := int(SaveManager.data["xp"])
	while left >= xp_for_next(current):
		left -= xp_for_next(current)
		current += 1
	return [current, left]

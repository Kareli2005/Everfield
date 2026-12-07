class_name Land

const PLOT_SIZE := 11
const PLOT_RADIUS := 3
const HOME := Vector2i.ZERO
const PRICE_PER_STEP := 500
const NEIGHBOURS: Array[Vector2i] = [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]


static func first_tile() -> int:
	return -PLOT_RADIUS * PLOT_SIZE - PLOT_SIZE / 2


static func last_tile() -> int:
	return -first_tile()


# Plots are centred on multiples of PLOT_SIZE, so the home plot surrounds tile (0, 0)
static func plot_of(tile: Vector2i) -> Vector2i:
	return Vector2i(((Vector2(tile) + Vector2.ONE * (PLOT_SIZE / 2)) / PLOT_SIZE).floor())


static func tiles_of(plot: Vector2i) -> Rect2i:
	return Rect2i(plot * PLOT_SIZE - Vector2i.ONE * (PLOT_SIZE / 2), Vector2i.ONE * PLOT_SIZE)


static func exists(plot: Vector2i) -> bool:
	return maxi(absi(plot.x), absi(plot.y)) <= PLOT_RADIUS


static func is_owned(plot: Vector2i) -> bool:
	return plot == HOME or SaveManager.data["plots"].has(SaveManager.tile_key(plot))


static func is_reachable(plot: Vector2i) -> bool:
	return NEIGHBOURS.any(func(step: Vector2i) -> bool: return exists(plot + step) and is_owned(plot + step))


# Keys other than "coins" are inventory items
static func cost_of(plot: Vector2i) -> Dictionary:
	return {"coins": PRICE_PER_STEP * (absi(plot.x) + absi(plot.y))}


static func buy(plot: Vector2i) -> bool:
	if not exists(plot) or is_owned(plot) or not is_reachable(plot):
		return false
	if not SaveManager.pay(cost_of(plot)):
		return false
	SaveManager.data["plots"].append(SaveManager.tile_key(plot))
	SaveManager.save_game()
	return true

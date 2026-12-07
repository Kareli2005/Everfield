extends Node

signal save_loaded(data: Dictionary)

const SAVE_PATH := "user://savegame.json"
const TEMP_PATH := "user://savegame.json.tmp"
const SAVE_VERSION := 1
const STARTING_COINS := 500
const STARTING_SEEDS := {"seed:wheat": 6}

var data := _new_data()


func _ready() -> void:
	load_game()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_WM_CLOSE_REQUEST:
		save_game()


func save_game() -> bool:
	data["version"] = SAVE_VERSION
	data["updated_at"] = int(Time.get_unix_time_from_system())

	# Write to a temp file first so a crash mid-write never corrupts the save
	var file := FileAccess.open(TEMP_PATH, FileAccess.WRITE)
	if file == null:
		push_error("SaveManager: cannot write %s (error %d)" % [TEMP_PATH, FileAccess.get_open_error()])
		return false
	file.store_string(JSON.stringify(data))
	file.close()
	return DirAccess.rename_absolute(TEMP_PATH, SAVE_PATH) == OK


func load_game() -> void:
	data = _new_data()
	if FileAccess.file_exists(SAVE_PATH):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
		if parsed is Dictionary:
			data.merge(parsed, true)
			data["coins"] = int(data["coins"])
		else:
			push_warning("SaveManager: invalid save file, starting fresh")
	save_loaded.emit(data)


func has_save() -> bool:
	return FileAccess.file_exists(SAVE_PATH)


func new_game() -> void:
	data = _new_data()
	save_game()


func add_coins(amount: int) -> void:
	data["coins"] += amount


func can_afford(cost: Dictionary) -> bool:
	return cost.keys().all(func(item: String) -> bool: return _amount_of(item) >= cost[item])


func pay(cost: Dictionary) -> bool:
	if not can_afford(cost):
		return false
	for item in cost:
		if item == "coins":
			add_coins(-cost[item])
		else:
			add_item(item, -cost[item])
	return true


func _amount_of(item: String) -> int:
	return int(data["coins"]) if item == "coins" else int(data["inventory"].get(item, 0))


func add_item(item_id: String, amount: int = 1) -> void:
	data["inventory"][item_id] = int(data["inventory"].get(item_id, 0)) + amount


func set_tile(tile: Vector2i, tile_data: Dictionary) -> void:
	data["tiles"][tile_key(tile)] = tile_data


func get_tile(tile: Vector2i) -> Dictionary:
	return data["tiles"].get(tile_key(tile), {})


static func tile_key(tile: Vector2i) -> String:
	return "%d,%d" % [tile.x, tile.y]


static func _new_data() -> Dictionary:
	return {
		"version": SAVE_VERSION,
		"updated_at": 0,
		"coins": STARTING_COINS,
		"inventory": STARTING_SEEDS.duplicate(),
		"xp": 0,
		"tiles": {},
		"plots": [],
		"layout": {},
	}

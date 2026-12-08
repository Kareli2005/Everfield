extends Node

signal save_loaded(data: Dictionary)

const SAVE_PATH := "user://savegame.json"
const TEMP_PATH := "user://savegame.json.tmp"
const SAVE_VERSION := 3
const BACKUP_PATH := "user://savegame.v%d.bak"
const STARTING_COINS := 500
const CURRENCIES := ["coins", "gems"]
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
			var version := int(parsed.get("version", 1))
			if version < SAVE_VERSION:
				# Versions 2 and 3 mostly added keys, which the defaults fill in; keep the old file regardless
				DirAccess.copy_absolute(SAVE_PATH, BACKUP_PATH % version)
			data.merge(parsed, true)
			data["coins"] = int(data["coins"])
			data["gems"] = int(data["gems"])
			if version < 3:
				_queue_old_jobs()
			_drop_people()
		else:
			push_warning("SaveManager: invalid save file, starting fresh")
	save_loaded.emit(data)


# People were taken off the farm; their old spots are dropped from the layout
func _drop_people() -> void:
	for key: String in data["layout"].keys():
		if key.begins_with("npc:"):
			data["layout"].erase(key)


# Version 2 makers ran one job, timed by the building's ready_at
func _queue_old_jobs() -> void:
	for building: Dictionary in data["buildings"].values():
		var recipes := Defs.recipes(building["type"])
		if not recipes.is_empty() and building.get("ready_at", 0.0) > 0.0:
			building["queue"] = [{"output": recipes[0]["output"], "ready_at": building["ready_at"]}]
			building["ready_at"] = 0.0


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
		if item in CURRENCIES:
			data[item] = int(data[item]) - cost[item]
		else:
			add_item(item, -cost[item])
	return true


func _amount_of(item: String) -> int:
	return int(data[item]) if item in CURRENCIES else int(data["inventory"].get(item, 0))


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
		"gems": 0,
		"inventory": STARTING_SEEDS.duplicate(),
		"xp": 0,
		"tiles": {},
		"plots": [],
		"layout": {},
		"quest": {},
		"buildings": {},
		"next_uid": 1,
		"stats": {},
		"awards": [],
		"daily": {},
		"orders": [],
		"dog_petted_at": 0.0,
	}

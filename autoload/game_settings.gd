extends Node

const PATH := "user://settings.cfg"
const MIN_CAMERA_SPEED := 0.5
const MAX_CAMERA_SPEED := 2.0

var master_volume := 1.0:
	set(value):
		master_volume = clampf(value, 0.0, 1.0)
		_apply_volume()

var music_volume := 0.7:
	set(value):
		music_volume = clampf(value, 0.0, 1.0)
		_apply_bus("Music", music_volume)

var effects_volume := 1.0:
	set(value):
		effects_volume = clampf(value, 0.0, 1.0)
		_apply_bus("Effects", effects_volume)

var fullscreen := false:
	set(value):
		fullscreen = value
		_apply_fullscreen()

var vsync := true:
	set(value):
		vsync = value
		_apply_vsync()

var camera_speed := 1.0:
	set(value):
		camera_speed = clampf(value, MIN_CAMERA_SPEED, MAX_CAMERA_SPEED)


func _ready() -> void:
	for bus: String in ["Music", "Effects"]:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, bus)
	var config := ConfigFile.new()
	if config.load(PATH) == OK:
		master_volume = config.get_value("audio", "master_volume", master_volume)
		music_volume = config.get_value("audio", "music_volume", music_volume)
		effects_volume = config.get_value("audio", "effects_volume", effects_volume)
		fullscreen = config.get_value("display", "fullscreen", fullscreen)
		vsync = config.get_value("display", "vsync", vsync)
		camera_speed = config.get_value("controls", "camera_speed", camera_speed)
	_apply_volume()
	_apply_bus("Music", music_volume)
	_apply_bus("Effects", effects_volume)
	_apply_fullscreen()
	_apply_vsync()


func reset() -> void:
	master_volume = 1.0
	music_volume = 0.7
	effects_volume = 1.0
	fullscreen = false
	vsync = true
	camera_speed = 1.0


func save() -> void:
	var config := ConfigFile.new()
	config.set_value("audio", "master_volume", master_volume)
	config.set_value("audio", "music_volume", music_volume)
	config.set_value("audio", "effects_volume", effects_volume)
	config.set_value("display", "fullscreen", fullscreen)
	config.set_value("display", "vsync", vsync)
	config.set_value("controls", "camera_speed", camera_speed)
	config.save(PATH)


func _apply_volume() -> void:
	AudioServer.set_bus_mute(0, master_volume <= 0.0)
	if master_volume > 0.0:
		AudioServer.set_bus_volume_db(0, linear_to_db(master_volume))


func _apply_bus(bus: String, volume: float) -> void:
	var index := AudioServer.get_bus_index(bus)
	if index < 0:
		return
	AudioServer.set_bus_mute(index, volume <= 0.0)
	if volume > 0.0:
		AudioServer.set_bus_volume_db(index, linear_to_db(volume))


func _apply_fullscreen() -> void:
	var mode := DisplayServer.WINDOW_MODE_FULLSCREEN if fullscreen else DisplayServer.WINDOW_MODE_WINDOWED
	DisplayServer.window_set_mode(mode)


func _apply_vsync() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if vsync else DisplayServer.VSYNC_DISABLED)

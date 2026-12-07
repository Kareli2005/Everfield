extends Node

const PATH := "user://settings.cfg"
const MIN_CAMERA_SPEED := 0.5
const MAX_CAMERA_SPEED := 2.0

var master_volume := 1.0:
	set(value):
		master_volume = clampf(value, 0.0, 1.0)
		_apply_volume()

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
	var config := ConfigFile.new()
	if config.load(PATH) == OK:
		master_volume = config.get_value("audio", "master_volume", master_volume)
		fullscreen = config.get_value("display", "fullscreen", fullscreen)
		vsync = config.get_value("display", "vsync", vsync)
		camera_speed = config.get_value("controls", "camera_speed", camera_speed)
	_apply_volume()
	_apply_fullscreen()
	_apply_vsync()


func reset() -> void:
	master_volume = 1.0
	fullscreen = false
	vsync = true
	camera_speed = 1.0


func save() -> void:
	var config := ConfigFile.new()
	config.set_value("audio", "master_volume", master_volume)
	config.set_value("display", "fullscreen", fullscreen)
	config.set_value("display", "vsync", vsync)
	config.set_value("controls", "camera_speed", camera_speed)
	config.save(PATH)


func _apply_volume() -> void:
	AudioServer.set_bus_mute(0, master_volume <= 0.0)
	if master_volume > 0.0:
		AudioServer.set_bus_volume_db(0, linear_to_db(master_volume))


func _apply_fullscreen() -> void:
	var mode := DisplayServer.WINDOW_MODE_FULLSCREEN if fullscreen else DisplayServer.WINDOW_MODE_WINDOWED
	DisplayServer.window_set_mode(mode)


func _apply_vsync() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if vsync else DisplayServer.VSYNC_DISABLED)

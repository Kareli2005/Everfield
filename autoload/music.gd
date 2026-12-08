extends Node

const PATH := "res://assets/sounds/music_%s.wav"
const FADE_SECONDS := 2.0
const CHECK_SECONDS := 3.0

var track := ""
var _player := AudioStreamPlayer.new()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_player.bus = "Music"
	add_child(_player)
	var timer := Timer.new()
	timer.wait_time = CHECK_SECONDS
	timer.autostart = true
	timer.timeout.connect(update)
	add_child(timer)
	update()


# Calm by day, quieter after dusk
func update() -> void:
	var wanted := "evening" if DayCycle.is_night() else "day"
	if wanted == track:
		return
	var changing := track != ""
	track = wanted
	if not changing:
		_start()
		return
	var tween := create_tween()
	tween.tween_property(_player, "volume_db", -40.0, FADE_SECONDS)
	tween.tween_callback(_start)
	tween.tween_property(_player, "volume_db", 0.0, FADE_SECONDS)


func _start() -> void:
	var stream: AudioStreamWAV = load(PATH % track)
	stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
	stream.loop_end = roundi(stream.get_length() * stream.mix_rate)
	_player.stream = stream
	_player.play()

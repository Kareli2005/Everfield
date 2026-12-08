extends Node

signal played(sound: String)

const PATH := "res://assets/sounds/%s.wav"
const NAMES := ["click", "till", "plant", "water", "harvest", "coins", "buy",
	"level_up", "land", "pick_up", "put_down", "rotate", "error",
	"open", "close", "quest", "cluck", "moo", "baa", "oink"]
const VOICES := 8

var _streams := {}
var _players: Array[AudioStreamPlayer] = []
var _next := 0
var _last_frame := -1


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for sound: String in NAMES:
		_streams[sound] = load(PATH % sound)
	for i in VOICES:
		var player := AudioStreamPlayer.new()
		player.bus = "Effects"
		add_child(player)
		_players.append(player)
	get_tree().node_added.connect(_wire_button)


func play(sound: String) -> void:
	var player := _players[_next]
	_next = (_next + 1) % VOICES
	player.stream = _streams[sound]
	player.play()
	_last_frame = Engine.get_process_frames()
	played.emit(sound)


func _wire_button(node: Node) -> void:
	if node is BaseButton:
		node.pressed.connect(func() -> void: _click.call_deferred(Engine.get_process_frames()))


# A button whose action has its own sound stays silent otherwise
func _click(pressed_frame: int) -> void:
	if _last_frame < pressed_frame:
		play("click")

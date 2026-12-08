class_name HelpPanel
extends MenuPanel

const CONTROLS := [
	["Move view", "WASD, arrows, right-drag or swipe"],
	["Zoom", "Mouse wheel, + / - or pinch"],
	["Home", "H returns to the house"],
	["Buy land", "Click a plot next to yours"],
	["Edit layout", "E, then click an object and a new spot"],
	["Rotate", "R while carrying an object"],
	["Tools", "1 Hand, 2 Hoe, 3 Seeds, 4 Water, 5 Fertilize"],
	["Farming", "Hoe, sow, water, then click ripe crops"],
	["Fertilizer", "From the Shop; one more crop at harvest"],
	["Build", "Build button, then click a free spot"],
	["Animals", "Click their house to feed, pet and collect"],
	["Workshops", "Queue several jobs; upgrades add places"],
	["Fruit trees", "Click a tree full of fruit to pick it"],
	["Orders", "Board by the house; pays more than selling"],
	["Fishing", "Click the sea; reel in when a fish bites"],
	["Gems", "From levels, awards and luck; finish waits"],
	["Villagers", "Click them for jobs and rewards"],
	["Dog", "Click your dog for a pat now and then"],
	["Menu", "Esc"],
]

var back_button: Button


func _init() -> void:
	super("How to play", 360.0)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 3)
	add_list(250.0).add_child(grid)
	for control in CONTROLS:
		for text: String in control:
			var label := Label.new()
			label.text = text
			label.add_theme_font_size_override("font_size", 11)
			grid.add_child(label)
		grid.get_child(-2).modulate = Color(0.98, 0.9, 0.5)
	back_button = add_button("Back", closed.emit)


func _ready() -> void:
	back_button.grab_focus()

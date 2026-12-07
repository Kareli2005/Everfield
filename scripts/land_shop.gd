class_name LandShop
extends CanvasLayer

const COIN_ICON := "res://assets/ui/icon_coin.png"

signal bought(plot: Vector2i)

var plot := Land.HOME
var coins_label := Label.new()
var dialog := ConfirmationDialog.new()


func _ready() -> void:
	var counter := PanelContainer.new()
	counter.position = Vector2(6, 6)
	add_child(counter)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	counter.add_child(row)
	var coin := TextureRect.new()
	coin.texture = load(COIN_ICON)
	coin.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	row.add_child(coin)
	row.add_child(coins_label)
	dialog.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	dialog.title = "Land"
	dialog.ok_button_text = "Buy"
	dialog.confirmed.connect(_buy)
	add_child(dialog)
	_show_coins()


func offer(target: Vector2i) -> void:
	if not Land.exists(target) or Land.is_owned(target):
		return
	plot = target
	var cost := Land.cost_of(plot)
	var price := ", ".join(cost.keys().map(func(item: String) -> String: return "%d %s" % [cost[item], item]))
	var reachable := Land.is_reachable(plot)
	if not reachable:
		dialog.dialog_text = "Buy a plot next to this one first."
	elif SaveManager.can_afford(cost):
		dialog.dialog_text = "Buy this plot for %s?" % price
	else:
		dialog.dialog_text = "This plot costs %s.\nYou do not have enough yet." % price
	dialog.get_ok_button().disabled = not (reachable and SaveManager.can_afford(cost))
	dialog.popup_centered()


func _buy() -> void:
	if Land.buy(plot):
		_show_coins()
		bought.emit(plot)


func _show_coins() -> void:
	coins_label.text = str(SaveManager.data["coins"])

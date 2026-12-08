class_name LandShop
extends CanvasLayer

const COIN_ICON := "res://assets/ui/icon_coin.svg"
const GEM_ICON := "res://assets/ui/icon_gem.svg"

signal bought(plot: Vector2i)

var plot := Land.HOME
var coins_label := Label.new()
var gems_label := Label.new()
var dialog := ConfirmationDialog.new()


func _ready() -> void:
	var counter := PanelContainer.new()
	counter.position = Vector2(6, 6)
	add_child(counter)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	counter.add_child(row)
	for part: Array in [[COIN_ICON, coins_label], [GEM_ICON, gems_label]]:
		var icon := TextureRect.new()
		icon.texture = load(part[0])
		icon.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
		row.add_child(icon)
		row.add_child(part[1])
	gems_label.tooltip_text = "Gems finish waits at once"
	gems_label.mouse_filter = Control.MOUSE_FILTER_PASS
	dialog.title = "Land"
	dialog.ok_button_text = "Buy"
	dialog.confirmed.connect(_buy)
	add_child(dialog)
	refresh_coins()


func offer(target: Vector2i) -> void:
	if not Land.exists(target) or Land.is_owned(target):
		return
	plot = target
	var cost := Land.cost_of(plot)
	var price := ", ".join(cost.keys().map(func(item: String) -> String: return "%s %s" % [format_amount(cost[item]), item]))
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
		Sound.play("land")
		refresh_coins()
		bought.emit(plot)


func refresh_coins() -> void:
	coins_label.text = format_amount(SaveManager.data["coins"])
	gems_label.text = format_amount(int(SaveManager.data["gems"]))


# 12,500 below a million, then 1.2M, 3B, 50T
static func format_amount(amount: int) -> String:
	for unit: Array in [[1_000_000_000_000, "T"], [1_000_000_000, "B"], [1_000_000, "M"]]:
		if amount >= unit[0]:
			return ("%.1f" % (floorf(amount * 10.0 / unit[0]) / 10.0)).trim_suffix(".0") + unit[1]
	var digits := str(amount)
	for at in range(digits.length() - 3, 0, -3):
		digits = digits.insert(at, ",")
	return digits

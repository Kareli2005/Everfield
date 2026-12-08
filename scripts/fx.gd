class_name Fx
extends CanvasLayer

const ICON_SIZE := Vector2(16, 16)
const MAX_ICONS := 6
const POP_SECONDS := 0.28
const FLY_SECONDS := 0.5
const STAGGER := 0.07
const TEXT_COLOR := Color(1, 0.96, 0.7)
const OUTLINE_COLOR := Color(0.16, 0.1, 0.05)
const CONFETTI := [Color(1, 0.84, 0.25), Color(0.95, 0.35, 0.3), Color(0.4, 0.8, 0.45), Color(0.45, 0.7, 1), Color(1, 0.6, 0.85)]
const XP_ICON := "res://assets/ui/icon_xp.svg"
const COIN_ICON := "res://assets/ui/icon_coin.svg"
const GEM_ICON := "res://assets/ui/icon_gem.svg"

# Icons still flying, so tests can wait for them
var flying := 0


func _init() -> void:
	layer = 5


func screen_of(world_position: Vector2) -> Vector2:
	return get_viewport().get_canvas_transform() * world_position


# Icons burst out of a spot in the world and fly into a part of the interface
func collect(world_position: Vector2, texture: Texture2D, count: int, target: Control) -> void:
	fly(screen_of(world_position), texture, count, target)


func fly(from: Vector2, texture: Texture2D, count: int, target: Control) -> void:
	for i in clampi(count, 1, MAX_ICONS):
		var icon := _icon(texture, from)
		var spread := Vector2(randf_range(-24, 24), randf_range(-30, -10))
		flying += 1
		var tween := icon.create_tween()
		tween.tween_interval(i * STAGGER)
		tween.tween_property(icon, "scale", Vector2.ONE, POP_SECONDS).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tween.parallel().tween_property(icon, "position", icon.position + spread, POP_SECONDS).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tween.tween_interval(0.1)
		if target and target.is_visible_in_tree():
			var end := target.get_global_rect().get_center() - ICON_SIZE / 2.0
			tween.tween_property(icon, "position", end, FLY_SECONDS).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			tween.parallel().tween_property(icon, "scale", Vector2.ONE * 0.6, FLY_SECONDS)
			tween.tween_callback(bump.bind(target))
		else:
			tween.tween_property(icon, "modulate:a", 0.0, FLY_SECONDS)
		tween.tween_callback(_landed.bind(icon))


# A short wobble so the player sees where things went
func bump(target: Control) -> void:
	if not is_instance_valid(target):
		return
	target.pivot_offset = target.size / 2.0
	var tween := target.create_tween()
	tween.tween_property(target, "scale", Vector2.ONE * 1.2, 0.08)
	tween.tween_property(target, "scale", Vector2.ONE, 0.14)


# Text with an optional icon that rises from a spot in the world and fades
func float_text(world_position: Vector2, text: String, texture: Texture2D = null, color := TEXT_COLOR) -> void:
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 2)
	if texture:
		var icon := TextureRect.new()
		icon.texture = texture
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.custom_minimum_size = Vector2(12, 12)
		row.add_child(icon)
	row.add_child(_label(text, 10, color))
	add_child(row)
	row.reset_size()
	row.position = screen_of(world_position) - Vector2(row.size.x / 2.0, 34)
	var tween := row.create_tween()
	tween.tween_property(row, "position:y", row.position.y - 20.0, 1.1).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.parallel().tween_property(row, "modulate:a", 0.0, 0.5).set_delay(0.6)
	tween.tween_callback(row.queue_free)


# A banner and confetti for big moments such as a new level
func celebrate(title: String, subtitle := "") -> void:
	var view := get_viewport().get_visible_rect().size
	var banner := VBoxContainer.new()
	banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	banner.alignment = BoxContainer.ALIGNMENT_CENTER
	banner.add_child(_label(title, 26, Color(1, 0.88, 0.35)))
	if subtitle:
		banner.add_child(_label(subtitle, 11, TEXT_COLOR))
	add_child(banner)
	banner.reset_size()
	banner.position = Vector2((view.x - banner.size.x) / 2.0, view.y * 0.3)
	banner.pivot_offset = banner.size / 2.0
	banner.scale = Vector2.ZERO
	var tween := banner.create_tween()
	tween.tween_property(banner, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.tween_interval(1.6)
	tween.tween_property(banner, "modulate:a", 0.0, 0.5)
	tween.tween_callback(banner.queue_free)
	for i in CONFETTI.size():
		_confetti(Vector2(view.x * (i + 1) / (CONFETTI.size() + 1.0), -6), CONFETTI[i])


func _confetti(at: Vector2, color: Color) -> void:
	var bits := CPUParticles2D.new()
	bits.position = at
	bits.one_shot = true
	bits.explosiveness = 0.9
	bits.amount = 18
	bits.lifetime = 2.2
	bits.direction = Vector2.DOWN
	bits.spread = 50.0
	bits.initial_velocity_min = 40.0
	bits.initial_velocity_max = 140.0
	bits.gravity = Vector2(0, 90)
	bits.angular_velocity_min = -360.0
	bits.angular_velocity_max = 360.0
	bits.scale_amount_min = 2.0
	bits.scale_amount_max = 3.5
	bits.color = color
	add_child(bits)
	bits.emitting = true
	bits.finished.connect(bits.queue_free)


func _icon(texture: Texture2D, at: Vector2) -> TextureRect:
	var icon := TextureRect.new()
	icon.texture = texture
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	icon.size = ICON_SIZE
	icon.pivot_offset = ICON_SIZE / 2.0
	icon.position = at - ICON_SIZE / 2.0
	icon.scale = Vector2.ZERO
	add_child(icon)
	return icon


func _landed(icon: TextureRect) -> void:
	flying -= 1
	icon.queue_free()


func _label(text: String, size: int, color: Color) -> Label:
	var label := Label.new()
	label.text = text
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", color)
	label.add_theme_color_override("font_outline_color", OUTLINE_COLOR)
	label.add_theme_constant_override("outline_size", 4)
	return label

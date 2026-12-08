extends SceneTree

# Turns the smooth SVG art into pixel art for a 64x32 tile:
# godot --headless --script tmp-sprites/tools/pixelize.gd
# Each drawing is rendered at 4/3 of its 48x24 design size, then gets hard edges,
# a small palette and a crisp dark outline. Results go to tmp-sprites/pixel/.
const WORLD := 4.0 / 3.0
const OUT := "res://tmp-sprites/pixel"
const COLORS := 16
const TERRAIN_COLORS := 40
const OUTLINE := Color("#2a1a0e")
# Edge pixels are darkened towards the outline rather than replaced, so thin parts keep their colour
const EDGE_DARKEN := 0.4
const SHADOW := Color(0.08, 0.12, 0.06, 0.32)
# Animals and people are shown smaller than they are drawn
const SHRINK := {"chicken": 0.4, "cow": 0.65, "sheep": 0.55, "pig": 0.52, "dog": 0.42}
const PERSON_SHRINK := 0.6
const ANIMATED_TILES := ["sea", "shoreline"]
const TILE_FRAMES := 6


func _initialize() -> void:
	# Names after -- redo only those interface images
	var only := OS.get_cmdline_user_args()
	if not only.is_empty():
		DirAccess.make_dir_recursive_absolute(OUT.path_join("ui"))
		for icon_name in only:
			_icon(icon_name)
		quit()
		return
	for category in ["buildings", "props", "crops", "animals", "characters"]:
		DirAccess.make_dir_recursive_absolute(OUT.path_join(category))
		for file in DirAccess.get_files_at("res://assets/sprites/" + category):
			if file.get_extension() == "png":
				_sprite(category, file.get_basename())
	_terrain()
	DirAccess.make_dir_recursive_absolute(OUT.path_join("ui"))
	for file in DirAccess.get_files_at("res://tmp-sprites/ui/hd"):
		if file.get_extension() == "svg" and file != "backdrop.svg":
			_icon(file.get_basename())
	quit()


func _sprite(category: String, sprite_name: String) -> void:
	var scale := WORLD
	var kind := sprite_name.get_slice("_", 0)
	if category == "animals":
		scale *= SHRINK[kind]
	elif category == "characters":
		scale *= PERSON_SHRINK
	var image := _render("res://tmp-sprites/%s/detail/%s.svg" % [category, sprite_name], scale)
	_pixelate([image], COLORS, true, true)
	_save(image, "%s/%s.png" % [category, sprite_name])


func _icon(icon_name: String) -> void:
	var image := _render("res://tmp-sprites/ui/hd/%s.svg" % icon_name, 1.0)
	# Panels and buttons are stretched by their edges, so they keep their own look without an outline
	var chrome := not (icon_name.begins_with("icon_") or icon_name.begins_with("item_") or icon_name.begins_with("crop_"))
	_pixelate([image], COLORS, not chrome, false)
	_save(image, "ui/%s.png" % icon_name)


# Ground tiles share one palette so neighbouring tiles match, and are cut to an exact diamond so they tile without gaps
func _terrain() -> void:
	DirAccess.make_dir_recursive_absolute(OUT.path_join("tiles"))
	var names := ["grass_0", "grass_1", "grass_2", "grass_3", "sand_0", "sand_1", "soil", "soil_wet"]
	var images := []
	for tile_name: String in names:
		images.append(_render("res://tmp-sprites/terrain/detail/%s.svg" % tile_name, WORLD))
	var frames := {}
	for sheet: String in ANIMATED_TILES:
		frames[sheet] = []
		for i in TILE_FRAMES:
			var frame := _render("res://tmp-sprites/terrain/detail/frames/%s_%d.svg" % [sheet, i], WORLD)
			frames[sheet].append(frame)
			images.append(frame)
	for image: Image in images:
		_cut_diamond(image)
	_pixelate(images, TERRAIN_COLORS, false, false)
	for i in names.size():
		_save(images[i], "tiles/%s.png" % names[i])
	for sheet: String in ANIMATED_TILES:
		var first: Image = frames[sheet][0]
		var strip := Image.create_empty(first.get_width() * TILE_FRAMES, first.get_height(), false, Image.FORMAT_RGBA8)
		for i in TILE_FRAMES:
			strip.blit_rect(frames[sheet][i], Rect2i(Vector2i.ZERO, first.get_size()), Vector2i(i * first.get_width(), 0))
		_save(strip, "tiles/%s.png" % sheet)


func _render(path: String, scale: float) -> Image:
	var image := Image.new()
	var error := image.load_svg_from_string(FileAccess.get_file_as_string(path), scale)
	assert(error == OK, path)
	image.convert(Image.FORMAT_RGBA8)
	return image


# The top face of a 64x32 tile is a diamond whose rows are 2, 6, 10 ... 62 pixels wide
func _cut_diamond(image: Image) -> void:
	var half := Vector2(image.get_width() / 2.0, 16.0)
	for y in image.get_height():
		for x in image.get_width():
			var inside := absf(x + 0.5 - half.x) / half.x + absf(y + 0.5 - half.y) / half.y <= 1.0
			var color := image.get_pixel(x, y)
			color.a = 1.0 if inside else 0.0
			image.set_pixel(x, y, color)


# Hard edges, faint shadows kept as one flat tone, colours reduced to a shared palette, then the outline
func _pixelate(images: Array, colors: int, outline: bool, shadows: bool) -> void:
	var samples := PackedColorArray()
	for image: Image in images:
		for y in image.get_height():
			for x in image.get_width():
				var color := image.get_pixel(x, y)
				if color.a >= 0.5:
					samples.append(color)
	var palette := _median_cut(samples, colors)
	for image: Image in images:
		var solid := {}
		var faint := []
		for y in image.get_height():
			for x in image.get_width():
				var color := image.get_pixel(x, y)
				if color.a >= 0.5:
					image.set_pixel(x, y, _nearest(palette, color))
					solid[Vector2i(x, y)] = true
				else:
					if shadows and color.a >= 0.12 and color.get_luminance() < 0.35:
						faint.append(Vector2i(x, y))
					image.set_pixel(x, y, Color.TRANSPARENT)
		# A faint pixel touching the drawing is its soft edge; only those away from it are shadow
		for cell: Vector2i in faint:
			if not [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN].any(func(side: Vector2i) -> bool: return solid.has(cell + side)):
				image.set_pixelv(cell, SHADOW)
		if outline:
			_outline(image, solid)


# Solid pixels on the silhouette's edge become the outline colour
func _outline(image: Image, solid: Dictionary) -> void:
	var edge: Array[Vector2i] = []
	for cell: Vector2i in solid:
		for side: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			if not solid.has(cell + side):
				edge.append(cell)
				break
	for cell in edge:
		var color := image.get_pixelv(cell)
		image.set_pixelv(cell, color.lerp(OUTLINE, EDGE_DARKEN) if color.get_luminance() > OUTLINE.get_luminance() + 0.1 else color)


func _median_cut(samples: PackedColorArray, count: int) -> PackedColorArray:
	var boxes: Array = [Array(samples)]
	while boxes.size() < count:
		var widest := -1
		var widest_range := 0.0
		var channel := 0
		for i in boxes.size():
			if boxes[i].size() < 2:
				continue
			for c in 3:
				var low := 1.0
				var high := 0.0
				for color: Color in boxes[i]:
					low = minf(low, color[c])
					high = maxf(high, color[c])
				if high - low > widest_range:
					widest_range = high - low
					widest = i
					channel = c
		if widest < 0 or widest_range < 0.02:
			break
		var box: Array = boxes.pop_at(widest)
		box.sort_custom(func(a: Color, b: Color) -> bool: return a[channel] < b[channel])
		boxes.append(box.slice(0, box.size() / 2))
		boxes.append(box.slice(box.size() / 2))
	var palette := PackedColorArray()
	for box: Array in boxes:
		if box.is_empty():
			continue
		var sum := Color(0, 0, 0, 0)
		for color: Color in box:
			sum += color
		var mean := sum / box.size()
		mean.a = 1.0
		palette.append(mean)
	return palette


func _nearest(palette: PackedColorArray, color: Color) -> Color:
	var best := palette[0]
	var best_distance := INF
	for candidate in palette:
		var d := Vector3(candidate.r - color.r, candidate.g - color.g, candidate.b - color.b)
		var distance := d.length_squared()
		if distance < best_distance:
			best_distance = distance
			best = candidate
	return best


func _save(image: Image, path: String) -> void:
	var error := image.save_png(OUT.path_join(path))
	print(path, " ", image.get_size(), " ", "ok" if error == OK else "failed %d" % error)

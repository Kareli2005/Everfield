extends SceneTree

# Renders the detailed SVGs to PNG at six times their in-game size:
# godot --headless --script tmp-sprites/tools/build_world.gd
const SCALE := 6
const FRAMES := 6
const ANIMATED := ["sea", "shoreline"]
const FRAME_DIR := "res://tmp-sprites/terrain/detail/frames"
const FOLDERS := ["res://tmp-sprites/terrain/detail", "res://tmp-sprites/buildings/detail", "res://tmp-sprites/props/detail", "res://tmp-sprites/crops/detail", "res://tmp-sprites/animals/detail", "res://tmp-sprites/characters/detail"]


func _initialize() -> void:
	for folder in FOLDERS:
		for file in DirAccess.get_files_at(folder):
			if file.get_extension() == "svg":
				_render(folder.path_join(file))
	for sheet in ANIMATED:
		_render_sheet(sheet)
	quit()


func _render(path: String) -> void:
	var image := Image.new()
	image.load_svg_from_string(FileAccess.get_file_as_string(path), SCALE)
	print(path.get_file(), " ", image.get_size(), " saved ", image.save_png(path.get_basename() + ".png"))


# Frames side by side, each cut to the diamond so its marks never spill onto a neighbour
func _render_sheet(sheet_name: String) -> void:
	var size := Vector2i(48, 30) * SCALE
	var sheet := Image.create_empty(size.x * FRAMES, size.y, false, Image.FORMAT_RGBA8)
	for frame in FRAMES:
		var image := Image.new()
		image.load_svg_from_string(FileAccess.get_file_as_string("%s/%s_%d.svg" % [FRAME_DIR, sheet_name, frame]), SCALE)
		image.convert(Image.FORMAT_RGBA8)
		for x in size.x:
			for y in size.y:
				var point := (Vector2(x, y) + Vector2(0.5, 0.5)) / SCALE - Vector2(24, 12)
				if absf(point.x) / 24.8 + absf(point.y) / 12.4 > 1.0:
					image.set_pixel(x, y, Color.TRANSPARENT)
		sheet.blit_rect(image, Rect2i(Vector2i.ZERO, size), Vector2i(frame * size.x, 0))
	print(sheet_name, " ", sheet.get_size(), " saved ", sheet.save_png("res://tmp-sprites/terrain/detail/%s.png" % sheet_name))

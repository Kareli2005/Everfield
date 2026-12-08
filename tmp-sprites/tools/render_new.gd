extends SceneTree

# Renders only the SVGs that have no PNG yet, so existing art is never rewritten:
# godot --headless --script tmp-sprites/tools/render_new.gd
const SCALE := 6
const FOLDERS := ["buildings", "props", "characters", "animals", "crops"]


func _initialize() -> void:
	for category: String in FOLDERS:
		var folder := "res://tmp-sprites/%s/detail" % category
		for file in DirAccess.get_files_at(folder):
			var target := folder.path_join(file.get_basename() + ".png")
			if file.get_extension() != "svg" or FileAccess.file_exists(target):
				continue
			var image := Image.new()
			image.load_svg_from_string(FileAccess.get_file_as_string(folder.path_join(file)), SCALE)
			print(file, " ", image.get_size(), " saved ", image.save_png(target))
	quit()

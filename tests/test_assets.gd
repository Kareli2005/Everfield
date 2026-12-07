extends "res://tests/test_case.gd"


func test_referenced_resources_exist() -> void:
	var path_pattern := RegEx.create_from_string("res://[A-Za-z0-9_/.]+\\.(png|tres|tscn|gd)")
	for folder in ["res://scripts", "res://scenes", "res://resources", "res://autoload"]:
		for file in _files_in(folder, ["gd", "tscn", "tres"]):
			for found in path_pattern.search_all(FileAccess.get_file_as_string(file)):
				var path := found.get_string()
				check(ResourceLoader.exists(path), "%s refers to missing %s" % [file, path])


func test_sprites_match_their_manifest() -> void:
	for manifest_path in _files_in("res://assets", ["json"]):
		var folder := manifest_path.get_base_dir()
		var manifest: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(manifest_path))
		for sprite in manifest:
			var path := folder.path_join(sprite + ".png")
			# A bitmap font carries its own page image, so Godot does not import it separately
			if FileAccess.file_exists(folder.path_join(sprite + ".fnt")):
				continue
			if not ResourceLoader.exists(path):
				check(false, "%s lists missing %s" % [manifest_path, path])
				continue
			var entry: Dictionary = manifest[sprite]
			var expected := Vector2i(int(entry["w"]) * int(entry["frames"]), int(entry["h"]))
			check_equal(Vector2i(load(path).get_size()), expected, path + " size")


func test_every_sprite_is_in_a_manifest() -> void:
	for path in _files_in("res://assets", ["png"]):
		var manifest_path := path.get_base_dir().path_join("manifest.json")
		var listed: Variant = JSON.parse_string(FileAccess.get_file_as_string(manifest_path))
		check(listed is Dictionary and listed.has(path.get_file().get_basename()), path + " is not in a manifest")


func _files_in(folder: String, extensions: Array) -> Array[String]:
	var found: Array[String] = []
	for file in DirAccess.get_files_at(folder):
		if file.get_extension() in extensions:
			found.append(folder.path_join(file))
	for child in DirAccess.get_directories_at(folder):
		found.append_array(_files_in(folder.path_join(child), extensions))
	return found

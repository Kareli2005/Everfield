extends SceneTree

const TEST_DIR := "res://tests"
const SAVE_FILES := ["user://savegame.json", "user://settings.cfg"]


class ErrorCatcher:
	extends Logger

	var errors: Array[String] = []

	func _log_error(_function: String, file: String, line: int, code: String, rationale: String,
			_editor_notify: bool, error_type: int, _backtraces: Array) -> void:
		if error_type != ERROR_TYPE_WARNING:
			errors.append("%s (%s:%d)" % [rationale if rationale else code, file, line])


var _catcher := ErrorCatcher.new()


func _initialize() -> void:
	OS.add_logger(_catcher)
	_run.call_deferred()


func _run() -> void:
	# Tests write to user://, so the player's own files are put back afterwards
	var backup := _read_user_files()
	var passed := 0
	var failed := 0

	# Names after -- pick which test files run, e.g. -- test_farm
	var only := OS.get_cmdline_user_args()
	for file in DirAccess.get_files_at(TEST_DIR):
		if not (file.begins_with("test_") and file.ends_with(".gd")) or file == "test_case.gd":
			continue
		if not only.is_empty() and not only.has(file.get_basename()):
			continue
		var script: GDScript = load(TEST_DIR.path_join(file))
		if script == null or not script.can_instantiate():
			print("FAIL  %s does not compile" % file)
			failed += 1
			continue
		for method in script.get_script_method_list():
			var test_name: String = method["name"]
			if not test_name.begins_with("test_"):
				continue
			var problems: Array[String] = await _run_test(script, test_name)
			if problems.is_empty():
				passed += 1
				print("ok    %s: %s" % [file, test_name])
			else:
				failed += 1
				print("FAIL  %s: %s" % [file, test_name])
				for problem in problems:
					print("        " + problem)

	_restore_user_files(backup)
	print("\n%d passed, %d failed" % [passed, failed])
	quit(1 if failed > 0 or passed == 0 else 0)


func _run_test(script: GDScript, test_name: String) -> Array[String]:
	for path in SAVE_FILES:
		DirAccess.remove_absolute(path)
	root.get_node("SaveManager").load_game()
	_catcher.errors.clear()

	var test: RefCounted = script.new()
	test.tree = self
	await test.call(test_name)

	var problems: Array[String] = test.failures.duplicate()
	if not test.allows_errors:
		problems.append_array(_catcher.errors)
	if test.checks == 0:
		problems.append("no checks ran")
	test.cleanup()
	await process_frame
	return problems


func _read_user_files() -> Dictionary:
	var files := {}
	for path in SAVE_FILES:
		if FileAccess.file_exists(path):
			files[path] = FileAccess.get_file_as_bytes(path)
	return files


func _restore_user_files(files: Dictionary) -> void:
	for path in SAVE_FILES:
		DirAccess.remove_absolute(path)
		if files.has(path):
			FileAccess.open(path, FileAccess.WRITE).store_buffer(files[path])
	root.get_node("SaveManager").load_game()

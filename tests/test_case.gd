extends RefCounted

var tree: SceneTree
var failures: Array[String] = []
var checks := 0
var allows_errors := false
var _nodes: Array[Node] = []

var save_manager: Node:
	get:
		return tree.root.get_node("SaveManager")


func check(condition: bool, message: String) -> void:
	checks += 1
	if not condition:
		failures.append(message)


func check_equal(actual: Variant, expected: Variant, message: String) -> void:
	check(actual == expected, "%s: expected %s, got %s" % [message, expected, actual])


func open_scene(path: String) -> Node:
	var node: Node = load(path).instantiate()
	_nodes.append(node)
	tree.root.add_child(node)
	return node


func wait_frames(count := 3) -> void:
	for i in count:
		await tree.process_frame


func cleanup() -> void:
	tree.paused = false
	for node in _nodes:
		if is_instance_valid(node):
			node.queue_free()

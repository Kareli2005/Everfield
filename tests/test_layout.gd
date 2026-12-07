extends "res://tests/test_case.gd"

const GAME_SCENE := "res://scenes/main.tscn"
const EMPTY := Vector2i(-4, 4)
const TREE_TILE := Vector2i(0, 2)


func test_edit_button_turns_editing_on_and_off() -> void:
	var editor: LayoutEditor = open_scene(GAME_SCENE).editor
	check(not editor.active, "off at start")
	editor.edit_button.pressed.emit()
	check(editor.active, "on after pressing")
	check_equal(editor.edit_button.text, "Done", "button text")
	editor.edit_button.pressed.emit()
	check(not editor.active, "off again")


func test_clicking_the_house_picks_it_up() -> void:
	var world := open_scene(GAME_SCENE)
	await wait_frames(2)
	world.editor.set_active(true)
	# A point on the wall, well above the footprint's middle tile
	world.editor.click(world.tile_to_world(world.HOUSE_TILE) + Vector2(30, -30))
	check(world.editor.selected != null, "something selected")
	if world.editor.selected:
		check_equal(world.editor.selected.id, "house", "selected object")


func test_objects_cannot_overlap_or_leave_owned_land() -> void:
	var world := open_scene(GAME_SCENE)
	var editor: LayoutEditor = world.editor
	var planted := _plant_tree(world)
	editor.pick_up(editor.object_at(world.tile_to_world(TREE_TILE) + Vector2(0, -30)))
	check(editor.selected == planted, "tree selected")
	check(not editor.place(world.HOUSE_TILE), "inside the house")
	check(not editor.place(Vector2i(Land.PLOT_SIZE, 0)), "on a locked plot")
	check(editor.place(EMPTY), "on empty owned land")
	check_equal(planted.tile, EMPTY, "tree moved")
	check_equal(planted.node.position, world.tile_to_world(EMPTY), "tree position")


func test_moving_frees_the_old_tiles() -> void:
	var world := open_scene(GAME_SCENE)
	var editor: LayoutEditor = world.editor
	var house: FarmObject = _object(editor, "house")
	var planted := _plant_tree(world)
	editor.pick_up(planted)
	editor.place(EMPTY)
	editor.pick_up(house)
	check(not editor.place(Vector2i(-3, 3)), "tree is in the way")
	check(editor.place(Vector2i(1, -1)), "house moves")
	check(editor.can_place(planted, Vector2i(-1, 0)), "old house tile is free")
	check(not editor.can_place(planted, Vector2i(2, -1)), "new house tile is taken")


func test_move_and_rotation_are_saved() -> void:
	var world := open_scene(GAME_SCENE)
	var editor: LayoutEditor = world.editor
	editor.pick_up(_object(editor, "house"))
	editor.rotate()
	check(editor.place(Vector2i(2, -2)), "placed")
	save_manager.load_game()
	var reopened := open_scene(GAME_SCENE)
	var house: FarmObject = _object(reopened.editor, "house")
	check_equal(house.tile, Vector2i(2, -2), "tile")
	check(house.flipped, "rotation")
	check_equal(house.node.position, reopened.tile_to_world(Vector2i(2, -2)), "position")


func test_cancel_puts_the_object_back() -> void:
	var world := open_scene(GAME_SCENE)
	var editor: LayoutEditor = world.editor
	var house: FarmObject = _object(editor, "house")
	editor.pick_up(house)
	editor.rotate()
	editor.move_preview(Vector2i(3, 3))
	editor.cancel()
	check(editor.selected == null, "nothing selected")
	check(not house.flipped, "rotation restored")
	check_equal(house.node.position, world.tile_to_world(world.HOUSE_TILE), "position restored")


func test_trees_on_locked_plots_cannot_be_moved() -> void:
	var world := open_scene(GAME_SCENE)
	var locked: Array = world.editor._objects.filter(
		func(object: FarmObject) -> bool: return not Land.is_owned(Land.plot_of(object.tile)))
	check(not locked.is_empty(), "expected locked trees")
	var tree: FarmObject = locked[0]
	check(world.editor.object_at(world.tile_to_world(tree.tile) + Vector2(0, -30)) != tree, "locked tree picked")


# The home plot starts without trees, so the tests plant their own
func _plant_tree(world: Node) -> FarmObject:
	world._add_tree(TREE_TILE, "oak")
	return _object(world.editor, "tree:" + save_manager.tile_key(TREE_TILE))


func _object(editor: LayoutEditor, id: String) -> FarmObject:
	return editor._objects.filter(func(object: FarmObject) -> bool: return object.id == id)[0]

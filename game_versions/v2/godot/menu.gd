extends CanvasLayer
## The Menu button (top left, or "M"). It drops down a list with everything you can open, shows
## the nutcracker you play as and your party beside it, and pauses the game.
## To add an entry: add a line to ENTRIES. The node must have a toggle() and a "panel".

const Kit := preload("res://ui_kit.gd")
const ENTRIES := [["Bag", "I", "Inventory", "bag", Kit.BLUE], ["Toy Box", "T", "ToyBox", "toys", Kit.RED], ["Workbench", "C", "Workbench", "bench", Kit.GREEN], ["Quests", "J", "Quests", "quests", Kit.ORANGE],
		["Mini-Zeppelin", "Z", "Zeppelin", "ship", Kit.BLUE]]      # text, shortcut, the last one only once you have it, node, picture, colour

var open_button: Button
var panel: HBoxContainer               ## the list, and beside it who you are playing with
var items: Array[Button] = []            ## every button in the list, from top to bottom
var _side: VBoxContainer
var _save: Button


func _ready() -> void:
	layer = 3
	open_button = Kit.toy_button("Menu", "", Kit.GREEN, "M")
	open_button.custom_minimum_size.x = 118
	open_button.position = Vector2(24, 16)
	open_button.pressed.connect(toggle)
	add_child(open_button)
	process_mode = Node.PROCESS_MODE_ALWAYS      # it works while the game is paused
	panel = HBoxContainer.new()
	panel.add_theme_constant_override("separation", 12)
	panel.position = Vector2(24, 76)
	panel.visible = false
	_watch.call_deferred()
	add_child(panel)
	var board := Kit.toy_board()
	board.custom_minimum_size.x = 300
	board.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	panel.add_child(board)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 12)
	board.add_child(list)
	for e in ENTRIES:
		_add(list, Kit.toy_button(e[0], e[3], e[4], e[1], 22), func() -> void: get_node("../" + e[2]).toggle())
	items[-1].visible = false
	_save = Kit.toy_button("Save", "save", Kit.BLUE, "", 22)
	_add(list, _save, func() -> void:
		get_parent().save_here()
		_save.text = "Saved!")
	_add(list, Kit.toy_button("Options", "options", Kit.ORANGE, "", 22), func() -> void: get_node("../Title").options_only())
	_add(list, Kit.toy_button("Main menu", "home", Kit.WOOD, "", 22), func() -> void:
		close()
		get_parent().save_here()
		preload("res://title.gd").seen = false
		preload("res://title.gd").again = true
		get_tree().reload_current_scene())
	var side := Kit.toy_board(Kit.BLUE)
	side.custom_minimum_size.x = 340
	side.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	panel.add_child(side)
	_side = VBoxContainer.new()
	_side.add_theme_constant_override("separation", 8)
	side.add_child(_side)


## The game stands still while the Menu or a window of its list is open. They go on working.
func _watch() -> void:
	var all: Array[Control] = [panel]
	for e in ENTRIES:
		var n := get_node("../" + e[2])
		n.process_mode = Node.PROCESS_MODE_ALWAYS
		all.append(n.panel)
	for p in all:
		p.visibility_changed.connect(func() -> void:
			if is_inside_tree():
				get_tree().paused = all.any(func(w: Control) -> bool: return w.visible))


func _exit_tree() -> void:
	get_tree().paused = false


## The nutcracker you play as, and the toys in your party.
func _show_side() -> void:
	for c in _side.get_children():
		_side.remove_child(c)
		c.queue_free()
	var me: Node3D = get_parent().get_node(get_parent().players[get_parent().active])
	var has := [Game.weapon, Game.worn].filter(func(n: String) -> bool: return n != "")
	_line(me.display_name.to_lower().replace(" ", ""), 96, me.display_name, "Lv %d   Nutcracker" % Game.level, Game.hp, Game.my_stats().hp, ", ".join(has) if has else "Nothing equipped")
	_side.add_child(Kit.rule())
	_side.add_child(Kit.label("Your party   %d / %d" % [Game.party.size(), Game.PARTY_MAX], 18))
	for i in Game.party:
		var t: Dictionary = Game.toys[i]
		_line(t.species, 58, Game.SPECIES[t.species].name, "Lv %d   %s" % [t.level, Game.type_name(t.species)], t.hp, Game.toy_stats(t).hp)
	if Game.party.is_empty():
		var none := Kit.label("No toys yet. Beat a wild one, then build it at the Workbench." if Game.toys.is_empty() else "Pick up to %d toys in the Toy Box." % Game.PARTY_MAX, 17)
		none.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		none.custom_minimum_size.x = 300     # or it is measured one word wide at first
		_side.add_child(none)


func _line(picture: String, size: float, title: String, note: String, hp: float, most: float, more := "") -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	row.add_child(Kit.picture(picture, size))
	var words := VBoxContainer.new()
	words.add_theme_constant_override("separation", 1)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_child(words)
	words.add_child(Kit.label(title, 22 if more else 18))
	var under := HBoxContainer.new()
	words.add_child(under)
	var l := Kit.label(note, 15)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	under.add_child(l)
	under.add_child(Kit.label("%d / %d" % [ceili(hp), roundi(most)], 15))
	words.add_child(Kit.toy_bar(hp, most))
	if more:
		words.add_child(Kit.label(more, 15))
	_side.add_child(row)


func _add(to: Container, b: Button, what: Callable) -> void:
	b.pressed.connect(what)
	to.add_child(b)
	items.append(b)


func toggle() -> void:
	if not visible or Game.in_battle:
		return
	panel.visible = not panel.visible
	if panel.visible:                     # one thing open at a time
		_show_side()
		_save.text = "Save"
		items[ENTRIES.size() - 1].visible = get_node("../Zeppelin").owned()
		panel.reset_size()
		for e in ENTRIES:
			get_node("../" + e[2]).panel.visible = false
		get_node("../Shop").panel.visible = false
		get_node("../Lessons").panel.visible = false


func close() -> void:
	panel.visible = false


## A click anywhere else closes the list.
func _input(event: InputEvent) -> void:
	if panel.visible and not get_node("../Title").over and event is InputEventMouseButton and event.pressed \
			and not panel.get_children().any(func(b: Control) -> bool: return b.get_global_rect().has_point(event.position)) and not open_button.get_global_rect().has_point(event.position):
		close()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode == KEY_M or (event.physical_keycode == KEY_ESCAPE and panel.visible):
			toggle()
			get_viewport().set_input_as_handled()

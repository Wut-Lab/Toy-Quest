extends CanvasLayer
## The Toy Box: your stats and every toy you've collected. "T" (or the Toys button) opens it.
## Up to three toys can be in your party; those are the ones you can send forward in battle.

const Kit := preload("res://ui_kit.gd")

var panel: PanelContainer
var list: VBoxContainer
var _apart := -1                       # the toy whose "Take apart" was clicked once


func _ready() -> void:
	layer = 3
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_TOP_WIDE)
	center.offset_top = 72
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	panel = Kit.toy_board(Kit.RED)
	panel.custom_minimum_size.x = 660
	panel.visible = false
	center.add_child(panel)
	list = VBoxContainer.new()
	list.add_theme_constant_override("separation", 10)
	panel.add_child(list)
	Game.changed.connect(_refresh)


func toggle() -> void:
	panel.visible = not panel.visible
	if panel.visible:
		get_node("../Menu").close()
		get_node("../Inventory").panel.visible = false
		get_node("../Workbench").panel.visible = false
		get_node("../Shop").panel.visible = false
		get_node("../Lessons").panel.visible = false
	_apart = -1
	_refresh()


func _refresh() -> void:
	if not panel.visible:
		return
	for c in list.get_children():
		list.remove_child(c)
		c.queue_free()
	var head := HBoxContainer.new()
	var title := Kit.label("Toy Box    Party %d / %d" % [Game.party.size(), Game.PARTY_MAX], 24)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	var close := Kit.block("Close", 16, Kit.RED)
	close.pressed.connect(toggle)
	head.add_child(close)
	list.add_child(head)
	list.add_child(Kit.label(_line("Nutcrackers", "nutcracker", Game.level, Game.my_stats()), 18))
	if Game.team_text():
		list.add_child(Kit.label(Game.team_text(), 17))
	list.add_child(Kit.rule())
	if Game.toys.is_empty():
		list.add_child(Kit.label("No toys yet. Beat one to find its instructions, then build it at the Workbench (C).", 18))
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.custom_minimum_size.y = minf(Game.toys.size() * 84.0, 252.0)
	var rows := VBoxContainer.new()
	rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(rows)
	list.add_child(scroll)
	for i in Game.toys.size():
		var t := Game.toys[i]
		var row := HBoxContainer.new()
		var l := Kit.label(_line(("★ " if i in Game.party else "") + Game.SPECIES[t.species].name, t.species, t.level, Game.toy_stats(t)), 17)
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(l)
		var b := Kit.block("Remove" if i in Game.party else "Add", 16, Kit.ORANGE if i in Game.party else Kit.GREEN)
		b.custom_minimum_size.x = 100
		b.disabled = not i in Game.party and Game.party.size() >= Game.PARTY_MAX
		b.pressed.connect(func(): _apart = -1; Game.toggle_party(i))
		row.add_child(b)
		var a := Kit.block("Sure?\n+%s" % Game.scrap_text(Game.parts_of(t.species)) if i == _apart else "Take apart", 14, Kit.RED)
		a.custom_minimum_size.x = 120
		a.pressed.connect(_take_apart.bind(i))
		row.add_child(a)
		rows.add_child(row)
	panel.reset_size()


func _line(n: String, species: String, lv: int, s: Dictionary) -> String:
	return "%s   Lv %d   -   %s   -   %s\nHealth %d   Attack %d   Defense %d   Speed %d   Luck %d\nSpecial: %s" % [n, lv, Game.type_name(species), Game.SPECIES[species].role, s.hp, roundi(s.atk), roundi(s.def), roundi(s.spd), roundi(s.luck),
		Game.MOVES[Game.SPECIES[species].special].name]


func _take_apart(i: int) -> void:
	if _apart == i:
		_apart = -1
		Game.take_apart(i)
	else:
		_apart = i
		_refresh()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode == KEY_T or (event.physical_keycode == KEY_ESCAPE and panel.visible):
			toggle()
			get_viewport().set_input_as_handled()

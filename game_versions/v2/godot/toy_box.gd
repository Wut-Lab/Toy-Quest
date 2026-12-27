extends CanvasLayer
## The Toy Box: every toy you've collected. On the right your party and the others; click one to see it on the left. "T" (or the Toys button) opens it.
## Up to three toys can be in your party; those are the ones you can send forward in battle.

const Kit := preload("res://ui_kit.gd")

var panel: PanelContainer
var list: VBoxContainer
var pick := 0                          # the toy shown on the left
var _apart := -1                       # the toy whose "Take apart" was clicked once


func _ready() -> void:
	layer = 3
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_TOP_WIDE)
	center.offset_top = 16
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	panel = Kit.toy_board(Kit.RED)
	panel.custom_minimum_size.x = 800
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
	pick = Game.party[0] if Game.party else 0
	_refresh()


func _refresh() -> void:
	if not panel.visible:
		return
	for c in list.get_children():
		list.remove_child(c)
		c.queue_free()
	var head := HBoxContainer.new()
	var title := Kit.label("Toy Box", 26)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	var close := Kit.block("Close", 16, Kit.RED)
	close.pressed.connect(toggle)
	head.add_child(close)
	list.add_child(head)
	if Game.toys.is_empty():
		list.add_child(Kit.label("No toys yet. Beat one to get its blueprint, then build it at the Workbench (C).", 18))
		panel.reset_size()
		return
	pick = clampi(pick, 0, Game.toys.size() - 1)
	var cols := HBoxContainer.new()
	cols.add_theme_constant_override("separation", 22)
	list.add_child(cols)
	cols.add_child(_card(pick))
	var right := VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_theme_constant_override("separation", 8)
	cols.add_child(right)
	right.add_child(Kit.label("Your party   %d / %d" % [Game.party.size(), Game.PARTY_MAX], 18))
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 8)
	right.add_child(top)
	for n in Game.PARTY_MAX:
		top.add_child(_tile(Game.party[n]) if n < Game.party.size() else _empty())
	var team := Kit.label(Game.team_text().replace(":  ", "\n").replace(", ", "\n"), 14)      # what toys of one kind do for each other
	team.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	top.add_child(team)
	right.add_child(Kit.rule())
	var rest := range(Game.toys.size()).filter(func(i): return not i in Game.party)
	right.add_child(Kit.label("In the box   %d" % rest.size(), 18))
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.custom_minimum_size.y = 236
	var grid := GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 10)
	scroll.add_child(grid)
	right.add_child(scroll)
	for i in rest:
		grid.add_child(_tile(i))
	panel.reset_size()


const TILE := Vector2(108, 110)

## A toy to click: its picture, name and level, with edges in the colour of its material.
func _tile(i: int) -> Button:
	var t := Game.toys[i]
	var b := Kit.block("", 14, Game.MATERIALS[Game.SPECIES[t.species].type].color)
	if i == pick:
		Kit.paint(b, Kit.RED, true)
	b.custom_minimum_size = TILE
	b.pressed.connect(func() -> void: pick = i; _apart = -1; _refresh())
	var col := VBoxContainer.new()
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", 0)
	var pic := Kit.picture(t.species, 56)
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(pic)
	for text in [Game.SPECIES[t.species].name, "Lv %d" % t.level]:
		var l := Kit.label(text, 12)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.add_theme_color_override("font_color", Kit.IVORY if i == pick else Kit.GRAIN)
		col.add_child(l)
	b.add_child(col)
	col.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 5)
	return b


## A place in the party that is still free.
func _empty() -> Control:
	var p := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.35, 0.22, 0.08, 0.07)
	sb.border_color = Kit.RULE
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(9)
	p.add_theme_stylebox_override("panel", sb)
	p.custom_minimum_size = TILE
	var l := Kit.label("Empty", 14)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_color_override("font_color", Color(Kit.INK, 0.5))
	p.add_child(l)
	return p


## Everything about the chosen toy, and what you can do with it.
func _card(i: int) -> Control:
	var t := Game.toys[i]
	var info: Dictionary = Game.SPECIES[t.species]
	var s := Game.toy_stats(t)
	var col := VBoxContainer.new()
	col.custom_minimum_size.x = 238
	col.add_theme_constant_override("separation", 7)
	var frame := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.62, 0.76, 0.84)
	sb.border_color = Kit.RULE
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(12)
	sb.set_content_margin_all(8)
	frame.add_theme_stylebox_override("panel", sb)
	frame.add_child(Kit.picture(t.species, 128))
	col.add_child(frame)
	col.add_child(Kit.label(info.name, 22))
	col.add_child(Kit.label("Lv %d   %s   %s" % [t.level, Game.type_name(t.species), info.role], 15))
	col.add_child(Kit.toy_bar(t.hp, s.hp))
	var stats := GridContainer.new()
	stats.columns = 2
	stats.add_theme_constant_override("h_separation", 24)
	stats.add_theme_constant_override("v_separation", 1)
	for text in ["Health  %d / %d" % [ceili(t.hp), roundi(s.hp)], "Attack  %d" % roundi(s.atk), "Defense  %d" % roundi(s.def), "Speed  %d" % roundi(s.spd), "Luck  %d" % roundi(s.luck)]:
		stats.add_child(Kit.label(text, 15))
	col.add_child(stats)
	var move: Dictionary = Game.MOVES[info.special]
	col.add_child(Kit.label("★ %s\n%s" % [move.name, move.note], 15))
	var room := Control.new()
	room.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.add_child(room)
	var inside := i in Game.party
	var full := not inside and Game.party.size() >= Game.PARTY_MAX
	var b := Kit.block("Take out of party" if inside else "Party is full" if full else "Add to party", 16, Kit.ORANGE if inside else Kit.GREEN)
	b.disabled = full
	b.pressed.connect(func() -> void: _apart = -1; Game.toggle_party(i))
	col.add_child(b)
	var a := Kit.block("Sure?  You get %s" % Game.scrap_text(Game.parts_of(t.species)) if i == _apart else "Take apart", 14, Kit.RED)
	a.pressed.connect(_take_apart.bind(i))
	col.add_child(a)
	return col


func _take_apart(i: int) -> void:
	if _apart == i:
		_apart = -1
		pick = 0
		Game.take_apart(i)
	else:
		_apart = i
		_refresh()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode == KEY_T or (event.physical_keycode == KEY_ESCAPE and panel.visible):
			toggle()
			get_viewport().set_input_as_handled()

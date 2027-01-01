extends CanvasLayer
## The workbench: build toys from a blueprint and scrap; only the blueprints you have are listed. "C" (or Workbench in the menu) opens it.
## A toy gets the level of its blueprint; scrap raises the best one of a kind, up to one level below your own.
## Click a pile of three or more to trade it for one of another kind. Recipes are in game_state.gd.

const Kit := preload("res://ui_kit.gd")

var panel: PanelContainer
var list: VBoxContainer
var _from := ""                       # the material being traded away


func _ready() -> void:
	layer = 3
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_TOP_WIDE)
	center.offset_top = 72
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	panel = Kit.toy_board(Kit.GREEN)
	panel.custom_minimum_size.x = 760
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
		get_node("../ToyBox").panel.visible = false
		get_node("../Shop").panel.visible = false
		get_node("../Lessons").panel.visible = false
	_from = ""
	_refresh()


func _refresh() -> void:
	if not panel.visible:
		return
	for c in list.get_children():
		list.remove_child(c)
		c.queue_free()
	var head := HBoxContainer.new()
	var title := Kit.label("Workbench", 24)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	var close := Kit.block("Close", 16, Kit.GREEN)
	close.pressed.connect(toggle)
	head.add_child(close)
	list.add_child(head)

	var piles := HBoxContainer.new()
	piles.add_theme_constant_override("separation", 8)
	for m in Game.MATERIALS:
		var b := Kit.block("%s  %d" % [Game.MATERIALS[m].name, Game.scrap[m]], 18)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.disabled = _from == "" and Game.scrap[m] < Game.TRADE
		Kit.paint(b, Game.MATERIALS[m].color, m == _from)      # edges in the material's colour
		b.add_theme_color_override("font_disabled_color", Kit.GRAIN)
		b.pressed.connect(_pile.bind(m))
		piles.add_child(b)
	list.add_child(piles)
	list.add_child(Kit.label("Trade: click a pile of %d or more to swap %d scrap for 1 of another kind." % [Game.TRADE, Game.TRADE] if _from == ""
			else "Trade %d %s for 1 of which kind?   (Click %s again to cancel.)" % [Game.TRADE, Game.MATERIALS[_from].name, Game.MATERIALS[_from].name], 15))
	list.add_child(Kit.rule())
	var any := false
	for s in Game.SPECIES:
		if Game.sheets_of(s) > 0:
			list.add_child(_recipe(s))
			any = true
	if not any:
		list.add_child(Kit.label("No blueprints yet. Beat a wild toy to get its blueprint.", 17))
	panel.reset_size()


func _recipe(s: String) -> Control:
	var info: Dictionary = Game.SPECIES[s]
	var own: Array = Game.sheets[s]
	var main: String = Game.MATERIALS[info.cost.keys()[0]].name
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	row.add_child(Kit.picture(s, 52))
	var text := VBoxContainer.new()
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	text.add_theme_constant_override("separation", 0)
	text.add_child(Kit.label("%s   -   %s   -   %s, %s" % [info.name, Game.type_name(s), info.rarity, info.role], 17))
	var needs: Array = info.cost.keys().map(func(m): return "%s %d/%d" % [Game.MATERIALS[m].name, Game.scrap[m], info.cost[m]])
	text.add_child(Kit.label("Needs  " + "   ".join(needs), 15))
	text.add_child(Kit.label("Blueprint level %d" % own[0] + ("   (spare: %s)" % ", ".join(own.slice(1)) if own.size() > 1 else ""), 15))
	row.add_child(text)
	if Game.spare_sheet(s):
		var spare := Kit.block("Recycle one\n+1 %s" % main, 14, Kit.ORANGE)
		spare.pressed.connect(Game.salvage_sheet.bind(s))
		row.add_child(spare)
	var top: bool = own[0] >= Game.sheet_most()
	var up := Kit.block("Top level\nfor now" if top else "Level up\n-%d %s" % [Game.raise_cost(s), main], 14, Kit.BLUE)
	up.custom_minimum_size = Vector2(96, 48)
	up.disabled = not Game.can_raise(s)
	up.pressed.connect(_raise.bind(s))
	row.add_child(up)
	var b := Kit.block("Build", 18, Kit.GREEN)
	b.custom_minimum_size = Vector2(100, 48)
	b.disabled = not Game.can_build(s)
	b.pressed.connect(_build.bind(s))
	row.add_child(b)
	return row


func _pile(m: String) -> void:
	if _from == "":
		_from = m
	elif _from == m:
		_from = ""
	else:
		var from := _from
		_from = ""
		Game.trade(from, m)
	_refresh()


func _raise(s: String) -> void:
	if Game.raise_sheet(s):
		Sound.play("level")


func _build(s: String) -> void:
	var joins: bool = Game.party.size() < Game.PARTY_MAX
	if Game.build(s):
		Sound.play("build")
		get_node("../Inventory").show_toast("You built a level %d %s! It %s." % [Game.toys[-1].level, Game.SPECIES[s].name, "joined your party" if joins else "is in your Toy Box (T)"])


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode == KEY_C or (event.physical_keycode == KEY_ESCAPE and panel.visible):
			toggle()
			get_viewport().set_input_as_handled()

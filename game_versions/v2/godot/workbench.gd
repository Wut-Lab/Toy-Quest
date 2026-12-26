extends CanvasLayer
## The workbench: build toys from an instruction sheet and scrap. "C" (or Craft in the menu) opens it.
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
	panel = Kit.panel()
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
	var close := Kit.button("Close", 16)
	close.pressed.connect(toggle)
	head.add_child(close)
	list.add_child(head)

	var piles := HBoxContainer.new()
	piles.add_theme_constant_override("separation", 8)
	for m in Game.MATERIALS:
		var b := Kit.button("%s  %d" % [Game.MATERIALS[m].name, Game.scrap[m]], 18)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.disabled = _from == "" and Game.scrap[m] < Game.TRADE
		for state in ["normal", "hover", "pressed", "disabled"]:      # a stripe in the material's colour
			var sb: StyleBoxFlat = b.get_theme_stylebox(state).duplicate()
			sb.border_color = Game.MATERIALS[m].color
			sb.border_width_bottom = 7
			if m == _from:
				sb.bg_color = Color(0.75, 0.94, 1.0)
			b.add_theme_stylebox_override(state, sb)
		b.add_theme_color_override("font_disabled_color", Kit.INK)
		b.pressed.connect(_pile.bind(m))
		piles.add_child(b)
	list.add_child(piles)
	list.add_child(Kit.label("Trade: click a pile of %d or more to swap %d scrap for 1 of another kind." % [Game.TRADE, Game.TRADE] if _from == ""
			else "Trade %d %s for 1 of which kind?   (Click %s again to cancel.)" % [Game.TRADE, Game.MATERIALS[_from].name, Game.MATERIALS[_from].name], 15))
	list.add_child(HSeparator.new())
	for s in Game.SPECIES:
		if Game.SPECIES[s].has("cost") and Game.findable(s):
			list.add_child(_recipe(s))
	panel.reset_size()


func _recipe(s: String) -> Control:
	var info: Dictionary = Game.SPECIES[s]
	var n: int = Game.sheets.get(s, 0)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	var text := VBoxContainer.new()
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	text.add_theme_constant_override("separation", 0)
	text.add_child(Kit.label("%s   -   %s   -   %s, %s" % [info.name, Game.type_name(s), info.rarity, info.role], 17))
	var needs: Array = info.cost.keys().map(func(m): return "%s %d/%d" % [Game.MATERIALS[m].name, Game.scrap[m], info.cost[m]])
	var sheet := "Instructions: %d" % n if n > 0 or s in Game.beaten else "Beat one to find its instructions"
	text.add_child(Kit.label("%s      %s" % ["   ".join(needs), sheet], 15))
	row.add_child(text)
	if Game.spare_sheet(s):
		var spare := Kit.button("Recycle sheet\n+1 %s" % Game.MATERIALS[info.cost.keys()[0]].name, 14)
		spare.pressed.connect(Game.salvage_sheet.bind(s))
		row.add_child(spare)
	var b := Kit.button("Build", 18)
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

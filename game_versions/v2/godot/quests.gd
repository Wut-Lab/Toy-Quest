extends CanvasLayer
## The Quests window ("J", or Quests in the menu): what you have said yes to, what comes next, and what is done.
## Nothing is saved for it: how far a quest is follows from the story itself (see all()). Only the quest you want to keep on
## screen is (Game.follow); its next step then stands in small letters under the Menu button. None is shown unless you ask for it.
## Names and words are in the map ("quests", layout.py). The web page has the same in quests.js.

const Kit := preload("res://ui_kit.gd")
const Map := preload("res://village/village_map.gd")
const OTHERS: Array[String] = ["Menu", "Inventory", "ToyBox", "Workbench", "Shop", "Lessons", "Zeppelin"]      ## one thing open at a time

var panel: PanelContainer
var list: VBoxContainer
var line: PanelContainer              ## the followed quest, under the Menu button
var line_name: Label
var line_step: Label


## Every quest you have said yes to: {id, name, from, step (what to do now), done (what came of it)}; one of the two is "".
static func all() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for q: Dictionary in Map.data.quests:
		var at := _stage(q.id)
		if at < 0:
			continue
		var over: bool = at >= q.steps.size()
		out.append({"id": q.id, "name": q.name, "from": q.from, "step": "" if over else _fill(q.id, q.steps[at]), "done": q.done if over else ""})
	return out


## Which of its steps a quest is at: -1 = you don't know of it (yet), past the last one = done.
static func _stage(id: String) -> int:
	match id:
		"letter":
			return Game.orders - 1
		"parcel":
			if Map.data.orders.parcel.upgrade in Game.upgrades:
				return 3
			if Game.parcel:
				return 2
			return -1 if Game.orders < 3 else 1 if 2 in Game.soldiers else 0
		"rounds":
			return 0 if Game.mail else -1      # a new one every day, so it is never done for good
		"clock":
			return Game.errand - 1
		"rats":
			return -1 if not int(Map.data.howard.id) in Game.heard else maxi(1 if Game.errand else 0, _in_the_hideout())
		"yam":
			return preload("res://village/farm.gd").stage()
		"boat":
			return _heard_so_far(Map.data.pond.ids, ["asked", "free", "done"])
	return -1


## The later steps of "rats": 2 = the door is open, 3 = both pages, 4 = the boss is beaten, 5 = you have the parts, 6 = it flies, 7 = done.
static func _in_the_hideout() -> int:
	var ids: Dictionary = Map.data.hideout.ids
	var has := func(n: String) -> bool: return int(ids[n]) in Game.heard
	if has.call("lesson"):
		return 7
	if Map.data.hideout.upgrade in Game.upgrades:
		return 6
	if has.call("parts"):
		return 5
	if has.call("boss"):
		return 4
	return 0 if not has.call("door") else 3 if has.call("clocks") and has.call("rocks") else 2


## For a favour whose steps are ids in Game.heard: the furthest one that is there.
static func _heard_so_far(ids: Dictionary, steps: Array) -> int:
	for i in range(steps.size() - 1, -1, -1):
		if int(ids[steps[i]]) in Game.heard:
			return i
	return -1


static func _fill(id: String, text: String) -> String:
	return text.format([Game.mail if id == "rounds" else str(Game.soldiers.size())], "{}")


func _ready() -> void:
	layer = 3
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_TOP_WIDE)
	center.offset_top = 16
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	panel = Kit.toy_board(Kit.ORANGE)
	panel.custom_minimum_size.x = 700
	panel.visible = false
	center.add_child(panel)
	list = VBoxContainer.new()
	list.add_theme_constant_override("separation", 12)
	panel.add_child(list)
	line = PanelContainer.new()
	line.add_theme_stylebox_override("panel", Kit.note(Kit.ORANGE, 7))
	line.position = Vector2(24, 74)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.visible = false
	add_child(line)
	var words := VBoxContainer.new()
	words.add_theme_constant_override("separation", 1)
	line.add_child(words)
	line_name = Kit.label("", 13)
	line_name.add_theme_font_override("font", Kit.bold())
	words.add_child(line_name)
	line_step = Kit.label("", 13)
	line_step.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	line_step.custom_minimum_size.x = 250
	words.add_child(line_step)
	_watch.call_deferred()


## Whatever else opens closes this.
func _watch() -> void:
	for n in OTHERS:
		var other: Control = get_node("../" + n).panel
		other.visibility_changed.connect(func() -> void:
			if other.visible:
				panel.visible = false)


func toggle() -> void:
	if not panel.visible:
		if not visible or Game.in_battle:
			return
		for n in OTHERS:
			get_node("../" + n).panel.visible = false
		_refresh()
	panel.visible = not panel.visible


func _refresh() -> void:
	for c in list.get_children():
		list.remove_child(c)
		c.queue_free()
	var head := HBoxContainer.new()
	var title := Kit.label("Quests", 26)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	var close := Kit.block("Close", 16, Kit.ORANGE)
	close.pressed.connect(toggle)
	head.add_child(close)
	list.add_child(head)
	var known := all()
	var now := known.filter(func(q: Dictionary) -> bool: return q.done == "")
	var over := known.filter(func(q: Dictionary) -> bool: return q.done != "")
	if now.is_empty():
		list.add_child(_text("Nothing to do right now. Talk to people, somebody may need a hand.", 17))
	for q: Dictionary in now:
		list.add_child(_open_quest(q))
	if over:
		list.add_child(Kit.rule())
		list.add_child(Kit.label("Done", 18))
	for q: Dictionary in over:
		var words := VBoxContainer.new()
		words.add_theme_constant_override("separation", 0)
		words.add_child(Kit.label("✓  " + q.name, 17))
		words.add_child(_text(q.done, 15))
		list.add_child(words)
	panel.reset_size()


func _text(text: String, size: int) -> Label:
	var l := Kit.label(text, size)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = 400
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


func _open_quest(q: Dictionary) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	var face := Kit.framed(Kit.picture(Kit.item(q.from), 64), 2)
	face.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	row.add_child(face)
	var words := VBoxContainer.new()
	words.add_theme_constant_override("separation", 2)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.add_child(Kit.label(q.name, 20))
	words.add_child(_text(q.step, 17))
	row.add_child(words)
	var on: bool = Game.follow == q.id
	var b := Kit.block("On screen" if on else "Show on screen", 15, Kit.ORANGE)
	Kit.paint(b, Kit.ORANGE, on)
	b.custom_minimum_size.x = 140
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.pressed.connect(func() -> void:
		Game.follow = "" if on else q.id
		Game.save_game()
		_refresh())
	row.add_child(b)
	return row


func _process(_delta: float) -> void:
	var q := {}
	if Game.follow and not Game.in_battle and not panel.visible and not get_node("../Title").visible \
			and not OTHERS.any(func(n: String) -> bool: return get_node("../" + n).panel.visible):
		for k in all():
			if k.id == Game.follow and k.step:
				q = k
	line.visible = not q.is_empty()
	if line.visible and (line_name.text != q.name or line_step.text != q.step):
		line_name.text = q.name
		line_step.text = q.step
		line.reset_size()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode == KEY_J or (event.physical_keycode == KEY_ESCAPE and panel.visible):
			toggle()
			get_viewport().set_input_as_handled()

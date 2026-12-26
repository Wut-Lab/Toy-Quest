extends CanvasLayer
## Howard's menu, and that of anybody else with something to offer: talk to him and pick a lesson, or leave. The lessons themselves are in the village map (layout.py).
## Hearing enough of them opens the path (see village/gate.gd).

const Kit := preload("res://ui_kit.gd")
const LEAVE_AT := 2.6                 ## walk this far away from him and the menu closes

var player: Node3D
var teacher: Node3D
var panel: PanelContainer
var title: Label
var text: Label
var hint: Label
var row: HBoxContainer
var picked := -1


func _ready() -> void:
	layer = 3
	var bottom := VBoxContainer.new()     # low on the screen, so that you can still see him
	bottom.set_anchors_preset(Control.PRESET_FULL_RECT)
	bottom.offset_bottom = -24
	bottom.alignment = BoxContainer.ALIGNMENT_END
	bottom.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bottom)
	panel = Kit.panel()
	panel.custom_minimum_size.x = 700
	panel.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	panel.visible = false
	bottom.add_child(panel)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 10)
	panel.add_child(list)
	var head := HBoxContainer.new()
	title = Kit.label("", 24)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	hint = Kit.label("", 15)
	head.add_child(hint)
	list.add_child(head)
	text = Kit.label("", 19)
	text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	text.custom_minimum_size.y = 84       # room for the longest one, so the buttons stay put
	list.add_child(text)
	row = HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	list.add_child(row)
	get_parent().switched.connect(func(p: Node3D) -> void: player = p)


## Called by talk.gd: open it, or close it again.
func toggle(who: Node3D) -> void:
	if panel.visible:
		close()
		return
	teacher = who
	picked = -1
	get_node("../Menu").close()
	for other in ["Inventory", "ToyBox", "Workbench", "Shop"]:
		get_node("../" + other).panel.visible = false
	panel.visible = true
	_refresh()


## How many of his lessons you have heard.
static func count(who: Node3D) -> int:
	return who.lessons.filter(func(x): return int(x.get("id", -1)) in Game.heard).size()


func close() -> void:
	panel.visible = false


func pick(i: int) -> void:
	picked = i
	teacher.talk(player)
	if teacher.lessons[i].has("duel"):    # a friendly battle instead
		close()
		get_node("../Village/Friends").play(teacher)
		return
	var id := int(teacher.lessons[i].id)
	if not id in Game.heard:
		Game.heard.append(id)
		Game.save_game()
	_refresh()


func _refresh() -> void:
	title.text = teacher.line.get_slice(":", 0)
	text.text = teacher.greet if picked < 0 else teacher.lessons[picked].text
	var more: int = int(teacher.block.get("needs", 0)) - count(teacher)
	hint.text = "Hear %d more %s" % [more, teacher.block.hint] if more > 0 else ""
	for c in row.get_children():
		row.remove_child(c)
		c.queue_free()
	for i in teacher.lessons.size():
		var b := _button(teacher.lessons[i].title + ("  ✓" if int(teacher.lessons[i].get("id", -1)) in Game.heard else ""), pick.bind(i))
		if i == picked:
			b.add_theme_stylebox_override("normal", b.get_theme_stylebox("pressed"))
			b.add_theme_stylebox_override("hover", b.get_theme_stylebox("pressed"))
	_button(teacher.leave, close)


func _button(label: String, what: Callable) -> Button:
	var b := Kit.button(label, 18)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.pressed.connect(what)
	row.add_child(b)
	return b


func _process(_delta: float) -> void:
	if not panel.visible:
		return
	if not is_instance_valid(teacher) or player.global_position.distance_to(teacher.global_position) > LEAVE_AT:
		close()
		return
	teacher.look_at_body = player         # he waits and looks at you
	teacher.wait = maxf(teacher.wait, 0.5)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_ESCAPE and panel.visible:
		close()
		get_viewport().set_input_as_handled()

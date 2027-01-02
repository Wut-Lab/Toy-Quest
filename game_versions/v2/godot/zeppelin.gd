extends CanvasLayer
## Fast travel with the Mini-Zeppelin ("Z", or Mini-Zeppelin in the menu): a map of the world with a pin for every place it flies to.
## Only out of doors, and not in the middle of something. The map is a picture taken from above (icons/world_map.webp, world_map.gd);
## where the pins stand is in the map data ("hideout" > "fly", hideout_plan.py). The web page has the same in zeppelin.js.

const Kit := preload("res://ui_kit.gd")
const Map := preload("res://village/village_map.gd")
const Hideout := preload("res://village/hideout.gd")
const Ship := preload("res://mini_zeppelin.glb")
const MAP := preload("res://icons/world_map.webp")
const OTHERS: Array[String] = ["Menu", "Inventory", "ToyBox", "Workbench", "Quests", "Shop", "Lessons"]      ## one thing open at a time
const WIDE := 840.0                   ## the map's width on the screen
const FLIGHT := 1.5                   ## seconds from one pin to another

var panel: PanelContainer
var chart: Control                    ## the map, with the pins on it
var hint: Label
var close: Button
var little: TextureRect               ## the ship on the map
var f: Dictionary = Map.data.hideout.fly
var _pins: Array[Button] = []
var _then := Callable()               # Howard is showing you around: what happens when you close it
var _away := false                    # it is flying


func _ready() -> void:
	layer = 3
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	panel = Kit.toy_board(Kit.BLUE)
	panel.visible = false
	center.add_child(panel)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 8)
	panel.add_child(list)
	var head := HBoxContainer.new()
	var title := Kit.label(f.title, 26)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	close = Kit.block("Close", 16, Kit.BLUE)
	close.pressed.connect(toggle)
	head.add_child(close)
	list.add_child(head)
	chart = Control.new()
	chart.custom_minimum_size = Vector2(WIDE, WIDE * MAP.get_height() / MAP.get_width())
	var paper := TextureRect.new()
	paper.texture = MAP
	paper.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	paper.set_anchors_preset(Control.PRESET_FULL_RECT)
	chart.add_child(paper)
	list.add_child(Kit.framed(chart, 4))
	for p: Array in f.places:
		var b := Kit.block(p[0], 15, Kit.RED)
		b.pressed.connect(fly.bind(p))
		chart.add_child(b)
		_pins.append(b)
	little = Kit.picture(Kit.item(Map.data.hideout.upgrade), 64)
	little.mouse_filter = Control.MOUSE_FILTER_IGNORE
	chart.add_child(little)
	hint = Kit.label("", 17)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	list.add_child(hint)
	_watch.call_deferred()


## Whatever else opens closes this.
func _watch() -> void:
	for n in OTHERS:
		var other: Control = get_node("../" + n).panel
		other.visibility_changed.connect(func() -> void:
			if other.visible and not _away:
				panel.visible = false)


func owned() -> bool:
	return Map.data.hideout.upgrade in Game.upgrades


func _player() -> CharacterBody3D:
	return get_parent().get_node(get_parent().players[get_parent().active])


## Where a place of the world is on the chart.
func _on_chart(x: float, z: float) -> Vector2:
	var v: Array = f.view
	return Vector2((x - v[0]) / (v[1] - v[0]), (z - v[2]) / (v[3] - v[2])).clamp(Vector2.ZERO, Vector2.ONE) * chart.custom_minimum_size


func toggle() -> void:
	if _away:
		return
	if panel.visible:
		panel.visible = false
		var then := _then
		_then = Callable()
		if then.is_valid():
			then.call()
		return
	if not visible or not owned() or Game.in_battle or not _free():
		return
	_open()


## Is he somewhere it can land?
func _free() -> bool:
	var p := _player()
	if get_node("../Doors").busy or get_node("../Benches").busy or not p.controlled:
		return false
	if p.global_position.x > Map.INDOORS:
		get_node("../Menu").close()
		get_node("../Inventory").show_toast(f.indoors, 3.5)
		return false
	return true


func _open() -> void:
	for n in OTHERS:
		get_node("../" + n).panel.visible = false
	var at := _player().global_position
	hint.text = f.lesson if _then.is_valid() else f.hint
	close.text = f.got if _then.is_valid() else "Close"
	var mine := _on_chart(at.x, at.z)
	little.position = mine - little.custom_minimum_size * Vector2(0.5, 0.8)
	for i in _pins.size():
		var p: Array = f.places[i]
		var b := _pins[i]
		b.reset_size()
		b.disabled = _then.is_valid()
		b.visible = p.size() < 5 or int(p[4]) in Game.heard      # a place to find on foot first
		b.position = (_on_chart(p[1], p[2]) - Vector2(b.size.x * 0.5, -10.0)).clamp(Vector2(4, 4), chart.custom_minimum_size - b.size - Vector2(4, 4))
	panel.visible = true


## Howard shows you the map. It can't be used yet; then = what he does when you close it.
func show_around(then: Callable) -> void:
	_then = then
	_open()


func fly(to: Array) -> void:
	if _away:
		return
	_away = true
	Sound.play("wind")
	hint.text = "Off to %s!" % to[0]
	var end := _on_chart(to[1], to[2]) - little.custom_minimum_size * Vector2(0.5, 0.8)
	little.flip_h = end.x < little.position.x
	var start := little.position
	var tw := create_tween()
	tw.tween_method(func(k: float) -> void: little.position = start.lerp(end, k) - Vector2(0, 34.0 * sin(k * PI)), 0.0, 1.0, FLIGHT).set_trans(Tween.TRANS_SINE)
	await tw.finished
	var doors: Node = get_node("../Doors")
	var me := _player()
	doors.busy = true
	me.controlled = false
	panel.visible = false                 # the game goes on
	await doors._fade(1.0, 0.25, 0.0)
	var at := Vector3(to[1], Map.climb(to[1], to[2]) + 0.1, to[2])
	me.heading = deg_to_rad(to[3])
	me.global_position = doors._clear_spot(me, at, Vector3(0.9, 0, 0))
	me.velocity = Vector3.ZERO
	me.reset_physics_interpolation()
	var rig := get_node("../CameraRig")
	rig.set_target(me)
	rig.arrive()
	var ship: Node3D = Ship.instantiate()
	get_parent().add_child(ship)
	ship.global_position = me.global_position + Vector3(0.0, 2.9, 0.0)
	ship.scale = Vector3.ONE * 1.25
	ship.rotation.y = me.heading + 0.9
	await get_tree().create_timer(0.15).timeout
	doors._fade(0.0, 0.35, 0.0)
	Hideout.leave(ship)
	doors.busy = false
	me.controlled = true
	_away = false
	get_parent().save_here()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode == KEY_Z or (event.physical_keycode in [KEY_ESCAPE, KEY_E] and panel.visible):
			toggle()
			get_viewport().set_input_as_handled()

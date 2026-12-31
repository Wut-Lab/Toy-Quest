extends Node3D
## Tin's errand. A grandfather clock fell across the back door of his shop, and he only lets somebody help him whom his friend
## Brass has vouched for. Brass lives up the snowy pass, behind the barrier between the two castle towers.
## Game.errand: 0 = not asked yet, 1 = off to Brass, 2 = on the way back with his note, 3 = the clock stands again, the back door is free.
## The words and places are in the map ("errand", layout.py). The web page has the same in errand.js.

const Map := preload("res://village/village_map.gd")
const SWING := 1.55                   ## radians the barrier opens
const FAR := 4.0                      ## metres: further away from him you are not listening any more

var orders: Node                      ## orders.gd: it lets people say several lines
var pole: Node3D                      ## the barrier's pole and the flames of Brass's fire; the village hands them over
var flame: Node3D
var rat: Node                         ## pass_rat.gd: the rat soldier on that road
var _pole_box: StaticBody3D
var _open := false
var _clocks := {}                     # "down" and "up": [the part of the room, what you bump into]
var _shown := ""
var _time := 0.0
@onready var e: Dictionary = Map.data.errand


func _ready() -> void:
	var gate := Node3D.new()
	gate.position = Vector3(e.bar.at[0], 0, e.bar.at[1])
	gate.rotation.y = deg_to_rad(e.bar.rot)
	gate.scale = Vector3.ONE * e.bar.s
	gate.add_child(pole)
	add_child(gate)
	_pole_box = _solid(gate.position, Vector3(0.5, 3.0, e.bar.half * 2.0))
	flame.position = Vector3(e.fire[0], e.fire[1], e.fire[2])
	for m: MeshInstance3D in flame.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(flame)


func _solid(at: Vector3, size: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	var c := CollisionShape3D.new()
	c.shape = BoxShape3D.new()
	c.shape.size = size
	body.add_child(c)
	body.position = at + Vector3(0, size.y * 0.5, 0)
	add_child(body)
	return body


func _room() -> Node:
	return get_tree().current_scene


func _player() -> CharacterBody3D:
	return _room().get_node(_room().players[_room().active])


func _somebody(n: String) -> Node3D:
	return get_parent().get_node(NodePath(n))


func _process(delta: float) -> void:
	if _room() == null or not _room().has_node("Doors"):
		return
	_time += delta
	flame.scale = Vector3(1.0 + 0.05 * sin(_time * 7.0), 1.0 + 0.11 * sin(_time * 9.3) + 0.06 * sin(_time * 15.1), 1.0 + 0.05 * cos(_time * 8.1))
	flame.rotation.y = 0.12 * sin(_time * 3.7)
	_place_clock()
	_watch_bar()


## The clock lies across the back door, or stands by the counter.
func _place_clock() -> void:
	var now := "up" if Game.errand >= 3 else "down"
	if now == _shown:
		return
	_shown = now
	if _clocks.is_empty():
		var shop: Node3D = _room().get_node("Doors").room_of("ClockShop")
		for k: String in ["down", "up"]:
			var b: Array = e.clock[k]
			_clocks[k] = [shop.find_child("Clock" + k.capitalize(), true, false), _solid(Vector3(e.clock.x + b[0], 0, b[1]), Vector3(b[2] * 2.0, b[4], b[3] * 2.0))]
	for k: String in _clocks:
		_clocks[k][0].visible = k == now
		_clocks[k][1].process_mode = Node.PROCESS_MODE_INHERIT if k == now else Node.PROCESS_MODE_DISABLED      # (disabled = not solid)


## The two sentries let you through once Tin has sent you.
func _watch_bar() -> void:
	if Game.errand == 0:
		if _open:                         # another game was loaded
			_open = false
			pole.rotation.y = 0.0
			_pole_box.process_mode = Node.PROCESS_MODE_INHERIT
		return
	var p := _player().global_position
	if _open or Game.in_battle or Vector2(p.x - e.bar.at[0], p.z - e.bar.at[1]).length() > e.bar.near:
		return
	_open = true
	_pole_box.process_mode = Node.PROCESS_MODE_DISABLED
	create_tween().tween_property(pole, "rotation:y", SWING, 1.1).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	Sound.play("door")
	if Game.errand == 1 and p.x < e.bar.at[0]:
		_speak(e.guards[0], [e.open])


# ---------- the back door ----------

## Does the clock lie in the way of this door? Only from the inside: whoever is behind the shop can always get back in.
func blocks(door: Dictionary) -> bool:
	return Game.errand < 3 and door.out == e.clock.door


func stuck() -> void:
	Sound.play("bonk")
	_speak(e.from, [e.stuck])


func squeezed_past(door: Dictionary) -> void:
	if Game.errand < 3 and door["in"] == e.clock.door:
		_toast(e.squeeze)


# ---------- talking ----------

func _toast(text: String) -> void:
	_room().get_node("Inventory").show_toast(text, 4.0)


func _speak(who: String, lines: Array, then := Callable()) -> void:
	orders.speak(_somebody(who), lines, then)


## What the guards and the rat soldier in this story answer when you talk to them; "" = nothing to do with it (now).
func answer(who: Node3D) -> String:
	if who == rat.rat:
		return rat.answer()
	var n := String(who.name)
	if n in e.guards:
		return "" if Game.errand == 0 else n + ": " + e.guard[e.guards.find(n)]
	return ""


## Tin and Brass tell their story in the window at the bottom, a page at a time. Returns false when it is somebody else.
func tells(who: Node3D) -> bool:
	var n := String(who.name)
	if n == e.from:
		match Game.errand:
			0:
				if _asked_before():
					_story(e.from, [e.again], _ask_tin, "Next")
				else:
					Game.heard.append(int(e.id))
					_story(e.from, e.ask, _ask_tin, "Next")
			1:
				_story(e.from, [e.where])
			2:
				_story(e.from, e.read, _lift, "Ready!")
			_:
				_story(e.from, [e.done, who.line.get_slice(": ", 1)])
		return true
	if n == e.to:
		match Game.errand:
			0, 1:
				_story(e.to, [e.hush], _ask_brass.bind(0) if Game.errand else Callable(), "..." if Game.errand else "Bye")
			2:
				_story(e.to, [e.after])
			_:
				_story(e.to, [e.told])
		return true
	return false


func _story(who: String, pages: Array, then := Callable(), last := "Bye") -> void:
	_room().get_node("Lessons").story(_somebody(who), pages, then, last)


func _asked_before() -> bool:
	return int(e.id) in Game.heard


func _ask_tin() -> void:
	_room().get_node("Lessons").ask(_somebody(e.from), e.please, [[e.yes, _accept], [e.no, _story.bind(e.from, [e.later])]])


func _accept() -> void:
	Game.errand = 1
	Game.save_game()
	Sound.play("item")
	_story(e.from, e.go, _toast.bind(e.got), "I'm off!")


## Brass lets you explain, one thing at a time.
func _ask_brass(i: int) -> void:
	var said: String = e.well if i == 0 else e.tell[i - 1][1]
	var next := _ask_brass.bind(i + 1) if i + 1 < e.tell.size() else _story.bind(e.to, [e.tell[i][1]] + e.note, _take_note, "Take the note")
	_room().get_node("Lessons").ask(_somebody(e.to), said, [[e.tell[i][0], next], [e.leave, Callable()]])


func _take_note() -> void:
	Game.errand = 2
	Game.save_game()
	Sound.play("item")
	_toast(e.noted)


## He takes the top, you take the bottom. It happens while the screen is dark.
func _lift() -> void:
	var me := _player()
	var tin := _somebody(e.from)
	var doors: Node = _room().get_node("Doors")
	if doors.busy or doors.home() != "ClockShop":
		return
	doors.busy = true
	me.controlled = false
	me.guided = true
	_room().set_process(false)
	_room().set_process_unhandled_input(false)
	orders.say(tin, tin.name + ": " + e.lift, 2.0)
	await get_tree().create_timer(1.1).timeout
	await doors._fade(1.0, 0.4, 0.0)
	Sound.play("bonk")
	Game.errand = 3
	_place_clock()
	me.global_position = doors._clear_spot(me, Vector3(e.clock.x + e.clock.up[0] + 1.15, 0.03, e.clock.up[1] + 0.35), Vector3.BACK)
	me.heading = -PI / 2.0
	me.velocity = Vector3.ZERO
	me.reset_physics_interpolation()
	await get_tree().create_timer(0.6).timeout
	Sound.play("upgrade")
	await doors._fade(0.0, 0.5, 0.0)
	me.guided = false
	me.controlled = true
	_room().set_process(true)
	_room().set_process_unhandled_input(true)
	doors.busy = false
	_room().save_here()
	_story(e.from, e.up, _toast.bind(e.free))

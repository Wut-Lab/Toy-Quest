extends Node
## Benches: come up to one and the action key (E) makes him sit down. E, Space or walking off gets him up again.
## There is room for two on each, and he stays seated when you switch to another nutcracker.

const Map := preload("res://village/village_map.gd")
const Switcher := preload("res://character_switcher.gd")
const REACH := 1.2                    ## how near a place on the bench you must be
const SEAT := Vector3(0, -0.05, 0.07)      ## where his feet would be while he sits, seen from the bench
const FRONT := 0.72                   ## he stands this far in front of it before sitting and after getting up

var seats: Array[Dictionary] = []     # {at, rot, side}
var kept: Array[Dictionary] = []      # those of them that are never free
var offer := {}
var busy := false                     # sitting down or getting up
var player: CharacterBody3D
var card: Button


func _ready() -> void:
	add_to_group(&"talk")                 # E asks this group first, then bonks
	var layer := CanvasLayer.new()
	layer.layer = 2
	add_child(layer)
	card = Switcher.make_card("Sit   E")
	card.pressed.connect(talk)
	layer.add_child(card)
	get_parent().switched.connect(func(p: Node3D) -> void: player = p)
	for b in Map.data.benches:
		for side in [-0.45, 0.45]:
			seats.append({"at": Vector3(b[0], b[3] if b.size() > 3 else 0.0, b[1]), "rot": deg_to_rad(b[2]), "side": side})
	for n in Map.data.npcs.filter(func(q: Dictionary) -> bool: return q.has("sits")):      # a denizen who sits there all day keeps that place
		for s in seats:
			for at: Array in Map.data.bertram.spots.get(n.name, n.route):      # (Bertram has one in the city as well)
				var d := _spot(s, SEAT) - Vector3(at[0], 0, at[1])
				if Vector2(d.x, d.z).length() < 0.3:
					kept.append(s)


func _spot(s: Dictionary, out: Vector3) -> Vector3:
	return s.at + (out + Vector3(s.side, 0, 0)).rotated(Vector3.UP, s.rot)


## He sits there from the start: 'side' 0 is the left half of the bench, 1 the right.
func put(me: CharacterBody3D, bench: int, side: int) -> void:
	_seat(me, seats[bench * 2 + side])


func _seat(me: CharacterBody3D, s: Dictionary) -> void:
	me.seat = s
	me.guided = true
	me.sit = 1.0
	me.heading = s.rot
	me.global_position = _spot(s, SEAT)
	me.reset_physics_interpolation()


## He sat here when the game was saved. Returns false when there is no free place on a bench any more.
func put_near(me: CharacterBody3D, at: Vector3) -> bool:
	var taken := get_tree().get_nodes_in_group(&"nutcrackers").map(func(n: Node) -> Dictionary: return n.seat)
	for i in seats.size():
		if _spot(seats[i], SEAT).distance_to(at) < 0.3 and seats[i] not in taken and seats[i] not in kept:
			put(me, i >> 1, i & 1)
			return true
	return false


## Two nutcrackers change places, seats included.
func trade(a: CharacterBody3D, b: CharacterBody3D) -> void:
	var was := [a, b].map(func(n: CharacterBody3D) -> Array: return [n.global_position, n.heading, n.velocity, n.seat])
	for i in 2:
		var n: CharacterBody3D = [a, b][i]
		var to: Array = was[1 - i]
		hop_off(n)
		if to[3]:
			_seat(n, to[3])
		else:
			n.global_position = to[0]
			n.heading = to[1]
			n.velocity = to[2]
			n.reset_physics_interpolation()


## Sit down or get up. Returns false when there is no bench here.
func talk() -> bool:
	if busy or Game.in_battle or player == null:
		return false
	if player.seat:
		_get_up()
		return true
	if offer.is_empty():
		return false
	_sit_down(offer)
	return true


## The nearest free place within reach, or nothing.
func _closest(reach: float) -> Dictionary:
	var taken := get_tree().get_nodes_in_group(&"nutcrackers").map(func(n: Node) -> Dictionary: return n.seat)
	var best := {}
	for s in seats:
		var d := _spot(s, Vector3(0, 0, 0.5)) - player.global_position
		if Vector2(d.x, d.z).length() < reach and absf(d.y) < 0.6 and s not in taken and s not in kept:
			reach = Vector2(d.x, d.z).length()
			best = s
	return best


## Is a free place closer than this? Then E sits down instead of talking to somebody who stands further away.
func nearer(than: float) -> bool:
	return player != null and not busy and not Game.in_battle and player.seat.is_empty() and player.is_on_floor() \
			and get_node("../Doors").offer.is_empty() and not _closest(minf(than, REACH)).is_empty()


func _process(_delta: float) -> void:
	offer = {}
	if player and not busy and not Game.in_battle and not get_node("../Doors").busy:
		if player.seat:
			for k in [KEY_W, KEY_A, KEY_S, KEY_D, KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_SPACE]:
				if Input.is_physical_key_pressed(k):
					_get_up()
					break
		elif get_node("../Talk").nearby == null and get_node("../Doors").offer.is_empty() and player.is_on_floor():
			offer = _closest(REACH)
	var cam := get_viewport().get_camera_3d()
	card.visible = false
	if offer and cam:
		var at := _spot(offer, Vector3(0, 1.25, 0))
		if not cam.is_position_behind(at):
			card.visible = true
			card.reset_size()
			card.position = cam.unproject_position(at) - Vector2(card.size.x * 0.5, card.size.y)


func _hold(on: bool) -> void:             # no switching to another nutcracker halfway
	busy = on
	get_parent().set_process(not on)
	get_parent().set_process_unhandled_input(not on)
	get_parent().card.visible = false


func _move(me: CharacterBody3D, to: Vector3, heading: float, sit: float, time: float) -> void:
	var from := me.global_position
	var h: float = me.heading
	var s: float = me.sit
	var tw := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	tw.tween_method(func(k: float) -> void:
		me.global_position = from.lerp(to, k)
		me.heading = lerp_angle(h, heading, minf(1.0, k * 1.6))
		me.sit = lerpf(s, sit, k), 0.0, 1.0, time).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await tw.finished


func _sit_down(s: Dictionary) -> void:
	_hold(true)
	var me := player
	me.guided = true
	me.seat = s
	var front := _spot(s, Vector3(0, 0, FRONT))
	me.puppet_walk = true
	await _move(me, front, s.rot, 0.0, maxf(0.35, me.global_position.distance_to(front) / 1.3))
	me.puppet_walk = false
	await _move(me, _spot(s, SEAT), s.rot, 1.0, 0.45)
	get_node("../CameraRig").look_at_face()
	_hold(false)


func _get_up() -> void:
	_hold(true)
	var me := player
	await _move(me, _spot(me.seat, Vector3(0, 0, FRONT)), me.heading, 0.0, 0.4)
	hop_off(me)
	_hold(false)


## Off the bench at once (a battle starts, or he has just got up).
func hop_off(me: CharacterBody3D) -> void:
	if me.seat.is_empty():
		return
	me.global_position = _spot(me.seat, Vector3(0, 0.03, FRONT))
	me.velocity = Vector3.ZERO
	me.seat = {}
	me.sit = 0.0
	me.reset_physics_interpolation()
	me.guided = false

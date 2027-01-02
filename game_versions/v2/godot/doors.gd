extends Node3D
## The doors of the houses. Come up to one and the action key (E) opens it: he steps out of its way, it swings open and he walks in.
## The station's two doors, on the square and on the platform, lead into its waiting room (station_inside.glb) and out again; the
## log house on the square has a room of its own too (house_inside.glb), and so do the players' own house and the three homes on the
## village's east road (homes.py), and the post office, the tower and the shops of the town (town_rooms.py). The tower's floors are rooms of
## their own, joined by stairs: those work like a door without a leaf. So does the dark forest
## behind Clock Repair (forest.py), but there you just walk in; it is a "room" without walls. Every other house is locked. All rooms stand far away in the same world. Light and sky follow
## whoever you are controlling.

const Map := preload("res://village/village_map.gd")
const Insides := {"station_inside": preload("res://station_inside.glb"), "house_inside": preload("res://house_inside.glb"),
		"pip_inside": preload("res://pip_inside.glb"), "maple_inside": preload("res://maple_inside.glb"), "figgy_inside": preload("res://figgy_inside.glb"),
		"ours_inside": preload("res://ours_inside.glb"), "howard_inside": preload("res://howard_inside.glb"), "huthall_inside": preload("res://huthall_inside.glb"), "hutclocks_inside": preload("res://hutclocks_inside.glb"),
		"hutrocks_inside": preload("res://hutrocks_inside.glb"), "hutboss_inside": preload("res://hutboss_inside.glb"), "post_inside": preload("res://post_inside.glb"),
		"tower1_inside": preload("res://tower1_inside.glb"), "tower2_inside": preload("res://tower2_inside.glb"), "tower3_inside": preload("res://tower3_inside.glb"), "shop_inside": preload("res://shop_inside.glb"),
		"clockshop_inside": preload("res://clockshop_inside.glb"), "forest_inside": preload("res://forest_inside.glb"),
		"market_inside": preload("res://market_inside.glb"), "clocktower_inside": preload("res://clocktower_inside.glb"), "hickory_inside": preload("res://hickory_inside.glb"),
		"clocktop_inside": preload("res://clocktop_inside.glb"), "nine1_inside": preload("res://nine1_inside.glb"), "nine2_inside": preload("res://nine2_inside.glb"), "nine3_inside": preload("res://nine3_inside.glb"),
		"repair_inside": preload("res://repair_inside.glb"), "nightshop_inside": preload("res://nightshop_inside.glb"),
		"dill_inside": preload("res://dill_inside.glb"), "heather_inside": preload("res://heather_inside.glb"), "thistle_inside": preload("res://thistle_inside.glb")}
const Switcher := preload("res://character_switcher.gd")

const INDOORS := 260.0                ## from this x on you are in one of the rooms
const REACH := 1.4                    ## how near the doorstep you must be
const OPEN := 1.5                     ## radians the door swings
const ASIDE := Vector2(0.45, 1.35)    ## where he waits while it swings: to the right, metres from the door
const STEEP := 0.94                   ## metres the stairs climb for every metre forward
const LADDER := 1.3                   ## metres up a ladder for every step he would have walked, and down through a hatch
const HATCH := 0.4                    ## how far over the hatch he goes first
const TRIP := 0.65                    ## so near its edge the dark forest takes him in
const GATE_OUT := 1.7                 ## and so far from it he comes out
const PACE := 1.5                     ## m/s while he is guided through

var doors: Array[Dictionary] = []     # {leaf, at, rot, wall, stand, front, top, in, out}, gate: no door but a way into the dark forest; in = the door of the room this one leads to, out = the way back; neither: locked
var offer := {}                       # the door you would open
var busy := false                     # somebody is on his way through a door
var player: CharacterBody3D
var card: Button
var fade: ColorRect
var inside := false
var _near := {}                       # nearest door and how far it is, before villagers and the stall have their say
var _dist := INF
var _rooms: Array[Dictionary] = []    # the furnished rooms: {size, node, sides}; sides = the walls: [parts, how far the wall is, the way it lies]
var _here := -1                       # which of them you are in
var _far := 0.0                       # how far the camera sees outdoors
var _outdoors: Environment
var _indoors: Environment
var _dark: Environment                # for a place with "light": "dark": the forest
@onready var errand: Node = $"../Village/Errand"
@onready var hideout: Node = $"../Village/Hideout"
@onready var sky: WorldEnvironment = $"../WorldEnvironment"
@onready var sun: DirectionalLight3D = $"../KeyLight"
@onready var _sun_out := [sun.rotation, sun.light_energy, sun.light_color]


func _ready() -> void:
	add_to_group(&"talk")                 # E asks this group first, then bonks
	var layer := CanvasLayer.new()
	layer.layer = 2
	add_child(layer)
	card = Switcher.make_card("Open door   E")
	card.pressed.connect(talk)
	layer.add_child(card)
	var top := CanvasLayer.new()
	top.layer = 6
	add_child(top)
	fade = ColorRect.new()
	fade.color = Color(0.9, 0.97, 1.0, 0.0)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	top.add_child(fade)
	get_parent().switched.connect(func(p: Node3D) -> void: player = p)
	var kit := Map.kit()
	for d in Map.data.doors:
		if d.has("gate"):
			_gate(Vector3(d.at[0], d.y, d.at[1]), deg_to_rad(d.rot), d["in"], "")
		else:
			_house_door(d, kit)
	kit.free()
	_build_light()
	for size: Dictionary in Map.data.rooms:
		_build_inside(size)


# ---------- building ----------

func _house_door(d: Dictionary, kit: Node) -> void:
	var house := Node3D.new()
	house.position = Vector3(d.at[0], d.get("y", 0.0), d.at[1])
	house.rotation.y = deg_to_rad(d.rot)
	add_child(house)
	var leaf := kit.find_child(d.house, true, false).find_children(d.get("leaf", "*Door"), "Node3D", true, false)[0].duplicate() as Node3D
	if d.has("behind"):                   # a door at the back: turned round, it is like any other
		leaf.transform = Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO) * leaf.transform
	leaf.position.x -= d.get("side", 0.0)      # one of two doors: this node stands in front of it, not in the middle of the house
	house.add_child(leaf)
	doors.append({"leaf": leaf, "at": house.position, "rot": house.rotation.y, "wall": d.wall, "stand": d.stand, "front": d.front,
			"top": d.top, "in": d.get("in", ""), "out": ""})
	if d.hw == 0.0:
		return                            # no doorstep: it opens onto the platform
	# the doorstep, with a short slope up to it so he doesn't wade through it
	var pts := PackedVector3Array()
	for x: float in [-d.hw, d.hw]:
		for p in [[d.front + 0.2, 0.0], [d.front - 0.2, d.top], [d.wall, d.top], [d.wall, 0.0]]:
			pts.append(Vector3(x, p[1], p[0]))
	var shape := ConvexPolygonShape3D.new()
	shape.points = pts
	_solid(house, shape, Vector3.ZERO)


## A way into the dark forest: no door, you simply walk in (TRIP) and come out at its other end.
func _gate(at: Vector3, rot: float, leads_in: String, leads_out: String) -> void:
	doors.append({"leaf": null, "at": at, "rot": rot, "wall": 0.0, "stand": 0.0, "front": 0.0, "top": 0.0, "off": GATE_OUT, "gate": true, "in": leads_in, "out": leads_out})


func _solid(parent: Node3D, shape: Shape3D, at: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.position = at
	var c := CollisionShape3D.new()
	c.shape = shape
	body.add_child(c)
	parent.add_child(body)
	return body


func _build_light() -> void:
	_outdoors = sky.environment
	_indoors = Environment.new()
	_indoors.background_mode = Environment.BG_COLOR
	_indoors.background_color = Color(0.2, 0.13, 0.09)
	_indoors.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_indoors.ambient_light_color = Color(1.0, 0.86, 0.7)
	_indoors.ambient_light_energy = 0.5
	_indoors.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_indoors.tonemap_white = 3.0
	_indoors.glow_enabled = true
	_indoors.glow_intensity = 0.5
	_indoors.glow_strength = 0.9
	_indoors.glow_bloom = 0.0
	_indoors.glow_blend_mode = _outdoors.glow_blend_mode
	_indoors.glow_hdr_threshold = 1.0
	_dark = _indoors.duplicate()
	_dark.background_color = Color(0.035, 0.055, 0.085)
	_dark.ambient_light_color = Color(0.52, 0.64, 0.95)
	_dark.ambient_light_energy = 0.42
	_dark.fog_enabled = true
	_dark.fog_light_color = Color(0.035, 0.055, 0.085)
	_dark.fog_density = 0.065
	_dark.fog_sky_affect = 0.0
	_dark.glow_intensity = 0.8


func _build_inside(size: Dictionary) -> void:
	var _station: Node3D = Insides[size.model].instantiate()
	var _sides: Array[Array] = []
	_rooms.append({"size": size, "node": _station, "sides": _sides})
	_station.position = Vector3(size.x, 0, size.z)
	_station.visible = false              # only drawn while you are in it
	add_child(_station)
	for m: MeshInstance3D in _station.find_children("*", "MeshInstance3D", true, false):
		if not m.name in [&"TicketOffice", &"Luggage", &"CoffeeTable", &"Furniture"]:
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF      # the room itself would keep the light out
	for w in [["WallFront", "FrontWay", size.hz, Vector3.BACK], ["WallBack", "BackWay", size.hz, Vector3.FORWARD],
			["WallRight", "RightWay", size.hx, Vector3.RIGHT], ["WallLeft", "LeftWay", size.hx, Vector3.LEFT], ["Ceiling", "", size.tall, Vector3.UP]]:
		_sides.append([[w[0], w[1]].map(func(n: String) -> Node: return _station.find_child(n, true, false) if n else null).filter(func(n: Node) -> bool: return n != null), w[2], w[3]])
		var s := BoxShape3D.new()
		s.size = Vector3(size.hx * 2 + 2, 6, size.hz * 2 + 2) * (Vector3.ONE - w[3].abs()) + w[3].abs()
		_solid(_station, s, w[3] * (w[2] + 0.5) + Vector3(0, 0.0 if w[3] == Vector3.UP else 2.5, 0))
	if size.has("sides"):                 # an eight-sided room: its corners are walls as well (what stops you there is in the map's solid boxes)
		for z in ["Front", "Back"]:
			for x in ["Left", "Right"]:
				_sides.append([[_station.find_child("Wall" + z + x, true, false)], size.hx, Vector3(1 if x == "Right" else -1, 0, 1 if z == "Front" else -1).normalized()])
	var ground := BoxShape3D.new()
	ground.size = Vector3(size.hx * 2 + 2, 1, size.hz * 2 + 2)
	_solid(_station, ground, Vector3(0, -0.5, 0))
	for n: String in size.ways:
		_room_door(_station, size, n, "", size.ways[n])
	for n: String in size.get("leads", {}):      # a door that leads on into another room
		_room_door(_station, size, n, size.leads[n], "")
	for n: String in size.get("gates", {}):      # [x, z, the way you face as you come out of it]
		var g: Array = size.gates[n]
		_gate(_station.position + Vector3(g[0], 0, g[1]), deg_to_rad(g[2]), "", n)
	for s: Dictionary in size.get("stairs", []):
		doors.append({"leaf": null, "at": _station.position + Vector3(s.at[0], 0, s.at[1]), "rot": deg_to_rad(s.rot), "wall": 0.0, "stand": 0.55,
				"front": 0.0, "top": 0.0, "climb": (LADDER if s.has("ladder") else STEEP) * s.up, "ladder": s.has("ladder"), "off": s.off, "in": s.in, "out": s.out})


## A door in one of a room's four walls.
func _room_door(room: Node3D, size: Dictionary, wall: String, leads_in: String, leads_out: String) -> void:
	var place: Array = {"Front": [Vector3(0, 0, size.hz), PI], "Back": [Vector3(0, 0, -size.hz), 0.0],
			"Left": [Vector3(-size.hx, 0, 0), PI / 2.0], "Right": [Vector3(size.hx, 0, 0), -PI / 2.0]}[wall]
	doors.append({"leaf": room.find_child(wall + "Door", true, false), "at": room.position + place[0], "rot": place[1],
			"wall": 0.12, "stand": 0.95, "front": 0.0, "top": 0.0, "in": leads_in, "out": leads_out})


# ---------- opening ----------

## Is a door closer than this? Then E opens it instead of talking to a villager who stands further away.
func nearer(than: float) -> bool:
	return not _near.is_empty() and not locked(_near) and _dist < than


func locked(d: Dictionary) -> bool:
	return d.in + d.out == ""


## Open the door in front of you. Returns false when there is none.
func talk() -> bool:
	if offer.is_empty() or busy or Game.in_battle:
		return false
	if locked(offer):
		_rattle(offer)
	elif errand.blocks(offer):
		errand.stuck()
	elif hideout.blocks(offer):
		hideout.stuck(offer)
	else:
		_go(offer)
	return true


## He tries the handle, and it won't open.
func _rattle(d: Dictionary) -> void:
	Sound.play("bonk")
	var tw := create_tween()
	for to: float in [0.05, 0.0, 0.035, 0.0]:
		tw.tween_property(d.leaf, "rotation:y", -to, 0.06)


## Whose room you are in; "" outside and in rooms that belong to nobody.
func home() -> String:
	return _rooms[_here].size.get("home", "") if _here >= 0 else ""


## The room that belongs to somebody, by the name home() gives it.
func room_of(owner_name: String) -> Node3D:
	if owner_name.is_empty():              # out of doors
		return get_node("../Village")
	return _rooms[_rooms.find_custom(func(q: Dictionary) -> bool: return q.size.get("home", "") == owner_name)].node


## Is this in the village, or within the walls of one of the rooms?
func exists(p: Vector3) -> bool:
	return p.x < INDOORS or _rooms.any(func(q: Dictionary) -> bool: return absf(p.x - q.size.x) < q.size.hx and absf(p.z - q.size.z) < q.size.hz)


func _words(d: Dictionary) -> String:
	if d.get("ladder", false):
		return "Climb up   E" if d.climb > 0.0 else "Climb down   E"
	if d.has("climb"):
		return "Go upstairs   E" if d.climb > 0.0 else "Go downstairs   E"
	return "Locked" if locked(d) else "Blocked   E" if errand.blocks(d) or hideout.blocks(d) else "Open door   E"


## A point given from the door's own view: x to its right-hand side, z out of the house.
func _spot(d: Dictionary, x: float, z: float) -> Vector3:
	var up := 0.0
	if d.top > 0.0:
		up = d.top * clampf((d.front + 0.2 - z) / 0.4, 0.0, 1.0)
	if d.get("ladder", false):            # straight up it, or a step out over the hatch and down
		var over: float = 0.0 if d.climb > 0.0 else HATCH
		up = d.climb * maxf(0.0, -z - over)
		z = maxf(z, -over)
	elif d.has("climb"):
		up = d.climb * maxf(0.0, -z)
	return d.at + Vector3(x, up, z).rotated(Vector3.UP, d.rot)


func _process(_delta: float) -> void:
	_near = {}
	_dist = REACH
	offer = {}
	if player and not busy and not Game.in_battle:
		for d in doors:
			if d.has("gate"):
				if _walks_into(d):
					_go(d)
					return
				continue
			var s := _spot(d, 0, d.stand) - player.global_position
			var far := Vector2(s.x, s.z).length()
			if far < _dist and absf(s.y) < 0.6:
				_dist = far
				_near = d
		if get_node("../Chests").nearer(_dist):
			_near = {}                    # a shut chest closer by wins
			_dist = REACH
		if get_node("../Talk").nearby == null and not get_node("../Shop").near and player.is_on_floor() and not hideout.challenged():
			offer = _near
	var cam := get_viewport().get_camera_3d()
	card.visible = false
	if offer and cam:
		var at := _spot(offer, 0, offer.wall) + Vector3(0, 1.95, 0)
		if not cam.is_position_behind(at):
			card.visible = true
			card.text = _words(offer)
			card.reset_size()
			card.position = (cam.unproject_position(at) - Vector2(card.size.x * 0.5, card.size.y)) \
					.clamp(Vector2(8, 8), get_viewport().get_visible_rect().size - card.size - Vector2(8, 8))
	if player and not Game.in_battle:     # (a battle keeps the light of the place it began in)
		var x: float = 0.0 if get_node("../Title").up() else player.global_position.x      # the title screen shows the village
		var here := _rooms.find_custom(func(q: Dictionary) -> bool: return absf(x - q.size.x) < 50.0)
		if (x > INDOORS) != inside or here != _here:
			_here = here
			_surroundings(x > INDOORS)
	if _here >= 0 and cam:                # never look at the back of a wall
		for s in _rooms[_here].sides:
			for part: Node3D in s[0]:
				part.visible = (cam.global_position - _rooms[_here].node.position).dot(s[2]) < s[1]


## Is he walking into the dark forest here?
func _walks_into(d: Dictionary) -> bool:
	var p: Vector3 = (player.global_position - d.at).rotated(Vector3.UP, -d.rot)
	return player.controlled and player.is_on_floor() and absf(p.x) < 1.6 and p.z < TRIP and p.z > -1.0 and absf(p.y) < 0.6 \
			and player.is_moving() and cos(player.heading - d.rot) < -0.3


func _surroundings(indoors: bool) -> void:
	inside = indoors
	for i in _rooms.size():
		_rooms[i].node.visible = i == _here
	var eye: Camera3D = get_node("../CameraRig/Camera3D")
	if _far == 0.0:
		_far = eye.far
	eye.far = 80.0 if indoors else _far     # the village is out there somewhere: don't see it past a hidden wall
	var dark: bool = _here >= 0 and _rooms[_here].size.get("light", "") == "dark"
	sky.environment = _dark if dark else _indoors if indoors else _outdoors
	sun.rotation = Vector3(deg_to_rad(-60), deg_to_rad(25), 0) if indoors else _sun_out[0]
	sun.light_energy = 0.4 if dark else 0.6 if indoors else _sun_out[1]
	sun.light_color = Color(0.62, 0.74, 1.0) if dark else Color(1.0, 0.86, 0.68) if indoors else _sun_out[2]


func _go(d: Dictionary) -> void:
	busy = true
	var stairs: bool = d.leaf == null     # or the dark forest: nothing to open
	if not stairs:
		Sound.play("door")
	var me := player
	var room := get_parent()
	me.controlled = false
	me.guided = true
	room.set_process(false)               # no switching to another nutcracker halfway
	room.set_process_unhandled_input(false)
	room.card.visible = false
	var hinge := _spot(d, -0.65, d.wall)
	if not stairs and Vector2(me.global_position.x - hinge.x, me.global_position.z - hinge.z).length() < 1.65:
		await _walk(me, d, ASIDE.x, d.wall + ASIDE.y)
	me.heading = _facing(me, _spot(d, 0, d.wall))
	if stairs:                            # a few steps (or rungs), and the next floor fades in
		var rungs: bool = d.get("ladder", false)
		_fade(1.0, 0.3, 1.5 if rungs else 0.75)
		await _walk(me, d, 0, -2.2 if rungs else -1.2)
	else:
		await _swing(d, OPEN, 0.55)
		_fade(1.0, 0.3, 0.55)
		await _walk(me, d, 0, d.wall - 0.1)
	await get_tree().create_timer(0.1).timeout
	if not stairs:
		d.leaf.rotation.y = 0.0
	var out: Dictionary = doors[doors.find_custom(func(o: Dictionary) -> bool: return o.in == d.out and o.out == d.in)]      # the door he comes out of
	if not stairs:
		out.leaf.rotation.y = -OPEN
	me.global_position = _clear_spot(me, _spot(out, 0.0, out.off) if stairs else _spot(out, 0.2, out.wall + 1.5), Vector3(sin(out.rot), 0, cos(out.rot)))
	me.heading = out.rot
	me.global_position.y += 0.03
	me.velocity = Vector3.ZERO
	me.guided = false
	me.reset_physics_interpolation()
	var rig := get_node("../CameraRig")
	rig.set_target(me)
	rig.arrive()
	await get_tree().create_timer(0.1).timeout
	await _fade(0.0, 0.35, 0.0)
	if not stairs:
		_swing(out, 0.0, 0.5)
	room.set_process(true)
	room.set_process_unhandled_input(true)
	me.controlled = true
	busy = false
	errand.squeezed_past(d)
	room.save_here()


## Not on top of another nutcracker.
func _clear_spot(me: Node3D, at: Vector3, step: Vector3) -> Vector3:
	for i in 3:
		for n in get_tree().get_nodes_in_group(&"nutcrackers") + get_tree().get_nodes_in_group(&"minis"):
			if n != me and Vector2(n.global_position.x - at.x, n.global_position.z - at.z).length() < 0.8:
				at += step * 0.9
				break
	return at


func _facing(me: Node3D, to: Vector3) -> float:
	return atan2(to.x - me.global_position.x, to.z - me.global_position.z)


func _walk(me: CharacterBody3D, d: Dictionary, x: float, z: float) -> void:
	var a: Vector3 = (me.global_position - d.at).rotated(Vector3.UP, -d.rot)
	var h0: float = me.heading
	var h1: float = d.rot + PI if d.get("ladder", false) else _facing(me, _spot(d, 0, minf(z, d.wall) - 0.3))      # he keeps his eyes on the door
	me.puppet_walk = true
	var tw := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	tw.tween_method(func(k: float) -> void:
		me.global_position = _spot(d, lerpf(a.x, x, k), lerpf(a.z, z, k))
		me.heading = lerp_angle(h0, h1, minf(1.0, k * 2.0)), 0.0, 1.0, maxf(0.15, Vector2(x - a.x, z - a.z).length() / PACE))
	await tw.finished
	me.puppet_walk = false


func _swing(d: Dictionary, to: float, time: float) -> void:
	var tw := create_tween()
	tw.tween_property(d.leaf, "rotation:y", -to, time).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	await tw.finished


func _fade(to: float, time: float, after: float) -> void:
	var tw := create_tween()
	tw.tween_property(fade, "color:a", to, time).set_delay(after)
	await tw.finished

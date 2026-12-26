extends Node3D
## The doors of the houses. Come up to one and the action key (E) opens it: he steps out of its way, it swings open and he walks in.
## The station's two doors, on the square and on the platform, lead into its waiting room (station_inside.glb) and out again; the
## log house on the square has a room of its own too (house_inside.glb).
## For now every other door leads to the test room (the old glowing grid room), whose own door leads back to the house he came
## from. All rooms stand far away in the same world. Light and sky follow whoever you are controlling.

const Map := preload("res://village/village_map.gd")
const ExitDoor := preload("res://exit_door.glb")
const Insides := {"station_inside": preload("res://station_inside.glb"), "house_inside": preload("res://house_inside.glb")}
const Grid := preload("res://digital_grid.gdshader")
const Switcher := preload("res://character_switcher.gd")

const ROOM := Vector3(200, 0, 0)      ## middle of the test room's floor
const HALF := 6.0                     ## the room is 12 x 12 m
const TALL := 4.5
const REACH := 1.4                    ## how near the doorstep you must be
const OPEN := 1.5                     ## radians the door swings
const ASIDE := Vector2(0.45, 1.35)    ## where he waits while it swings: to the right, metres from the door
const PACE := 1.5                     ## m/s while he is guided through

var doors: Array[Dictionary] = []     # {leaf, at, rot, wall, stand, front, top, exit, in, out}: in = the door of a furnished room this one leads to, out = the way back
var came_by := {}                     # nutcracker -> the door he went in by
var offer := {}                       # the door you would open
var busy := false                     # somebody is on his way through a door
var player: CharacterBody3D
var card: Button
var fade: ColorRect
var inside := false
var _near := {}                       # nearest door and how far it is, before villagers and the stall have their say
var _dist := INF
var _exit: Node3D
var _room: Node3D
var _rooms: Array[Dictionary] = []    # the furnished rooms: {size, node, sides}; sides = the walls: [parts, how far the wall is, the way it lies]
var _here := -1                       # which of them you are in
var _lamplit: Environment
var _far := 0.0                       # how far the camera sees outdoors
var _outdoors: Environment
var _indoors: Environment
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
		_house_door(d, kit)
	kit.free()
	_build_room()
	for size: Dictionary in Map.data.rooms:
		_build_inside(size)


# ---------- building ----------

func _house_door(d: Dictionary, kit: Node) -> void:
	var house := Node3D.new()
	house.position = Vector3(d.at[0], 0, d.at[1])
	house.rotation.y = deg_to_rad(d.rot)
	add_child(house)
	var leaf := kit.find_child(d.house, true, false).find_children(d.get("leaf", "*Door"), "Node3D", true, false)[0].duplicate() as Node3D
	if d.has("leaf"):                     # a door at the back: turned round, it is like any other
		leaf.transform = Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO) * leaf.transform
	house.add_child(leaf)
	doors.append({"leaf": leaf, "at": house.position, "rot": house.rotation.y, "wall": d.wall, "stand": d.stand, "front": d.front,
			"top": d.top, "exit": false, "in": d.get("in", ""), "out": ""})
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


func _solid(parent: Node3D, shape: Shape3D, at: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.position = at
	var c := CollisionShape3D.new()
	c.shape = shape
	body.add_child(c)
	parent.add_child(body)
	return body


func _build_room() -> void:
	var room := Node3D.new()
	room.position = ROOM
	room.visible = false                  # only drawn while you are in it
	_room = room
	add_child(room)
	var mat := ShaderMaterial.new()
	mat.shader = Grid
	# one-sided faces, so the camera can look in from outside
	for f in [[Vector3.ZERO, Vector3(-PI / 2, 0, 0), HALF * 2], [Vector3(0, TALL, 0), Vector3(PI / 2, 0, 0), HALF * 2],
			[Vector3(0, TALL / 2, -HALF), Vector3.ZERO, TALL], [Vector3(0, TALL / 2, HALF), Vector3(0, PI, 0), TALL],
			[Vector3(-HALF, TALL / 2, 0), Vector3(0, PI / 2, 0), TALL], [Vector3(HALF, TALL / 2, 0), Vector3(0, -PI / 2, 0), TALL]]:
		var quad := QuadMesh.new()
		quad.size = Vector2(HALF * 2, f[2])
		var m := MeshInstance3D.new()
		m.mesh = quad
		m.material_override = mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.position = f[0]
		m.rotation = f[1]
		room.add_child(m)
	for b in [[Vector3(0, -0.5, 0), Vector3(14, 1, 14)], [Vector3(0, TALL + 0.5, 0), Vector3(14, 1, 14)],
			[Vector3(0, 2.25, -HALF - 0.5), Vector3(14, 6, 1)], [Vector3(0, 2.25, HALF + 0.5), Vector3(14, 6, 1)],
			[Vector3(-HALF - 0.5, 2.25, 0), Vector3(1, 6, 14)], [Vector3(HALF + 0.5, 2.25, 0), Vector3(1, 6, 14)]]:
		var s := BoxShape3D.new()
		s.size = b[1]
		_solid(room, s, b[0])
	# the two boxes to jump on
	var box_mat: ShaderMaterial = mat.duplicate()
	var look := {"base_color": Color(0.6, 0.64, 0.7), "panel_tint": Color(0.6, 0.64, 0.7), "line_color": Color(0.4, 0.9, 1.0),
			"cell_size": 0.25, "subdivisions": 1.0, "line_width": 0.03, "line_energy": 1.6, "minor_energy": 0.0}
	for key in look:
		box_mat.set_shader_parameter(key, look[key])
	for b in [[Vector3(-1.3, 0.25, 2.4), Vector3(1.6, 0.5, 1.6)], [Vector3(1.5, 0.4, 3.0), Vector3(2.4, 0.8, 1.6)]]:
		var s := BoxShape3D.new()
		s.size = b[1]
		var body := _solid(room, s, b[0])
		var mesh := BoxMesh.new()
		mesh.size = b[1]
		var m := MeshInstance3D.new()
		m.name = "Mesh"                   # bonking makes this jolt
		m.mesh = mesh
		m.material_override = box_mat
		body.add_child(m)
	var glow := OmniLight3D.new()
	glow.position = Vector3(0, 4, 0)
	glow.light_energy = 1.2
	glow.light_color = Color(0.8, 0.92, 1.0)
	glow.omni_range = 12.0
	room.add_child(glow)
	_exit = ExitDoor.instantiate()
	_exit.position = Vector3(0, 0, -HALF)
	room.add_child(_exit)
	doors.append({"leaf": _exit.find_child("ExitDoor", true, false), "at": ROOM + _exit.position, "rot": 0.0, "wall": 0.225, "stand": 0.9,
			"front": 0.0, "top": 0.0, "exit": true, "in": "", "out": ""})
	_outdoors = sky.environment
	_indoors = Environment.new()
	_indoors.background_mode = Environment.BG_COLOR
	_indoors.background_color = Color(0.8, 0.83, 0.86)
	_indoors.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_indoors.ambient_light_color = Color(0.85, 0.9, 0.95)
	_indoors.ambient_light_energy = 0.45
	_indoors.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_indoors.tonemap_white = 3.0
	_indoors.glow_enabled = true
	_indoors.glow_intensity = 0.5
	_indoors.glow_strength = 0.9
	_indoors.glow_bloom = 0.0
	_indoors.glow_blend_mode = _outdoors.glow_blend_mode
	_indoors.glow_hdr_threshold = 1.0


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
			["WallRight", "", size.hx, Vector3.RIGHT], ["WallLeft", "", size.hx, Vector3.LEFT], ["Ceiling", "", size.tall, Vector3.UP]]:
		_sides.append([[w[0], w[1]].map(func(n: String) -> Node: return _station.find_child(n, true, false) if n else null).filter(func(n: Node) -> bool: return n != null), w[2], w[3]])
		var s := BoxShape3D.new()
		s.size = Vector3(size.hx * 2 + 2, 6, size.hz * 2 + 2) * (Vector3.ONE - w[3].abs()) + w[3].abs()
		_solid(_station, s, w[3] * (w[2] + 0.5) + Vector3(0, 0.0 if w[3] == Vector3.UP else 2.5, 0))
	var ground := BoxShape3D.new()
	ground.size = Vector3(size.hx * 2 + 2, 1, size.hz * 2 + 2)
	_solid(_station, ground, Vector3(0, -0.5, 0))
	for n: String in size.ways:
		var z: float = size.hz if n == "Front" else -size.hz
		doors.append({"leaf": _station.find_child(n + "Door", true, false), "at": _station.position + Vector3(0, 0, z), "rot": PI if n == "Front" else 0.0,
				"wall": 0.12, "stand": 0.95, "front": 0.0, "top": 0.0, "exit": false, "in": "", "out": size.ways[n]})
	if _lamplit:
		return
	_lamplit = _indoors.duplicate()
	_lamplit.background_color = Color(0.2, 0.13, 0.09)
	_lamplit.ambient_light_color = Color(1.0, 0.86, 0.7)
	_lamplit.ambient_light_energy = 0.5


# ---------- opening ----------

## Is a door closer than this? Then E opens it instead of talking to a villager who stands further away.
func nearer(than: float) -> bool:
	return not _near.is_empty() and _dist < than


## Open the door in front of you. Returns false when there is none.
func talk() -> bool:
	if offer.is_empty() or busy or Game.in_battle:
		return false
	_go(offer)
	return true


## A point given from the door's own view: x to its right-hand side, z out of the house.
func _spot(d: Dictionary, x: float, z: float) -> Vector3:
	var up := 0.0
	if d.top > 0.0:
		up = d.top * clampf((d.front + 0.2 - z) / 0.4, 0.0, 1.0)
	return d.at + Vector3(x, up, z).rotated(Vector3.UP, d.rot)


func _process(_delta: float) -> void:
	_near = {}
	_dist = REACH
	offer = {}
	if player and not busy and not Game.in_battle:
		for d in doors:
			var s := _spot(d, 0, d.stand) - player.global_position
			var far := Vector2(s.x, s.z).length()
			if far < _dist and absf(s.y) < 0.6:
				_dist = far
				_near = d
		if get_node("../Talk").nearby == null and not get_node("../Shop").near and player.is_on_floor():
			offer = _near
	var cam := get_viewport().get_camera_3d()
	card.visible = false
	if offer and cam:
		var at := _spot(offer, 0, offer.wall) + Vector3(0, 1.95, 0)
		if not cam.is_position_behind(at):
			card.visible = true
			card.reset_size()
			card.position = (cam.unproject_position(at) - Vector2(card.size.x * 0.5, card.size.y)) \
					.clamp(Vector2(8, 8), get_viewport().get_visible_rect().size - card.size - Vector2(8, 8))
	if player:
		var x := player.global_position.x
		var here := _rooms.find_custom(func(q: Dictionary) -> bool: return absf(x - q.size.x) < 50.0)
		if (x > ROOM.x / 2) != inside or here != _here:
			_here = here
			_surroundings(x > ROOM.x / 2)
	if _here >= 0 and cam:                # never look at the back of a wall
		for s in _rooms[_here].sides:
			for part: Node3D in s[0]:
				part.visible = (cam.global_position - _rooms[_here].node.position).dot(s[2]) < s[1]
	elif inside and cam:
		_exit.visible = cam.global_position.z > -HALF      # don't look at its back when the camera is behind that wall


func _surroundings(indoors: bool) -> void:
	inside = indoors
	var furnished := _here >= 0
	_room.visible = indoors and not furnished
	for i in _rooms.size():
		_rooms[i].node.visible = i == _here
	var eye: Camera3D = get_node("../CameraRig/Camera3D")
	if _far == 0.0:
		_far = eye.far
	eye.far = 80.0 if indoors else _far     # the village is out there somewhere: don't see it past a hidden wall
	sky.environment = _lamplit if furnished else _indoors if indoors else _outdoors
	sun.rotation = Vector3(deg_to_rad(-60), deg_to_rad(25), 0) if indoors else _sun_out[0]
	sun.light_energy = 0.6 if furnished else 0.9 if indoors else _sun_out[1]
	sun.light_color = Color(1.0, 0.86, 0.68) if furnished else Color(0.96, 0.98, 1.0) if indoors else _sun_out[2]


func _go(d: Dictionary) -> void:
	busy = true
	Sound.play("door")
	var me := player
	var room := get_parent()
	me.controlled = false
	me.guided = true
	room.set_process(false)               # no switching to another nutcracker halfway
	room.set_process_unhandled_input(false)
	room.card.visible = false
	var hinge := _spot(d, -0.65, d.wall)
	if Vector2(me.global_position.x - hinge.x, me.global_position.z - hinge.z).length() < 1.65:
		await _walk(me, d, ASIDE.x, d.wall + ASIDE.y)
	me.heading = _facing(me, _spot(d, 0, d.wall))
	await _swing(d, OPEN, 0.55)
	_fade(1.0, 0.3, 0.55)
	await _walk(me, d, 0, d.wall - 0.1)
	await get_tree().create_timer(0.1).timeout
	d.leaf.rotation.y = 0.0
	var out: Dictionary = came_by.get(me, doors[0]) if d.exit else {}              # the door he comes out of
	for o in doors:                       # a furnished room: from the house's door to its own, and back
		if d.in + d.out != "" and o.in == d.out and o.out == d.in:
			out = o
	if out:
		out.leaf.rotation.y = -OPEN
		me.global_position = _clear_spot(me, _spot(out, 0.2, out.wall + 1.5), Vector3(sin(out.rot), 0, cos(out.rot)))
		me.heading = out.rot
	else:
		came_by[me] = d
		me.global_position = _clear_spot(me, ROOM, Vector3(1, 0, 0))
		me.heading = PI                   # looking at the way out
	me.global_position.y += 0.03
	me.velocity = Vector3.ZERO
	me.guided = false
	me.reset_physics_interpolation()
	var rig := get_node("../CameraRig")
	rig.set_target(me)
	rig.arrive()
	await get_tree().create_timer(0.1).timeout
	await _fade(0.0, 0.35, 0.0)
	if out:
		_swing(out, 0.0, 0.5)
	room.set_process(true)
	room.set_process_unhandled_input(true)
	me.controlled = true
	busy = false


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
	var h1 := _facing(me, _spot(d, 0, d.wall - 0.3))      # he keeps his eyes on the door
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

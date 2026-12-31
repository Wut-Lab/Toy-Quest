extends Node3D
## The pond north of the village: a toy boat that is stuck in the reeds, stepping stones to it, and what happens when you miss one.
## There is no wall round the water: whoever falls in is set down again where he last stood dry.
## How far the favour is = which ids are in Game.heard. Places and words are in the map ("pond", layout.py, pond_shape.py). The web page has the same in pond.js.

const Map := preload("res://village/village_map.gd")
const Switcher := preload("res://character_switcher.gd")
const FLAT := 1 << 19                 ## the layer for the ground
const SAIL := 0.75                    ## m/s
const PLANTS := {"reeds": [0.3, 0.55, 1.0], "lily": [0.0, 0.5, 1.0]}      ## share of them that is drawn with the water on low, medium and high (Options)
const UNDER := 0.6                    ## seconds until he is out of the water again

var kit: Node                         ## the pieces to build it from; the village hands them over
var boat: Node3D
var card: Button
var sailed := -1.0                    # metres since it was pushed; -1 = not on its way
var _water: ShaderMaterial
var _detail := 2
var _mirror: SubViewport              # the reflection: the scene once more, half as fine, from a camera that hangs mirrored below the water
var _eye: Camera3D
var _beds := []                       # the batches of water plants: [batch, their kind, how many always stay]
var _dry := Vector3.INF               # where he last stood dry, and who that was
var _who: Node3D
var _wet: Node3D                      # who is in the water, and for how much longer
var _left := 0.0
var _rings: Node3D
@onready var p: Dictionary = Map.data.pond


func _ready() -> void:
	add_to_group(&"talk")                 # E asks this group first, then bonks
	boat = kit.find_child("toy_boat", true, false).duplicate()
	add_child(boat)
	_make_water((kit.find_child("PondWater", true, false) as MeshInstance3D).mesh)
	_find_beds()
	kit = null
	choose_water(Sound.water, false)
	var layer := CanvasLayer.new()
	layer.layer = 2
	add_child(layer)
	card = Switcher.make_card(p.card)
	card.pressed.connect(talk)
	layer.add_child(card)
	_rings = _splash_rings()


## The batches the village has made of the reeds and the water lilies.
func _find_beds() -> void:
	for kind: String in PLANTS:
		var shapes := kit.find_child(kind, true, false).find_children("*", "MeshInstance3D", true, false).map(func(q: MeshInstance3D) -> Mesh: return q.mesh)
		var first: Array = Map.data.put[kind].slice(0, p.keep) if kind == "reeds" else []      # those that hold the boat and hide the gap
		for bed in get_parent().get_children():
			if bed is MultiMeshInstance3D and bed.multimesh.mesh in shapes:
				var stay := 0             # (they come first in every batch)
				for i in bed.multimesh.instance_count:
					var at: Vector3 = bed.multimesh.get_instance_transform(i).origin
					if first.any(func(q: Array) -> bool: return Vector2(q[0] - at.x, q[1] - at.z).length() < 0.05):
						stay = i + 1
				_beds.append([bed.multimesh, kind, stay])


## The water's own paint (water.gdshader), and the camera for what it mirrors.
func _make_water(mesh: Mesh) -> void:
	var old: BaseMaterial3D = mesh.surface_get_material(0)
	_water = ShaderMaterial.new()
	_water.shader = load("res://village/water.gdshader")
	_water.set_shader_parameter("waves", old.normal_texture)
	_water.set_shader_parameter("middle", Vector2(p.at[0], p.at[1]))
	_water.set_shader_parameter("size", Vector2(p.r[0], p.r[1]))
	_water.set_shader_parameter("stones", PackedVector3Array(Map.data.put.step_stone.map(func(s: Array) -> Vector3: return Vector3(s[0], s[1], 0.53 * s[3]))))
	mesh.surface_set_material(0, _water)
	_mirror = SubViewport.new()
	_mirror.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_mirror.positional_shadow_atlas_size = 0
	add_child(_mirror)
	_eye = Camera3D.new()
	_eye.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_mirror.add_child(_eye)
	_water.set_shader_parameter("mirror", _mirror.get_texture())
	RenderingServer.frame_pre_draw.connect(_reflect)


## Just before the picture is drawn, and only when the pond is in it. The mirrored picture is upside down, and the water reads it upside down.
func _reflect() -> void:
	if not is_inside_tree():
		return
	if Sound.water != _detail:             # (the graphics have stepped down)
		choose_water(Sound.water, false)
	var cam := get_viewport().get_camera_3d()
	var middle := Vector3(p.at[0], 0.0, p.at[1])
	var on: bool = Sound.water == 2 and cam != null and not Game.in_battle and cam.global_position.distance_to(middle) < 32.0 \
			and (middle - cam.global_position).dot(-cam.global_basis.z) > -float(p.r[0])
	_mirror.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
	if not on:
		return
	var full := get_viewport().get_visible_rect().size
	_mirror.size = Vector2i(maxi(2, int(full.x / 2.0)), maxi(2, int(full.y / 2.0)))
	if _eye.environment == null:
		_leave_out_ground()
		# the same sky, but the colours as they are: the water goes through the last steps itself
		_eye.environment = cam.get_world_3d().environment.duplicate()
		_eye.environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR
		_eye.environment.glow_enabled = false
	var at := cam.get_global_transform_interpolated()
	var b := at.basis.orthonormalized()
	_eye.fov = cam.fov
	_eye.near = cam.near
	_eye.far = cam.far
	_eye.global_transform = Transform3D(Basis(b.x * Vector3(1, -1, 1), b.y * Vector3(-1, 1, -1), b.z * Vector3(1, -1, 1)),
			Vector3(at.origin.x, 2.0 * 0.045 - at.origin.y, at.origin.z))


## From below the ground would hide everything, so whatever lies flat on it is not in the mirrored picture: it is drawn on a layer of its own.
func _leave_out_ground() -> void:
	for g: GeometryInstance3D in get_parent().find_children("*", "GeometryInstance3D", true, false):
		var box := g.global_transform * g.get_aabb()
		if box.end.y < 0.08 and box.size.x * box.size.z > 0.5:
			g.layers = FLAT
	_eye.cull_mask = 0xFFFFF & ~FLAT


## Low 0, Medium 1 or High 2, for slower computers: still water, moving water that only mirrors the colours of the sky, or a true reflection; and fewer plants.
func choose_water(to: int, keep := true) -> void:
	if keep:
		Sound.set_water(to)
	_detail = to
	_water.set_shader_parameter("detail", to)
	for b: Array in _beds:
		b[0].visible_instance_count = maxi(b[2], ceili(b[0].instance_count * PLANTS[b[1]][to]))


func _heard(id: String) -> bool:
	return int(p.ids[id]) in Game.heard


func _remember(id: String) -> void:
	if not _heard(id):
		Game.heard.append(int(p.ids[id]))
	Game.save_game()


## How deep in the pond a place is: below 1 = in the water (the same sum as in pond_shape.py).
func wet(x: float, z: float) -> float:
	var u: float = (x - p.at[0]) / p.r[0]
	var v: float = (z - p.at[1]) / p.r[1]
	var a := atan2(v, u)
	var shore := 1.0
	for w: Array in p.wave:
		shore += w[0] * sin(w[1] * a + w[2])
	return Vector2(u, v).length() / shore


func _room() -> Node:
	return get_tree().current_scene


## Push the boat, if you are next to it. Returns false when you are not.
func talk() -> bool:
	if not card.visible:
		return false
	_remember("free")
	sailed = 0.0
	Sound.play("item")
	_room().get_node("Inventory").show_toast(p.pushed, 3.0)
	return true


## Whoever waits on the dock talks in the window at the bottom. Returns false when it is somebody else.
func tells(who: Node3D) -> bool:
	if who.name != p.who:
		return false
	var lessons: Node = _room().get_node("Lessons")
	if _heard("done"):
		lessons.story(who, p.knows if _heard("secret") else p.after)
	elif _heard("free"):
		lessons.story(who, p.back, _thanks, "Thank you!")
	elif _heard("asked"):
		lessons.story(who, p.wait)
	else:
		_remember("asked")
		lessons.story(who, p.ask, Callable(), "I'll try!")
	return true


func _thanks() -> void:
	if _heard("done"):
		return
	var room_for: bool = Game.consumables.get(p.item, 0) < Game.HOLD
	var gold: int = int(p.gold) + (0 if room_for else int(p.more))      # no room for the kit: a little more gold instead
	if room_for:
		Game.consumables[p.item] = Game.consumables.get(p.item, 0) + 1
	Game.gold += gold
	_remember("done")
	Game.changed.emit()
	Sound.play("gold")
	_room().get_node("Inventory").show_toast((p.gave if room_for else p.gave_gold) % gold, 4.0)


func _process(delta: float) -> void:
	var room := _room()
	if room == null or not room.has_node("Inventory"):
		return
	_move_boat(delta)
	var me: CharacterBody3D = room.get_node(room.players[room.active])
	_swim(me, delta)
	var at := me.global_position
	if not _heard("secret") and not Game.in_battle and at.x > p.cove[0] and at.x < p.cove[1] and at.z > p.cove[2] and at.z < -51.0:
		_remember("secret")
		Sound.play("upgrade")
		room.get_node("Inventory").show_toast(p.found, 4.5)
	card.visible = false
	var near: bool = Vector2(at.x - p.boat[0], at.z - p.boat[1]).length() < p.reach
	var cam := get_viewport().get_camera_3d()
	if near and cam and not _heard("free") and me.is_on_floor() and not Game.in_battle:
		var over := boat.global_position + Vector3(0, 1.15, 0)
		if not cam.is_position_behind(over):
			card.visible = true
			card.reset_size()
			card.position = (cam.unproject_position(over) - Vector2(card.size.x * 0.5, card.size.y)) \
					.clamp(Vector2(8, 8), get_viewport().get_visible_rect().size - card.size - Vector2(8, 8))


## In the reeds, on its way along "way", or back at the dock.
func _move_boat(delta: float) -> void:
	var t := Time.get_ticks_msec() * 0.001
	var spot := Vector2(p.boat[0], p.boat[1])
	var turn := deg_to_rad(p.boat[2])
	if not _heard("free"):
		sailed = -1.0
	else:
		if sailed >= 0.0:
			sailed += SAIL * delta
		var left: float = sailed if sailed >= 0.0 else INF
		for i in p.way.size() - 1:
			var a := Vector2(p.way[i][0], p.way[i][1])
			var b := Vector2(p.way[i + 1][0], p.way[i + 1][1])
			spot = a.lerp(b, minf(1.0, left / a.distance_to(b)))
			turn = atan2(a.y - b.y, b.x - a.x)
			left -= a.distance_to(b)
			if left <= 0.0:
				break
		if left > 0.0:
			sailed = -1.0                 # she is there
	boat.position = Vector3(spot.x, 0.02 + 0.012 * sin(t * 1.7), spot.y)
	boat.rotation = Vector3(0.05 * sin(t * 1.3), lerp_angle(boat.rotation.y, turn, minf(1.0, delta * 2.0)), 0.03 * sin(t * 1.9))


func _swim(me: CharacterBody3D, delta: float) -> void:
	if _wet:
		_left -= delta
		var k := 1.0 - _left / UNDER
		for i in _rings.get_child_count():
			_rings.get_child(i).scale = Vector3.ONE * maxf(0.01, (k - 0.22 * i) * 1.5)
		if _left <= 0.0:
			_rings.visible = false
			_wet.global_position = _dry
			_wet.velocity = Vector3.ZERO
			_wet.visible = true
			_wet.guided = false
			_wet = null
		return
	if me != _who:
		_who = me
		_dry = Vector3.INF
	var at := me.global_position
	if absf(at.x) > 16.0 or at.z > -30.0 or at.z < -60.0 or me.guided or Game.in_battle:
		return
	var deep := wet(at.x, at.z)
	if deep < 0.97 and at.y < p.dry:
		if not _dry.is_finite():          # (a saved game that ends in the water)
			_dry = Vector3(3.6, 0.05, -32.6)
		_wet = me
		_left = UNDER
		me.velocity = Vector3.ZERO
		me.guided = true
		me.visible = false
		_rings.position = Vector3(at.x, 0.06, at.z)
		_rings.visible = true
		Sound.play("splash")
	elif me.is_on_floor() and (deep > 1.02 or at.y > p.dry + 0.08):
		_dry = _steady(at)


## The middle of the stone he stands on, so that he isn't set down on its edge.
func _steady(at: Vector3) -> Vector3:
	for q: Array in Map.data.put.step_stone:
		if Vector2(at.x - q[0], at.z - q[1]).length() < 0.75:
			return Vector3(q[0], at.y + 0.02, q[1])
	return at + Vector3(0, 0.02, 0)


func _splash_rings() -> Node3D:
	var all := Node3D.new()
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.86, 0.94, 0.95, 0.65)
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	for i in 3:
		var ring := MeshInstance3D.new()
		var shape := TorusMesh.new()
		shape.inner_radius = 0.62
		shape.outer_radius = 0.7
		ring.mesh = shape
		ring.material_override = paint
		ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		all.add_child(ring)
	all.visible = false
	add_child(all)
	return all

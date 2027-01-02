extends Node3D
## Builds the village from the map: ground, houses, fences, plants, street lights, solid shapes and the denizens.
## Pieces come from village_kit.glb and are drawn in batches, so that hundreds of them stay cheap.

const Gate := preload("res://village/gate.gd")
const Friends := preload("res://village/friends.gd")
const Orders := preload("res://village/orders.gd")
const Errand := preload("res://village/errand.gd")
const Bertram := preload("res://village/bertram.gd")
const Toot := preload("res://village/toot.gd")
const Repairs := preload("res://village/repairs.gd")
const Stream := preload("res://village/stream.gd")
const Farm := preload("res://village/farm.gd")
const Yam := preload("res://village/yam.gd")
const Sweethearts := preload("res://village/sweethearts.gd")
const Pond := preload("res://village/pond.gd")
const Perch := preload("res://village/perch.gd")
const Tips := preload("res://village/tips.gd")
const Howard := preload("res://village/howard.gd")
const Dusk := preload("res://village/dusk.gd")
const NorthRoad := preload("res://village/north_road.gd")
const CutRoad := preload("res://village/shortcut.gd")
const Hideout := preload("res://village/hideout.gd")
const PassRat := preload("res://village/pass_rat.gd")
const Pointer := preload("res://village/pointer.gd")
const Pet := preload("res://village/pet.gd")
const Map := preload("res://village/village_map.gd")
const MUSHROOM := {1.0: Color(0.2, 1.0, 0.86), 2.0: Color(0.6, 0.35, 1.0), 3.0: Color(1.0, 0.66, 0.34)}      ## the light of the two kinds in the dark forest, and of a lantern on a battle screen
const STAGE := Vector3(0, 0, -300)    ## the battle screens stand here, far from everything
const SCENERY := 4                    ## render layer of whatever casts shadows by lamplight
const FLAT := ["snow_stage", "track", "kerb", "platform", "marble_ring", "mountain", "mountain_strip", "snow", "ice", "ridge", "pond_water", "village_stream"]    ## too low, or too far away, to need shadows of their own
const CELL := 24.0                    ## batches cover this many metres, so unseen parts can be skipped
const MINI_SCALE := 7.6               ## denizens stand about 1.5 m tall
const MINIS := {
	"green": preload("res://nutcracker_mini_green.tscn"),
	"red": preload("res://nutcracker_mini_red.tscn"),
	"blue": preload("res://nutcracker_mini_blue.tscn"),
	"guide": preload("res://nutcracker_mini_guide.tscn"),
	"friend": preload("res://nutcracker_mini_friend.tscn"),
	"pepper": preload("res://nutcracker_mini_pepper.tscn"),
	"viola": preload("res://nutcracker_mini_viola.tscn"),
	"gregg": preload("res://nutcracker_mini_gregg.tscn"), "thimble": preload("res://nutcracker_mini_thimble.tscn"), "bodkin": preload("res://nutcracker_mini_bodkin.tscn"), "bertram": preload("res://nutcracker_mini_bertram.tscn"),
	"brass": preload("res://nutcracker_mini_brass.tscn"),
	"scarf_purple": preload("res://nutcracker_mini_scarf_purple.tscn"), "scarf_red": preload("res://nutcracker_mini_scarf_red.tscn"), "scarf_yellow": preload("res://nutcracker_mini_scarf_yellow.tscn"),
	"old_lady": preload("res://nutcracker_mini_old_lady.tscn"), "old_gentleman": preload("res://nutcracker_mini_old_gentleman.tscn"), "goddard": preload("res://nutcracker_mini_goddard.tscn"), "dill": preload("res://nutcracker_mini_dill.tscn"),
	"tin": preload("res://nutcracker_mini_tin.tscn"),
}

var howard := Howard.new()            # which of the Howards are there (see howard.gd)
var arenas: Array[Node3D] = []        # one battle screen per kind of place, only visible during a battle there


func _ready() -> void:
	var kit := Map.kit()
	for kind in Map.data.put:
		var piece := kit.find_child(kind, true, false) as Node3D
		for part: MeshInstance3D in piece.find_children("*", "MeshInstance3D", true, false):
			if part.name.ends_with("Door"):
				continue                  # doors swing: see doors.gd
			_batch(kind, part, Map.data.put[kind], self)
	for part: MeshInstance3D in kit.find_child("tree_fir", true, false).find_children("*", "MeshInstance3D", true, false):
		_batch("tree_fir", part, Map.data.ring, self, false)      # the wood around the village
	var ground := kit.find_child("ground", true, false)
	ground.get_parent().remove_child(ground)
	ground.owner = null
	add_child(ground)
	for part: MeshInstance3D in ground.find_children("*", "MeshInstance3D", true, false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_floors(Map.data.patches, ground, self)
	_bridge_road(ground)
	_hills(ground)
	for a in Map.data.arenas:
		_arena(a, kit, ground)
	_solids()
	for l in Map.data.lamps:
		var lamp := OmniLight3D.new()
		lamp.position = Vector3(l[0], l[1], l[2])
		lamp.light_color = Color(1.0, 0.66, 0.34)
		lamp.light_energy = 5.0
		lamp.light_size = 0.04
		lamp.omni_range = 13.0
		lamp.omni_attenuation = 1.4
		lamp.shadow_enabled = l[1] - (Map.climb(l[0], l[2]) if l[0] > 165.0 and l[0] < 250.0 else 0.0) > 3.0      # not the small ones on a wall, nor the lanterns and the fire high up on the pass
		lamp.shadow_bias = 0.06
		lamp.omni_shadow_mode = OmniLight3D.SHADOW_DUAL_PARABOLOID      # two pictures instead of six
		lamp.distance_fade_enabled = true     # far lamps: no shadows, then no light
		lamp.distance_fade_shadow = 14.0
		lamp.distance_fade_begin = 45.0
		lamp.distance_fade_length = 8.0
		lamp.shadow_caster_mask = SCENERY     # figures only cast shadows in sunlight: lamp shadows are the dearest part of the picture
		if lamp.shadow_enabled:
			lamp.add_to_group(&"lamps")
		else:
			lamp.light_energy = 2.5
			lamp.omni_range = 8.0
		if l.size() > 3 and l[3] > 3.0:       # Lantern Village: 5 = the great lantern, 4 = a small one. It is dusk there, so they shine further
			lamp.shadow_enabled = false
			lamp.remove_from_group(&"lamps")
			lamp.light_energy = 7.0 if l[3] > 4.0 else 3.2
			lamp.omni_range = 17.0 if l[3] > 4.0 else 9.0
		elif l.size() > 3:                    # a glowing mushroom in the dark forest
			lamp.light_color = MUSHROOM[l[3]]
			lamp.light_energy = 1.7
			lamp.omni_range = 5.5
		add_child(lamp)
	for n in Map.data.npcs:
		_denizen(n, kit)
	var pointer := Pointer.new()
	pointer.name = "Pointer"
	pointer.letter = kit.find_child("rat_letter", true, false).duplicate()
	pointer.parcel = kit.find_child("parcel", true, false).duplicate()
	pointer.mail = _mail(kit.find_child("post_letter", true, false))
	var orders := Orders.new()
	pointer.orders = orders
	add_child(pointer)
	orders.parcel = pointer.parcel.duplicate()
	var errand := Errand.new()
	errand.pole = kit.find_child("BarDoor", true, false).duplicate()
	errand.flame = kit.find_child("camp_flame", true, false).duplicate()
	errand.orders = orders
	orders.errand = errand
	var rat := PassRat.new()
	rat.name = "PassRat"
	rat.orders = orders
	errand.rat = rat
	for c in Map.data.chests:                 # a treasure chest out of doors: see chests.gd
		if c.home == "":
			var box: Node3D = kit.find_child("Chest" + c.id, true, false).duplicate()
			box.position = Vector3(c.x, c.y, c.z)
			box.rotation.y = deg_to_rad(c.rot)
			add_child(box)
	var cut := CutRoad.new()
	cut.name = "Shortcut"
	cut.kit = kit
	add_child(cut)
	var north := NorthRoad.new()
	north.name = "NorthRoad"
	north.kit = kit
	add_child(north)
	var dusk := Dusk.new()
	dusk.name = "Dusk"
	add_child(dusk)
	orders.pond = Pond.new()
	orders.pond.name = "Pond"
	orders.pond.kit = kit
	add_child(orders.pond)
	var stream := Stream.new()
	stream.name = "Stream"
	var wet := kit.find_child("StreamWater", true, false) as MeshInstance3D
	stream.water = wet.mesh.surface_get_material(0)
	stream.at = Vector3(Map.data.humps[0][0], 0, Map.data.humps[0][1])
	add_child(stream)
	var hideout := Hideout.new()
	hideout.name = "Hideout"
	hideout.orders = orders
	hideout.arrow = kit.find_child("hide_arrow", true, false).duplicate()
	hideout.toy_ship = kit.find_child("bench_ship", true, false).duplicate()
	hideout.howard = howard.guide
	orders.hideout = hideout
	orders.name = "Orders"
	add_child(orders)
	errand.name = "Errand"
	add_child(errand)
	orders.bertram = Bertram.new()
	orders.bertram.name = "BertramMoves"
	add_child(orders.bertram)
	orders.repairs = Repairs.new()
	orders.repairs.name = "Repairs"
	add_child(orders.repairs)
	orders.farm = Farm.new()
	orders.farm.name = "Farm"
	add_child(orders.farm)
	orders.farm.put_sign(kit)
	kit.free()
	add_child(rat.rat)
	add_child(rat)
	howard.name = "HowardsWay"
	orders.howard = howard
	add_child(howard)
	add_child(hideout)
	for w: Dictionary in Map.data.sweets:
		var couple := Sweethearts.new()
		couple.name = "And".join(w.who)
		couple.w = w
		add_child(couple)
	var friends := Friends.new()
	friends.name = "Friends"
	add_child(friends)


## The letter from Post's hat, big enough to float over somebody.
func _mail(small: Node3D) -> Node3D:
	var mesh: MeshInstance3D = small.find_children("*", "MeshInstance3D", true, false)[0].duplicate()
	mesh.transform = Transform3D(Basis.from_scale(Vector3.ONE * 14.0), -mesh.get_aabb().get_center() * 14.0)
	var n := Node3D.new()
	n.add_child(mesh)
	return n


## The battle screen for this place. The second path looks like the first.
func arena_for(at: Vector3) -> Node3D:
	var by_name: StringName = &"Arena_taiga" if Map.in_wood(at.x, at.z) else &"Arena_pass" if Map.on_pass(at) else &""
	if by_name:
		return arenas[arenas.find_custom(func(a: Node3D) -> bool: return a.name == by_name)]
	var x: float = Map.data.end + 1.0 if Map.on_second(at) else at.x
	var best := arenas[0]
	for i in arenas.size():
		if x >= Map.data.arenas[i].from:
			best = arenas[i]
	return best


func _arena(a: Dictionary, kit: Node, ground: Node) -> void:
	var g := Node3D.new()
	g.name = "Arena_" + a.name
	g.position = STAGE
	g.visible = false
	arenas.append(g)
	_floors(a.floor, ground, g)
	for kind in a.put:
		for part: MeshInstance3D in kit.find_child(kind, true, false).find_children("*", "MeshInstance3D", true, false):
			_batch(kind, part, a.put[kind], g)
	for l in a.put.get("streetlight", []):
		var lamp := OmniLight3D.new()        # no shadows: this has to stay cheap
		lamp.position = Vector3(l[0], 3.64, l[1])
		lamp.light_color = Color(1.0, 0.66, 0.34)
		lamp.light_energy = 3.0
		lamp.omni_range = 9.0
		g.add_child(lamp)
	for l: Array in a.get("glow", []):       # its glowing mushrooms
		var glow := OmniLight3D.new()
		glow.position = Vector3(l[0], l[1], l[2])
		glow.light_color = MUSHROOM[l[3]]
		glow.light_energy = 3.0
		glow.omni_range = 6.5
		g.add_child(glow)
	add_sibling.call_deferred(g)             # next to the village, which is hidden during a battle


func _floors(list: Array, ground: Node, into: Node3D) -> void:
	for f in list:
		for part: MeshInstance3D in ground.find_children("*", "MeshInstance3D", true, false):
			for i in part.mesh.get_surface_count():
				var mat := part.mesh.surface_get_material(i)
				if mat.resource_name.to_lower().begins_with(f[0]):
					into.add_child(_floor(f, mat))


func _floor(f: Array, mat: Material) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for c in [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]:
		var p := Vector3(f[1] + c[0] * f[3], f[5], f[2] + c[1] * f[4])
		st.set_normal(Vector3.UP)
		st.set_uv(Vector2(p.x, p.z) / f[6] if f[6] > 0.0 else Vector2(c[0] + 1, c[1] + 1) / 2.0)
		st.add_vertex(p)
	st.set_material(mat)
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m


## Low, round hills of turf that you can walk over: [x, z, radius, height, metres per tile].
func _hills(ground: Node) -> void:
	for h: Array in Map.data.hills:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var n := 20
		for i in n * n:
			for c in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
				var x: float = h[0] + h[2] * (2.0 * (i % n + c[0]) / n - 1.0)
				@warning_ignore("integer_division")
				var z: float = h[1] + h[2] * (2.0 * (i / n + c[1]) / n - 1.0)
				st.set_smooth_group(0)
				st.set_uv(Vector2(x, z) / h[4])
				st.add_vertex(Vector3(x, Map.hill(x, z) - (0.004 if Map.hill(x, z) == 0.0 else 0.0), z))
		st.generate_normals()
		st.generate_tangents()
		for part: MeshInstance3D in ground.find_children("*", "MeshInstance3D", true, false):
			for i in part.mesh.get_surface_count():
				if part.mesh.surface_get_material(i).resource_name.to_lower().begins_with("turf"):
					st.set_material(part.mesh.surface_get_material(i))
		var m := MeshInstance3D.new()
		m.name = "Hill"
		m.mesh = st.commit()
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(m)
		m.create_trimesh_collision()


## The cobbles that climb over the clock bridge, on the same stones as the roads.
func _bridge_road(ground: Node) -> void:
	var b: Dictionary = Map.data.bridge
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var along := 0.0
	for i in b.prof.size() - 1:
		var p := Vector2(b.prof[i][0], b.prof[i][1])
		var q := Vector2(b.prof[i + 1][0], b.prof[i + 1][1])
		var on := along + p.distance_to(q)
		for c in [[p, -1, along], [q, -1, on], [q, 1, on], [p, -1, along], [q, 1, on], [p, 1, along]]:
			st.set_normal(Vector3(p.y - q.y, q.x - p.x, 0).normalized())
			st.set_uv(Vector2(b.prof[0][0] + c[2], b.z + c[1] * b.hw) / 2.1)
			st.add_vertex(Vector3(c[0].x, c[0].y + 0.024, b.z + c[1] * b.hw))
		along = on
	st.generate_tangents()
	for part: MeshInstance3D in ground.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			if part.mesh.surface_get_material(i).resource_name.to_lower().begins_with("cobble"):
				st.set_material(part.mesh.surface_get_material(i))
	var m := MeshInstance3D.new()
	m.name = "BridgeRoad"
	m.mesh = st.commit()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)


func _batch(kind: String, part: MeshInstance3D, places: Array, into: Node3D, shadows := true) -> void:
	var cells := {}
	for p in places:
		var key := Vector2i(floori(p[0] / CELL), floori(p[1] / CELL))
		var t := Transform3D(Basis(Vector3.UP, deg_to_rad(p[2])) * Basis.from_scale(Vector3(p[3] * p[4], p[3], p[3])), Vector3(p[0], p[5] if p.size() > 5 else 0.0, p[1]))
		if not cells.has(key):
			cells[key] = []
		cells[key].append(t * part.transform)
	var grass := kind.begins_with("grass")
	if kind in FLAT:
		shadows = false
	for key in cells:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = part.mesh
		mm.instance_count = cells[key].size()
		for i in mm.instance_count:
			mm.set_instance_transform(i, cells[key][i])
		var m := MultiMeshInstance3D.new()
		m.multimesh = mm
		if grass or not shadows or part.name.contains("Flame") or part.name.contains("Glass"):
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if part.name.contains("LampPost"):
			m.layers = 2                  # its own lamp must not shadow it into a black stick
		elif kind in ["train", "house_bridge"]:
			m.layers = 1                  # sunlight only: too many parts to draw again for every lamp
		else:
			m.layers = 1 | SCENERY
		if grass:
			m.visibility_range_end = 34.0
		into.add_child(m)


## The village's north side is open to the pond. Beyond the water only a strip leads on, to the hidden harbour: whoever wants to go there has to take the stones.
func _pond_walls(body: StaticBody3D, h: float) -> void:
	var near: Array = Map.data.pond.regs[0]      # each is [x0, x1, z0, z1]
	var strip: Array = Map.data.pond.regs[1]
	var cove: Array = Map.data.pond.regs[2]
	for e in [[-h - 1.0, near[0]], [near[1], h + 1.0]]:
		_box(body, (e[0] + e[1]) / 2, -h - 0.5, (e[1] - e[0]) / 2, 0.5, -1.0, 9.0)
	for x in [near[0] - 0.5, near[1] + 0.5]:
		_box(body, x, (near[2] - h) / 2, 0.5, (-h - near[2]) / 2 + 1, -1.0, 9.0)
	for e in [[near[0], strip[0]], [strip[1], near[1]]]:
		_box(body, (e[0] + e[1]) / 2, near[2] - 0.5, (e[1] - e[0]) / 2, 0.5, -1.0, 9.0)
	_box(body, strip[0] - 0.5, (near[2] + cove[3]) / 2, 0.5, (near[2] - cove[3]) / 2, -1.0, 9.0)
	_box(body, (cove[0] + strip[0]) / 2, cove[3] + 0.5, (strip[0] - cove[0]) / 2, 0.5, -1.0, 9.0)
	_box(body, strip[1] + 0.5, (near[2] + cove[2]) / 2, 0.5, (near[2] - cove[2]) / 2, -1.0, 9.0)
	_box(body, cove[0] - 0.5, (cove[2] + cove[3]) / 2, 0.5, (cove[3] - cove[2]) / 2 + 1, -1.0, 9.0)
	_box(body, (cove[0] + cove[1]) / 2, cove[2] - 0.5, (cove[1] - cove[0]) / 2 + 1, 0.5, -1.0, 9.0)


func _shape(body: StaticBody3D, s: Shape3D, at: Vector3) -> void:
	var c := CollisionShape3D.new()
	c.shape = s
	c.position = at
	body.add_child(c)


func _box(body: StaticBody3D, x: float, z: float, hx: float, hz: float, bottom: float, top: float) -> void:
	var s := BoxShape3D.new()
	s.size = Vector3(hx * 2, top - bottom, hz * 2)
	_shape(body, s, Vector3(x, (top + bottom) / 2, z))


## The ground up the mountain pass, which also keeps the camera out of the rock, and the line around it that nobody crosses.
func _mountain_pass(body: StaticBody3D, tall: StaticBody3D) -> void:
	var g: Dictionary = Map.data.ground
	var spot := func(i: int, j: int) -> Vector3: return Vector3(g.x + i, g.h[j * int(g.nx) + i] * 0.01, g.z + j)
	var faces := PackedVector3Array()
	for j in int(g.nz) - 1:
		for i in int(g.nx) - 1:
			for c: Array in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
				faces.append(spot.call(i + c[0], j + c[1]))
	_faces(tall, faces)
	faces = PackedVector3Array()
	for l: Array in Map.data.walls:
		var a := Vector3(l[0], -1.0, l[1])
		var b := Vector3(l[2], -1.0, l[3])
		var up := Vector3(0, 40, 0)
		faces.append_array([a, b, b + up, a, b + up, a + up])
	_faces(body, faces)


func _faces(body: StaticBody3D, faces: PackedVector3Array) -> void:
	var s := ConcavePolygonShape3D.new()
	s.backface_collision = true
	s.set_faces(faces)
	_shape(body, s, Vector3.ZERO)


func _solids() -> void:
	var body := StaticBody3D.new()
	var tall := StaticBody3D.new()        # houses also stop the camera (layer 2)
	tall.collision_layer = 3
	add_child(body)
	add_child(tall)
	for b in Map.data.boxes:
		_box(tall if Map.is_house(b) else body, b[0], b[1], b[2], b[3], 0.0, b[4])
	var h: float = Map.data.half
	var far: float = Map.data.east[0]     # the path runs on to here, in a lane this wide to each side
	var lane: float = Map.data.east[1]
	_box(body, 0, 0, 110, 110, -1.0, 0.0)
	_box(body, 75, (100 + Map.data.town.z1) / 2, 35, (Map.data.town.z1 - 100) / 2 + 1, -1.0, 0.0)      # the far end of the town
	_box(body, STAGE.x, STAGE.z, 20, 20, -1.0, 0.0)
	_box(body, -h - 0.5, 0, 0.5, h + 1, -1.0, 9.0)
	_box(body, far + 0.5, 0, 0.5, lane + 1, -1.0, 9.0)
	var south: Dictionary = Map.data.south      # the second path leaves through the south side of that lane
	for e in [[h - 1.0, south.x0], [south.x1, far + 1.0]]:
		_box(body, (e[0] + e[1]) / 2, lane + 0.5, (e[1] - e[0]) / 2, 0.5, -1.0, 9.0)
	for x in [south.x0 - 0.5, south.x1 + 0.5]:
		_box(body, x, (lane + Map.data.town.z0) / 2, 0.5, (Map.data.town.z0 - lane) / 2, -1.0, 9.0)
	var town: Dictionary = Map.data.town        # and it ends in the town square, which is wider
	for e in [[town.x0, south.x0], [south.x1, town.x1]]:
		_box(body, (e[0] + e[1]) / 2, town.z0 - 0.5, (e[1] - e[0]) / 2, 0.5, -1.0, 9.0)
	var lanes: Array = Map.data.lanes.values()  # two more paths lead out of its west side, one north of the other: each is [x0, x1, z0, z1]
	var cut: Array = Map.data.short.reg         # the short cut runs from the village's south side to the first of them
	for w: Array in lanes:
		for z in [w[2] - 0.5, w[3] + 0.5]:
			var from: float = cut[1] if z < cut[3] else w[0]
			_box(body, (from + town.x0) / 2, z, (town.x0 - from) / 2, 0.5, -1.0, 9.0)
		_box(body, w[0] - 0.5, (w[2] + w[3]) / 2, 0.5, (w[3] - w[2]) / 2 + 1, -1.0, 9.0)
	_box(body, (cut[0] + lanes[0][0]) / 2, lanes[0][2] - 0.5, (lanes[0][0] - cut[0]) / 2, 0.5, -1.0, 9.0)
	for x in [cut[0] - 0.5, cut[1] + 0.5]:
		_box(body, x, (h + lanes[0][2]) / 2, 0.5, (lanes[0][2] - h) / 2, -1.0, 9.0)
	for e in [[-h - 1.0, cut[0]], [cut[1], h + 1.0]]:
		_box(body, (e[0] + e[1]) / 2, h + 0.5, (e[1] - e[0]) / 2, 0.5, -1.0, 9.0)
	_pond_walls(body, h)
	var south_of: float = lanes[-1][3]
	_box(body, town.x0 - 0.5, (south_of + town.z1) / 2, 0.5, (town.z1 - south_of) / 2 + 1, -1.0, 9.0)
	var b: Dictionary = Map.data.bridge          # on the east side the clock bridge leads out: reg = [x0, x1, z0, z1]
	for e in [[town.z0 - 1, b.reg[2]], [b.reg[3], town.z1 + 1]]:
		_box(body, town.x1 + 0.5, (e[0] + e[1]) / 2, 0.5, (e[1] - e[0]) / 2, -1.0, 9.0)
	for z in [b.reg[2] - 0.5, b.reg[3] + 0.5]:
		_box(body, (town.x1 + b.pass[0]) / 2, z, (b.pass[0] - town.x1) / 2, 0.5, -1.0, 12.0)
	var w: Array = b.pass                        # beyond it, the road to the castle towers, which is wider
	for z in [w[2] - 0.5, w[3] + 0.5]:
		_box(body, (w[0] + w[1]) / 2 - 0.7, z, (w[1] - w[0]) / 2, 0.5, -1.0, 9.0)
	for e in [[w[2], b.reg[2]], [b.reg[3], w[3]]]:
		_box(body, w[0] - 0.5, (e[0] + e[1]) / 2, 0.5, (e[1] - e[0]) / 2, -1.0, 9.0)
	_box(body, (110 + w[1]) / 2, b.z, (w[1] - 110) / 2, 10, -1.0, 0.0)
	var v: Array = b.village                     # Lantern Village lies beyond the pass, on level ground; its edge is in "walls"
	_box(body, (v[0] + v[1]) / 2, (v[2] + v[3]) / 2, (v[1] - v[0]) / 2 + 1, (v[3] - v[2]) / 2 + 1, -1.0, 0.0)
	var wood: Array = b.wood                     # the wood around it
	_box(body, (wood[0] + wood[1]) / 2, (wood[2] + wood[3]) / 2, (wood[1] - wood[0]) / 2 + 1, (wood[3] - wood[2]) / 2 + 1, -1.0, 0.0)
	_mountain_pass(body, tall)
	for i in b.prof.size() - 1:
		var p: Array = b.prof[i]
		var q: Array = b.prof[i + 1]
		var slab := PackedVector3Array()
		for z in [b.z - b.hw - 0.1, b.z + b.hw + 0.1]:
			slab.append_array([Vector3(p[0], -0.5, z), Vector3(q[0], -0.5, z), Vector3(p[0], p[1], z), Vector3(q[0], q[1], z)])
		var hull := ConvexPolygonShape3D.new()
		hull.points = slab
		_shape(body, hull, Vector3.ZERO)
	_box(body, (town.x0 + town.x1) / 2, town.z1 + 0.5, (town.x1 - town.x0) / 2 + 1, 0.5, -1.0, 9.0)
	for s in [-1, 1]:
		_box(body, h + 0.5, s * (lane + h + 1) / 2, 0.5, (h + 1 - lane) / 2, -1.0, 9.0)
		if s < 0:
			_box(body, (h + far) / 2, s * (lane + 0.5), (far - h) / 2 + 1, 0.5, -1.0, 9.0)
	# raised ground: a square block, and slopes for the steps up to it (rising from x0 - slope to x0)
	for q in Map.data.raised:
		var up := PackedVector3Array()
		for z in [q.z0, q.z1]:
			up.append_array([Vector3(q.x0 - q.slope, 0, z), Vector3(q.x1, 0, z), Vector3(q.x0, q.top, z), Vector3(q.x1, q.top, z)])
		var hill := ConvexPolygonShape3D.new()
		hill.points = up
		_shape(body, hill, Vector3.ZERO)
	for q in Map.data.humps:              # arched bridges along x: [x, z, half as long, half as wide, height]
		var arch := PackedVector3Array()
		for i in 15:
			var u := i / 7.0 - 1.0
			for s in [-1.0, 1.0]:
				arch.append(Vector3(q[0] + u * q[2], q[4] * (1.0 - u * u), q[1] + s * q[3]))
		var bow := ConvexPolygonShape3D.new()
		bow.points = arch
		_shape(body, bow, Vector3.ZERO)
	# the road is slightly rounded: 2 cm above the ground at its edges, 5 cm in the middle
	var r: float = Map.data.road
	var e: float = Map.data.end
	for turn in [false, true]:
		var pts := PackedVector3Array()
		for end in [-e, e]:
			for p in [[-r - 0.12, 0.0], [-r, 0.02], [-r / 2, 0.0425], [0, 0.05], [r / 2, 0.0425], [r, 0.02], [r + 0.12, 0.0]]:
				pts.append(Vector3(end, p[1], p[0]) if turn else Vector3(p[0], p[1], end))
		var s := ConvexPolygonShape3D.new()
		s.points = pts
		_shape(body, s, Vector3.ZERO)


func _denizen(n: Dictionary, kit: Node) -> void:
	var pet: bool = n.has("pet")
	var m: CharacterBody3D = (Toot if n.has("worries") else Yam if n.has("follows") else Pet).new() if pet else MINIS[n.color].instantiate()
	if pet:
		m.setup(n.pet)
	m.name = n.name
	if n.has("follows"):
		m.leader = n.follows
	if n.name == Map.data.orders.from:      # his Paper Dove sits on his box
		var dove := Perch.new()
		dove.name = "Stamp"
		dove.post = m
		add_child(dove)
	m.line = n.name + ": " + n.line
	m.lessons = n.get("lessons", [])
	m.greet = n.get("greet", "")
	m.block = n.get("block", {})
	m.leave = n.get("leave", "Leave")
	m.duel = n.get("duel", {})
	if m.duel.get("species", "") in Game.pals:
		m.greet = n.again
	m.card_up = n.get("up", 0.0)
	var k: float = MINI_SCALE / 4.0 * n.size
	m.walk_speed = 0.3 * k
	for p in n.route:
		m.route.append(Vector3(p[0], 0, p[1]))
	m.loop = n.has("loop")
	m.face = deg_to_rad(n.face)
	m.pinned = n.has("pin")
	m.sits = n.has("sits")
	m.lean = n.get("lean", [])
	m.position = m.route[0] + Vector3(0, (0.0 if m.pinned else 0.08) + n.get("y", 0.0), 0)
	if n.has("roam"):
		m.roam = n.roam
		m.route.clear()
	m.get_node("Model").scale = Vector3.ONE * n.size * (1.0 if pet else MINI_SCALE)
	if n.has("hat"):                     # it is already in place, so it only has to hang on his head
		m.find_child(n.get("on", "Head"), true, false).add_child(kit.find_child(n.hat, true, false).duplicate())
	var c := CapsuleShape3D.new()
	c.radius = 0.34
	c.height = 0.8 * k
	m.get_node("Collision").shape = c
	m.get_node("Collision").position.y = 0.4 * k
	add_child(m)
	if n.name == "Howard":
		howard.add(m, n.get("part", ""))
	if n.has("block"):
		var gate := Gate.new()
		gate.setup(m, n.block)
		add_child(gate)
	if n.has("tips"):
		var tips := Tips.new()
		tips.guide = m
		tips.words = n.tips
		add_child(tips)

extends RefCounted
## The village map (village.json, made by layout.py), shared by everything that needs to know what stands where.
## The web version reads the same file.

static var data: Dictionary = load("res://village/village.json").data
static var boxes: Array = _all_boxes()   ## [centre x, centre z, half x, half z, top, and the height of the ground there if it isn't 0]
const INDOORS := 260.0                ## from this x on you are in one of the rooms, far off in the same world



## All building pieces under one node: the village's, the station's, the post office's and the players' own house. The caller frees it.
static func kit() -> Node:
	var all: Node = load("res://village/village_kit.glb").instantiate()
	for f in ["station_kit", "post_kit", "home_kit", "forest_kit", "pass_kit"]:
		var more: Node = load("res://village/%s.glb" % f).instantiate()
		for c in more.get_children():
			more.remove_child(c)
			c.owner = null
			all.add_child(c)
		more.free()
	return all


static func _all_boxes() -> Array:
	var t: Array = data.train
	return data.boxes + [[t[0] - 0.685, t[1], 1.235, 0.24, 0.7]]


## How far the camera can go from here in this direction without ending up inside a fence or a tree. (Houses: see orbit_camera.gd.)
static func camera_room(from: Vector3, way: Vector3, most: float) -> float:
	var end := from + way * most
	var best := most
	for b in boxes:
		var hx: float = b[2] + 0.25
		var hz: float = b[3] + 0.25
		if absf(end.x - b[0]) < hx and absf(end.z - b[1]) < hz and end.y < b[4] + 0.15 and not is_house(b):
			var into := 0.0
			if absf(way.x) > 0.0001:
				into = maxf(into, (b[0] - signf(way.x) * hx - from.x) / way.x)
			if absf(way.z) > 0.0001:
				into = maxf(into, (b[1] - signf(way.z) * hz - from.z) / way.z)
			if into > 0.0:
				best = minf(best, maxf(0.9, into))
	return best


## How high the ground is on one of the low hills (0 beside them).
static func hill(x: float, z: float) -> float:
	for h in data.hills:
		var d: float = Vector2(x - h[0], z - h[1]).length() / h[2]
		if d < 1.0:
			return h[3] * (1.0 if d < 0.4 else 0.5 + 0.5 * cos(PI * (d - 0.4) / 0.6))
	return 0.0


## Houses and the like stop the camera; fences and trees only bring it closer.
static func is_house(b: Array) -> bool:
	return b[4] - (b[5] if b.size() > 5 else 0.0) >= 6.0


## How high the ground is up the mountain pass: read off a table with a height for every metre ("ground" in the map, in centimetres).
static func climb(x: float, z: float) -> float:
	var g: Dictionary = data.ground
	var u: float = x - g.x
	var v: float = z - g.z
	if u < 0.0 or v < 0.0 or u >= g.nx - 1.0 or v >= g.nz - 1.0:
		return 0.0
	var i := int(u)
	var at := int(v) * int(g.nx) + i
	var h: Array = g.h
	return lerpf(lerpf(h[at], h[at + 1], u - i), lerpf(h[at + int(g.nx)], h[at + int(g.nx) + 1], u - i), v - int(v)) * 0.01


## How high the clock bridge is at this x.
static func bridge(x: float) -> float:
	var prof: Array = data.bridge.prof
	for i in prof.size() - 1:
		if x >= prof[i][0] and x < prof[i + 1][0]:
			return lerpf(prof[i][1], prof[i + 1][1], (x - prof[i][0]) / (prof[i + 1][0] - prof[i][0]))
	return 0.0


static func on_bridge(p: Vector3) -> bool:
	return absf(p.x - data.bridge.x) < data.bridge.half and absf(p.z - data.bridge.z) < 3.0


## Is there room for something here?
static func is_free(x: float, z: float, gap: float) -> bool:
	for b in boxes:
		if absf(x - b[0]) < b[2] + gap and absf(z - b[1]) < b[3] + gap:
			return false
	return true


## Can you walk straight from a to b?
static func clear(a: Vector3, b: Vector3, gap: float) -> bool:
	var dx := b.x - a.x
	var dz := b.z - a.z
	var mx := a.x + dx * 0.5
	var mz := a.z + dz * 0.5
	var rx := absf(dx) * 0.5 + gap
	var rz := absf(dz) * 0.5 + gap
	for x in boxes:
		if absf(x[0] - mx) >= x[2] + rx or absf(x[1] - mz) >= x[3] + rz:
			continue                      # nowhere near
		var t0 := 0.0
		var t1 := 1.0
		for ax in [[a.x - x[0], dx, x[2] + gap], [a.z - x[1], dz, x[3] + gap]]:
			if absf(ax[1]) < 0.0001:
				if absf(ax[0]) >= ax[2]:
					t1 = -1.0
			else:
				var p: float = (-ax[2] - ax[0]) / ax[1]
				var q: float = (ax[2] - ax[0]) / ax[1]
				t0 = maxf(t0, minf(p, q))
				t1 = minf(t1, maxf(p, q))
		if t0 < t1:
			return false
	return true


## Is this on the second path, the one that leaves the station's square, or in the town it leads to?
static func on_second(p: Vector3) -> bool:
	var s: Dictionary = data.south
	return p.x > s.x0 and p.x < s.x1 and p.z > s.z0 or in_town(p)


## Is this in Minute City, the town at the end of it (or on its bridge, the road beyond, or one of the paths that lead out of it)?
static func in_town(p: Vector3) -> bool:
	var t: Dictionary = data.town
	return p.x > t.x0 and p.x < t.x1 and p.z > t.z0 or [data.bridge.reg, data.bridge.pass, data.bridge.yard, data.lanes.woods, data.lanes.yard, data.short.reg].any(func(b: Array) -> bool:
		return p.x > b[0] and p.x < b[1] and p.z > b[2] and p.z < b[3])


## How far is this from the middle of the nearest path?
static func off_path(x: float, z: float) -> float:
	var best := INF
	for p in data.trail + data.trail2 + data.trail3 + data.trail4 + data.trail5 + data.hut_way + data.next_way + data.den_way + data.wood_way:
		best = minf(best, Vector2(p[0] - x, p[1] - z).length())
	return best


## The paths where wild toys live, in the order of Game.PATHS.
static func path_way(path: int) -> Array:
	return [data.trail, data.trail2, data.trail3, data.trail4, data.trail5, data.hut_way, data.next_way, data.den_way, data.wood_way][path]


## How far a spot is from one of them.
static func off_way(x: float, z: float, path: int) -> float:
	var best := INF
	for p: Array in path_way(path):
		best = minf(best, Vector2(p[0] - x, p[1] - z).length())
	return best


## Which of them you are on, -1 = none.
static func road_at(x: float, z: float) -> int:
	var best := -1
	var near := 6.0
	for i in 9:
		var d := off_way(x, z, i)
		if d < near:
			near = d
			best = i
	return best


## Is this on the part of Ridge Line Road where wild toys live?
static func on_ridge_road(p: Vector3) -> bool:
	var w: Array = data.lanes.woods
	return p.x > w[0] and p.x < w[1] and p.z > w[2] and p.z < w[3]


## Is this up the mountain pass, behind the barrier?
static func on_pass(p: Vector3) -> bool:
	return p.x > data.bridge.foot and p.x < INDOORS


## The place of interest you are at, "" = none. owned = the upgrades you have: the rats' hideout is no place to rest before it is yours.
static func haven_at(p: Vector3, owned: Array) -> String:
	for h: Dictionary in data.havens:
		var b: Array = h.area
		if p.x > b[0] and p.x < b[1] and p.z > b[2] and p.z < b[3] and (not h.has("need") or h.need in owned):
			return h.name
	return ""


## The one with this name. Older saves don't know where you came by last: then a likely one for where you are.
static func haven(n: String, p: Vector3) -> Dictionary:
	for h: Dictionary in data.havens:
		if h.name == n:
			return h
	if p.x < INDOORS:
		for h: Dictionary in data.havens:
			if h.has("guess") and p.x > h.guess[0] and p.x < h.guess[1] and p.z > h.guess[2] and p.z < h.guess[3]:
				return h
	return data.havens[3 if in_forest(p) else 0]


## How much of an evening it is here, 0 to 1: it is always dusk in Lantern Village, and it grows dark on the way down to it (the web page has the same in dusk.js).
static func dusk(p: Vector3) -> float:
	var v: Array = data.bridge.village
	var x: float = p.x - (v[0] + v[1]) / 2.0
	if p.x > INDOORS or p.y > 40.0:       # (or high above, where the map is drawn from)
		return 0.0
	if x < 0.0:                           # dark as far as the wood reaches, and day again before you come to the station
		x = x * 0.75 if x > -34.0 else -25.5 + (x + 34.0) * 3.5
	return 1.0 - smoothstep(26.0, 58.0, Vector2(x, p.z - (v[2] + v[3]) / 2.0).length())


## Inside the fence of Lantern Village.
static func by_lanterns(x: float, z: float) -> bool:
	return Vector2(x - data.wood.at[0], z - data.wood.at[1]).length() < data.wood.edge


## In the wood around it, where wild toys live.
static func in_wood(x: float, z: float) -> bool:
	var w: Array = data.bridge.wood
	return x > w[0] and x < w[1] and z > w[2] and z < w[3] and not by_lanterns(x, z)


## Is this in the rat soldiers' cabin?
static func in_hut(p: Vector3) -> bool:
	return p.x > INDOORS and data.rooms.any(func(r: Dictionary) -> bool: return r.get("home", "").begins_with("Hut") and absf(p.x - r.x) < 50.0)


## Is this in the dark forest behind Clock Repair?
static func in_forest(p: Vector3) -> bool:
	return absf(p.x - data.rooms[-1].x) < 50.0


## May wild toys come here? Not into the village, the station's square or the town, nor past the rat soldiers.
static func for_toys(x: float, z: float) -> bool:
	if x > INDOORS:                       # the dark forest: only its open, level ground
		return off_path(x, z) < 0.7
	if in_wood(x, z):                     # the wood around Lantern Village: on its open ground, and not into the village
		return off_way(x, z, 8) < 1.3
	if by_lanterns(x, z):
		return false
	if x > 130.0:                         # up the pass: on the road, but not down to the rat soldier, on the bridge or up at Brass's place
		return x > data.errand.rat.toys and off_path(x, z) < 2.2
	return x < data.lanes.woods[1] if z > data.lanes.woods[2] and x < 60.0 else x > 28.0 and (x < 70.0 or z > data.orders.clear)


## A random free spot on or beside one of the paths where wild toys live, clear of the village and the station.
static func path_spot(gap: float, path := 0) -> Vector3:
	var way := path_way(path)
	var wide := Vector2(2.6, 1.0) if path == 1 else Vector2(0.3, 0.3) if path == 3 else Vector2(1.0, 2.6)      # the second path runs south, the first and third along x
	for i in 300:
		var p: Array = way.pick_random()
		var x: float = p[0] + randf_range(-wide.x, wide.x)
		var z: float = p[1] + randf_range(-wide.y, wide.y)
		if (path >= 2 or x > 29.0) and (path < 4 or for_toys(x, z)) and (path != 1 or z > data.orders.clear + 1.0) and is_free(x, z, gap):
			return Vector3(x, climb(x, z) + 0.02, z)
	return Vector3(way[45][0], climb(way[45][0], way[45][1]) + 0.02, way[45][1]) if path else Vector3(40, 0.02, 0)

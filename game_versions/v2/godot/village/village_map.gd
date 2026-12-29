extends RefCounted
## The village map (village.json, made by layout.py), shared by everything that needs to know what stands where.
## The web version reads the same file.

static var data: Dictionary = load("res://village/village.json").data
static var boxes: Array = _all_boxes()   ## [centre x, centre z, half x, half z, top]



## All building pieces under one node: the village's, the station's, the post office's and the players' own house. The caller frees it.
static func kit() -> Node:
	var all: Node = load("res://village/village_kit.glb").instantiate()
	for f in ["station_kit", "post_kit", "home_kit"]:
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
		if absf(end.x - b[0]) < hx and absf(end.z - b[1]) < hz and end.y < b[4] + 0.15 and b[4] != 6:
			var into := 0.0
			if absf(way.x) > 0.0001:
				into = maxf(into, (b[0] - signf(way.x) * hx - from.x) / way.x)
			if absf(way.z) > 0.0001:
				into = maxf(into, (b[1] - signf(way.z) * hz - from.z) / way.z)
			if into > 0.0:
				best = minf(best, maxf(0.9, into))
	return best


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


## Is this in Minute City, the town at the end of it (or on its bridge, or on the road beyond)?
static func in_town(p: Vector3) -> bool:
	var t: Dictionary = data.town
	return p.x > t.x0 and p.x < t.x1 and p.z > t.z0 or [data.bridge.reg, data.bridge.pass].any(func(b: Array) -> bool:
		return p.x > b[0] and p.x < b[1] and p.z > b[2] and p.z < b[3])


## How far is this from the middle of the nearest path?
static func off_path(x: float, z: float) -> float:
	var best := INF
	for p in data.trail + data.trail2:
		best = minf(best, Vector2(p[0] - x, p[1] - z).length())
	return best


## A random free spot on or beside the first or the second path, clear of the village and the station.
static func path_spot(gap: float, second := false) -> Vector3:
	for i in 300:
		var p: Array = (data.trail2 if second else data.trail).pick_random()
		var x: float = p[0] + (randf_range(-2.6, 2.6) if second else randf_range(-1.0, 1.0))
		var z: float = p[1] + (randf_range(-1.0, 1.0) if second else randf_range(-2.6, 2.6))
		if x > 29.0 and (not second or z > data.orders.clear + 1.0) and is_free(x, z, gap):
			return Vector3(x, 0.02, z)
	return Vector3(data.trail2[45][0], 0.02, data.trail2[45][1]) if second else Vector3(40, 0.02, 0)

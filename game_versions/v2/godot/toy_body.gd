extends Node3D
## The visible part of a creature. Plays the model's own clips when it has them (the rat);
## toys without clips (the train) get simple bounces and tilts made here.
## Moves: Idle, Walk, Attack, Hit, Defeat.

var species := ""
var anim: AnimationPlayer
var pivot: Node3D
var move := "Idle"
var _t := randf() * TAU
var _tween: Tween
var _key: Node3D                     # wind-up key, turns all the time
var _wheels: Array[Node3D] = []
var _gears: Dictionary[Node3D, float] = {}      # clockwork that shows: how fast each turns
var _wings: Array[Node3D] = []        # left, right
var _key_axis := Vector3.UP
var _hover := 0.0
var _arms: Array = []                 # parts that swing to a beat (drumsticks, a pecking neck): [part, turned pose, sharpness, idle share]
var _roll := 0.0                      # seconds of fast drumming left
var _beat := 0.0
var _pace := 1.0                      # how fast they swing when not attacking
var _legs: Array[Node3D] = []         # left, right: they stride when it walks
var _hugs: Array = []                 # left, right: [arm, its pose in a hug, its pose over the eyes]
var _embrace := 0.0                   # how far the arms are closed, and how far they hide its eyes
var _shy := 0.0
var _crows: Array[Node3D] = []        # neck, lower beak: the head goes back and the beak opens when it crows
var _crow := 0.0
var _blade: Node3D                    # the arm with the weapon, held upright until it strikes
const SmoothLoop := preload("res://smooth_loop.gd")
var _jam := INF                       # seconds until its works get stuck for a moment; below zero = stuck
var _glow: OmniLight3D                # the light inside a lantern
var _wild := 0.0                      # eases from the idle swing to the full one


func setup(s: String) -> void:
	species = s
	var info: Dictionary = Game.SPECIES[s]
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON
	pivot = Node3D.new()
	pivot.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(pivot)
	var m: Node3D = load(info.scene).instantiate()
	m.scale = Vector3.ONE * float(info.scale)
	m.position.z = float(info.center_z) * float(info.scale)
	pivot.add_child(m)
	var found := m.find_children("*", "AnimationPlayer", true, false)
	_hover = info.get("hover", 0.0)
	_key_axis = info.get("key_axis", Vector3.UP)
	for w in info.get("wings", []):
		_wings.append(m.find_child(w, true, false))
	_pace = info.get("pace", 1.0)
	for a in info.get("drum", []):
		_arms.append([m.find_child(a[0], true, false), Quaternion(a[1].normalized(), a[2].normalized()), a[3], a[4]])
	if info.has("key"):
		_key = m.find_child(info.key, true, false)
	for g in info.get("gears", {}):
		_gears[m.find_child(g, true, false) as Node3D] = info.gears[g]
	for l in info.get("legs", []):
		_legs.append(m.find_child(l, true, false))
	for a in info.get("hugs", []):
		var side := 1.0 if a.ends_with("L") else -1.0
		var hangs := Vector3(side * 0.43, -0.9, 0.29).normalized()
		_hugs.append([m.find_child(a, true, false), Quaternion(hangs, Vector3(side * -0.3, 0.1, 1.0).normalized()), Quaternion(hangs, Vector3(side * -0.38, 0.6, 0.75).normalized())])
	for c in info.get("crows", []):
		_crows.append(m.find_child(c, true, false))
	if info.has("blade"):
		_blade = m.find_child(info.blade, true, false)
	if info.has("glow"):
		_glow = OmniLight3D.new()
		_glow.light_color = info.glow[0]
		_glow.light_energy = info.glow[1]
		_glow.omni_range = 2.6
		_glow.distance_fade_enabled = true
		_glow.distance_fade_begin = 18.0
		_glow.distance_fade_length = 6.0
		pivot.add_child(_glow)
		_glow.position = Vector3(0, 0.4, 0)
	if info.has("jams"):
		_jam = randf_range(1.5, 6.0)
	for w in info.get("wheels", []):
		_wheels.append(m.find_child(w, true, false))
	if not found.is_empty() and found[0].has_animation("Idle"):
		anim = found[0]
		for n in ["Idle", "Walk"]:
			SmoothLoop.apply(anim.get_animation(n), n == "Walk")
		anim.play("Idle")


## How far the camera is: a long way off it stands still, further still it is not drawn.
func near(dist: float) -> void:
	visible = dist < 50.0
	set_process(dist < 30.0)
	if anim:
		anim.active = dist < 30.0


func play(what: String) -> void:
	if what == move and what in ["Idle", "Walk"]:
		return
	move = what
	if what == "Attack":
		_roll = 0.8
		_beat = 0.0
	if anim:
		anim.play(what, 0.12)
		if what in ["Attack", "Hit", "Rebuild"]:      # "Collapse" stays down
			anim.queue("Idle")
			move = "Idle"
		return
	if _tween:
		_tween.kill()
	_tween = create_tween().set_trans(Tween.TRANS_SINE)
	match what:
		"Crow":                           # stretches up, throws its head back, and lets go, beating its wings
			_roll = 1.35
			_beat = 0.0
			_tween.tween_property(self, "_crow", 1.0, 0.25)
			_tween.parallel().tween_property(pivot, "rotation:x", -0.2, 0.25)
			_tween.tween_property(self, "_crow", 0.0, 0.3).set_delay(0.85)
			_tween.parallel().tween_property(pivot, "rotation:x", 0.0, 0.3).set_delay(0.85)
		"Attack" when _blade:             # levels it, winds up, and sweeps right round
			_jam = maxf(_jam, 2.0)
			_tween.tween_property(_blade, "rotation:x", PI / 2, 0.22)
			_tween.parallel().tween_property(pivot, "rotation:y", -1.0, 0.28)
			_tween.tween_property(pivot, "rotation:y", 1.15, 0.2)
			_tween.tween_property(pivot, "rotation:y", 0.0, 0.3).set_delay(0.12)
			_tween.parallel().tween_property(_blade, "rotation:x", 0.0, 0.3).set_delay(0.12)
		"Attack" when _hugs:              # opens up, leans in, and holds on tight
			_shy = 0.0
			_tween.tween_property(self, "_embrace", 1.0, 0.28)
			_tween.parallel().tween_property(pivot, "rotation:x", 0.2, 0.28)
			_tween.tween_property(self, "_embrace", 0.0, 0.35).set_delay(0.3)
			_tween.parallel().tween_property(pivot, "rotation:x", 0.0, 0.35).set_delay(0.3)
		"Hit" when _hugs:                 # covers its eyes
			_embrace = 0.0
			_tween.tween_property(self, "_shy", 1.0, 0.12)
			_tween.parallel().tween_property(pivot, "rotation:x", -0.16, 0.12)
			_tween.tween_property(self, "_shy", 0.0, 0.3).set_delay(0.45)
			_tween.parallel().tween_property(pivot, "rotation:x", 0.0, 0.3).set_delay(0.45)
		"Defeat" when _hugs:              # sits down with a thump
			for l in _legs:
				_tween.parallel().tween_property(l, "rotation:x", -PI / 2, 0.35)
			_tween.parallel().tween_property(pivot, "position:y", -0.1 * float(Game.SPECIES[species].scale), 0.4).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
			_tween.parallel().tween_property(pivot, "rotation:x", 0.1, 0.4)
		"Defeat" when Game.SPECIES[species].has("folds"):      # sinks down and folds up flat
			_tween.tween_property(pivot, "position:y", 0.0, 0.45)
			_tween.parallel().tween_property(pivot, "scale:y", 0.24, 0.5).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
			_tween.parallel().tween_property(_glow, "light_energy", 0.0, 0.4)
		"Attack":                         # rear up, then slam down
			_tween.tween_property(pivot, "rotation:x", -0.35, 0.12)
			_tween.tween_property(pivot, "rotation:x", 0.12, 0.09)
			_tween.tween_property(pivot, "rotation:x", 0.0, 0.25)
		"Hit":
			for a in [0.3, -0.22, 0.12, 0.0]:
				_tween.tween_property(pivot, "rotation:z", a, 0.09)
		"Defeat":                         # tips over onto its side
			_tween.tween_property(pivot, "rotation:z", -0.2, 0.2)
			_tween.tween_property(pivot, "rotation:z", PI / 2, 0.45).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
			_tween.parallel().tween_property(pivot, "position:y", 0.14, 0.4)
		_:
			_tween.tween_property(pivot, "rotation", Vector3.ZERO, 0.15)
			_tween.parallel().tween_property(pivot, "position", Vector3.ZERO, 0.15)
			if _blade:
				_tween.parallel().tween_property(_blade, "rotation:x", 0.0, 0.15)
	if what in ["Attack", "Hit", "Crow"]:
		move = "Idle"


func _process(delta: float) -> void:
	if anim or move == "Defeat":
		return
	_jam -= delta
	if _jam < 0.0:                        # stuck: it shudders on the spot, and then everything runs again
		var busy := _tween and _tween.is_running()
		if _jam < -0.55 or busy:
			_jam = randf_range(3.5, 8.0)
		if not busy:
			var jerk := 0.0 if _jam > 0.0 else signf(sin(_jam * 95.0)) * 0.045
			pivot.rotation = Vector3(jerk * 0.6, jerk, 0.0)
		return
	_t += delta * (11.0 if move == "Walk" else 3.0)
	for i in _legs.size():
		_legs[i].rotation.x = lerpf(_legs[i].rotation.x, (1 - 2 * (i % 2)) * 0.5 * sin(_t * 0.8) if move == "Walk" else 0.0, minf(1.0, delta * 14.0))
	for i in _hugs.size():                # the arms swing against the legs
		var q := Quaternion(Vector3.RIGHT, (2 * i - 1) * 0.35 * sin(_t * 0.8) if move == "Walk" else 0.05 * sin(_t * 0.5))
		_hugs[i][0].quaternion = q.slerp(_hugs[i][1], _embrace).slerp(_hugs[i][2], _shy)
	if move == "Walk" and _hugs and not (_tween and _tween.is_running()):
		pivot.rotation.z = 0.06 * sin(_t * 0.8)      # it sways
	if _key:
		_key.rotate_object_local(_key_axis, delta * (7.0 if move == "Walk" else 2.0))
	for g in _gears:
		g.rotate_object_local(Vector3.BACK, delta * _gears[g] * (4.0 if move == "Walk" or _roll > 0.0 else 1.2))
	for i in _wings.size():
		_wings[i].rotation.y = (1 - 2 * i) * 0.3 * sin(Time.get_ticks_msec() * 0.001 * (34.0 if move == "Walk" else 22.0))
	if not _arms.is_empty():
		_wild = move_toward(_wild, 1.0 if _roll > 0.0 else 0.0, delta * 8.0)
		_roll = maxf(0.0, _roll - delta)
		_beat += delta * TAU * (5.0 if _roll > 0.0 else _pace * (1.6 if move == "Walk" else 0.7))
		for a in _arms:
			a[0].quaternion = Quaternion.IDENTITY.slerp(a[1], pow(0.5 - 0.5 * cos(_beat), a[2]) * lerpf(a[3], 1.0, _wild))
	if _crows:
		_crows[0].quaternion = _crows[0].quaternion.slerp(Quaternion(Vector3.RIGHT, -0.5), _crow)
		_crows[1].rotation.x = 0.55 * _crow
	if _glow:                             # it flickers a little, and flares up when it attacks
		_glow.light_energy = Game.SPECIES[species].glow[1] * (1.0 + 0.12 * sin(_t * 2.3) * sin(_t * 1.1) + 1.4 * _wild)
	if _hover > 0.0:
		pivot.position.y = _hover + 0.03 * sin(_t)
	if move == "Walk":
		for w in _wheels:
			w.rotate_object_local(Vector3.RIGHT, delta * 10.0)
	pivot.scale.y = 1.0 + sin(_t) * (0.035 if move == "Walk" else 0.015)

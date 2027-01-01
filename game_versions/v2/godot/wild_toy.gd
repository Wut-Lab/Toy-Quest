extends "res://mini_nutcracker.gd"
## A wild toy roaming the path, or a rat soldier on patrol beside it.
## Touching it starts a battle; bonking it first starts the battle with a free hit.

const ToyBody := preload("res://toy_body.gd")
const SEE := 2.6                      ## metres at which a chaser notices you
const TOUCH := 0.72                   ## metres between centres that starts the battle

const FIERCE := 0.4                   ## chance that a wild toy is a fierce one: it runs at you when it sees you
const FIERCE_SEE := 5.0               ## metres at which it does
const FIERCE_LOSE := 7.5              ## and at which it gives up
const FIERCE_SPEED := 1.5             ## faster than you walk, slower than you run
const FIERCE_TIME := 6.0              ## seconds until it is out of breath
const BREATH := 5.0                   ## seconds it then needs

const FLEE := 4.5                     ## metres at which a toy smells pepper spray and walks away
const FLEE_SPEED := 1.3

var species := ""
var party: Array = []                 # toys it brings along, see Game.foe_toy
var toy := {}                         # the same for a wild toy itself; stays empty for those who own toys
var brings: Array = []                # the species it brings along
var picks: Array = []                 # which milestone bonuses each of them has, see "picks" in layout.py
var followers: Array[Node3D] = []     # their bodies, rolling along behind it
var level := 1
var battle: Node
var calm := 2.0                       # seconds before it will chase or start a battle
var partner: Node3D                   # the soldier across the path; they turn round together
var turns := 0                        # how often it has reached an end of its patrol
var _chasing := false
var fierce := false
var _charge := 0.0                    # for how long it has been running at you
var _breath := 0.0                    # seconds until it can again
var _fleeing := 0.0                   # seconds until it looks for another way out
var path := 0                         # which path it lives on, see Game.PATHS
var _asleep := false                  # too far from the camera to matter
var frozen := false                   # the battle is moving it


func setup(s: String, lv: int, b: Node) -> void:
	species = s
	level = lv
	battle = b
	var body := ToyBody.new()
	body.name = "Model"
	add_child(body)
	var shape := CapsuleShape3D.new()
	shape.radius = 0.25
	shape.height = 0.8
	var col := CollisionShape3D.new()
	col.shape = shape
	col.position.y = 0.4
	add_child(col)


func _ready() -> void:
	add_to_group(&"wild")
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON
	model.setup(species)
	walk_speed = Game.SPECIES[species].walk
	heading = randf_range(-PI, PI)
	wait = randf_range(0.3, 1.5)
	_pick_target()
	if Game.SPECIES[species].type != "owner":
		toy = Game.foe_toy(species, level)
		fierce = randf() < FIERCE
	party = range(brings.size()).map(func(i): return Game.foe_toy(brings[i], level, picks[i] if i < picks.size() else []))
	for t in party:
		var f := ToyBody.new()
		f.top_level = true
		add_child(f)
		f.setup(t.species)
		followers.append(f)
	line_up()


## Put the followers in a row behind it.
func line_up() -> void:
	for i in followers.size():
		followers[i].global_position = global_position - Vector3(sin(heading), 0, cos(heading)) * 0.65 * (i + 1)
		followers[i].rotation.y = heading
		followers[i].play("Idle")
		followers[i].reset_physics_interpolation()


func _follow(delta: float) -> void:
	var ahead := global_position
	for f in followers:
		var d := ahead - f.global_position
		d.y = 0.0
		var far := d.length() > 0.65
		if far:
			f.global_position += d.normalized() * minf(d.length() - 0.65, walk_speed * 2.2 * delta)
			f.rotation.y = lerp_angle(f.rotation.y, atan2(d.x, d.z), minf(1.0, 8.0 * delta))
		f.global_position.y = global_position.y
		f.play("Walk" if far else "Idle")
		ahead = f.global_position


func get_bonked(_dir: Vector3) -> void:
	battle.start(self, true)


func _physics_process(delta: float) -> void:
	if frozen:
		return
	var dist := _camera_distance(delta)
	if dist < INF:
		_asleep = dist > 55.0             # nobody can see it: it stands still and costs nothing
		model.near(dist)
		for f in followers:
			f.near(dist)
	if _asleep:
		return
	if not is_on_floor():
		velocity.y -= gravity * delta
	calm = maxf(0.0, calm - delta)
	var speed := 0.0
	var player: Node3D = battle.current_player()
	var to := player.global_position - global_position
	var flat := Vector2(to.x, to.z).length()
	var level_with := absf(to.y) < 0.45
	var sprayed: bool = Game.spray_left > 0.0 and not toy.is_empty()      # toy owners don't mind the smell
	if sprayed:
		calm = maxf(calm, 1.0)            # bumping into it starts nothing; bonking it still does
	if calm <= 0.0 and level_with and flat < TOUCH:
		battle.start(self, false)
		return
	var was_chasing := _chasing
	_chasing = false
	if sprayed and flat < FLEE:
		wait = 0.0
		_fleeing -= delta
		if _fleeing <= 0.0:
			_fleeing = 0.35
			_pick_way_out(player)
		if Vector2(target.x - global_position.x, target.z - global_position.z).length() > 0.1 and absf(_turn_to(target, 7.0 * delta)) < 1.0:
			speed = FLEE_SPEED
	elif calm <= 0.0 and level_with and Game.SPECIES[species].chases and flat < SEE and not Map.by_lanterns(player.global_position.x, player.global_position.z) \
			and _clear(global_position, player.global_position):
		wait = 0.0
		_chasing = true
		target = player.global_position
		if absf(_turn_to(target, 3.0 * delta)) < 0.7:
			speed = walk_speed * 1.6
	elif fierce and _runs_at(player, flat, absf(to.y), was_chasing, delta):
		wait = 0.0
		_chasing = true
		target = player.global_position
		if absf(_turn_to(target, 6.0 * delta)) < 0.9:
			speed = FIERCE_SPEED
	elif wait > 0.0:
		wait -= delta
		if wait <= 0.0:
			if route and is_instance_valid(partner) and partner.turns < turns and not partner._chasing:
				wait = 0.1                # not until the other one is there too
			else:
				_pick_target()
	else:
		if was_chasing and route:
			target = route[_leg]          # lost you: back to its patrol
		if absf(_turn_to(target, turn_rate * delta)) < 0.6:
			speed = walk_speed
		if Vector2(target.x - global_position.x, target.z - global_position.z).length() < 0.15:
			if route.is_empty():
				wait = randf_range(0.8, 2.5)
			elif _leg in [0, route.size() - 1]:
				turns += 1
				wait = 1.2
			else:
				_pick_target()
	velocity.x = sin(heading) * speed
	velocity.z = cos(heading) * speed
	var before := global_position
	move_and_slide()
	_stuck = _stuck + delta if speed > 0.0 and before.distance_to(global_position) < speed * delta * 0.4 else 0.0
	if _stuck > 0.4:
		_stuck = 0.0
		_pick_target()
	model.rotation.y = heading
	model.play("Walk" if speed > 0.0 else "Idle")
	_follow(delta)


## Does a fierce toy run at you now? It stays where toys may go, leaves you alone while you talk or walk through a door, and has to catch its breath.
func _runs_at(player: Node3D, flat: float, up: float, already: bool, delta: float) -> bool:
	_breath = maxf(0.0, _breath - delta)
	var at := player.global_position
	if calm > 0.0 or _breath > 0.0 or not player.controlled or up > 1.5 or flat > (FIERCE_LOSE if already else FIERCE_SEE) or not Map.for_toys(at.x, at.z) or not _clear(global_position, at):
		return false
	if not already:
		_charge = 0.0
		_call_out()
	_charge += delta
	if _charge > FIERCE_TIME:
		_breath = BREATH
	return true


## The "!" above a toy that has seen you.
func _call_out() -> void:
	Sound.play("bonk")
	var l := Label3D.new()
	l.text = "!"
	l.font_size = 120
	l.outline_size = 34
	l.pixel_size = 0.006
	l.modulate = Color("ff7a3d")
	l.outline_modulate = Color("3a2013")
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	l.position.y = Game.SPECIES[species].get("top", 0.7) + 0.35
	add_child(l)
	var tw := create_tween()
	tw.tween_property(l, "scale", Vector3.ONE, 0.25).from(Vector3.ONE * 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(0.8)
	tw.tween_callback(l.queue_free)


## Pepper spray: of all the steps it could take, the one that gets it farthest away from you and from where you are heading, so it steps out of your way.
func _pick_way_out(from: Node3D) -> void:
	var here := global_position
	var a0 := Vector2(from.global_position.x, from.global_position.z)
	var a1 := a0 + Vector2(from.velocity.x, from.velocity.z) * 1.2
	var off := func(p: Vector3) -> float: return Vector2(p.x, p.z).distance_to(Geometry2D.get_closest_point_to_segment(Vector2(p.x, p.z), a0, a1))
	var most := maxf(2.6, _off(here.x, here.z))
	var best: float = off.call(here) - 0.2
	target = here
	for i in 16:
		var a := TAU * i / 16.0
		var to := here + Vector3(sin(a), 0.0, cos(a)) * 1.2
		var far: float = off.call(to)
		if far > best and Map.for_toys(to.x, to.z) and _off(to.x, to.z) <= most and _clear(here, to):
			best = far
			target = to


## How far this is from the path it must keep to: by the hideout, in the yetis' hollow and in the wood around Lantern Village they stay where they live.
func _off(x: float, z: float) -> float:
	return Map.off_way(x, z, path) if path in [5, 7, 8] else Map.off_path(x, z)


## Toys stay on and beside the path; a soldier walks to the next point of its patrol (see mini_nutcracker.gd).
func _pick_target() -> void:
	if route:
		super()
		return
	var here := global_position
	var most := maxf(2.6, _off(here.x, here.z))
	for i in 40:
		var a := randf_range(-PI, PI)
		var d := randf_range(1.0, 5.0)
		target = here + Vector3(sin(a) * d, 0.0, cos(a) * d)
		if Map.for_toys(target.x, target.z) and _off(target.x, target.z) < most and _clear(here, target):
			return
	target = here

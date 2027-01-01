extends CharacterBody3D
## A denizen of the village: stands at its house or walks a short path, stops for a moment when you come close,
## and turns to you and answers when you talk to it (see talk.gd).

const SmoothLoop := preload("res://smooth_loop.gd")

@export var line := "Hi!"             ## what it says
@export var walk_speed := 0.3         ## m/s - matches the stride of the short legs
@export var turn_rate := 1.6          ## radians per second
@export var room_half := 29.0         ## strollers without a path stay this far inside the edge of the world

const Map := preload("res://village/village_map.gd")
const BOX_GAP := 0.4

var greet := ""                       # what the menu says before you pick a lesson
var leave := "Leave"                  # what the button to close it says
var duel := {}                        # somebody who owns toys and battles for fun (see village/friends.gd)
var block := {}                       # somebody who bars the way until he is heard (see village/gate.gd)
var lessons: Array = []               # somebody with lessons to give opens a menu instead (see lessons.gd)
var card_up := 0.0                    # how much higher its cards sit (for a tall hat)
var route: Array[Vector3] = []        # its path, walked to and fro; a single point = it stands there
var loop := false                     # walks round and round instead
var roam: Array = []                  # wanders freely inside these borders: x and z from, x and z to
var pinned := false                   # never leaves its place, not even to fall (it stands behind a counter)
var sits := false                     # sits on a bench or a chair, legs straight out, and never turns or gets up
var lean: Array = []                  # how it nestles up to somebody while it sits: [bone, degrees forward, round, sideways]
var _leant := {}                      # bone -> how the clip had it, and how it is now
var face := 0.0                       # which way it looks while standing at its house
var _leg := 0
var _way := 1
var heading := 0.0
var target := Vector3.ZERO
var wait := 0.0                       # seconds left standing still
var talk_left := 0.0                  # seconds the speech bubble stays up
var look_at_body: Node3D              # who it is facing while standing
var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
var anim: AnimationPlayer
var _stuck := 0.0
var _near := false
var _check := 0.0                     # seconds until it looks again how far the camera is

@onready var model: Node3D = $Model


func _ready() -> void:
	add_to_group(&"minis")
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON
	for c in model.get_children():
		c.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_check = randf() * 0.4
	heading = face
	wait = randf_range(0.3, 1.5)
	anim = model.find_children("*", "AnimationPlayer", true, false)[0]
	for n in ["Idle", "Walk"]:
		SmoothLoop.apply(anim.get_animation(n), n == "Walk")
	anim.play("Idle")
	anim.seek(randf() * 2.0)
	if sits:
		anim.mixer_applied.connect(_apply_sit)
	_pick_target()


## No knees: sitting, the wooden legs stick straight out, like those of the three nutcrackers you play as.
func _apply_sit() -> void:
	var skel: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
	for n in ["Leg_L", "Leg_R"]:
		var b := skel.find_bone(n)
		skel.set_bone_pose_rotation(b, skel.get_bone_rest(b).basis.get_rotation_quaternion() * Quaternion(Vector3.RIGHT, -1.5))
	for q in lean:
		var b := skel.find_bone(q[0])
		var was := skel.get_bone_pose_rotation(b)
		if _leant.has(b) and was.is_equal_approx(_leant[b][1]):      # the clip left this bone alone since: don't lean twice
			was = _leant[b][0]
		skel.set_bone_pose_rotation(b, was * Quaternion.from_euler(Vector3(deg_to_rad(q[1]), deg_to_rad(q[2]), deg_to_rad(q[3]))))
		_leant[b] = [was, skel.get_bone_pose_rotation(b)]


## Called by talk.gd.
func talk(to: Node3D) -> void:
	look_at_body = to
	talk_left = 0.0 if lessons else 2.2
	wait = talk_left + 0.4
	anim.stop(true)
	anim.play("Chomp", 0.08)
	anim.queue("Idle")


## Called by talk.gd every frame: somebody is close enough to talk to it.
func set_near(who: Node3D) -> void:
	if who and not _near:
		look_at_body = who
		wait = maxf(wait, 2.5)        # give them time to say something, then stroll on
	_near = who != null


## Every now and then: how far is the camera? INF = not yet time to look.
func _camera_distance(delta: float) -> float:
	_check -= delta
	var cam := get_viewport().get_camera_3d()
	if _check > 0.0 or cam == null:
		return INF
	_check = 0.4
	return cam.global_position.distance_to(global_position)


func _physics_process(delta: float) -> void:
	var dist := _camera_distance(delta)
	if dist < INF:
		_seen_from(dist)
	if not is_on_floor():
		velocity.y -= gravity * delta
	talk_left = maxf(0.0, talk_left - delta)
	var speed := 0.0
	if wait > 0.0:
		wait -= delta
		if look_at_body:
			_turn_to(look_at_body.global_position, 4.0 * delta)
		elif route.size() == 1:
			_turn_to(global_position + Vector3(sin(face), 0, cos(face)), turn_rate * delta)
		if wait <= 0.0:
			look_at_body = null
			_pick_target()
	else:
		var off := _turn_to(target, turn_rate * delta)
		if absf(off) < 0.6:
			speed = walk_speed
		if Vector2(target.x - global_position.x, target.z - global_position.z).length() < 0.15:
			wait = randf_range(0.8, 2.5) if route.is_empty() or _leg in [0, route.size() - 1] else 0.01
	velocity.x = sin(heading) * speed
	velocity.z = cos(heading) * speed
	var before := global_position
	if not pinned:
		move_and_slide()
	# walked into something: go somewhere else
	_stuck = _stuck + delta if speed > 0.0 and before.distance_to(global_position) < speed * delta * 0.4 else 0.0
	if _stuck > 0.4:
		_stuck = 0.0
		if loop:                          # somebody is in the way: back to the last corner, and round the other way
			_way = -_way
			_leg = posmod(_leg + _way, route.size())
		_pick_target()
	model.rotation.y = heading
	_animate()


## A long way off it stands still, further still it is not drawn.
func _seen_from(dist: float) -> void:
	model.visible = dist < 50.0
	anim.active = dist < 30.0


func _animate() -> void:
	var want := "Walk" if wait <= 0.0 else "Idle"
	if not anim.current_animation in ["Chomp", want]:
		anim.play(want, 0.25)


func _turn_to(p: Vector3, step: float) -> float:
	if sits:
		return 0.0
	var off := angle_difference(heading, atan2(p.x - global_position.x, p.z - global_position.z))
	heading = wrapf(heading + clampf(off, -step, step), -PI, PI)
	return off


## A random spot nearby with a clear, straight way to it.
func _pick_target() -> void:
	var here := global_position
	if route.size() == 1:
		target = route[0]
		if Vector2(target.x - here.x, target.z - here.z).length() < 0.2:
			wait = 3.0                    # at its place; otherwise it walks there
		return
	if route:
		if loop:                          # after a chat it goes on to the same corner
			if Vector2(route[_leg].x - here.x, route[_leg].z - here.z).length() < 0.2:
				_leg = posmod(_leg + _way, route.size())
			target = route[_leg]
			return
		if _leg + _way < 0 or _leg + _way >= route.size():
			_way = -_way
		_leg += _way
		target = route[_leg]
		return
	for i in 40:
		var a := randf_range(-PI, PI)
		var d := randf_range(1.0, 3.5)
		target = here + Vector3(sin(a) * d, 0.0, cos(a) * d)
		var inside: bool = absf(target.x) <= room_half and absf(target.z) <= room_half if roam.is_empty() \
				else target.x > roam[0] and target.z > roam[1] and target.x < roam[2] and target.z < roam[3]
		if inside and _clear(here, target):
			return
	target = here


func _clear(a: Vector3, b: Vector3) -> bool:
	return Map.clear(a, b, BOX_GAP)

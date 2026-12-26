extends CharacterBody3D
## A mini nutcracker: strolls slowly around the room, stops for a moment when you come close,
## and turns to you and answers when you talk to it (see talk.gd).

@export var line := "Hi!"             ## what it says
@export var walk_speed := 0.3         ## m/s - matches the stride of the short legs
@export var turn_rate := 1.6          ## radians per second
@export var room_half := 5.0          ## stay this far inside the walls (room is 12 x 12)

## Keep-out areas: centre x, centre z, half sizes (matches the scene's boxes)
const BOXES := [[-1.3, 2.4, 0.8, 0.8], [1.5, 3.0, 1.2, 0.8], [-2.885, -4.4, 1.235, 0.24]]
const BOX_GAP := 0.4

var heading := 0.0
var target := Vector3.ZERO
var wait := 0.0                       # seconds left standing still
var talk_left := 0.0                  # seconds the speech bubble stays up
var look_at_body: Node3D              # who it is facing while standing
var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
var anim: AnimationPlayer
var _stuck := 0.0
var _near := false

@onready var model: Node3D = $Model


func _ready() -> void:
	add_to_group(&"minis")
	heading = randf_range(-PI, PI)
	wait = randf_range(0.3, 1.5)
	anim = model.find_children("*", "AnimationPlayer", true, false)[0]
	for n in ["Idle", "Walk"]:
		anim.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	anim.play("Idle")
	anim.seek(randf() * 2.0)
	_pick_target()


## Called by talk.gd.
func talk(to: Node3D) -> void:
	look_at_body = to
	talk_left = 2.2
	wait = 2.6
	anim.stop(true)
	anim.play("Chomp", 0.08)
	anim.queue("Idle")


## Called by talk.gd every frame: somebody is close enough to talk to it.
func set_near(who: Node3D) -> void:
	if who and not _near:
		look_at_body = who
		wait = maxf(wait, 2.5)        # give them time to say something, then stroll on
	_near = who != null


func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= gravity * delta
	talk_left = maxf(0.0, talk_left - delta)
	var speed := 0.0
	if wait > 0.0:
		wait -= delta
		if look_at_body:
			_turn_to(look_at_body.global_position, 4.0 * delta)
		if wait <= 0.0:
			look_at_body = null
			_pick_target()
	else:
		var off := _turn_to(target, turn_rate * delta)
		if absf(off) < 0.6:
			speed = walk_speed
		if Vector2(target.x - global_position.x, target.z - global_position.z).length() < 0.15:
			wait = randf_range(0.8, 2.5)
	velocity.x = sin(heading) * speed
	velocity.z = cos(heading) * speed
	var before := global_position
	move_and_slide()
	# walked into something: go somewhere else
	_stuck = _stuck + delta if speed > 0.0 and before.distance_to(global_position) < speed * delta * 0.4 else 0.0
	if _stuck > 0.4:
		_stuck = 0.0
		_pick_target()
	model.rotation.y = heading
	if anim.current_animation != "Chomp":
		var want := "Walk" if wait <= 0.0 else "Idle"
		if anim.current_animation != want:
			anim.play(want, 0.25)


func _turn_to(p: Vector3, step: float) -> float:
	var off := angle_difference(heading, atan2(p.x - global_position.x, p.z - global_position.z))
	heading = wrapf(heading + clampf(off, -step, step), -PI, PI)
	return off


## A random spot nearby with a clear, straight way to it.
func _pick_target() -> void:
	var here := global_position
	for i in 40:
		var a := randf_range(-PI, PI)
		var d := randf_range(1.0, 3.5)
		target = here + Vector3(sin(a) * d, 0.0, cos(a) * d)
		if absf(target.x) <= room_half and absf(target.z) <= room_half and _clear(here, target):
			return
	target = here


func _clear(a: Vector3, b: Vector3) -> bool:
	for i in range(1, 13):
		var p := a.lerp(b, i / 12.0)
		for x in BOXES:
			if absf(p.x - x[0]) < x[2] + BOX_GAP and absf(p.z - x[1]) < x[3] + BOX_GAP:
				return false
	return true

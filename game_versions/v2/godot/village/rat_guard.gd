extends "res://mini_nutcracker.gd"
## A rat soldier on guard: stands there, can be talked to, fights when it has its
## orders, and runs away when it is beaten (see orders.gd).

const ToyBody := preload("res://toy_body.gd")
const RUN := 3.2                      ## m/s

var way: Array[Vector3] = []          # what is left of its way when it runs
var index := 0                        # 0 and 1 = in front of the path, 2 = at the end of it
var species := "rat"
var ran := false                      # it has been sent running
var _pace := RUN


func setup(at: Vector3, looks: float, what := "rat") -> void:
	species = what
	var body := ToyBody.new()
	body.name = "Model"
	add_child(body)
	body.setup(species)
	var shape := CapsuleShape3D.new()
	shape.radius = 0.34
	shape.height = 1.0
	var col := CollisionShape3D.new()
	col.shape = shape
	col.position.y = 0.5
	add_child(col)
	position = at
	face = looks
	card_up = -0.45


func _ready() -> void:
	add_to_group(&"minis")
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON
	heading = face


## Off it goes. Nothing stops it.
func run(where: Array[Vector3]) -> void:
	way = where
	ran = true
	_pace = RUN
	global_position.y = Map.climb(global_position.x, global_position.z)
	collision_layer = 0
	collision_mask = 0
	model.anim.speed_scale = 2.0


## To and fro, at its ease; it stays solid and can be spoken to.
func stroll(where: Array[Vector3]) -> void:
	way = where
	_pace = 0.8


## Sits down at a desk, or gets up again. It has no knees: the legs stick straight out (as in mini_nutcracker.gd).
func sit(on: bool) -> void:
	if on == sits:
		return
	sits = on
	if on:
		model.anim.mixer_applied.connect(_bend)
	else:
		model.anim.mixer_applied.disconnect(_bend)


func _bend() -> void:
	var skel: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
	for n in ["Leg_L", "Leg_R"]:
		var b := skel.find_bone(n)
		skel.set_bone_pose_rotation(b, skel.get_bone_rest(b).basis.get_rotation_quaternion() * Quaternion(Vector3.RIGHT, -1.5))


func talk(to: Node3D) -> void:
	look_at_body = to


func _physics_process(delta: float) -> void:
	var dist := _camera_distance(delta)
	if dist < INF:
		model.near(dist)
	if sits:                              # at its desk: it looks up, and that is all
		talk_left = maxf(0.0, talk_left - delta)
		heading = face
		model.rotation.y = face
		model.play("Idle")
		return
	if way.is_empty() and collision_mask == 0:             # arrived
		collision_layer = 1
		collision_mask = 1
		model.anim.speed_scale = 1.0
	if way:
		velocity.y = 0.0
		global_position.y = Map.climb(global_position.x, global_position.z)
	elif not is_on_floor():
		velocity.y -= gravity * delta
	talk_left = maxf(0.0, talk_left - delta)
	var speed := 0.0
	if talk_left > 0.0 and look_at_body:
		_turn_to(look_at_body.global_position, 4.0 * delta)
	elif way:
		if absf(_turn_to(way[0], 10.0 * delta)) < 0.8:
			speed = _pace
		if Vector2(way[0].x - global_position.x, way[0].z - global_position.z).length() < 0.35:
			way.pop_front()
	else:
		_turn_to(global_position + Vector3(sin(face), 0, cos(face)), turn_rate * delta)
	velocity.x = sin(heading) * speed
	velocity.z = cos(heading) * speed
	move_and_slide()
	model.rotation.y = heading
	model.play("Walk" if speed > 0.0 else "Idle")

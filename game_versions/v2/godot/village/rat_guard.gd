extends "res://mini_nutcracker.gd"
## A rat soldier on guard: stands there, can be talked to, fights when it has its
## orders, and runs away when it is beaten (see orders.gd).

const ToyBody := preload("res://toy_body.gd")
const RUN := 3.2                      ## m/s

var way: Array[Vector3] = []          # what is left of its way when it runs
var index := 0                        # 0 and 1 = in front of the path, 2 = at the end of it


func setup(at: Vector3, looks: float) -> void:
	var body := ToyBody.new()
	body.name = "Model"
	add_child(body)
	body.setup("rat")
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
	global_position.y = Map.climb(global_position.x, global_position.z)
	collision_layer = 0
	collision_mask = 0
	model.anim.speed_scale = 2.0


func talk(to: Node3D) -> void:
	look_at_body = to


func _physics_process(delta: float) -> void:
	var dist := _camera_distance(delta)
	if dist < INF:
		model.near(dist)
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
			speed = RUN
		if Vector2(way[0].x - global_position.x, way[0].z - global_position.z).length() < 0.35:
			way.pop_front()
	else:
		_turn_to(global_position + Vector3(sin(face), 0, cos(face)), turn_rate * delta)
	velocity.x = sin(heading) * speed
	velocity.z = cos(heading) * speed
	move_and_slide()
	model.rotation.y = heading
	model.play("Walk" if speed > 0.0 else "Idle")

extends "res://mini_nutcracker.gd"
## A toy that lives with somebody: potters about near its owner and can be talked to, but never fights.
## In the map (layout.py) it is a denizen with "pet" = its species.

const ToyBody := preload("res://toy_body.gd")


func setup(species: String) -> void:
	var body := ToyBody.new()
	body.name = "Model"
	add_child(body)
	body.setup(species)
	var col := CollisionShape3D.new()
	col.name = "Collision"
	add_child(col)


func _ready() -> void:
	add_to_group(&"minis")
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON
	heading = face
	wait = randf_range(0.3, 1.5)
	_pick_target()


func talk(to: Node3D) -> void:
	look_at_body = to
	talk_left = 2.2
	wait = talk_left + 0.4
	model.play("Attack")


func _seen_from(dist: float) -> void:
	model.near(dist)


func _animate() -> void:
	model.play("Walk" if wait <= 0.0 else "Idle")

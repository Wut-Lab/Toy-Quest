extends Node
## The stream by Lantern Village: its little waves run along it while you are near. With the water on Low (Options) it lies still, like the pond.

const SPEED := 0.16                   ## pictures of waves a second

var water: BaseMaterial3D
var at := Vector3.ZERO


func _process(delta: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if water and cam and Sound.water > 0 and cam.global_position.distance_to(at) < 45.0:
		water.uv1_offset.y = fposmod(water.uv1_offset.y + SPEED * delta, 1.0)

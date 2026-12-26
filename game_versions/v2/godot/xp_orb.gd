extends Area3D
## A glowing XP orb on the market stall. It bobs and pulses; see shop.gd for buying it.

var _t := randf() * TAU
@onready var visual: Node3D = $Visual
@onready var light: OmniLight3D = $Light


func _process(delta: float) -> void:
	_t += delta
	visual.position.y = sin(_t * 2.2) * 0.06
	visual.rotation.y += delta * 1.2
	var pulse := 1.0 + sin(_t * 4.0) * 0.06
	visual.scale = Vector3.ONE * pulse
	light.light_energy = 0.9 + sin(_t * 4.0) * 0.15

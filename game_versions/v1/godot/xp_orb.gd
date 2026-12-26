extends Area3D
## A glowing XP orb. It bobs and pulses; when a nutcracker touches it,
## it emits `collected`, pops, and removes itself.

signal collected

var _t := randf() * TAU
var _taken := false
@onready var visual: Node3D = $Visual
@onready var light: OmniLight3D = $Light


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func _process(delta: float) -> void:
	if _taken:
		return
	_t += delta
	visual.position.y = sin(_t * 2.2) * 0.06
	visual.rotation.y += delta * 1.2
	var pulse := 1.0 + sin(_t * 4.0) * 0.06
	visual.scale = Vector3.ONE * pulse
	light.light_energy = 0.9 + sin(_t * 4.0) * 0.15


func _on_body_entered(body: Node3D) -> void:
	if _taken or not body.is_in_group(&"nutcrackers"):
		return
	_taken = true
	set_deferred("monitoring", false)
	collected.emit()
	# quick "pop": swell, then shrink away
	var tw := create_tween()
	tw.tween_property(visual, "scale", Vector3.ONE * 1.7, 0.08)
	tw.parallel().tween_property(light, "light_energy", 2.5, 0.08)
	tw.tween_property(visual, "scale", Vector3.ONE * 0.01, 0.16)
	tw.parallel().tween_property(light, "light_energy", 0.0, 0.16)
	tw.tween_callback(queue_free)

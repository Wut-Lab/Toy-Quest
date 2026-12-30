extends Node
## The great clock in the dark forest: its hands show the player's own time, its works turn, and winding it up (see chests.gd)
## makes them race for a moment. The parts are in forest_inside.glb, made by forest_clocks.py.

const WIND := 1.7                     ## seconds it takes to wind it up

var wound := 0.0                      # seconds of racing left
var _t := 0.0
var _parts := {}


func setup(place: Node3D) -> void:
	for n in ["Hour", "Minute", "Key", "Cog1", "Cog2", "Pendulum"]:
		_parts[n] = place.find_child("Great" + n, true, false)


func wind() -> void:
	wound = WIND


func _process(delta: float) -> void:
	if not _parts.Hour.is_visible_in_tree():
		return
	var now := Time.get_time_dict_from_system()
	var minutes: float = now.minute + now.second / 60.0
	_parts.Minute.rotation.z = -TAU * minutes / 60.0
	_parts.Hour.rotation.z = -TAU * (now.hour % 12 + minutes / 60.0) / 12.0
	wound = maxf(0.0, wound - delta)
	var pace := 14.0 if wound > 0.0 else 1.0
	_t += delta
	_parts.Pendulum.rotation.z = 0.14 * sin(_t * PI)
	_parts.Cog1.rotate_z(-0.35 * pace * delta)
	_parts.Cog2.rotate_z(0.49 * pace * delta)
	if wound > 0.0:                       # turned by hand: a push, a rest, a push
		_parts.Key.rotate_z(-9.0 * maxf(0.0, sin(_t * 15.0)) * delta)

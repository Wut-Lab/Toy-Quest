extends Node3D
## Third-person camera: sits behind the nutcracker and follows him.
## Click and drag (left or right mouse button) to orbit around him; mouse wheel zooms.
## When he moves, the camera swings back behind him; while he stands still it stays where you left it.

@export var target_path: NodePath = ^".."
@export var distance := 3.8           ## metres from the look-at point
@export var look_height := 1.35       ## look-at point above his feet
@export var pitch_deg := -16.0        ## starting tilt (negative = looking down)
@export var mouse_sensitivity := 0.3  ## degrees per pixel dragged
@export var return_speed := 2.5       ## how quickly it swings back behind him while he moves
@export var min_distance := 1.6
@export var max_distance := 8.0

var yaw := 0.0                        # orbit offset from "directly behind", radians
var pitch := 0.0
var dragging := false
var _y := 0.0
const Map := preload("res://village/village_map.gd")
var _peek := NAN                       # orbit offset to ease to while he stands and talks (NAN = none)
@onready var target: Node3D = get_node(target_path)
@onready var cam: Camera3D = $Camera3D


func _ready() -> void:
	top_level = true                  # don't inherit the player's transform; we place ourselves
	pitch = deg_to_rad(pitch_deg)
	_y = target.global_position.y + look_height
	cam.position = Vector3(0, 0, distance)
	_place(0.0)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		match event.button_index:
			MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT:
				dragging = event.pressed
			MOUSE_BUTTON_WHEEL_UP:
				if event.pressed: distance = max(min_distance, distance * 0.9)
			MOUSE_BUTTON_WHEEL_DOWN:
				if event.pressed: distance = min(max_distance, distance * 1.1)
	elif event is InputEventMouseMotion and dragging:
		yaw -= deg_to_rad(event.relative.x * mouse_sensitivity)
		pitch = clamp(pitch - deg_to_rad(event.relative.y * mouse_sensitivity), deg_to_rad(-70), deg_to_rad(12))


func set_target(t: Node3D) -> void:
	target = t
	yaw = 0.0
	_peek = NAN


## He sat down: come round to see his face.
func look_at_face() -> void:
	_peek = 2.45


## He was put somewhere else: be there at once.
func arrive() -> void:
	_y = target.global_position.y + look_height
	cam.position.z = distance
	_place(0.0)


## Swing to the side so that he doesn't hide whoever he is talking to.
func show_beside(other: Vector3) -> void:
	var d := other - target.global_position
	var off := angle_difference(target.heading + yaw, atan2(d.x, d.z))
	if absf(off) < 0.8:
		_peek = yaw + off - (0.95 if off >= 0.0 else -0.95)


func _process(delta: float) -> void:
	_place(delta)


func _place(delta: float) -> void:
	var heading: float = target.heading if delta == 0.0 else target.shown_heading()
	var at := target.global_position if delta == 0.0 else target.get_global_transform_interpolated().origin
	var moving: bool = target.has_method("is_moving") and target.is_moving()
	if moving or dragging:
		_peek = NAN
	elif not is_nan(_peek):
		yaw = lerp_angle(yaw, _peek, clamp(5.0 * delta, 0.0, 1.0))
	if moving and not dragging:
		yaw = lerp_angle(yaw, 0.0, clamp(return_speed * delta, 0.0, 1.0))
	yaw = wrapf(yaw, -PI, PI)
	# follow height smoothly so jumps don't jerk the view
	var want_y := at.y + look_height
	_y = want_y if delta == 0.0 else lerp(_y, want_y, clamp(5.0 * delta, 0.0, 1.0))
	global_position = Vector3(at.x, _y, at.z)
	# he faces (sin h, 0, cos h); rotating the rig by h + PI makes the camera (at local +Z) sit behind him
	rotation = Vector3(pitch, heading + PI + yaw, 0.0)
	var far := distance                   # a house in the way: come closer instead of going inside
	var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(
			global_position, global_position + global_basis.z * (distance + 0.3), 2))
	if hit:
		far = maxf(0.9, global_position.distance_to(hit.position) - 0.3)
	var soft := Map.camera_room(global_position, global_basis.z, far)      # never inside a fence or a tree either
	if soft < far and delta > 0.0 and cam.position.z > soft:
		cam.position.z = lerpf(minf(cam.position.z, far), soft, minf(1.0, 12.0 * delta))
		return
	far = soft
	cam.position.z = far if delta == 0.0 or far < cam.position.z else lerpf(cam.position.z, far, minf(1.0, 4.0 * delta))

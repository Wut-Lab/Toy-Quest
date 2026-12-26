extends Node3D
## Third-person camera: sits behind the nutcracker and follows him.
## Click and drag (left or right mouse button) to orbit around him; mouse wheel zooms.
## When he moves, the camera swings back behind him; while he stands still it stays where you left it.

@export var target_path: NodePath = ^".."
@export var distance := 3.4           ## metres from the look-at point
@export var look_height := 1.15       ## look-at point above his feet
@export var pitch_deg := -16.0        ## starting tilt (negative = looking down)
@export var mouse_sensitivity := 0.3  ## degrees per pixel dragged
@export var return_speed := 2.5       ## how quickly it swings back behind him while he moves
@export var min_distance := 1.6
@export var max_distance := 8.0

var yaw := 0.0                        # orbit offset from "directly behind", radians
var pitch := 0.0
var dragging := false
var _y := 0.0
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


## Swing to the side so that he doesn't hide whoever he is talking to.
func show_beside(other: Vector3) -> void:
	var d := other - target.global_position
	var off := angle_difference(target.heading + yaw, atan2(d.x, d.z))
	if absf(off) < 0.8:
		_peek = yaw + off - (0.95 if off >= 0.0 else -0.95)


func _process(delta: float) -> void:
	_place(delta)


func _place(delta: float) -> void:
	var heading := 0.0
	if "heading" in target:
		heading = target.heading
	var moving: bool = target.has_method("is_moving") and target.is_moving()
	if moving or dragging:
		_peek = NAN
	elif not is_nan(_peek):
		yaw = lerp_angle(yaw, _peek, clamp(5.0 * delta, 0.0, 1.0))
	if moving and not dragging:
		yaw = lerp_angle(yaw, 0.0, clamp(return_speed * delta, 0.0, 1.0))
	yaw = wrapf(yaw, -PI, PI)
	# follow height smoothly so jumps don't jerk the view
	var want_y := target.global_position.y + look_height
	_y = want_y if delta == 0.0 else lerp(_y, want_y, clamp(5.0 * delta, 0.0, 1.0))
	global_position = Vector3(target.global_position.x, _y, target.global_position.z)
	# he faces (sin h, 0, cos h); rotating the rig by h + PI makes the camera (at local +Z) sit behind him
	rotation = Vector3(pitch, heading + PI + yaw, 0.0)
	cam.position.z = distance

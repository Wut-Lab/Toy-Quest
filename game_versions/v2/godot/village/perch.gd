extends Node3D
## Stamp, Post's friend: a Paper Dove that sits on his box on the platform. He never fights and is not for catching. He looks about,
## watches whoever comes near, ruffles his wings now and then and flutters up when Post speaks. Talk to him and he makes a proud noise.
## For talk.gd he is one of the little ones, standing where the box stands. The web page has the same in perch.js.

const Map := preload("res://village/village_map.gd")
const FOLD := 0.55                    ## how wide the folded wings are
const SEES := 4.0                     ## metres

const PROUD := 1.3                    ## seconds he puffs himself up

const voice := "coo"                  # what talk.gd asks of everybody
var line := ""
var lessons := []
var sits := false
var face := 0.0
var card_up := 0.0
var talk_left := 0.0
var wait := 0.0
var look_at_body: Node3D

var post: Node3D
var _bird: Node3D
var _body: Node3D
var _proud := 0.0                     # seconds left, and how puffed up he is
var _puff := 0.0
var _wings: Array = []                # [part, folded, spread, beaten down]
var _head: Node3D
var _tail: Node3D
var _y := 0.0
var _flutter := 0.0                   # seconds left
var _open := 0.0
var _t := 0.0
var _next := 1.0                      # seconds until it looks elsewhere, and until it ruffles its wings
var _ruffle := 5.0
var _yaw := 0.0
var _tilt := 0.0
var _spoke := false


func _ready() -> void:
	var d: Dictionary = Map.data.perch
	add_to_group(&"minis")
	line = d.name + ": " + d.line
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	position = Vector3(d.at[0], d.at[1], d.at[2])
	rotation.y = deg_to_rad(d.at[3])
	_y = d.up
	var m: Node3D = load("res://paper_dove.glb").instantiate()
	add_child(m)
	_bird = m
	_body = m.find_child("DoveBody", true, false)
	_head = m.find_child("DoveHead", true, false)
	_tail = m.find_child("DoveTail", true, false)
	for side in [["DoveWing_L", 1.0], ["DoveWing_R", -1.0]]:
		var turn := func(x: float, y: float) -> Quaternion: return Quaternion(Vector3(0.91 * side[1], 0.41, 0).normalized(), Vector3(x * side[1], y, 0).normalized())
		_wings.append([m.find_child(side[0], true, false), turn.call(0.3, -0.95), turn.call(0.7, 0.71), turn.call(0.95, -0.3)])
	_pose()


func flutter(time := 1.1) -> void:
	_flutter = maxf(_flutter, time)


func talk(_to: Node3D) -> void:
	_proud = PROUD


func set_near(_who: Node3D) -> void:
	pass


func _process(delta: float) -> void:
	talk_left = maxf(0.0, talk_left - delta)
	_proud = maxf(0.0, _proud - delta)
	_puff = move_toward(_puff, 1.0 if _proud > 0.0 else 0.0, delta * 5.0)
	var dist := global_position.distance_to(get_viewport().get_camera_3d().global_position)
	visible = dist < 50.0
	if dist > 30.0:
		return
	_t += delta
	var speaks: bool = post != null and post.talk_left > 0.0
	if speaks and not _spoke:
		flutter()
	_spoke = speaks
	_ruffle -= delta
	if _ruffle < 0.0:
		_ruffle = randf_range(6.0, 13.0)
		flutter(0.35)
	_look(delta)
	_flutter = maxf(0.0, _flutter - delta)
	_open = move_toward(_open, 1.0 if _flutter > 0.0 else 0.0, delta * 6.0)
	_pose()


## Birds move their heads in quick little turns, and hold still in between.
func _look(delta: float) -> void:
	_next -= delta
	if _next < 0.0:
		_next = randf_range(0.7, 2.4)
		_yaw = randf_range(-1.1, 1.1)
		_tilt = randf_range(-0.22, 0.22)
		var room: Node = get_tree().current_scene
		var to := to_local(room.get_node(room.players[room.active]).global_position)
		if Vector2(to.x, to.z).length() < SEES:
			_next = 0.35
			_yaw = clampf(atan2(to.x, to.z), -1.3, 1.3)
	var k := minf(1.0, delta * 14.0)
	_head.rotation = Vector3(-0.45 * _puff, lerp_angle(_head.rotation.y, _yaw, k), lerpf(_head.rotation.z, _tilt, k))


func _pose() -> void:
	var beat := 0.5 - 0.5 * cos(_t * TAU * 6.0)
	for w in _wings:
		var q: Quaternion = w[1].slerp(w[2].slerp(w[3], beat), _open)
		var s := lerpf(FOLD, 1.0, _open)
		w[0].basis = Basis(q).scaled_local(Vector3(s, s, 1.0))
	_tail.scale.x = lerpf(0.62, 1.0, maxf(_open, _puff))
	_tail.rotation.x = 0.35 * _puff
	_body.scale = Vector3.ONE * (1.0 + _puff * (0.16 + 0.03 * sin(_t * 30.0)))
	_bird.position.y = _y + 0.07 * _open + 0.006 * sin(_t * 2.2)

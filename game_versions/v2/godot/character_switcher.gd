extends Node3D
## Three nutcrackers share the world; you control one, the others stand or sit idle.
## A game begins with the red one in front of their house and the other two on a bench under the apple tree.
## Walk up to another nutcracker and a "Switch?" card pops up above its head:
## press F (or click the card) to take control of that one.
## Tab (or Q) still cycles through all of them. The camera follows whoever is in control.

signal switched(player: Node3D)       ## sent whenever another nutcracker takes over (and once at the start)

const Kit := preload("res://ui_kit.gd")
const Map := preload("res://village/village_map.gd")

@export var players: Array[NodePath] = [^"Player", ^"RedPlayer", ^"BluePlayer"]
@export var camera_rig_path: NodePath = ^"CameraRig"
@export var switch_range := 1.2      ## metres between centres (they bump at 0.7)
@export var card_height := 2.3      ## card sits this far above the nutcracker's feet
var active := 1                       # the red one
var nearby: Node3D = null             # the idle nutcracker you're close enough to switch to
var card: Button


func _ready() -> void:
	_build_card()
	_places()
	_apply()


## Where everybody is when a game begins or goes on.
func _places() -> void:
	var start: Dictionary = Map.data.start
	var red: CharacterBody3D = get_node(players[1])
	red.global_position = Vector3(start.at[0], 0.03, start.at[1])
	red.heading = deg_to_rad(start.face)
	red.reset_physics_interpolation()
	$Benches.put(get_node(players[0]), start.bench, 0)
	$Benches.put(get_node(players[2]), start.bench, 1)


func _build_card() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 2
	add_child(layer)
	card = make_card("Switch?   F")
	card.pressed.connect(_switch_to_nearby)
	layer.add_child(card)


## The little block that says what you can do here, also used by talk.gd, doors.gd, benches.gd and shop.gd.
static func make_card(text: String) -> Button:
	var c := Kit.block(text, 22, Kit.GREEN)
	c.visible = false
	return c


func _process(_delta: float) -> void:
	var me := get_node(players[active]) as Node3D
	nearby = null
	var best := switch_range
	for i in players.size():
		if i == active:
			continue
		var other := get_node(players[i]) as Node3D
		var d := Vector2(other.global_position.x - me.global_position.x,
				other.global_position.z - me.global_position.z).length()
		if d < best and absf(other.global_position.y - me.global_position.y) < 1.0:
			best = d
			nearby = other
	var cam := get_viewport().get_camera_3d()
	if nearby == null or cam == null:
		card.visible = false
		return
	var head := nearby.get_global_transform_interpolated().origin + Vector3(0, card_height, 0)
	if cam.is_position_behind(head):
		card.visible = false
		return
	card.visible = true
	card.reset_size()
	card.position = cam.unproject_position(head) - Vector2(card.size.x * 0.5, card.size.y)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode in [KEY_TAB, KEY_Q]:
			next()
			get_viewport().set_input_as_handled()
		elif event.physical_keycode == KEY_F and nearby:
			_switch_to_nearby()
			get_viewport().set_input_as_handled()


func next() -> void:
	active = (active + 1) % players.size()
	_apply()


func _switch_to_nearby() -> void:
	if nearby == null:
		return
	for i in players.size():
		if get_node(players[i]) == nearby:
			active = i
	_apply()


func _apply() -> void:
	for i in players.size():
		var p := get_node(players[i])
		p.controlled = (i == active)
	var rig := get_node_or_null(camera_rig_path)
	if rig:
		rig.set_target(get_node(players[active]))
	switched.emit(get_node(players[active]))

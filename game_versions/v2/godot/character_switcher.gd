extends Node3D
## Three nutcrackers share the room; you control one, the others stand idle.
## Walk up to another nutcracker and a "Switch?" card pops up above its head:
## press F (or click the card) to take control of that one.
## Tab (or Q) still cycles through all of them. The camera follows whoever is in control.

signal switched(player: Node3D)       ## sent whenever another nutcracker takes over (and once at the start)

@export var players: Array[NodePath] = [^"Player", ^"RedPlayer", ^"BluePlayer"]
@export var camera_rig_path: NodePath = ^"CameraRig"
@export var switch_range := 1.2      ## metres between centres (they bump at 0.7)
@export var card_height := 2.3      ## card sits this far above the nutcracker's feet
var active := 0
var nearby: Node3D = null             # the idle nutcracker you're close enough to switch to
var card: Button


func _ready() -> void:
	_build_card()
	_apply()


func _build_card() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 2
	add_child(layer)
	card = make_card("Switch?   F")
	card.pressed.connect(_switch_to_nearby)
	layer.add_child(card)


## The little glowing card, also used by talk.gd.
static func make_card(text: String) -> Button:
	var c := Button.new()
	c.text = text
	c.focus_mode = Control.FOCUS_NONE
	c.add_theme_font_size_override("font_size", 22)
	c.add_theme_color_override("font_color", Color(0.04, 0.15, 0.2))
	c.add_theme_color_override("font_hover_color", Color(0.04, 0.15, 0.2))
	c.add_theme_color_override("font_pressed_color", Color(0.04, 0.15, 0.2))
	for state in ["normal", "hover", "pressed"]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0.96, 0.99, 1.0, 0.92) if state != "hover" else Color(0.82, 0.96, 1.0, 0.95)
		sb.border_color = Color(0.31, 0.84, 1.0)
		sb.set_border_width_all(2)
		sb.set_corner_radius_all(10)
		sb.content_margin_left = 14; sb.content_margin_right = 14
		sb.content_margin_top = 6; sb.content_margin_bottom = 6
		sb.shadow_color = Color(0.31, 0.84, 1.0, 0.45)
		sb.shadow_size = 8
		c.add_theme_stylebox_override(state, sb)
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
			active = (active + 1) % players.size()
			_apply()
			get_viewport().set_input_as_handled()
		elif event.physical_keycode == KEY_F and nearby:
			_switch_to_nearby()
			get_viewport().set_input_as_handled()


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

extends Node3D
## Three nutcrackers share the world; you control one, the others stand or sit idle.
## A game begins with the red one in front of their house and the other two on a bench under the apple tree.
## Walk up to another nutcracker and a "Switch?" card pops up above its head:
## press F (or click the card) to take control of that one.
## Tab (or Q) still cycles through all of them. The camera follows whoever is in control.
## Where they are belongs to the save file: it is written down every few seconds, behind every door, when you save and when you leave.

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
const SAVE_EVERY := 20.0              ## seconds between two saves while you walk about
var _noted := 0.0                     # since their places were last written down
var _unsaved := 0.0                   # since the last save of this kind
var _saved_at := Vector3.INF


func _ready() -> void:
	_build_card()
	_places()
	_apply()
	if $Title.seen:                       # otherwise the title screen comes first, and calls it later
		resume()


## Where everybody is when a game begins or goes on.
func _places() -> void:
	var start: Dictionary = Map.data.start
	var red: CharacterBody3D = get_node(players[1])
	red.global_position = Vector3(start.at[0], 0.03, start.at[1])
	red.heading = deg_to_rad(start.face)
	red.reset_physics_interpolation()
	$Benches.put(get_node(players[0]), start.bench, 0)
	$Benches.put(get_node(players[2]), start.bench, 1)


## Back to where everybody was in this save file.
func resume() -> void:
	var at: Array = Game.where.get("at", [])
	if at.size() != players.size():
		return
	for i in players.size():
		var me: CharacterBody3D = get_node(players[i])
		var q: Array = at[i]
		var spot := Vector3(q[0], q[1], q[2])
		$Benches.hop_off(me)
		if q[4] and $Benches.put_near(me, spot):
			continue
		me.global_position = spot + Vector3(0, 0.03, 0)
		me.heading = q[3]
		me.velocity = Vector3.ZERO
		me.reset_physics_interpolation()
	active = clampi(int(Game.where.get("active", 1)), 0, players.size() - 1)
	_apply()
	$CameraRig.arrive()
	for i in 2:
		await get_tree().physics_frame
	if players.any(func(n: NodePath) -> bool: return not _fits(get_node(n))):      # the village has changed since: begin at the house
		for n in players:
			$Benches.hop_off(get_node(n))
		Game.where = {}
		active = 1
		_places()
		_apply()
		$CameraRig.arrive()


## Does he stand free, somewhere that exists? People may walk up to him, so only what stands still counts.
func _fits(me: CharacterBody3D) -> bool:
	if not me.seat.is_empty():
		return true
	if not $Doors.exists(me.global_position):
		return false
	var body := CapsuleShape3D.new()      # slimmer than he is: he may lean against a wall
	body.radius = 0.2
	body.height = 1.4
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = body
	q.transform.origin = me.global_position + Vector3(0, 1.1, 0)
	return not me.get_world_3d().direct_space_state.intersect_shape(q).any(func(hit: Dictionary) -> bool: return hit.collider is StaticBody3D)


## Writes down who you are and where everybody is, unless somebody is on his way through a door, up in the air or in a battle.
func note_places() -> void:
	var me: CharacterBody3D = get_node(players[active])
	if $Title.up() or Game.in_battle or $Doors.busy or $Benches.busy or (me.seat.is_empty() and not me.is_on_floor()):
		return
	Game.where = {"active": active, "at": players.map(func(n: NodePath) -> Array:
		var p: CharacterBody3D = get_node(n)
		var at := p.global_position.snappedf(0.01)
		return [at.x, at.y, at.z, snappedf(p.heading, 0.01), not p.seat.is_empty()])}


func save_here() -> void:
	note_places()
	Game.save_game()
	_unsaved = 0.0
	_saved_at = get_node(players[active]).global_position


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST and not $Title.up():
		save_here()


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


func _process(delta: float) -> void:
	var me := get_node(players[active]) as Node3D
	_noted += delta
	_unsaved += delta
	if _noted > 0.25 and not $Title.up():
		_noted = 0.0
		note_places()
		if _unsaved > SAVE_EVERY and not Game.in_battle and me.global_position.distance_to(_saved_at) > 1.0:
			save_here()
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

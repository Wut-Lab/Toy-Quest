extends Node3D
## Three nutcrackers, one player: they are like costumes. The one you play as is where you are;
## the other two always sit on the bench under the apple tree.
## Tab (or Q) changes to the next one on the spot: he appears where you stand, and the one you were takes his seat.
## Walk up to one on the bench and a "Switch?" card pops up above its head: press F (or click the card) to become that one.
## Where you are belongs to the save file: it is written down every few seconds, behind every door, when you save and when you leave.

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


## You as this one at the spot where a game begins, the other two on their bench.
func _places(who := 1) -> void:
	var start: Dictionary = Map.data.start
	active = who
	var me: CharacterBody3D = get_node(players[who])
	$Benches.hop_off(me)
	me.global_position = Vector3(start.at[0], 0.03, start.at[1])
	me.heading = deg_to_rad(start.face)
	me.velocity = Vector3.ZERO
	me.reset_physics_interpolation()
	var side := 0
	for i in players.size():
		if i != who:
			$Benches.put(get_node(players[i]), start.bench, side)
			side += 1
	_settle(me)


## Back to where you were in this save file.
func resume() -> void:
	if Game.where.size() != 6:
		return
	var who := clampi(int(Game.where[0]), 0, players.size() - 1)
	var spot := Vector3(Game.where[1], Game.where[2], Game.where[3])
	_places(who)
	var me: CharacterBody3D = get_node(players[who])
	if not (Game.where[5] and $Benches.put_near(me, spot)):
		me.global_position = spot + Vector3(0, 0.03, 0)
		me.heading = Game.where[4]
		me.reset_physics_interpolation()
	_apply()
	$CameraRig.arrive()
	await _settle(me)
	if active == who and not _fits(me):                     # the village has changed since: begin at the house
		_places(who)
		_apply()
		$CameraRig.arrive()


## He stands still for a moment: until the physics has caught up, the one who was here before him would push him away.
func _settle(me: CharacterBody3D) -> void:
	$Benches.busy = true
	me.guided = true
	for i in 3:
		await get_tree().physics_frame
	me.guided = not me.seat.is_empty()
	$Benches.busy = false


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


## Writes down who you are and where, unless you are on your way through a door, up in the air or in a battle.
func note_places() -> void:
	var me: CharacterBody3D = get_node(players[active])
	if $Title.up() or Game.in_battle or $Doors.busy or $Benches.busy or (me.seat.is_empty() and not me.is_on_floor()):
		return
	var at := me.global_position
	var near := Map.haven_at(at, Game.upgrades)
	if near:
		Game.haven = near
		for p: Array in $Zeppelin.f.places:      # from now on the ship can land here
			if p[0] == near and p.size() > 4 and not int(p[4]) in Game.heard:
				Game.heard.append(int(p[4]))
				if $Zeppelin.owned():
					$Inventory.show_toast($Zeppelin.f.new.format([near], "{}"), 4.0)
	Game.where = [active, snappedf(at.x, 0.01), snappedf(at.y, 0.01), snappedf(at.z, 0.01), snappedf(me.heading, 0.01), int(not me.seat.is_empty())]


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
	_become((active + 1) % players.size())


func _switch_to_nearby() -> void:
	for i in players.size():
		if get_node(players[i]) == nearby:
			_become(i)
			return


## Another costume: he takes your place and you take his. Not in the middle of a jump.
func _become(who: int) -> void:
	var me: CharacterBody3D = get_node(players[active])
	if $Doors.busy or $Benches.busy or (me.seat.is_empty() and not me.is_on_floor()):
		return
	$Benches.trade(me, get_node(players[who]))
	active = who
	_apply()
	if not get_node(players[who]).seat.is_empty():
		$CameraRig.look_at_face()
	_settle(get_node(players[who]))


func _apply() -> void:
	for i in players.size():
		var p := get_node(players[i])
		p.controlled = (i == active)
	var rig := get_node_or_null(camera_rig_path)
	if rig:
		rig.set_target(get_node(players[active]))
	switched.emit(get_node(players[active]))

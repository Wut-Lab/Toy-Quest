extends Node
## Howard, at the start of the path and again at its end: he stands in the middle of the road and lets nobody by until you have
## heard enough of his lessons (see lessons.gd; what he says and how many he wants is in the map, layout.py). Then he steps aside to his place under the lamp.

const Lessons := preload("res://lessons.gd")
const VILLAGE_END := 100.0            ## beyond this x is the room indoors

var guide: Node3D
var post: Vector3                     # his place under the lamp
var line_x: float                     # nobody gets past this line, not even over the grass
const EARLY := 1.5                    ## he wishes you luck this far before the line, while you can still see him
const NEAR := 6.0                     ## further off than this his words show as a message instead of a bubble

var _blocking := false                # he still stands in the middle of the road
var _warned := 0.0
var _close := false                   # the one you play is standing with him
var _who: Node3D                      # who was walking here a moment ago, and where
var _x := 0.0


func setup(m: Node3D, block: Dictionary) -> void:
	guide = m
	post = m.route[0]
	line_x = block.line
	process_physics_priority = 10         # after the player has moved
	_blocking = shut()
	if not _blocking:
		_look()
	if _blocking:
		m.route[0] = Vector3(block.at[0], 0, block.at[1])
		m.position = m.route[0] + Vector3(0, 0.08, 0)


## Under his lamp he may look another way than while he blocks the road.
func _look() -> void:
	guide.face = deg_to_rad(guide.block.get("face", rad_to_deg(guide.face)))


func shut() -> bool:
	return Lessons.count(guide) < guide.block.needs


func _physics_process(delta: float) -> void:
	_warned -= delta
	if Game.in_battle:
		return
	var room := get_tree().current_scene
	if room == null:
		return
	if _blocking and not shut():
		_blocking = false
		guide.route[0] = post             # he steps aside once you have closed his menu
		_look()
		room.get_node("Inventory").show_toast(guide.block.open)
	var p: Node3D = room.get_node(room.players[room.active])
	var x := p.global_position.x
	var gate_x := line_x - EARLY
	var passed := p == _who and _x <= gate_x and x > gate_x and x - _x < 1.0      # on the way out just now
	_who = p
	_x = x
	if not shut():
		if passed and p.global_position.distance_to(guide.global_position) < NEAR:
			room.get_node("Talk").say(guide, "Howard: " + guide.block.bye)
		return
	var dist := p.global_position.distance_to(guide.global_position)
	var came := not _close and dist < 2.4
	_close = dist < (4.0 if _close else 2.4)
	if x > line_x and x < VILLAGE_END:
		p.global_position.x = line_x
		_x = line_x
	elif not came:
		return
	if _warned > 0.0 or guide.talk_left > 0.0 or room.get_node("Lessons").panel.visible:
		return
	_warned = 4.0
	var text: String = "Howard: " + guide.block.hold
	if dist < NEAR:
		room.get_node("Talk").say(guide, text)
	else:
		room.get_node("Inventory").show_toast(text)

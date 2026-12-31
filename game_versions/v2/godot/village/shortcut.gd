extends Node3D
## The short cut between Minute City and the village's south road. A fir lies across it, behind a barrier, until you come round the
## bend from the city for the first time; by then the two at the toy repair shop there have sawn it into logs.
## Open = its id is in Game.heard. Places and words are in the map ("short", layout.py). The web page has the same in shortcut.js.

const Map := preload("res://village/village_map.gd")

var kit: Node                         ## the pieces to build it from; the village hands them over
var _shut: Array[Node] = []           # what is there while the road is closed, and what is there afterwards
var _clear: Array[Node] = []
var _shown := -1
@onready var s: Dictionary = Map.data.short


func _ready() -> void:
	_piece("fir_stump", s.stump)
	_shut.append(_piece("road_closed", s.bar))
	var fir := _piece("tree_fir", [s.tree[0], s.tree[1], 0])      # the village's own tree, laid down: its lower branches are pressed flat, its tip points past the barrier
	fir.transform = Transform3D(Basis(Vector3.UP, 0.24) * Basis.from_scale(Vector3(1, 0.78, 1)) * Basis(Vector3.BACK, -PI / 2 - 0.05) * Basis.from_scale(Vector3.ONE * s.tree[2]), fir.position + Vector3(0, 0.55, 0))
	_shut.append(fir)
	_shut.append(_solid(s.solid, 3.0))
	_shut.append(_solid(s.wall, 3.0))
	_clear.append(_piece("fir_logs", s.logs))
	_clear.append(_solid(s.logbox, s.logbox[4]))
	kit = null


func _piece(n: String, at: Array) -> Node3D:
	var node: Node3D = kit.find_child(n, true, false).duplicate()
	node.position = Vector3(at[0], 0, at[1])
	node.rotation.y = deg_to_rad(at[2])
	add_child(node)
	return node


func _solid(b: Array, top: float) -> StaticBody3D:
	var body := StaticBody3D.new()
	var c := CollisionShape3D.new()
	c.shape = BoxShape3D.new()
	c.shape.size = Vector3(b[2] * 2.0, top, b[3] * 2.0)
	body.add_child(c)
	body.position = Vector3(b[0], top * 0.5, b[1])
	add_child(body)
	return body


func _process(_delta: float) -> void:
	var room := get_tree().current_scene
	if room == null or not room.has_node("Inventory"):
		return
	var open: bool = int(s.id) in Game.heard
	if not open and not Game.in_battle:
		var p: Vector3 = room.get_node(room.players[room.active]).global_position
		if p.x > s.reg[0] and p.x < s.opens[0] and p.z > s.reg[2] + 10.0 and p.z < s.opens[1]:
			open = true
			Game.heard.append(int(s.id))
			Game.save_game()
			Sound.play("item")
			room.get_node("Inventory").show_toast(s.toast, 4.0)
	if int(open) == _shown:
		return
	_shown = int(open)                    # (it closes again when another game is loaded)
	for n in _shut + _clear:
		var here := (n in _clear) == open
		n.set("visible", here)
		n.process_mode = Node.PROCESS_MODE_INHERIT if here else Node.PROCESS_MODE_DISABLED      # (disabled = not solid)

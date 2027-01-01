extends Node3D
## The road that leads north from the roadblock on the Mountain Pass, to the yetis' hollow and the next village. Snow and boulders lie
## across it until the rat soldiers' captain is beaten (whether the Mini-Zeppelin is built or not): then Rook and Bastion have dug it out,
## and the board on their roadblock says so. Places and words are in the map ("north", layout.py). The web page has the same in north_road.js.

const Map := preload("res://village/village_map.gd")

var kit: Node                         ## the pieces to build it from; the village hands them over
var _shut: Array[Node] = []           # what is there while the road is closed ...
var _open: Array[Node] = []           # ... and afterwards
var _shown := -1
@onready var n: Dictionary = Map.data.north


func _ready() -> void:
	_shut = [_piece("slide", n.slide[0], n.slide[1], 0, n.slide[2]), _piece("road_sign_shut", n.sign[0], n.sign[1], n.sign[2], n.sign[3])]
	_open = [_piece("road_sign_open", n.sign[0], n.sign[1], n.sign[2], n.sign[3])]
	for r: Array in n.rocks:
		var rock := _piece("rock_snow", r[0], r[1], r[2], r[4])
		rock.scale = Vector3.ONE * r[3]
		_shut.append(rock)
	var body := StaticBody3D.new()
	var c := CollisionShape3D.new()
	c.shape = BoxShape3D.new()
	c.shape.size = Vector3(n.solid[2] * 2.0, n.solid[4], n.solid[3] * 2.0)
	body.add_child(c)
	body.position = Vector3(n.solid[0], n.solid[4] * 0.5, n.solid[1])
	add_child(body)
	_shut.append(body)
	kit = null


func _piece(what: String, x: float, z: float, turn: float, y: float) -> Node3D:
	var node: Node3D = kit.find_child(what, true, false).duplicate()
	node.position = Vector3(x, y, z)
	node.rotation.y = deg_to_rad(turn)
	add_child(node)
	return node


func _process(_delta: float) -> void:
	var open: bool = int(n.need) in Game.heard
	if int(open) != _shown:
		_shown = int(open)                # (it closes again when another game is loaded)
		for q in _shut + _open:
			var here := (q in _open) == open
			q.set("visible", here)
			q.process_mode = Node.PROCESS_MODE_INHERIT if here else Node.PROCESS_MODE_DISABLED      # (disabled = not solid)
	if not open or int(n.id) in Game.heard or Game.in_battle:
		return
	var room := get_tree().current_scene
	if room == null or not room.has_node("Inventory"):
		return
	var p: Vector3 = room.get_node(room.players[room.active]).global_position
	if Vector2(p.x - n.near[0], p.z - n.near[1]).length() < n.near[2]:      # the first time you come by
		Game.heard.append(int(n.id))
		Game.save_game()
		Sound.play("item")
		room.get_node("Inventory").show_toast(n.toast, 5.0)

extends Node
## Bertram, who taught the menders their trade, and Toot, his Trumpet Fairy. They sit at the station, beside the road to Minute City, until
## you reach the city for the first time. He mends toys there, but only as far as "share" goes: the whole job is done at Toy Repair.
## From then on (the id "id" is in Game.heard) they sit in Toy Repair, and he talks about his pupils.
## Words and places are in the map ("bertram", layout.py); the mending is repairs.gd. The web page has the same in bertram.js.

const Map := preload("res://village/village_map.gd")

var _there := -1                      # where they were last put: 0 = the station, 1 = the city, -1 = nowhere yet
var _said := 0
@onready var b: Dictionary = Map.data.bertram


func _process(_delta: float) -> void:
	var room := get_tree().current_scene
	if room == null or not room.has_node("Lessons") or Game.in_battle:
		return
	var moved: bool = int(b.id) in Game.heard
	if not moved and not room.get_node("Title").up():
		var at: Vector3 = room.get_node(room.players[room.active]).global_position
		if b.been.any(func(i: float) -> bool: return int(i) in Game.heard) or (at.x > b.city[0] and at.x < b.city[1] and at.z > b.city[2] and at.z < b.city[3]):
			moved = true
			Game.heard.append(int(b.id))
	if int(moved) != _there:              # you have just arrived, or a game was loaded
		_there = int(moved)
		for who: String in b.spots:
			_put(get_parent().get_node(who), b.spots[who][_there])


func _put(m: Node3D, spot: Array) -> void:
	m.talk_left = 0.0
	m.velocity = Vector3.ZERO
	m.route = [Vector3(spot[0], 0, spot[1])] as Array[Vector3]
	m.target = m.route[0]
	m.position = Vector3(spot[0], m.position.y, spot[1])
	m.face = deg_to_rad(spot[2])
	m.heading = m.face
	m.reset_physics_interpolation()


## In the city he only talks. Returns false when it is somebody else, or when he is still at the station (then repairs.gd takes over).
func tells(who: Node3D) -> bool:
	if who.name != b.name or _there != 1:
		return false
	var first: bool = not int(b.met) in Game.heard
	if first:
		Game.heard.append(int(b.met))
		Game.save_game()
	else:
		_said += 1
	get_tree().current_scene.get_node("Lessons").story(who, b.there if first else [b.pupils[(_said - 1) % b.pupils.size()]])
	return true

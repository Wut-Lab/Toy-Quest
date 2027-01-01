extends Node
## Howard in the middle of the clock bridge. He is on his way to the next town, but the big bangs up on the mountain worry him. Nobody passes
## until he has told them how to get ready: about the repair shops and about shopping. At the end he mentions the rat soldiers he saw, and
## walks off. From then on (the id "id" is in Game.heard) every other Howard is gone as well, and he is at home in his gray house.
## Words and places are in the map ("howard", layout.py). The web page has the same in howard.js.

const Map := preload("res://village/village_map.gd")
const PARK := Vector3(0, -60, 0)      ## where he is while he is not there
const HEARS := 2.6                    ## metres: so near he starts by himself
const BANG := 13.0                    ## and so near the bang is heard that he talks about
const WALK := 1.3                     ## m/s on his way home
const AWAY := 16.0                    ## once he walks, he is gone when you are this far off

var bridge: Node3D                    ## the Howard who stands on the bridge
var home: Node3D                      ## the one in his house
var guide: Node3D                     ## the one who comes up to the hideout (hideout.gd)
var others: Array[Node3D] = []        ## all the rest of them
var _spots := {}                      # where each of them belongs
var _gone := -1                       # what was last set up: 1 = he is at home, 0 = he still stands on the bridge, -1 = nothing yet
var _way: Array = []                  # what is left of his way home
var _leaving := false
var _ready_to := true                 # he starts by himself once each time you come up to him
var _banged := false
var _quiet := 0.0
@onready var w: Dictionary = Map.data.howard


## The village hands them over as it makes them. part = "bridge", "home" or "".
func add(m: Node3D, part: String) -> void:
	if part == "bridge":
		bridge = m
	elif part == "home":
		home = m
	elif part == "hideout":
		guide = m
	else:
		others.append(m)


func _ready() -> void:
	process_physics_priority = 10         # after the player has moved
	for m: Node3D in others + [home, bridge]:
		_spots[m] = m.position
	_spots[bridge].y = Map.bridge(bridge.position.x) + 0.08


func _room() -> Node:
	return get_tree().current_scene


func _put(m: Node3D, here: bool) -> void:
	m.talk_left = 0.0
	m.velocity = Vector3.ZERO
	m.position = _spots[m] if here else PARK
	m.visible = here
	m.process_mode = Node.PROCESS_MODE_INHERIT if here else Node.PROCESS_MODE_DISABLED      # (disabled = not solid either)
	m.reset_physics_interpolation()


func _physics_process(delta: float) -> void:
	var gone := 1 if int(w.id) in Game.heard else 0
	if int(Map.data.hideout.ids.lesson) in Game.heard:
		gone = 2                          # off to the next town: his house is empty
	if gone != _gone:                     # he has just told you, or a game was loaded
		_gone = gone
		for m in others:
			_put(m, gone == 0)
		_put(home, gone == 1)
		if not _leaving:
			_put(bridge, gone == 0)
	if _room() == null or not _room().has_node("Lessons") or Game.in_battle:
		return
	var p: CharacterBody3D = _room().get_node(_room().players[_room().active])
	var far := p.global_position.distance_to(bridge.global_position)
	if _leaving:
		_walk(far)
		return
	if gone:
		return
	_quiet -= delta
	if far < BANG and not _banged:
		_banged = true
		Sound.play("cannon")
	if far > HEARS + 1.4:
		_ready_to = true
	var over: float = p.global_position.x - w.line
	if over > 0.0 and over < 1.5 and Map.on_bridge(p.global_position):      # (whoever comes from the other side is let through)
		p.global_position.x = w.line
		if _quiet < 0.0:
			_ready_to = true
	if _room().get_node("Lessons").panel.visible:
		_quiet = 3.0
	elif _ready_to and far < HEARS and not p.guided:
		tells(bridge)
		_room().get_node("CameraRig").show_beside(bridge.global_position)


## What he has to say on the bridge, a page at a time. Returns false when it is somebody else.
func tells(who: Node3D) -> bool:
	if who != bridge or _leaving:
		return false
	_ready_to = false
	_room().get_node("Lessons").story(bridge, w.pages, _told, w.last)
	return true


func _told() -> void:
	_leaving = true
	_way = w.home.duplicate()
	Game.heard.append(int(w.id))
	Game.save_game()
	Sound.play("item")
	_room().get_node("Inventory").show_toast(w.got, 4.0)
	_room().get_node("Talk").say(bridge, "Howard: " + w.bye, 2.5)
	for n: String in _room().players:     # the bridge is narrow: he squeezes past
		bridge.add_collision_exception_with(_room().get_node(n))
	_next()


func _next() -> void:
	var q: Array = _way.pop_front()
	bridge.route = [Vector3(q[0], 0, q[1])] as Array[Vector3]
	bridge.target = bridge.route[0]


func _walk(far: float) -> void:
	var to: Vector3 = bridge.route[0]
	if _way and Vector2(to.x - bridge.position.x, to.z - bridge.position.z).length() < 0.4:
		_next()
	if bridge.talk_left <= 0.0:
		bridge.walk_speed = WALK
		bridge.wait = 0.0                 # no rest at the corners, nor for whoever stands beside him
		bridge.anim.speed_scale = 1.9
	if far > AWAY:
		_leaving = false
		_put(bridge, false)

extends Node
## A rat soldier on the mountain road, part of Tin's errand (errand.gd). He stands a short way past the barrier and lets nobody up:
## he has his orders. Once beaten he runs into the trees. When you come back down with Brass's note he is there again and lets
## nobody down into town: he wants a rematch.
## Game.pass_rat: how often he has been beaten (0, 1, 2). His places and words are in the map (ERRAND's "rat", layout.py).
## The web page has the same in pass_rat.js.

const Guard := preload("res://village/rat_guard.gd")
const Map := preload("res://village/village_map.gd")
const PARK := Vector3(0, -60, 0)      ## where he is while nobody is meant to see him
const HEARS := 3.4                    ## metres: so near he speaks to you by himself
const NEAR := 4.5                     ## further away from him there is no battle

var orders: Node                      ## orders.gd: people's lines, and the battle
var rat: Node3D
var _turn := -1                       # which of his two battles is up: 0 or 1; -1 = neither, he is away
var _told := false                    # he has said why he is there; the next time he is brief
var _quiet := 0.0
var _beaten := false                  # just lost; has yet to say something and run
var _leaving := false
var o: Dictionary = Map.data.errand.rat


## The village adds him: he has to be there before the speech bubbles are made (talk.gd).
func _init() -> void:
	process_physics_priority = 10         # after the player has moved
	rat = Guard.new()
	rat.name = "Rat Soldier"
	rat.line = "Rat Soldier: " + o.hide
	rat.setup(PARK, 0.0)


func _ready() -> void:
	_park()


func _room() -> Node:
	return get_tree().current_scene


func _player() -> CharacterBody3D:
	return _room().get_node(_room().players[_room().active])


func _wanted() -> int:
	if Game.errand >= 1 and Game.pass_rat == 0:
		return 0
	return 1 if Game.errand == 2 and Game.pass_rat == 1 else -1


func _park() -> void:
	rat.way.clear()
	rat.talk_left = 0.0
	rat.velocity = Vector3.ZERO
	rat.position = PARK
	rat.set_physics_process(false)


func _put(at: Array, looks: float) -> void:
	rat.position = Vector3(at[0], Map.climb(at[0], at[1]) + 0.05, at[1])
	rat.face = looks
	rat.heading = looks
	rat.reset_physics_interpolation()
	rat.set_physics_process(true)


func _spots(list: Array) -> Array[Vector3]:
	var way: Array[Vector3] = []
	for q: Array in list:
		way.append(Vector3(q[0], 0, q[1]))
	return way


func _physics_process(delta: float) -> void:
	if _room() == null or not rat.is_inside_tree() or not _room().has_node("Talk") or Game.in_battle:
		return
	_quiet -= delta
	if _beaten:
		_run_away()
	if _leaving:
		if rat.way.is_empty():
			_leaving = false
			_turn = -1
			_park()
		return
	if _turn != _wanted():
		_turn = _wanted()
		_told = false
		_park()
		if _turn == 0:
			_put(o.at, -PI / 2.0)
	if _turn == -1:
		return
	var p := _player()
	var up: bool = p.global_position.x > o.lines[1] - 1.5 and Map.on_pass(p.global_position)
	if _turn == 1 and rat.position.y < -10.0:
		if not up or p.global_position.x > o.near:
			return
		_put(o.flee[-1], PI)              # out of the trees he comes
		rat.face = PI / 2.0
		var back: Array = o.flee.duplicate()
		back.reverse()
		rat.run(_spots(back.slice(1) + [o.at]))
	# nobody gets by. (Whoever is already far beyond him was there before he was)
	var line: float = o.lines[_turn]
	var over := p.global_position.x - line if _turn == 0 else line - p.global_position.x
	if over > 0.0 and over < 1.5:
		p.global_position.x = line
	if _quiet <= 0.0 and rat.way.is_empty() and orders.silent() and _far(p) < HEARS:
		orders.speak(rat, _words(), _fight)


func _far(p: Node3D) -> float:
	return p.global_position.distance_to(rat.global_position)


## What he has to say before the battle.
func _words() -> Array:
	var all: Array = [o.again[_turn]] if _told else o.first[_turn]
	_told = true
	_quiet = 5.0
	return all


## You talked to him.
func answer() -> String:
	return rat.line if _leaving or _turn == -1 or rat.way else orders.tell(rat, _words(), _fight)


func _fight() -> void:
	_quiet = 5.0
	if _turn >= 0 and not _leaving and _far(_player()) < NEAR:
		orders.duel(rat, o.levels[_turn], o.brings, o.picks, 4, _over)


func _over(result: String) -> void:
	_quiet = 5.0
	if result == "win":
		Game.pass_rat = _turn + 1             # the battle saves the game after this
		_beaten = true


func _run_away() -> void:
	_beaten = false
	_leaving = true
	Sound.play("flee")
	orders.say(rat, "Rat Soldier: " + o.lost[_turn], 3.0)
	_room().get_node("Inventory").show_toast(o.open[_turn], 4.0)
	rat.run(_spots(o.flee))


## Whoever loses a battle up here with the note, and with him still in the way, rests at Brass's fire instead of in the village.
func rests_here(at: Vector3) -> bool:
	return Game.errand == 2 and Game.pass_rat == 1 and Map.on_pass(at)


func rest() -> Vector3:
	_room().get_node("Inventory").show_toast(o.woke, 4.0)
	return Vector3(o.rest[0], Map.climb(o.rest[0], o.rest[1]) + 0.05, o.rest[1])

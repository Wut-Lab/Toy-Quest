extends Node
## Friendly battles: a denizen who owns toys asks you to play (its menu: lessons.gd). Nobody is sent home, everybody is
## fixed up afterwards, and you can play as often as you like. Only the first win pays gold (Game.pals).
## Who, with which toys, and the words: "duel" in the map (layout.py).

const Map := preload("res://village/village_map.gd")

var _who: Node3D                      # who is about to play, and in how many seconds
var _until := 0.0
var _foe: Node3D                      # the stand-in on the battle screen
var _after := ""                      # what is said once you are back


func play(who: Node3D) -> void:
	_who = who
	_until = 1.6
	_say(who.duel.ready, 1.6)


func _say(text: String, time: float) -> void:
	get_tree().current_scene.get_node("Talk").say(_who, "%s: %s" % [_who.name, text], time)


func _physics_process(delta: float) -> void:
	if _who == null or Game.in_battle:
		return
	if _after:
		_say(_after, 5.0)
		_after = ""
		_who = null
		return
	_who.look_at_body = get_tree().current_scene.get_node("Battle").current_player()      # and no walking off now
	_who.wait = maxf(_who.wait, 0.5)
	_until -= delta
	if _until <= 0.0:
		_start()


func _start() -> void:
	var room := get_tree().current_scene
	var b: Node = room.get_node("Battle")
	if _who.global_position.distance_to(b.current_player().global_position) > 4.0:      # you walked off
		_who = null
		return
	_foe = b._wild(_who.duel.species, b.level_like_yours())
	_foe.path = 1
	_foe.brings = _who.duel.brings
	_foe.picks = _who.duel.picks
	_foe.position = _who.global_position
	_foe.collision_layer = 0              # they stand in the same spot for a moment
	_foe.collision_mask = 0
	room.add_child(_foe)
	_foe.heading = _who.heading
	_foe.model.rotation.y = _who.heading
	_foe.line_up()
	b.start(_foe, false)
	if not Game.in_battle:                # you sat down, or went through a door
		_foe.queue_free()
		_who = null
		return
	_who.talk_left = 0.0
	b.over.connect(_over, CONNECT_ONE_SHOT)


func _over(result: String) -> void:
	var known: bool = _foe.species in Game.pals
	_after = _who.duel["more" if known and result == "win" else result]
	if result != "win":
		_foe.queue_free()
	elif not known:
		Game.pals.append(_foe.species)    # the battle saves the game after this
	for n in Map.data.npcs:
		if n.name == _who.name:
			_who.greet = n.again

extends Node
## The rat soldiers' story. Two of them stand in front of the second path and let nobody by until they get their new orders:
## a letter that Post has for them on the station's platform. It is from the third one, at the end of the path: nobody passes
## without a duel, one at a time. Each of the two runs to the third when he is beaten; when he is beaten too, they all run away.
## Game.orders: 0 = nobody has the letter yet, 1 = you carry it, 2 = delivered,
## 3 = Post has thanked you with some gold. Game.soldiers: who has been beaten (0, 1, 2).
## The words and places are in the map (layout.py).

const Guard := preload("res://village/rat_guard.gd")
const Map := preload("res://village/village_map.gd")
const SAYS := "Rat Soldier: "

var guards: Array[Node3D] = []
var _said := 0                        # which of their two lines comes next
var _warned := 0.0
var _next: Node3D                     # who is about to fight, and in how many seconds
var _until := 0.0
var _fighting: Node3D                 # the soldier you are fighting, and his stand-in on the battle screen
var _foe: Node3D
var _beaten: Node3D                   # just lost; has yet to say something and run
var _leaving := false                 # all three are running into the trees


func _ready() -> void:
	process_physics_priority = 10         # after the player has moved
	var o: Dictionary = Map.data.orders
	if 2 in Game.soldiers:
		return
	for i in 3:
		var at: Array = o.ends[i] if i == 2 or i in Game.soldiers else o.rats[i]
		var g := Guard.new()
		g.name = "RatGuard%d" % i
		g.index = i
		g.line = SAYS + o.halt[0]
		g.setup(Vector3(at[0], 0.08, at[1]), PI)
		add_child(g)
		guards.append(g)


## The ones who still bar the way.
func front() -> Array[Node3D]:
	return guards.filter(func(g): return g.index < 2 and not g.index in Game.soldiers)


## What somebody answers when you talk to them: their part of the story, or their own line.
func answer(who: Node3D) -> String:
	var o: Dictionary = Map.data.orders
	if who in guards:
		if who.index in Game.soldiers:
			return SAYS + o.hide
		if who.index == 2:
			return SAYS + _challenge(who)
		if Game.orders == 0:
			return _halt()
		if Game.orders == 1:
			Game.orders = 2
			Game.save_game()
			_room().get_node("Inventory").show_toast(o.fight)
			return SAYS + o.read
		return SAYS + _challenge(who)
	if who.name == o.from and Game.orders < 2:
		if Game.orders == 1:
			return o.from + ": " + o.again
		Game.orders = 1
		Game.save_game()
		_room().get_node("Inventory").show_toast(o.got)
		Sound.play("item")
		return o.from + ": " + o.letter
	if who.name == o.from and Game.orders == 2:
		Game.orders = 3
		Game.gold += int(o.gift)
		Game.save_game()
		Game.changed.emit()
		_room().get_node("Inventory").show_toast(o.gave)
		Sound.play("gold")
		return o.from + ": " + o.thanks
	return who.line


func _halt() -> String:
	_said += 1
	return SAYS + Map.data.orders.halt[(_said - 1) % 2]


## He says so first; the battle starts a moment later.
func _challenge(g: Node3D) -> String:
	_next = g
	_until = 1.6
	return Map.data.orders.last if g.index == 2 else Map.data.orders.duel[Game.soldiers.size()]


func _room() -> Node:
	return get_tree().current_scene


func _physics_process(delta: float) -> void:
	_warned -= delta
	if guards.is_empty() or Game.in_battle or _room() == null:
		return
	if _beaten:
		_run_away()
	if _leaving:
		if guards.all(func(g): return g.way.is_empty()):
			dismiss()
		return
	var p: Node3D = _room().get_node(_room().players[_room().active])
	var o: Dictionary = Map.data.orders
	var s: Dictionary = Map.data.south
	var bar := front()
	var over: bool = bar and p.global_position.z > o.line and p.global_position.x >= s.x0 and p.global_position.x <= 90.0      # (the platform reaches a little further than the fence)
	if over:
		p.global_position.z = o.line
	if _next:
		_until -= delta
		if _until <= 0.0:
			if _next.global_position.distance_to(p.global_position) < 4.0:
				_fight(_next)
			_next = null
		return
	if over:
		var near: Node3D = bar[0]
		for g in bar:
			if g.global_position.distance_to(p.global_position) < near.global_position.distance_to(p.global_position):
				near = g
		if _quiet() and near.global_position.distance_to(p.global_position) < 3.0:
			_warned = 5.0
			_say(near, _halt() if Game.orders == 0 else SAYS + ("Is that a letter?" if Game.orders == 1 else _challenge(near)))
	elif bar.is_empty() and _quiet() and guards[2].global_position.distance_to(p.global_position) < 3.2:
		_warned = 12.0
		_say(guards[2], SAYS + o.stop)


func _quiet() -> bool:
	return _warned <= 0.0 and guards.all(func(g): return g.talk_left <= 0.0)


func _say(g: Node3D, text: String, time := 3.0) -> void:
	_room().get_node("Talk").say(g, text, time)


# ---------- the duels ----------

## A wild rat soldier takes his place for the battle.
func _fight(g: Node3D) -> void:
	var b: Node = _room().get_node("Battle")
	_foe = b._wild("rat")
	_foe.second = true
	_foe.brings = Map.data.orders.brings[g.index]
	_foe.position = g.global_position
	_foe.collision_layer = 0              # they stand in the same spot for a moment
	_foe.collision_mask = 0
	_room().add_child(_foe)
	_foe.heading = g.heading
	_foe.model.rotation.y = g.heading
	_foe.line_up()
	b.start(_foe, false)
	if not Game.in_battle:                # you sat down, or went through a door
		_foe.queue_free()
		return
	g.talk_left = 0.0
	_fighting = g
	b.over.connect(_over, CONNECT_ONE_SHOT)


func _over(result: String) -> void:
	if result == "win":
		Game.soldiers.append(_fighting.index)          # the battle saves the game after this
		_beaten = _fighting
	elif is_instance_valid(_foe):
		_foe.queue_free()
	_fighting = null
	_warned = 5.0


func _run_away() -> void:
	var o: Dictionary = Map.data.orders
	var toast: Node = _room().get_node("Inventory")
	var g := _beaten
	_beaten = null
	Sound.play("flee")
	if g.index == 2:
		_say(g, SAYS + o.end, 1.8)
		toast.show_toast(o.gone)
		for k in guards:
			k.run([k.global_position + Vector3(0, 0, 8.5)] as Array[Vector3])
		_leaving = true
		return
	_say(g, SAYS + o.lost[Game.soldiers.size() - 1], 2.0)
	if front().is_empty():
		toast.show_toast(o.open)
	var way: Array[Vector3] = []
	var to: Array = o.ends[g.index]
	for i in range(0, Map.data.trail2.size(), 4):
		var q: Array = Map.data.trail2[i]
		if q[1] > g.global_position.z + 0.5 and q[1] < to[1] - 2.5:
			way.append(Vector3(q[0] + (-0.8 if g.index == 0 else 0.8), 0, q[1]))
	way.append(Vector3(to[0], 0, to[1]))
	g.run(way)


func dismiss() -> void:
	for g in guards:
		_room().get_node("Talk").forget(g)
		g.queue_free()
	guards.clear()

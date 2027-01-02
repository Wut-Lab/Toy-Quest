extends Node
## The rat soldiers' story. Two of them stand in front of the second path and let nobody by until they get their new orders:
## a letter that Post has for them on the station's platform. It is from the third one, at the end of the path: nobody passes
## without a duel, one at a time. Each of the two runs to the third when he is beaten; when he is beaten too, they all run away.
## Game.orders: 0 = nobody has the letter yet, 1 = you carry it, 2 = delivered,
## 3 = Post has thanked you with some gold. Game.soldiers: who has been beaten (0, 1, 2).
## The third one also has a parcel that belongs to Post. It stays behind when they run (Game.parcel = you carry it). Post opens it
## and gives you what is in it: the first permanent upgrade (reward.gd).
## From then on he has a letter a day for somebody in the village (Game.mail = who it is for).
## The words and places are in the map (layout.py).

const Guard := preload("res://village/rat_guard.gd")
const Map := preload("res://village/village_map.gd")
const Reward := preload("res://reward.gd")
const SAYS := "Rat Soldier: "
const REACH := 1.4                    ## metres to the parcel: a toy may be standing in the way

var parcel: Node3D                    ## the parcel; the village hands it over
var guards: Array[Node3D] = []
var _said := 0                        # which of their two lines comes next
var _warned := 0.0
var _next: Node3D                     # who is about to fight, and in how many seconds
var _until := 0.0
var _fighting: Node3D                 # the soldier you are fighting
var _beaten: Node3D                   # just lost; has yet to say something and run
var _leaving := false                 # all three are running into the trees
var errand: Node                      ## errand.gd: Tin and Brass
var bertram: Node                     ## bertram.gd: the old mender, once he has moved to the city
var repairs: Node                     ## repairs.gd: the toy repair shop
var pond: Node3D                      # the boat in the reeds, see pond.gd
var howard: Node                      ## howard.gd: Howard on the clock bridge
var farm: Node                        ## farm.gd: Dill and his yetis
var hideout: Node                     ## hideout.gd: the rat soldiers' cabin
var _on_board := ""                    # what the board in the post office shows
var _at_office := false               # you were in the post office a moment ago
var _speaker: Node3D                  # who is telling you something in several lines, and the seconds left for this one (E = go on)
var _lines: Array = []
var _line_left := 0.0
var _then: Callable                   # what happens after the last line


func _ready() -> void:
	process_physics_priority = 10         # after the player has moved
	var o: Dictionary = Map.data.orders
	parcel.position = Vector3(o.ends[2][0] + o.parcel.at[0], 0, o.ends[2][1] + o.parcel.at[1])
	parcel.rotation.y = PI + 0.35         # its label faces whoever comes down the path
	parcel.visible = _lies_there()
	add_child(parcel)
	if _person(Game.mail).is_empty():
		Game.mail = ""                    # nobody by that name: Post will find another letter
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


## What somebody answers when you talk to them: their part of the story, or their own line. "" = they opened a window instead.
func answer(who: Node3D) -> String:
	var o: Dictionary = Map.data.orders
	if who == _speaker:
		return _go_on()
	if who.name == Game.mail:
		return _deliver(who)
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
		return tell(who, [o.thanks] + ([o.parcel.here] + o.parcel.gift if Game.parcel else [_about_parcel(o.parcel.lost)] if _lies_there() else []),
				_reward if Game.parcel else Callable())
	if who.name == o.from and Game.parcel:
		return tell(who, o.parcel.gift, _reward)
	if who.name == o.from and _lies_there():
		return o.from + ": " + _about_parcel(o.parcel.ask)
	if who.name == o.from:
		return _round(who)
	if hideout.tells(who) or errand.tells(who) or bertram.tells(who) or repairs.tells(who) or pond.tells(who) or howard.tells(who):
		return ""                         # they talk in the window at the bottom (lessons.gd)
	var text: String = errand.answer(who) + hideout.answer(who)
	return text if text else who.line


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


# ---------- somebody has more to say ----------

## Several lines, one after the other. Returns the first.
func tell(who: Node3D, lines: Array, then := Callable()) -> String:
	_speaker = who
	_lines = lines.duplicate()
	_then = then
	return _next_line()


## Somebody tells you something without being asked.
func speak(who: Node3D, lines: Array, then := Callable()) -> void:
	var text := tell(who, lines, then)
	say(who, text, _line_left + 0.3)


## Nobody is in the middle of telling you something.
func silent() -> bool:
	return _speaker == null


func _next_line() -> String:
	var text: String = _lines.pop_front()
	_line_left = clampf(1.4 + text.length() * 0.05, 2.5, 5.0)      # time to read it
	return "%s: %s" % [_speaker.name, text]


## You pressed E while somebody was talking: on to the next line, or done.
func _go_on() -> String:
	if _lines:
		return _next_line()
	_line_left = 0.0
	return _room().get_node("Talk").bubbles[_speaker].text


func _keep_talking(delta: float) -> void:
	_line_left -= delta
	if _line_left > 0.0 or _room().get_node("Doors").busy or _room().get_node("Benches").busy:
		return
	if _lines:
		var text := _next_line()
		say(_speaker, text, _line_left + 0.3)
		return
	var then := _then
	_room().get_node("Talk").bubbles[_speaker].visible = false
	_speaker.talk_left = 0.0
	_speaker = null
	if then.is_valid():
		then.call()


# ---------- the parcel ----------

## It is still at the end of the path, guarded or not.
func _lies_there() -> bool:
	return not Game.parcel and not Map.data.orders.parcel.upgrade in Game.upgrades


## What Post says about it: he knows more once the soldiers have run.
func _about_parcel(before: String) -> String:
	return Map.data.orders.parcel.left if 2 in Game.soldiers else before


func _watch_parcel() -> void:
	parcel.visible = _lies_there()
	var p: Node3D = _room().get_node(_room().players[_room().active])
	if parcel.visible and 2 in Game.soldiers and not guards.any(func(g): return g.index == 2) and p.global_position.distance_to(parcel.global_position) < REACH:
		Game.parcel = true
		Game.save_game()
		Sound.play("item")
		_room().get_node("Inventory").show_toast(Map.data.orders.parcel.got, 4.0)
	var doors: Node = _room().get_node("Doors")
	if doors.home() == "PostOffice":
		_fill_board(doors)
	if doors.busy:
		return
	var at_office: bool = doors.home() == "PostOffice"      # the label says Post, but he works at the station
	if at_office and not _at_office and Game.parcel:
		_room().get_node("Inventory").show_toast(Map.data.orders.parcel.nobody, 4.0)
	_at_office = at_office


## Post has opened it: the big moment, and then he asks for your help with his rounds.
func _reward() -> void:
	var post: Node3D = get_parent().get_node(NodePath(Map.data.orders.from))
	var r := Reward.new()
	r.upgrade = Map.data.orders.parcel.upgrade
	r.closed.connect(func() -> void: 
		var text := tell(post, Map.data.orders.parcel.bye)
		say(post, text, _line_left + 0.3))
	add_child(r)


# ---------- Post's rounds: a letter a day ----------

## He has one for you today.
func mail_waits() -> bool:
	return Map.data.orders.parcel.upgrade in Game.upgrades and Game.mail == "" and Game.mail_day != Game.today()


func _round(post: Node3D) -> String:
	var o: Dictionary = Map.data.orders.rounds
	if Game.mail:
		return tell(post, [o.still.format([Game.mail], "{}"), _person(Game.mail)[1]])
	if not mail_waits():
		return post.name + ": " + o.done
	Game.mail_day = Game.today()
	var to: Array = o.to[Game.mail_day % o.to.size()]      # everybody gets their turn
	Game.mail = to[0]
	Game.save_game()
	Sound.play("item")
	_room().get_node("Inventory").show_toast(o.got.format([to[0]], "{}"), 3.0)
	return tell(post, [o.ask[0].format([to[0]], "{}"), to[1], o.ask[1]])


## The board in the post office: who today's letter is for, and how far it has come. A letter you still carry stays up there.
## Every name and note is a part of its own in the room (town_rooms.py).
func _fill_board(doors: Node) -> void:
	var to: Array = Map.data.orders.rounds.to
	var who: String = Game.mail if Game.mail else to[Game.today() % to.size()][0]
	var note := "carried" if Game.mail else "delivered" if Game.mail_day == Game.today() else "waiting"
	if _on_board == who + note:
		return
	_on_board = who + note
	for part: Node3D in doors.room_of("PostOffice").find_children("Mail_*", "Node3D", true, false):
		part.visible = part.name in ["Mail_" + who, "Mail_" + note]


func _deliver(who: Node3D) -> String:
	var o: Dictionary = Map.data.orders.rounds
	var text: String = _person(Game.mail)[2]
	Game.mail = ""
	Game.gold += int(o.gold)
	Game.save_game()
	Game.changed.emit()
	Sound.play("gold")
	_room().get_node("Inventory").show_toast(o.gave.format([int(o.gold)], "{}"), 3.0)
	return tell(who, [text])


## [who, where they are, what they say], or nothing if there is no such person.
func _person(n: String) -> Array:
	for p in Map.data.orders.rounds.to:
		if p[0] == n:
			return p
	return []


func _physics_process(delta: float) -> void:
	_warned -= delta
	if _room() and not Game.in_battle:
		_watch_parcel()
		if _speaker:
			_keep_talking(delta)
	if guards.is_empty() or Game.in_battle or _room() == null:
		return
	if _beaten:
		_run_away()
	if _leaving:
		for g in guards.filter(func(k): return k.way.is_empty()):
			_dismiss(g)
		return
	var p: Node3D = _room().get_node(_room().players[_room().active])
	var o: Dictionary = Map.data.orders
	var s: Dictionary = Map.data.south
	var bar := front()
	var over: bool = bar and p.global_position.z > o.line and p.global_position.x >= s.x0 and p.global_position.x <= 90.0      # (the platform reaches a little further than the fence)
	if over:
		p.global_position.z = o.line
	var past: bool = p.global_position.x < 260.0 and p.global_position.z > o.line2      # the third one guards the road into the town
	if past:
		p.global_position.z = o.line2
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
			say(near, _halt() if Game.orders == 0 else SAYS + ("Is that a letter?" if Game.orders == 1 else _challenge(near)))
	elif bar.is_empty() and _quiet() and (past or guards[2].global_position.distance_to(p.global_position) < 3.2):
		_warned = 12.0
		say(guards[2], SAYS + o.stop)


func _quiet() -> bool:
	return _warned <= 0.0 and guards.all(func(g): return g.talk_left <= 0.0)


func say(g: Node3D, text: String, time := 3.0) -> void:
	_room().get_node("Talk").say(g, text, time)


# ---------- the duels ----------

func _fight(g: Node3D) -> void:
	var o: Dictionary = Map.data.orders
	if duel(g, int(o.levels[g.index]), o.brings[g.index], o.picks[g.index], 1, _over):
		_fighting = g


## A wild rat soldier takes his place for the battle. Returns false if there is none now: you sat down, or went through a door.
func duel(g: Node3D, level: int, brings: Array, picks: Array, path: int, then: Callable) -> bool:
	var b: Node = _room().get_node("Battle")
	var foe: Node3D = b._wild(g.species, level)
	foe.path = path
	foe.brings = brings
	foe.picks = picks
	foe.position = g.global_position
	foe.collision_layer = 0              # they stand in the same spot for a moment
	foe.collision_mask = 0
	_room().add_child(foe)
	foe.heading = g.heading
	foe.model.rotation.y = g.heading
	foe.line_up()
	b.start(foe, false)
	if not Game.in_battle:
		foe.queue_free()
		return false
	g.talk_left = 0.0
	b.over.connect(func(result: String) -> void:
		if result != "win" and is_instance_valid(foe):
			foe.queue_free()
		then.call(result), CONNECT_ONE_SHOT)
	return true


func _over(result: String) -> void:
	if result == "win":
		Game.soldiers.append(_fighting.index)          # the battle saves the game after this
		_beaten = _fighting
	_fighting = null
	_warned = 5.0


func _run_away() -> void:
	var o: Dictionary = Map.data.orders
	var toast: Node = _room().get_node("Inventory")
	var g := _beaten
	_beaten = null
	Sound.play("flee")
	if g.index == 2:
		say(g, SAYS + o.end, 2.6)
		toast.show_toast(o.gone, 4.0)
		for k in guards:
			var rest: Array[Vector3] = k.way.slice(0, -1)      # whoever is still on his way here stays on the path first
			rest.append(Vector3(o.flee[k.index][0], 0, o.flee[k.index][1]))
			k.run(rest)
		_leaving = true
		return
	say(g, SAYS + o.lost[Game.soldiers.size() - 1], 2.0)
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


func _dismiss(g: Node3D) -> void:
	_room().get_node("Talk").forget(g)
	guards.erase(g)
	g.queue_free()

extends Node
## The rat soldiers' hideout, part two of "Rats Who Want to Fly". Two of them stand in front of the cabin: one fights, the other opens up and
## runs. Inside, two sit at their desks; each leaves a page of the airship's plans when he is beaten. With both pages the boss's door opens:
## his guard comes first, then Lieutenant Rind, who has the last page. The parts lie in the corner of his room. Pages and parts go together at
## the workbench outside: that is the Mini-Zeppelin (zeppelin.gd). Howard comes up, shows you how to fly with it, and leaves for the next town.
## How far you are is a few numbers in Game.heard ("ids"); who is beaten stays beaten. Everything else is in the map ("hideout", hideout_plan.py).
## The web page has the same in hideout_rats.js.

const Guard := preload("res://village/rat_guard.gd")
const Map := preload("res://village/village_map.gd")
const Reward := preload("res://reward.gd")
const Switcher := preload("res://character_switcher.gd")
const Ship := preload("res://mini_zeppelin.glb")
const PARK := Vector3(0, -60, 0)      ## where they are while nobody is meant to see them
const NEAR := 5.0                     ## further away from him there is no battle
const AWAY := 24.0                    ## Howard is gone when you are this far off

enum { WAITS, TALKS, LEAVES, GONE, COMES }      # COMES = back for the boss's retreat

var orders: Node                      ## orders.gd: people's lines, and the battles
var howard: Node3D                    ## the Howard who comes up here
var arrow: Node3D                     ## pieces of the village: the arrow that hangs over what you need next ...
var toy_ship: Node3D                  ## ... and the ship on the bench that the rats never finished
var rats: Array[Node3D] = []          ## in the order of the map; the last one is the other one at the door
var h: Dictionary = Map.data.hideout
var card: Button
var _state: Array[int] = []
var _told := {}                       # who has said his piece; the next time he is brief
var _quiet := 0.0
var _mumble := 2.0
var _line := 0
var _beaten := -1                     # just lost; has yet to say something and run
var _rout := -1.0                     # seconds since the boss called for a retreat; -1 = nobody is retreating
var _parted := false                  # the boss has said his last words
var _offer := ""                      # what E does here: "parts", "bench" or nothing
var _seen := ""                       # which room you were in
var _flying := false                  # the Mini-Zeppelin is taking off for the first time
var _way: Array = []                  # Howard's
var _walks := ""                      # "here", "off" or nothing
var _ready_to := false
var ticker: Node3D                    ## the one who daydreams of clocks: later on he is Tin's apprentice
var _moved_in := false


## The village adds them before the speech bubbles are made (talk.gd).
func _init() -> void:
	process_physics_priority = 10         # after the player has moved
	for i in h.rats.size() + 1:
		var r: Dictionary = h.rats[i] if i < h.rats.size() else h.mate
		var g := Guard.new()
		var who: String = h.boss if r.has("species") else h.name
		g.name = who
		g.index = i
		g.line = who + ": " + r.get("hide", "...")
		g.setup(PARK, deg_to_rad(r.rot), r.get("species", "rat"))
		var place := Node3D.new()         # one each, so that they can all go by the same name
		place.add_child(g)
		add_child(place)
		rats.append(g)
		_state.append(WAITS)
	ticker = Guard.new()
	ticker.name = h.tock.name
	ticker.line = h.tock.name + ": " + h.tock.again
	ticker.setup(PARK, deg_to_rad(h.tock.rot))
	add_child(ticker)


func _ready() -> void:
	add_to_group(&"talk")                 # E asks this group first, then bonks
	add_child(arrow)
	add_child(toy_ship)
	var b: Dictionary = h.bench
	toy_ship.position = Vector3(b.ship[0], Map.climb(b.at[0], b.at[1]) + b.up, b.ship[1])
	toy_ship.rotation.y = deg_to_rad(b.turn)
	for m: MeshInstance3D in arrow.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var layer := CanvasLayer.new()
	layer.layer = 2
	add_child(layer)
	card = Switcher.make_card("")
	card.pressed.connect(talk)
	layer.add_child(card)
	for i in rats.size():
		if _over(i):
			_dismiss(i)
		else:
			_stand(i)
	_park(howard)
	_park(ticker)


# ---------- what has happened so far ----------

func did(what: String) -> bool:
	return int(h.ids[what]) in Game.heard


func _note(what: String) -> void:
	if not did(what):
		Game.heard.append(int(h.ids[what]))
	Game.save_game()


func built() -> bool:
	return h.upgrade in Game.upgrades


func _over(i: int) -> bool:
	return did("door") if i == rats.size() - 1 else did(h.rats[i].key)


## The airship pages you carry, by number. They are gone once the ship flies.
static func pages() -> Array:
	var ids: Dictionary = Map.data.hideout.ids
	if Map.data.hideout.upgrade in Game.upgrades:
		return []
	return range(3).filter(func(i: int) -> bool: return int(ids[["clocks", "rocks", "boss"][i]]) in Game.heard)


static func has_parts() -> bool:
	return int(Map.data.hideout.ids.parts) in Game.heard and not Map.data.hideout.upgrade in Game.upgrades


func _room() -> Node:
	return get_tree().current_scene


func _player() -> CharacterBody3D:
	return _room().get_node(_room().players[_room().active])


func _toast(text: String, time := 4.0) -> void:
	if text:
		_room().get_node("Inventory").show_toast(text, time)


# ---------- the rat soldiers ----------

func _stand(i: int) -> void:
	var r: Dictionary = h.rats[i] if i < h.rats.size() else h.mate
	var g := rats[i]
	g.position = Vector3(r.at[0], (Map.climb(r.at[0], r.at[1]) + 0.05) if i in [0, rats.size() - 1] else 0.03, r.at[1])
	if r.has("sits"):
		g.sit(true)
		g.position.y = r.sits


func _park(g: Node3D) -> void:
	g.talk_left = 0.0
	g.velocity = Vector3.ZERO
	g.position = PARK
	g.visible = false
	g.process_mode = Node.PROCESS_MODE_DISABLED      # (disabled = not solid either)


func _dismiss(i: int) -> void:
	rats[i].way.clear()
	_park(rats[i])
	_state[i] = GONE


func _far(g: Node3D) -> float:
	return _player().global_position.distance_to(g.global_position)


## Is it his turn? The boss lets his guard go first.
func _up(i: int) -> bool:
	return i < h.rats.size() and _state[i] == WAITS and (not h.rats[i].has("after") or int(h.rats[i].after) in Game.heard)


func _busy() -> bool:
	return _flying or not orders.silent() or _room().get_node("Lessons").panel.visible or _room().get_node("Doors").busy


## He has seen you: up from his desk, says his piece, and then the battle.
func _challenge(i: int) -> void:
	var r: Dictionary = h.rats[i]
	var g := rats[i]
	_state[i] = TALKS
	_quiet = 4.0
	g.way.clear()
	if r.has("sits"):
		g.sit(false)
		g.position = Vector3(r.at[0] + r.up[0], 0.03, r.up[1])
		Sound.play("bonk")
	var words: Array = r.again if _told.has(i) else r.first
	_told[i] = true
	if r.has("window"):
		_room().get_node("Lessons").story(g, words, _fight.bind(i), r.last)
		_room().get_node("CameraRig").show_beside(g.global_position)
	elif r.has("turns") and words.size() > 1:
		_take_turns(words, r.turns, _fight.bind(i))
	else:
		orders.speak(g, words, _fight.bind(i))


## The two at the door finish each other's sentences.
func _take_turns(words: Array, turns: Array, then: Callable, from := 0) -> void:
	var g: Node3D = rats[0] if turns[from] == 0 else rats[-1]
	orders.speak(g, [words[from]], then if from == words.size() - 1 else _take_turns.bind(words, turns, then, from + 1))


func _fight(i: int) -> void:
	_quiet = 4.0
	var r: Dictionary = h.rats[i]
	if _state[i] != TALKS or _far(rats[i]) > NEAR or not orders.duel(rats[i], r.level, r.brings, r.picks, 4, _result.bind(i)):
		_calm_down(i)


## It didn't come to a battle, or he won: back to what he was doing.
func _calm_down(i: int) -> void:
	_state[i] = WAITS
	_quiet = 4.0
	_stand(i)


func _result(result: String, i: int) -> void:
	_quiet = 4.0
	if result != "win":
		_calm_down(i)
		return
	_note(h.rats[i].key)                  # (the battle saves the game after this as well)
	_beaten = i


func _lost(i: int) -> void:
	var r: Dictionary = h.rats[i]
	_beaten = -1
	_state[i] = LEAVES
	if r.has("window"):
		_parted = false
		_room().get_node("Lessons").story(rats[i], r.lost, Callable(), "...")
		_room().get_node("CameraRig").show_beside(rats[i].global_position)
		return
	Sound.play("flee")
	orders.say(rats[i], h.name + ": " + r.lost, 3.0)
	_page(r)
	rats[i].run(_spots(r.flee))
	if i == 0:                            # the other one has seen enough
		orders.say(rats[-1], h.name + ": " + h.mate.yield, 5.0)
		_state[-1] = LEAVES
		_toast(h.mate.toast)
		get_tree().create_timer(2.2).timeout.connect(func() -> void:
			if _state[-1] == LEAVES:
				rats[-1].run(_spots(h.mate.flee)))


func _page(r: Dictionary) -> void:
	if r.has("page"):
		Sound.play("item")
		Game.changed.emit()
	_toast(r.toast, 5.0)


func _spots(list: Array) -> Array[Vector3]:
	var way: Array[Vector3] = []
	for q: Array in list:
		way.append(Vector3(q[0], 0, q[1]))
	return way


## The boss is beaten and calls for a retreat. His soldiers come running to him, he shows them the door, and he is the last to leave.
func _retreat(delta: float) -> void:
	var i: int = h.rats.size() - 1
	var r: Dictionary = h.rats[i].rout
	var was := _rout
	_rout += delta
	for c: Array in r.come:
		var g := rats[c[0]]
		if was <= c[1] and _rout > c[1]:
			g.sit(false)                  # (two of them had desks)
			g.position = Vector3(r.from[0], 0.03, r.from[1])
			g.visible = true
			g.process_mode = Node.PROCESS_MODE_INHERIT
			g.run(_spots(c[2]))
			g.reset_physics_interpolation()
			_state[c[0]] = COMES
			Sound.play("flee")
		elif _state[c[0]] == COMES and g.way.is_empty() and g.ran:
			g.ran = false
			orders.say(g, h.name + ": " + c[3], r.says)
	if _rout < r.when:
		return
	_rout = -1.0
	orders.say(rats[i], h.boss + ": " + r.shout, r.time)
	rats[i].run(_spots(h.rats[i].flee))   # once he has said it
	for c: Array in r.come:
		_state[c[0]] = LEAVES
		rats[c[0]].run(_spots(r.out))
	Sound.play("flee")


func _watch_rats(delta: float) -> void:
	_quiet -= delta
	if _rout >= 0.0:
		_retreat(delta)
	if _beaten >= 0:
		_lost(_beaten)
	for i in rats.size():
		var g := rats[i]
		match _state[i]:
			LEAVES:
				if i < h.rats.size() and h.rats[i].has("window") and not _parted:
					if not _room().get_node("Lessons").panel.visible:      # he has finished, or you have heard enough
						_parted = true
						_page(h.rats[i])
						_rout = 0.0
				elif _rout < 0.0 and g.way.is_empty() and (i < rats.size() - 1 or g.ran):
					_dismiss(i)
			TALKS:
				if h.rats[i].has("window") and not _room().get_node("Lessons").panel.visible and not Game.in_battle:
					_calm_down(i)     # you walked off, or closed the window
			WAITS:
				if not _up(i) or _far(g) > 12.0:
					continue
				var r: Dictionary = h.rats[i]
				if r.has("walk") and g.way.is_empty() and g.talk_left <= 0.0:
					g.stroll(_spots(r.walk))
				if _quiet > 0.0 or _busy() or not _player().is_on_floor():
					continue
				if _far(g) < r.hears:
					_challenge(i)
					return
				if r.has("mumble"):
					_mumble -= delta
					if _mumble < 0.0:
						orders.say(g, h.name + ": " + r.mumble[_line % r.mumble.size()], 3.4)
						_line += 1
						_mumble = 4.2


## Nobody gets by: not past the roadblock before Howard has said what is going on, and not past the boss.
func _hold(p: CharacterBody3D) -> void:
	if not int(h.need) in Game.heard:
		var over: float = p.global_position.x - h.gap[0]
		if over > 0.0 and over < 1.5 and Map.on_pass(p.global_position) and p.global_position.z < 60.0:
			p.global_position.x = h.gap[0]
			if _quiet < 0.0:
				_quiet = 6.0
				_toast(h.gaptext, 5.0)


# ---------- doors (doors.gd asks) ----------

## Does something keep this door shut? "" = no.
func blocks(door: Dictionary) -> String:
	if door["in"] == h.outdoor and not did("door"):
		return "door"
	return "boss" if door["in"] == h.bossdoor and not did("boss") and pages().size() < 2 else ""


## One of them has challenged you: the doors stay shut until that is settled.
func challenged() -> bool:
	return TALKS in _state


func stuck(door: Dictionary) -> void:
	Sound.play("bonk")
	if blocks(door) == "boss":
		_toast(h.noentry.format([pages().size()], "{}"), 5.0)
	elif _up(0) and not _busy():
		_challenge(0)


# ---------- the pages, the parts and the workbench ----------

func _at(what: String) -> Vector3:
	var q: Dictionary = h[what]
	return Vector3(q.at[0], Map.climb(q.at[0], q.at[1]), q.at[1])


func _look_around(p: CharacterBody3D) -> void:
	_offer = ""
	card.visible = false
	var here: String = _room().get_node("Doors").home()
	var loot: Node3D = _room().get_node("Doors").room_of(h.bossdoor)
	loot.find_child("HutParts", true, false).visible = not did("parts")
	for k: String in {"HutClocks": "clocks", "HutRocks": "rocks", "HutBoss": "boss"}:
		_room().get_node("Doors").room_of(k).find_child("HutPage", true, false).visible = not did({"HutClocks": "clocks", "HutRocks": "rocks", "HutBoss": "boss"}[k])
	var want := ""                        # what the arrow hangs over
	if did("boss") and not did("parts") and here == h.bossdoor and _state[4] == GONE:
		want = "parts"
	elif has_parts() and not _flying and here == "" and Map.on_pass(p.global_position):
		want = "bench"
	arrow.visible = want != ""
	loot.find_child("HutArrow", true, false).visible = false
	if want:
		arrow.position = _at(want) + Vector3(0, (h.parts.up if want == "parts" else h.bench.mark) + 0.10 * sin(Time.get_ticks_msec() * 0.004), 0)
		if want == "bench":
			arrow.position.z = h.bench.ship[1]
		arrow.rotation.y = Time.get_ticks_msec() * 0.0016
	_rooms(here)
	if _busy() or Game.in_battle or not p.is_on_floor() or _room().get_node("Talk").nearby:
		return
	if want == "parts" and p.global_position.distance_to(_at("parts")) < h.parts.reach:
		_offer = "parts"
	elif here == "" and not built() and p.global_position.distance_to(_at("bench")) < h.bench.reach and did("door"):
		_offer = "bench"
	if _offer:
		card.text = (h.parts.card if _offer == "parts" else h.bench.build if has_parts() else h.bench.look) + "   E"
		_place(_at(_offer) + Vector3(0, 1.35 if _offer == "parts" else 1.9, 0))


func _place(at: Vector3) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or cam.is_position_behind(at):
		return
	card.visible = true
	card.reset_size()
	card.position = (cam.unproject_position(at) - Vector2(card.size.x * 0.5, card.size.y)) \
			.clamp(Vector2(8, 8), get_viewport().get_visible_rect().size - card.size - Vector2(8, 8))


## What you are told as you come out of a room.
func _rooms(here: String) -> void:
	if here == _seen or _room().get_node("Doors").busy:
		return
	var from := _seen
	_seen = here
	if from == h.bossdoor and did("boss") and not did("parts"):
		_toast(h.parts.nudge, 5.0)
	if from == h.outdoor and here == "" and has_parts() and not did("nudge"):
		_note("nudge")
		_toast(h.bench.here, 5.0)
		_room().get_node("CameraRig").show_beside(toy_ship.global_position)


## E: take the parts, or see to the ship on the bench. Returns false when there is nothing of the kind here.
func talk() -> bool:
	if _offer == "" or _busy() or Game.in_battle:
		return false
	var p := _player()
	var at := _at(_offer)
	p.heading = atan2(at.x - p.global_position.x, at.z - p.global_position.z)
	if _offer == "parts":
		_note("parts")
		Game.changed.emit()
		Sound.play("item")
		_toast(h.parts.got, 5.5)
	elif has_parts():
		_build(p)
	else:
		_toast(h.bench.not, 5.0)
	_offer = ""
	return true


# ---------- it flies ----------

func _build(p: CharacterBody3D) -> void:
	_flying = true
	p.controlled = false
	arrow.visible = false
	Sound.play("wind")
	_come(p)
	var ship: Node3D = Ship.instantiate()
	add_child(ship)
	ship.transform = toy_ship.transform
	toy_ship.visible = false
	_room().get_node("CameraRig").show_beside(toy_ship.global_position)
	spin(ship, 4.4)
	var tw := create_tween()
	tw.tween_property(ship, "scale", Vector3.ONE * 1.25, 0.5).from(Vector3.ONE * 0.9).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(0.7)
	tw.tween_property(ship, "position:y", ship.position.y + 1.25, 2.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.parallel().tween_property(ship, "rotation:y", ship.rotation.y + 1.9, 2.6).set_trans(Tween.TRANS_SINE)
	await tw.finished
	await get_tree().create_timer(0.4).timeout
	var r := Reward.new()
	r.upgrade = h.upgrade
	r.closed.connect(func() -> void:
		_ready_to = true
		leave(ship))
	add_child(r)


## Its propeller and its key turn for so long.
static func spin(ship: Node3D, time: float) -> void:
	var tw := ship.create_tween().set_parallel()
	tw.tween_property(ship.find_child("ZepProp", true, false), "rotation:z", time * 16.0, time).as_relative()
	tw.tween_property(ship.find_child("ZepKey", true, false), "rotation:y", time * 3.0, time).as_relative()


## Up and away: it follows you around up there, out of sight, until you call it.
static func leave(ship: Node3D) -> void:
	spin(ship, 4.0)
	var tw := ship.create_tween()
	var on := Vector3(sin(ship.rotation.y), 0, cos(ship.rotation.y)) * 7.0
	tw.tween_property(ship, "position", ship.position + on + Vector3(0, 9, 0), 3.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	tw.tween_callback(ship.queue_free)


# ---------- Howard ----------

func _come(_p: CharacterBody3D) -> void:
	var from: Array = h.howard.from[0]
	howard.process_mode = Node.PROCESS_MODE_INHERIT
	howard.visible = true
	howard.position = Vector3(from[0], Map.climb(from[0], from[1]) + 0.08, from[1])
	howard.reset_physics_interpolation()
	_way = h.howard.from.slice(1)
	_walks = "here"
	_step()


func _step() -> void:
	var q: Array = _way.pop_front()
	howard.route = [Vector3(q[0], 0, q[1])] as Array[Vector3]
	howard.target = howard.route[0]


func _watch_howard(p: CharacterBody3D) -> void:
	if _walks == "":
		if built() and not did("lesson") and not _flying and not _room().get_node("Zeppelin").panel.visible:
			if howard.position.y < -10.0 and Map.on_pass(p.global_position) and p.global_position.x > h.bowl:
				_come(p)                  # the game was closed in the middle of it
				_ready_to = true
			elif howard.position.y > -10.0 and _far(howard) < 2.2 and not _busy():
				_lesson(p)
		return
	var to: Vector3 = howard.route[0]
	var there := Vector2(to.x - howard.position.x, to.z - howard.position.z).length() < 0.4
	if there and _way:
		_step()
		there = false
	howard.walk_speed = 1.7
	howard.wait = 0.0
	howard.anim.speed_scale = 2.2
	if _walks == "here":
		if there and _way.is_empty() or _far(howard) < h.howard.stop:
			_walks = "wait"
	elif _walks == "wait":
		howard.wait = 1.0
		howard.anim.speed_scale = 1.0
		if _ready_to:
			_walks = ""
			_lesson(p)
	elif _far(howard) > AWAY or there and _way.is_empty():
		_walks = ""
		_park(howard)


## How to fly with it: he tells you, you see the map, and then he is off.
func _lesson(p: CharacterBody3D) -> void:
	_ready_to = false
	_flying = false
	p.controlled = true
	p.heading = atan2(howard.global_position.x - p.global_position.x, howard.global_position.z - p.global_position.z)
	_room().get_node("Lessons").story(howard, h.howard.first, _show_map, h.howard.show)
	_room().get_node("CameraRig").show_beside(howard.global_position)


func _show_map() -> void:
	_room().get_node("Zeppelin").show_around(func() -> void:
		_room().get_node("Lessons").story(howard, h.howard.then, _farewell, h.howard.last))


func _farewell() -> void:
	_note("lesson")
	Sound.play("item")
	_toast(h.howard.got)
	_room().get_node("Talk").say(howard, "Howard: " + h.howard.bye, 2.5)
	_way = h.howard.off.duplicate()
	_walks = "off"
	_step()


# ---------- talking, and losing ----------

## Howard up here, or one of the rats. Returns false when it is somebody else.
func tells(who: Node3D) -> bool:
	if who == howard and _walks == "" and not did("lesson"):
		_lesson(_player())
		return true
	if who == ticker and not _told.has("ticker"):
		_told["ticker"] = true
		_room().get_node("Lessons").story(ticker, h.tock.pages)
		return true
	if who.name == Map.data.errand.from and _moved_in and Game.errand == 3 and not did("tin"):
		_note("tin")
		_room().get_node("Lessons").story(who, h.tock.tin)
		return true
	var i := rats.find(who)
	if i < 0 or not _up(i) or _busy():
		return false
	_challenge(i)
	return true


func answer(who: Node3D) -> String:
	if who in rats and h.rats.size() > who.index and h.rats[who.index].has("wait"):
		return h.boss + ": " + h.rats[who.index].wait
	return ""


## Whoever loses a battle up here wakes up at Brass's fire. The soldiers who were beaten stay away.
func rests_here(at: Vector3) -> bool:
	return not built() and (Map.in_hut(at) or Map.on_pass(at) and at.x > h.bowl and Game.haven != "Lantern Village")


func rest() -> Vector3:
	_toast(h.woke, 5.0)
	var q: Array = Map.data.errand.rat.rest
	return Vector3(q[0], Map.climb(q[0], q[1]) + 0.05, q[1])


func _physics_process(delta: float) -> void:
	if _room() == null or not _room().has_node("Talk") or not _room().has_node("Doors") or Game.in_battle:
		return
	var p := _player()
	_hold(p)
	_watch_rats(delta)
	_watch_howard(p)
	_look_around(p)
	toy_ship.visible = not built() and not _flying
	if built() and not _moved_in:
		_moved_in = true
		ticker.process_mode = Node.PROCESS_MODE_INHERIT
		ticker.visible = true
		ticker.position = Vector3(h.tock.at[0], h.tock.up, h.tock.at[1])
		ticker.sit(true)
		ticker.reset_physics_interpolation()

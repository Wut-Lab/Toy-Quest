extends Node
## Treasure chests: come up to one and the action key (E) opens it. The lid swings up, what is in it rises out and goes into the
## bag, and it stays open for good (Game.chests). Where they are and what they hold is in the map (layout.py).
## The one at the great clock ("wind") is different: it holds a surprise (Game.draw_prize), and winding up the clock fills it again, once a day.

const Map := preload("res://village/village_map.gd")
const GreatClock := preload("res://great_clock.gd")
const Switcher := preload("res://character_switcher.gd")
const REACH := 1.45                   ## metres from its middle
const OPEN := -1.9                    ## how far the lid swings back, in radians

var offer := {}
var player: CharacterBody3D
var card: Button
var clock := GreatClock.new()
var _parts := {}                      # id -> {lid, loot}


func _ready() -> void:
	add_child(clock)
	add_to_group(&"talk")                 # E asks this group first, then bonks
	var layer := CanvasLayer.new()
	layer.layer = 2
	add_child(layer)
	card = Switcher.make_card("Open chest   E")
	card.pressed.connect(talk)
	layer.add_child(card)
	get_parent().switched.connect(func(p: Node3D) -> void: player = p)
	for c in Map.data.chests:
		var model: Node3D = get_node("../Doors").room_of(c.home).find_child("Chest" + c.id, true, false)
		var loot: Array = range(c.holds.size() + (1 if c.gold else 0)).map(func(i: int) -> Node: return model.find_child("%sLoot%d" % [c.id, i], true, false))
		for l: Node3D in loot:
			l.visible = false
			l.set_meta("home", l.position)
		if c.has("wind"):
			clock.setup(model.get_parent())
		_parts[c.id] = {"lid": model.find_child(c.id + "Lid", true, false), "loot": loot}


## Open the chest in front of you. Returns false when there is none.
func talk() -> bool:
	if offer.is_empty() or Game.in_battle:
		return false
	var c := offer
	var toast: Node = get_node("../Inventory")
	if Game.can_wind(c):
		_wind(c)
		return true
	if c.has("wind"):
		_surprise(c)
		return true
	var full := Game.open_chest(c)        # this also saves
	if full:
		toast.show_toast("You can't carry another %s. Use one, then come back." % full, 4.0)
		return true
	_lift_lid(c)
	var found: Array = []
	for n: String in c.holds:
		var say: String = ("a " if c.holds.count(n) == 1 else "%d " % c.holds.count(n)) + n + ("s" if c.holds.count(n) > 1 else "")
		if not say in found:
			found.append(say)
	if c.gold:
		found.append("%d gold" % c.gold)
	toast.show_toast("You found %s!" % " and ".join(found), 4.5)
	for i in _parts[c.id].loot.size():
		_rise(_parts[c.id].loot[i], 0.45 + 0.25 * i, "item" if i < c.holds.size() else "gold")
	return true


func _lift_lid(c: Dictionary) -> void:
	offer = {}
	Sound.play("door")
	_look(Vector3(c.x, c.get("y", 0.0), c.z))


## Turns to it, and brings the camera round so that he doesn't hide it.
func _look(at: Vector3) -> void:
	player.heading = atan2(at.x - player.global_position.x, at.z - player.global_position.z)
	get_node("../CameraRig").show_beside(at)


## Winds up the great clock: its works race, the lid falls shut, and there is something in the chest again.
func _wind(c: Dictionary) -> void:
	offer = {}
	Game.wind_clock(c)
	clock.wind()
	Sound.play("wind")
	_look(Vector3(c.wind[0], 0, c.wind[1]))
	get_node("../Inventory").show_toast("Tick, tock... The great clock is wound, and something rattles in the chest!", 4.0)


## Opens the great clock's chest. One thing a day, and nobody knows which.
func _surprise(c: Dictionary) -> void:
	var got := Game.open_prize(c)
	_lift_lid(c)
	var text := ""
	var show: Array = []
	if got.has("gold"):
		text = "You found %d gold!" % got.gold
		show = ["gold"]
	elif got.has("scrap"):
		text = "You found some scrap: %s." % Game.scrap_text(got.scrap)
		for m in got.scrap:
			for i in got.scrap[m]:
				show.append(m)
	elif got.has("item"):
		text = "You found a %s!" % got.item
		show = [got.item]
	else:
		text = "A rare level %d blueprint: %s! Build it at the workbench (C)." % [got.level, Game.SPECIES[got.sheet].name]
		show = ["sheet"]
	get_node("../Inventory").show_toast(text + ("\nWind the clock again tomorrow." if Game.wound_day == Game.today() else ""), 5.0)
	for i in show.size():
		var l: Node3D = _parts[c.id].loot[c.holds.find(show[i])].duplicate()      # there can be two of a kind
		_parts[c.id].lid.get_parent().add_child(l)
		l.set_meta("home", l.position + Vector3((i - (show.size() - 1) * 0.5) * 0.3, 0, 0))
		_rise(l, 0.45 + 0.25 * i, "gold" if show[i] == "gold" else "upgrade" if show[i] == "sheet" else "item", true)


## One thing comes up out of the chest, turns for a moment and is gone: into the bag.
func _rise(l: Node3D, after: float, sound: String, copy := false) -> void:
	var from: Vector3 = l.get_meta("home")
	l.position = from
	l.rotation = Vector3.ZERO
	l.scale = Vector3.ONE * 0.4
	var t := create_tween()
	t.tween_interval(after)
	t.tween_callback(func() -> void:
		l.visible = true
		Sound.play(sound))
	t.tween_property(l, "position", from + Vector3(0, 0.85, 0), 0.7).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	t.parallel().tween_property(l, "scale", Vector3.ONE, 0.5)
	t.parallel().tween_property(l, "rotation:y", TAU, 2.4).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_SINE)
	t.tween_property(l, "scale", Vector3.ONE * 0.05, 0.25)
	t.tween_callback(l.queue_free if copy else l.hide)


## Is there a chest to open closer by than this? (Measured from its edge: you can't stand on it.)
func nearer(than: float) -> bool:
	return Map.data.chests.any(func(c: Dictionary) -> bool: return not c.id in Game.chests and not c.has("wind") \
			and Vector2(c.x - player.global_position.x, c.z - player.global_position.z).length() < minf(than + 0.55, REACH))


func _process(delta: float) -> void:
	offer = {}
	for c in Map.data.chests:
		var opened: bool = c.id in Game.chests
		var lid: Node3D = _parts[c.id].lid
		var to := OPEN if opened else 0.0
		lid.rotation.x = move_toward(lid.rotation.x, to, delta * 4.0) if lid.is_visible_in_tree() else to
		var use: bool = Game.can_wind(c) or (not opened and clock.wound == 0.0) if c.has("wind") else not opened
		if player and use and not Game.in_battle and not get_node("../Doors").busy and get_node("../Talk").nearby == null and player.is_on_floor() \
				and Vector2(c.x - player.global_position.x, c.z - player.global_position.z).length() < REACH:
			offer = c
	var cam := get_viewport().get_camera_3d()
	card.visible = false
	if offer and cam:
		var at := Vector3(offer.x, offer.get("y", 0.0) + 1.15, offer.z)
		if not cam.is_position_behind(at):
			card.visible = true
			card.text = "Wind the clock   E" if Game.can_wind(offer) else "Open chest   E"
			card.reset_size()
			card.position = (cam.unproject_position(at) - Vector2(card.size.x * 0.5, card.size.y)) \
					.clamp(Vector2(8, 8), get_viewport().get_visible_rect().size - card.size - Vector2(8, 8))

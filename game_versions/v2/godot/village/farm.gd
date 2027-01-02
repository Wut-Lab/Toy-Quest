extends Node
## Dill's favour: Wheat needs a friend to help tend the fields, so Dill asks for a yeti toy of yours, one that is not in your party. You pick
## it in the Toy Box (toy_box.gd, offer). Dill calls him Yam, and from then on he follows Wheat around the farm (yam.gd). In return you get
## the blueprint of a toy that Dill meant to build himself and that is found nowhere else ("reward" in the map, "" = none yet).
## While you look for a yeti they leave their blueprints more often (Game.sheet_chance).
## How far it is: ids in Game.heard. Words and places are in the map ("farm", layout.py). The web page has the same in farm.js.

const Map := preload("res://village/village_map.gd")

var _there := -1                      # is Yam here? -1 = not decided yet
var _sign: Node3D                     # the little board with Yam's name, beside the names over the door
var _spots := {}                      # who -> where they stood at first
@onready var f: Dictionary = Map.data.farm


static func has(step: String) -> bool:
	return int(Map.data.farm.ids[step]) in Game.heard


## For the Quests window: -1 = he has not asked you, 0 = find a blueprint, 1 = build, 2 = bring him one, 3 = done.
static func stage() -> int:
	if not has("went"):
		return -1
	if has("given"):
		return 3
	var kind: String = Map.data.farm.species
	return 2 if Game.toys.any(func(t: Dictionary) -> bool: return t.species == kind) else 1 if Game.sheets_of(kind) > 0 else 0


func _room() -> Node:
	return get_tree().current_scene


func _who(part: String) -> Node3D:
	return get_parent().get_node(NodePath(f[part]))


## The names over the door of their house. Yam's own board is only there once he is.
func put_sign(kit: Node) -> void:
	for piece: String in ["dill_sign", "dill_sign_yam"]:
		_sign = kit.find_child(piece, true, false).duplicate()
		get_parent().add_child(_sign)
		_sign.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(f.sign[3])), Vector3(f.sign[0], f.sign[1], f.sign[2]))
	_sign.visible = has("given")


func _process(_delta: float) -> void:
	var now := int(has("given"))
	if now != _there:                     # you have just given him one, or a game was loaded
		_there = now
		_settle(now == 1)


func _settle(here: bool) -> void:
	var yam := _who("new")
	var wheat := _who("friend")
	if _spots.is_empty():
		_spots = {"yam": yam.position, "roam": wheat.roam}
	if _sign:
		_sign.visible = here
	yam.talk_left = 0.0
	yam.velocity = Vector3.ZERO
	yam.position = _spots.yam if here else Vector3(0, -60, 0)
	yam.visible = here
	yam.process_mode = Node.PROCESS_MODE_INHERIT if here else Node.PROCESS_MODE_DISABLED      # (disabled = not solid either)
	yam.reset_physics_interpolation()
	wheat.roam = [] if here else _spots.roam
	wheat.route.clear()
	if here:                              # with two of them there is time for a walk round the farm
		for p: Array in f.round:
			wheat.route.append(Vector3(p[0], 0, p[1]))
	wheat._leg = 0
	wheat._way = 1
	wheat.target = wheat.route[0] if here else wheat.position


## Dill talks in the window at the bottom as long as there is something to settle. Returns false when it is somebody else, or when all is done.
func tells(who: Node3D) -> bool:
	if who.name != f.from or (has("given") and (has("paid") or f.reward == "")):
		return false
	if has("given"):
		_pay()
	elif not has("went"):
		if has("asked"):
			_story([f.again], _ask, "Next")
		else:
			_mark("asked")
			_story(f.ask, _ask, "Next")
	elif _spare().is_empty():
		_story([f.team if stage() == 2 else f.sheet if stage() == 1 else f.none])
	else:
		_box().ask(who, f.have, [[f.pick, _choose], [f.wait, Callable()]])
	return true


## Your yetis outside the party.
func _spare() -> Array:
	return range(Game.toys.size()).filter(func(i: int) -> bool: return Game.toys[i].species == f.species and not i in Game.party)


func _box() -> Node:
	return _room().get_node("Lessons")


func _story(pages: Array, then := Callable(), last := "Bye") -> void:
	_box().story(_who("from"), pages, then, last)


func _mark(step: String) -> void:
	if not has(step):
		Game.heard.append(int(f.ids[step]))
	Game.save_game()


func _ask() -> void:
	_box().ask(_who("from"), f.please, [[f.yes, _accept], [f.no, _story.bind([f.later])]])


func _accept() -> void:
	_mark("went")
	Sound.play("item")
	_story(f.go)


func _choose() -> void:
	_room().get_node("ToyBox").offer(f.merged({"then": _give}))


func _give(i: int) -> void:
	if has("given") or not i in _spare():
		return
	Game.part_with(i)
	_mark("given")
	Sound.play("upgrade")
	_story(f.thanks, _pay if f.reward else Callable(), "Next" if f.reward else "Bye")


func _pay() -> void:
	_story(f.gift, _take, f.take)


func _take() -> void:
	if has("paid"):
		return
	var lv := Game.sheet_most()
	Game.add_sheet(f.reward, lv)
	_mark("paid")
	Game.changed.emit()
	Sound.play("item")
	_room().get_node("Inventory").show_toast(f.got.format([lv, Game.SPECIES[f.reward].name], "{}"), 5.0)

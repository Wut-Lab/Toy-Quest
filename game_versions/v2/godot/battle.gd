extends Node
## Turn-based battles between two sides, and the wild toys that start them.
## Each side is a leader plus up to three toys. Every round one of yours meets one of theirs:
##   yours  = whoever you send forward (Fight = the nutcracker, Toys = one of your party), using a move
##   theirs = one of them steps up each round and goes for one of yours; signs show who, what and whom before you choose
## The faster one goes first, and only the one you sent forward can be hit back
## (except by moves that hit everyone). The moves themselves are in game_state.gd.

signal chosen(action: String)
signal over(result: String)           ## "win", "lose" or "run", while the screen is still dark

const Kit := preload("res://ui_kit.gd")
const Wild := preload("res://wild_toy.gd")
const ToyBody := preload("res://toy_body.gd")
const STAGE := preload("res://village/village.gd").STAGE      ## where battles are held: a small screen of its own for each kind of place (arenas in layout.py)
const LEADER_AT := Vector3(1.4, 0, 0)
const TOYS_AT: Array[Vector3] = [Vector3(1.0, 0, 0.8), Vector3(1.0, 0, -0.85), Vector3(2.35, 0, 0.6)]  ## mirrored for your side
const PARTY_ALL := 4                  ## the most fighters on one side: a leader and three toys
const WILD_TOYS: Array[int] = [6, 5, 6, 6, 7, 5, 5, 6, 8]      ## how many toys roam each path at a time (see Game.PATHS)
const SEED_GAP := 14.0                ## metres from you at which the one drawn by birdseed turns up
var _extra := false                   # it has been added to that road since the road was last filled
const BOX_KEEP := 0.7

## A fighter is a Dictionary: {mine, leader, species, name, level, stats, hp, node, body, toy, at, top, card}
var room: Node3D
var player: Node3D
var foe: Node3D                       # the wild toy that leads the other side
var me := {}
var my_toys: Array[Dictionary] = []
var _tries := 0                        # how often you tried to run from this battle
var foes: Array[Dictionary] = []      # in the order they step up: toys first, leader last
var weapon := {}
var cam: Camera3D
var signs: Array[Label3D] = []        # float over the fighters while you choose: their plan, or the numbers of your targets
var plan := {}                        # what they do this round (see Game.plan_round)
var layer: CanvasLayer
var message: Label
var buttons: Array[Button] = []
var actions: Array[String] = ["", "", "", "", ""]
var grid: GridContainer
var left: VBoxContainer
var right: VBoxContainer
var fade: ColorRect
var arena: Node3D                     # the battle screen in use
var _hidden: Array[Node] = []
var _waiting := false
var _blizzard: CPUParticles3D         # the snow from a Snow Globe, while it blows
var _been: Array[bool] = [false, false, false, false, false, false, false, false, false]      # someone has been out on that path since it was last filled


func _ready() -> void:
	room = get_parent()
	cam = Camera3D.new()
	cam.fov = 50
	add_child(cam)
	cam.look_at_from_position(STAGE + Vector3(0, 1.75, 4.1), STAGE + Vector3(0, 0.75, 0))
	for i in PARTY_ALL:
		var l := _label3d("", Color.WHITE)
		l.pixel_size = 0.0015
		l.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
		l.visible = false
		add_child(l)
		signs.append(l)
	_build_ui()
	load_path.call_deferred()


func current_player() -> Node3D:
	return room.get_node(room.players[room.active])


# ---------- wild toys ----------

## Fill all paths with new toys, drawn by rarity.
func load_path() -> void:
	for i in WILD_TOYS.size():
		_stock(i)


## Birdseed: new toys on every road at once, but not on the one you are on, where you would see them change. There, one more
## comes along instead, out of your sight. True if you are on a road.
func refill() -> bool:
	var at := current_player().global_position
	var road := Wild.Map.road_at(at.x, at.z)
	var more := road >= 0 and not (Game.seed_road == road and _extra)
	if road >= 0:
		Game.seed_road = road
	for i in WILD_TOYS.size():
		if not _been[4 if i in [5, 6, 7] else i]:
			_stock(i)
	if more and _been[4 if road in [5, 6, 7] else road]:
		_spawn(Game.roll_wild(road), road, SEED_GAP)
		_extra = true
	Game.save_game()
	return road >= 0


func _stock(path: int) -> void:
	_been[path] = false
	for w in get_tree().get_nodes_in_group(&"wild"):
		if w.path == path:
			w.remove_from_group(&"wild")
			w.queue_free()
	var extra := 1 if Game.seed_left > 0.0 and Game.seed_road == path else 0      # drawn by birdseed
	if Game.seed_road == path:
		_extra = extra > 0
	for i in WILD_TOYS[path] + extra:
		_spawn(Game.roll_wild(path), path)


func _wild(species: String, lv: int) -> Node3D:
	var w := Wild.new()
	w.setup(species, lv, self)
	return w


## For friends you can battle again and again: as good as you are, or one level below.
func level_like_yours() -> int:
	return maxi(1, Game.level - randi_range(0, 1))


func _spawn(species: String, path := 0, far := 6.0) -> void:
	var span: Array = Wild.Map.data.levels[path]      # every path has its own levels, see LEVELS in layout.py
	var w := _wild(species, randi_range(int(span[0]), int(span[1])))
	w.path = path
	var p := Vector3.ZERO
	for i in 300:
		p = Wild.Map.path_spot(BOX_KEEP, path)
		var ok := true
		for n in get_tree().get_nodes_in_group(&"nutcrackers") + get_tree().get_nodes_in_group(&"wild") + get_tree().get_nodes_in_group(&"minis"):
			var gap := far if n == current_player() else 2.5
			ok = ok and Vector2(n.global_position.x - p.x, n.global_position.z - p.z).length() > gap
		if ok:
			break
	w.position = p
	room.add_child(w)


## New toys for every visit. They change once you are back in the village, so you never see them appear.
func _physics_process(_delta: float) -> void:
	if Game.in_battle or room.get_node("Doors").busy:
		return
	var at := current_player().global_position
	var x := at.x
	if Wild.Map.on_ridge_road(at):
		_been[2] = true
	elif _been[2] and (x > 75.0 or at.z < 25.0):
		_stock(2)                         # across the square, back in the village, or indoors
	if Wild.Map.in_forest(at):
		_been[3] = true
	elif _been[3]:
		_stock(3)
	if Wild.Map.on_pass(at):
		_been[4] = true
	elif _been[4] and (x < 130.0 or x > Wild.Map.INDOORS):
		_stock(4)                         # back over the bridge
		for i in [5, 6, 7]:
			_stock(i)
	if Wild.Map.in_wood(x, at.z):
		_been[8] = true
	elif _been[8] and (x > Wild.Map.INDOORS or Vector2(x - Wild.Map.data.wood.at[0], at.z - Wild.Map.data.wood.at[1]).length() < 11.0 or x > 170.0 or at.z > 60.0 or x < 97.0):
		_stock(8)                         # back at the great lantern, indoors, or gone from the village
	if Wild.Map.on_second(at):
		_been[1] = true
	elif _been[1] and (x < 62.0 or x > Wild.Map.INDOORS):
		_stock(1)                         # far enough from the station, or indoors
	var on_path: bool = x > Wild.Map.data.end and x < Wild.Map.data.east[0] + 5.0
	if on_path:
		_been[0] = true
	elif _been[0] and (x < 14.0 or x > Wild.Map.INDOORS):
		_stock(0)


# ---------- the battle ----------

func start(wild: Node3D, first_hit: bool) -> void:
	if Game.in_battle or room.get_node("Doors").busy or room.get_node("Benches").busy:
		return
	room.get_node("Benches").hop_off(current_player())
	Game.in_battle = true
	foe = wild
	player = current_player()
	player.controlled = false
	room.set_process_unhandled_input(false)      # no switching to another nutcracker while the screen fades
	foe.frozen = true
	var home := player.global_position
	var home_heading: float = player.heading
	var foe_home := foe.global_position
	await _fade_to(1.0)

	_pause_room(true)
	arena = room.get_node("Village").arena_for(home)
	arena.visible = true
	room.get_node("Village").visible = false
	_set_stage()
	cam.current = true
	layer.visible = true
	_menu("off")
	var foe_name: String = foes[-1].name
	if _friendly():
		message.text = "%s wants a friendly battle, with %d toys!" % [foe_name, foes.size() - 1]
	elif Game.SPECIES[foe.species].has("title"):
		message.text = "%s attacks, with %d toys!" % [Game.SPECIES[foe.species].title, foes.size() - 1]
	elif not Game.SPECIES[foe.species].chases:
		message.text = ("A wild %s charges at you!" if foe._chasing and not first_hit else "A wild %s wants to play!") % foe_name
	elif foes.size() > 1:
		message.text = "A %s attacks, with %d toy%s!" % [foe_name, foes.size() - 1, "" if foes.size() == 2 else "s"]
	else:
		message.text = "A %s attacks!" % foe_name
	await _fade_to(0.0)
	await _pause(0.9)

	var result := ""
	if first_hit:
		message.text = "You bonked first! Free hit."
		await _pause(0.5)
		await _strike(me, _standing(foes)[0], "bonk", false)
		result = _foe_check()
	while result == "":
		result = await _round()
	await _finish(result, home, home_heading, foe_home)


func _set_stage() -> void:
	_blizzard = null
	get_tree().call_group(&"blizzard", "queue_free")
	for box: VBoxContainer in [left, right]:
		for c in box.get_children():
			box.remove_child(c)
			c.queue_free()
	weapon = Game.WEAPONS.get(Game.weapon, {})
	me = _fighter(true, "nutcracker", Game.level, player, null, LEADER_AT)
	me.stats = Game.my_stats()
	me.hp = ceilf(Game.hp)
	me.stats.atk += weapon.get("atk", 0)
	_tries = 0
	my_toys.clear()
	for t in Game.party_toys():
		var b := ToyBody.new()
		room.add_child(b)
		b.setup(t.species)
		var f := _fighter(true, t.species, t.level, b, b, TOYS_AT[my_toys.size()])
		f.toy = t
		_fit(f, t)
		f.hp = ceilf(t.hp) if t.hp >= 1.0 else 0.0
		f.stats.atk += weapon.get("toy_atk", 0)
		if f.hp <= 0.0:
			b.play("Defeat")
		my_toys.append(f)
	foes.clear()
	for i in foe.party.size():
		foes.append(_fighter(false, foe.party[i].species, foe.party[i].level, foe.followers[i], foe.followers[i], TOYS_AT[i]))
		_fit(foes[i], foe.party[i])
		foes[i].hp = float(foes[i].stats.hp)
	foes.append(_fighter(false, foe.species, foe.level, foe, foe.model, LEADER_AT))
	if foe.toy:
		_fit(foes[-1], foe.toy)
		foes[-1].hp = float(foes[-1].stats.hp)
	_make_card(me, left)
	for f in my_toys:
		_make_card(f, left)
	_make_card(foes[-1], right)
	for f in foes.slice(0, -1):
		_make_card(f, right)


## What a toy brings into battle: its own stats, and the bonuses of its milestones.
func _fit(f: Dictionary, t: Dictionary) -> void:
	f.stats = Game.toy_stats(t)
	f.quick = int(Game.perk(t, "quick"))
	f.mends = Game.perk(t, "mends")
	f.wind = Game.perk(t, "wind") > 0.0


func _fighter(mine: bool, species: String, lv: int, node: Node3D, body: Node3D, at: Vector3) -> Dictionary:
	var stats := Game.stats(species, lv)
	var f := {"mine": mine, "leader": node == player or node == foe, "species": species, "name": Game.SPECIES[species].name,
		"level": lv, "stats": stats, "hp": float(stats.hp), "node": node, "body": body, "toy": {}, "card": {},
		"at": STAGE + (at * Vector3(-1, 1, 1) if mine else at), "top": 2.25 if node == player else Game.SPECIES[species].get("top", 1.15 if species == "rat" else 0.7)}
	f.merge(Game.battle_state())
	node.global_position = f.at
	node.reset_physics_interpolation()
	if body:
		body.near(0.0)
	if f.leader:
		node.velocity = Vector3.ZERO
	_face(f, PI / 2 if mine else -PI / 2)
	if body:
		body.play("Idle")
	return f


## The other side battles for fun: nobody is sent home. Nobody is fixed up afterwards either.
func _friendly() -> bool:
	return Game.SPECIES[foe.species].get("friendly", false)


func _standing(side: Array) -> Array:
	return side.filter(func(f): return f.hp > 0.0)


## Whom a move aimed at one of them hits: that one, everybody, or also the one standing nearest to it.
func _struck_by(id: String, at: Dictionary) -> Array[Dictionary]:
	var m: Dictionary = Game.MOVES[id]
	var out: Array[Dictionary] = []
	if not m.has("power"):
		return out
	out.assign(_standing([me] + my_toys if at.mine else foes))
	if not m.has("all"):
		out.sort_custom(func(a, b): return a.at.distance_to(at.at) < b.at.distance_to(at.at))      # it is nearest to itself
		out.assign(out.slice(0, 2 if m.has("two") else 1))
	return out


## Which of yours their plan is aimed at.
func _aimed_at() -> Array:
	return _struck_by(plan.move, plan.at)


## Their plan in words.
func _forecast() -> String:
	var who: String = plan.who.name
	var m: Dictionary = Game.MOVES[plan.move]
	if plan.move == "rebuild":
		return "%s is about to put itself back together." % who
	if m.has("guard"):
		return "%s is about to brace itself." % who
	if m.has("rouse"):
		return "%s is about to use %s to rouse its side and rattle yours!" % [who, m.name]
	if m.has("mend"):
		return "%s is about to use %s on %s." % [who, m.name, "itself" if is_same(plan.at, plan.who) else plan.at.name]
	return "%s is about to use %s on %s!" % [who, m.name, "all of you" if m.has("all") else " and ".join(([me] + my_toys).filter(func(f): return f in _aimed_at()).map(func(f): return "you" if f == me else "your " + f.name))]


## Signs over the fighters: [[fighter, text, color], ...]. None = take them all down.
func _show_signs(list: Array = []) -> void:
	for i in signs.size():
		signs[i].visible = i < list.size()
		if signs[i].visible:
			var f: Dictionary = list[i][0]
			signs[i].text = list[i][1]
			signs[i].modulate = list[i][2]
			var over := Vector3(0.12, 1.72, 0) if f.node == player else Vector3(0, f.top + (0.05 if "▼" in signs[i].text else -0.1), 0)      # clear of the cards
			signs[i].global_position = f.at + over


func _show_plan() -> void:
	var m: Dictionary = Game.MOVES[plan.move]
	var list := [[plan.who, ("★ " if m.has("rest") else "") + m.name + "\n▼", Color(1.0, 0.85, 0.4)]]
	if not _aimed_at().is_empty() and not m.has("all"):      # a move for everybody shows on the cards
		for f in _aimed_at():
			list.append([f, "Target", Color(1.0, 0.55, 0.45)])
	_show_signs(list)


## After they were hit: "win" when all are down.
func _foe_check() -> String:
	if foes.all(func(f): return f.hp <= 0.0):
		return "win"
	return ""


func _round() -> String:
	plan = Game.plan_round(foes, [me] + my_toys)
	for f in _aimed_at():
		_fill(f, false)
	var pick := await _choose()
	_menu("off")
	var struck := _aimed_at()
	var them: Dictionary = plan.who
	var reply: String = plan.move
	var their_target: Dictionary = plan.at
	plan = {}
	for f in struck:
		_fill(f, false)
	var running: bool = pick[0] == "run"
	if running and (_friendly() or randf() < _run_chance()):
		message.text = "You got away!"
		await _pause(0.8)
		return "run"
	var mine: Dictionary = me if running else pick[1]
	var target: Dictionary = {} if running else pick[2]
	if running:                               # that was your turn
		_tries += 1
		Sound.play("miss")
		message.text = "You couldn't get away!"
		await _pause(0.9)
		await _use(them, their_target, reply)
	elif pick[0] in Game.CONSUMABLES:           # always comes first
		if Game.CONSUMABLES[pick[0]].has("storm"):
			await _shake(pick[0])
		else:
			await _mend(pick[0], mine)
		await _use(them, their_target, reply)
	elif Game.goes_first(mine, pick[0], them, reply):
		await _use(mine, target, pick[0])
		if them.hp > 0.0:
			await _use(them, their_target, reply)
	else:
		await _use(them, their_target, reply)
		if mine.hp > 0.0 and me.hp > 0.0:
			await _use(mine, target, pick[0])
	if me.hp <= 0.0:
		return "lose"
	if _foe_check() == "win":
		return "win"
	await _smolder()
	if me.hp <= 0.0:
		return "lose"
	if _foe_check() == "win":
		return "win"
	for f in _everyone():
		Game.end_round(f)
		_fill(f, false)
	if _blizzard and not _snowing():
		_blizzard.emitting = false
		_blizzard = null
	for f in my_toys + foes:                  # back on its feet at the end of the round it had to sit out
		if f.has("heap") and f.down == 0 and f.hp > 0.0:
			await _rebuild(f)
	if weapon.has("heal") and me.hp < me.stats.hp:
		var amount := minf(ceilf(me.stats.hp * weapon.heal), me.stats.hp - me.hp)
		_set_hp(me, me.hp + amount)
		_pop("+%d" % amount, me.at + Vector3(0, me.top, 0), Color(0.5, 1.0, 0.6))
		Sound.play("heal")
		message.text = "The candy cane tastes good."
		await _pause(0.7)
	var share: float = Game.keepsake().get("toy_heal", 0.0)
	var mends := func(f: Dictionary) -> float: return f.get("mends", 0.0) + (share if f.mine else 0.0)
	var tired := (my_toys + foes).filter(func(f): return mends.call(f) > 0.0 and f.hp > 0.0 and f.hp < f.stats.hp)
	if tired:
		for f in tired:
			var back := minf(ceilf(f.stats.hp * mends.call(f)), f.stats.hp - f.hp)
			_set_hp(f, f.hp + back)
			_pop("+%d" % ceili(back), f.at + Vector3(0, f.top, 0), Color(0.5, 1.0, 0.6))
		Sound.play("heal")
		message.text = "The music box plays for your toys." if share > 0.0 and tired[0].mine else "%s%s mends itself." % ["Your " if tired[0].mine else "", tired[0].name] if tired.size() == 1 else "%s mend themselves." % ("Your toys" if tired[-1].mine else "The toys")
		await _pause(0.7)
	return ""


## The embers on everyone who smolders do their work.
func _smolder() -> void:
	var hot := _everyone().filter(func(f): return f.burn > 0 and f.hp > 0.0)
	if hot.is_empty():
		return
	message.text = "The embers go on smoldering."
	for f in hot:
		_land(f, {"dmg": Game.smolder(f), "big": false}, Vector3(0, 0, 0.3))
	await _pause(0.8)
	await _worn_out(hot)


## Says which of them are out of action now.
func _worn_out(those: Array) -> void:
	for t in those:
		if t.hp <= 0.0 and not t.leader:
			message.text = "%s%s is worn out!" % ["Your " if t.mine else "", t.name]
			await _pause(0.8)


func _everyone() -> Array:
	return [me] + my_toys + foes


## Walks through the menus. Returns ["run"], [move, who uses it, on whom] or [consumable, who gets it, {}].
func _choose() -> Array:
	var which := "main"
	var who := me
	var move := ""
	while true:
		match which:
			"main": message.text = _forecast()
			"toys": message.text = "Send which toy?"
			"moves": message.text = "What will %s do?" % ("you" if who == me else "your " + who.name)
			"targets": message.text = "Target?"
			"bag": message.text = "Use what?"
			"patients": message.text = "Use %s on whom?" % (Game.MOVES[move].name if Game.MOVES.has(move) else "a " + move)
		if which == "targets":
			var up := _standing(foes)
			_show_signs(range(up.size()).map(func(i): return [up[i], "%d\n▼" % (i + 1), Color(1.0, 0.85, 0.4)]))
		else:
			_show_plan()
		_menu(which, who, move)
		var act: String = await chosen
		if act == "run":
			return [act]
		elif act == "back":
			which = "moves" if which == "targets" else "toys" if which == "moves" and who != me else ("moves" if Game.MOVES.has(move) else "bag") if which == "patients" else "main"
		elif act == "fight":
			who = me
			which = "moves"
		elif act == "toys":
			which = "toys"
		elif act == "bag":
			which = "bag"
		elif which == "bag":
			if Game.CONSUMABLES[act].has("storm"):      # for everybody over there
				return [act, me, {}]
			move = act
			which = "patients"
		elif which == "patients":
			var friend: Dictionary = ([me] + my_toys)[int(act)]
			return [move, who, friend] if Game.MOVES.has(move) else [move, friend, {}]
		elif which == "toys":
			who = my_toys[int(act)]
			which = "moves"
		elif which == "targets":
			return [move, who, _standing(foes)[int(act)]]
		else:
			move = act
			var m: Dictionary = Game.MOVES[move]
			if m.has("mend"):
				which = "patients"
				continue
			if _standing(foes).size() <= (2 if m.has("two") else 1) or m.has("all") or not m.has("power"):      # nothing to pick
				return [move, who, _standing(foes)[0]]
			which = "targets"
	return []


func _use(who: Dictionary, at: Dictionary, id: String) -> void:
	if id == "rebuild":
		await _rebuild(who)
		return
	message.text = "%s%s uses %s!" % ["Your " if who.mine else "", who.name, Game.MOVES[id].name]
	Game.spend(who, id)
	if Game.MOVES[id].has("power"):
		await _strike(who, at, id)
	elif Game.MOVES[id].has("mend"):
		await _nurse(who, at if at.hp > 0.0 else who, id)
	elif Game.MOVES[id].has("rouse"):
		await _rouse(who, id)
	else:
		await _brace(who)


## The little show each one puts on when it makes its move.
func _perform(who: Dictionary, id: String) -> void:
	if who.node == player:
		if id == "crunch":
			player.chomp()
		else:
			player.swing()
		await _pause(0.22)
		return
	var m: Dictionary = Game.MOVES[id]
	who.body.play("Collapse" if m.has("falls") else "Crow" if m.has("rouse") else "Attack")
	if m.has("falls"):
		get_tree().create_timer(0.36).timeout.connect(Sound.play.bind("flee"))
	if Game.SPECIES[who.species].has("shout"):
		_pop(Game.SPECIES[who.species].shout, who.node.global_position + Vector3(0, who.top, 0), Color(1.0, 0.8, 0.9))
	await _pause(m.get("hit_t", Game.SPECIES[who.species].hit_t))


## A pile of blocks tumbles back to its own side, still in pieces.
func _tumble(who: Dictionary) -> void:
	var from: Vector3 = who.node.global_position
	var tw := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	tw.tween_method(func(k: float): who.node.global_position = from.lerp(who.at, k) + Vector3(0, absf(sin(k * PI * 3.0)) * 0.16 * (1.0 - 0.6 * k), 0), 0.0, 1.0, 0.55)
	await tw.finished
	who.node.global_position = who.at
	Sound.play("land")
	_face(who, PI / 2 if who.mine else -PI / 2)


## Back in one piece, after a round of doing nothing else.
func _rebuild(who: Dictionary) -> void:
	message.text = "%s%s puts itself back together." % ["Your " if who.mine else "", who.name]
	who.down = 0
	who.erase("heap")
	who.body.play("Rebuild")
	Sound.play("build")
	_fill(who, false)
	await _pause(1.3)


## One of yours gets something from the bag.
func _mend(n: String, f: Dictionary) -> void:
	var before: float = f.hp
	_set_hp(f, Game.use_up(n, f.hp, f.stats.hp))
	message.text = "You use a %s on %s." % [n, "yourself" if f == me else "your " + f.name]
	if before <= 0.0:                         # wound up again: nothing is left of what was wrong with it
		f.merge({"charged": false, "guard": false, "dizzy": 0.0, "down": 0, "late": 0, "open": 0, "burn": 0, "rouse": 0, "rattle": 0}, true)
		f.body.play("Rebuild" if f.erase("heap") else "Idle")
		_fill(f, false)
		message.text = "Your %s is wound up and back on its feet!" % f.name
	_pop("+%d" % ceili(f.hp - before), f.at + Vector3(0, f.top, 0), Color(0.5, 1.0, 0.6))
	Sound.play("heal")
	await _pause(1.0)


## Is there a blizzard blowing in their faces?
func _snowing() -> bool:
	return foes.any(func(f): return f.snow > 0)


## The Snow Globe: held up high and shaken, until what is inside comes out.
func _shake(n: String) -> void:
	message.text = "You shake the %s as hard as you can!" % n
	var globe: Node3D = room.find_child("DenLoot0", true, false).duplicate()      # the one from the chest it lies in
	room.add_child(globe)
	globe.visible = true
	globe.scale = Vector3.ONE * 1.7
	var up: Vector3 = me.at + Vector3(0.62, 1.2, 0.25)
	globe.global_position = up
	var tw := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	for i in 8:
		tw.tween_property(globe, "global_position", up + Vector3(0, 0.16 * (1 - 2 * (i % 2)), 0), 0.08)
		tw.parallel().tween_property(globe, "rotation:z", 0.3 * (1 - 2 * (i % 2)), 0.08)
	Sound.play("wind")
	await tw.finished
	Game.shake(n, foes)
	var middle: Vector3 = foes.reduce(func(sum, f): return sum + f.at, Vector3.ZERO) / foes.size()
	_blizzard = _flakes(middle)
	message.text = "A blizzard! They can hardly see a thing."
	for f in _standing(foes):
		_pop("Brrr!", f.at + Vector3(0, f.top, 0), Color(0.75, 0.9, 1.0))
		_fill(f, false)
	await _pause(0.4)
	var away := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	away.tween_property(globe, "scale", Vector3.ONE * 0.05, 0.25)
	away.tween_callback(globe.queue_free)
	await _pause(0.9)


## Snow that blows across their half of the battle screen. It is gone with the stage, at the latest.
func _flakes(at: Vector3) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	var flake := SphereMesh.new()
	flake.radius = 0.028
	flake.height = 0.056
	flake.radial_segments = 6
	flake.rings = 3
	var white := StandardMaterial3D.new()
	white.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	white.albedo_color = Color(0.95, 0.97, 1.0)
	flake.material = white
	p.mesh = flake
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.amount = 260
	p.lifetime = 0.9
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(1.6, 1.3, 1.8)
	p.direction = Vector3(1, -0.25, 0.1)
	p.spread = 14.0
	p.initial_velocity_min = 3.2
	p.initial_velocity_max = 5.5
	p.gravity = Vector3(0, -1.5, 0)
	p.scale_amount_min = 0.5
	room.add_child(p)
	p.add_to_group(&"blizzard")
	p.global_position = at + Vector3(-1.6, 1.4, 0)
	return p


## Mends one of its own side, and protects it for the rest of the round.
func _nurse(who: Dictionary, friend: Dictionary, id: String) -> void:
	if not is_same(friend, who):
		_face(who, atan2(friend.at.x - who.at.x, friend.at.z - who.at.z))
	Sound.play("whistle")
	await _perform(who, id)
	await _pause(0.3)
	var back := Game.nurse(friend, id)
	if back > 0.0:
		who.dealt = true                      # counts for the XP
		_set_hp(friend, friend.hp + back)
		_pop("+%d" % ceili(back), friend.at + Vector3(0, friend.top, 0), Color(0.5, 1.0, 0.6))
	else:
		_pop("Protected!", friend.at + Vector3(0, friend.top, 0), Color(0.7, 0.95, 1.0))
	Sound.play("heal")
	_fill(friend, false)
	who.charged = false
	_fill(who, false)
	await _pause(0.8)
	_face(who, PI / 2 if who.mine else -PI / 2)


## A crow that makes its whole side hit harder for a while, and the other side less hard.
func _rouse(who: Dictionary, id: String) -> void:
	Sound.play("crow")
	await _perform(who, id)
	await _pause(0.5)
	var side := _standing([me] + my_toys if who.mine else foes)
	var others := _standing(foes if who.mine else [me] + my_toys)
	Game.rouse(side, others, id)
	who.dealt = true                          # counts for the XP
	who.charged = false
	for f in side:
		_pop("Fired up!", f.at + Vector3(0, f.top, 0), Color(1.0, 0.8, 0.35))
		_fill(f, false)
	for f in others:
		_pop("Rattled!", f.at + Vector3(0, f.top, 0), Color(0.72, 0.8, 1.0))
		_fill(f, false)
	await _pause(0.9)


## Little embers rise from someone for as long as they smolder. Like the snow, they are gone with the battle.
func _glimmer(f: Dictionary) -> void:
	var hot: bool = f.burn > 0 and f.hp > 0.0
	if hot == f.has("glimmer"):
		return
	if not hot:
		f.glimmer.emitting = false
		f.erase("glimmer")
		return
	var p := CPUParticles3D.new()
	var ember := SphereMesh.new()
	ember.radius = 0.016
	ember.height = 0.032
	ember.radial_segments = 6
	ember.rings = 3
	var hue := StandardMaterial3D.new()
	hue.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	hue.albedo_color = Color(1.0, 0.55, 0.15)
	ember.material = hue
	p.mesh = ember
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.amount = 16
	p.lifetime = 1.3
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(0.24, f.top * 0.25, 0.24)
	p.direction = Vector3.UP
	p.spread = 25.0
	p.initial_velocity_min = 0.2
	p.initial_velocity_max = 0.45
	p.gravity = Vector3(0, 0.15, 0)
	p.scale_amount_min = 0.5
	room.add_child(p)
	p.add_to_group(&"blizzard")
	p.global_position = f.at + Vector3(0, f.top * 0.4, 0)
	f.glimmer = p


## Hunkers down for the round.
func _brace(who: Dictionary) -> void:
	var squash := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	squash.tween_property(who.node, "scale", Vector3(1.08, 0.88, 1.08), 0.12)
	squash.tween_property(who.node, "scale", Vector3.ONE, 0.25).set_delay(0.3)
	Game.brace(who)
	Sound.play("brace")
	_pop("Brace!", who.at + Vector3(0, who.top, 0), Color(0.7, 0.95, 1.0))
	_fill(who, false)
	await _pause(1.0)


## A damaging move: step up, swing, land the hit (or hits), step back.
func _strike(who: Dictionary, at: Dictionary, id: String, can_dodge := true) -> void:
	var m: Dictionary = Game.MOVES[id]
	var targets := _struck_by(id, at)
	var goal: Vector3 = targets.reduce(func(sum, f): return sum + f.at, Vector3.ZERO) / targets.size()      # between them, if there are two
	var way: Vector3 = (goal - who.at).normalized()
	if not m.has("all"):                      # those are done from where it stands
		_face(who, atan2(way.x, way.z))
		if m.has("shot"):
			await _pause(0.3)                # takes aim
		else:
			_walk(who, true)
			var tw := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
			tw.tween_property(who.node, "global_position", goal - way * 0.95, 0.24 if m.has("def_too") else 0.42)
			await tw.finished
			_walk(who, false)
	var dazed: Array[Dictionary] = []
	for n in m.get("hits", 1):
		if at.hp <= 0.0:
			break
		await _perform(who, id)
		if m.has("shot"):
			await _shoot(who, at)
		for t in targets:
			var hit := Game.roll_hit(who, t, id, can_dodge)
			if hit.dmg > 0:
				who.dealt = true              # counts for the XP
			_land(t, hit, (t.at - who.at).normalized())
			if hit.dmg > 0 and m.has("dizzy") and t.hp > 0.0:
				t.dizzy = maxf(t.dizzy, m.dizzy)
				t.burn = maxi(t.burn, m.get("burn", 0))
				dazed.append(t)
			t.open = 0
			if hit.dmg > 0 and m.has("slow") and t.hp > 0.0:
				Game.slow(t)
		await _pause(0.4)
	who.charged = false
	who.late = 0
	who.dizzy = 0.0
	if m.has("falls"):
		who.heap = true
		who.down = 2                         # the end of this round counts one off
	_fill(who, false)
	if not dazed.is_empty():
		await _pause(0.4)                    # let the damage number clear first
		Sound.play("dizzy")
		for t in dazed:
			_pop("Sizzle!" if m.has("burn") else "Hugged!" if m.has("hug") else "Dizzy!", t.at + Vector3(0, t.top, 0), Color(1.0, 0.7, 0.35) if m.has("burn") else Color(0.75, 0.7, 1.0))
			_fill(t, false)
	if m.has("slow"):
		await _pause(0.4)
		Sound.play("dizzy")
		for t in targets.filter(func(f): return f.late > 0):
			_pop("Slowed!", t.at + Vector3(0, t.top, 0), Color(0.6, 0.85, 1.0))
			_fill(t, false)
	if m.has("heal"):
		Sound.play("heal")
		for f in (([me] + my_toys) if who.mine else foes).filter(func(f): return f.hp > 0.0 and f.hp < f.stats.hp):
			var amount := minf(ceilf(f.stats.hp * m.heal), f.stats.hp - f.hp)
			_set_hp(f, f.hp + amount)
			_pop("+%d" % ceili(amount), f.node.global_position + Vector3(0, f.top, 0), Color(0.5, 1.0, 0.6))
		await _pause(0.5)
	if m.has("shot"):
		await _pause(0.3)
		_face(who, PI / 2 if who.mine else -PI / 2)
	elif m.has("falls"):
		await _pause(0.35)
		await _tumble(who)
	elif not m.has("all"):
		_walk(who, true)
		var back := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
		back.tween_property(who.node, "global_position", who.at, 0.36)
		await back.finished
		_walk(who, false)
		_face(who, PI / 2 if who.mine else -PI / 2)
	else:
		await _pause(0.3)
	await _worn_out(targets)
	await _pause(0.2)


## Its cork flies at the target; a new one is in the barrel a moment later.
func _shoot(who: Dictionary, at: Dictionary) -> void:
	var cork: Node3D = who.body.find_child(Game.SPECIES[who.species].shot, true, false)
	var home := cork.position
	Sound.play(Game.SPECIES[who.species].get("shot_fx", "cannon"))
	var tw := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	tw.tween_property(cork, "global_position", at.at + Vector3(0, at.top * 0.5, 0), 0.18)
	await tw.finished
	cork.position = home
	cork.hide()
	get_tree().create_timer(0.9).timeout.connect(cork.show)


## Shows one hit (or dodge) on the one it was aimed at.
func _land(at: Dictionary, hit: Dictionary, way: Vector3) -> void:
	var push := way * 0.15
	Sound.play("miss" if hit.dmg == 0 else "big" if hit.big or hit.get("strong", false) else "hit")
	var held: bool = at.get("wind", false) and at.hp > 0.0 and hit.dmg >= at.hp      # it had a second wind left
	if held:
		at.wind = false
	_set_hp(at, 1.0 if held else at.hp - hit.dmg)
	if hit.dmg == 0:
		push = Vector3(0, 0, -0.35)       # hops out of the way
	elif at.node == player:
		player.wobble(way)
	elif not at.has("heap"):                 # it can't fall over twice
		at.body.play("Defeat" if at.hp <= 0.0 else "Hit")
	var above: Vector3 = at.at + Vector3(0, at.top, 0)
	if hit.dmg == 0:
		_pop("Missed!" if hit.has("missed") else "Dodged!", above, Color(0.75, 0.7, 1.0) if hit.has("missed") else Color(0.7, 0.95, 1.0))
	elif hit.big or hit.get("strong", false):
		_pop("%s%s  -%d" % ["Strong! " if hit.get("strong", false) else "", "Big hit!" if hit.big else "", hit.dmg], above, Color(1.0, 0.6, 0.3))
	else:
		_pop("-%d" % hit.dmg, above, Color(1.0, 0.9, 0.45))
	if held:
		_pop("Second wind!", above + Vector3(0, 0.35, 0), Color(0.5, 1.0, 0.6))
	var nudge := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	nudge.tween_property(at.node, "global_position", at.at + push, 0.06 if hit.dmg > 0 else 0.12)
	nudge.tween_property(at.node, "global_position", at.at, 0.25)


func _set_hp(f: Dictionary, to: float) -> void:
	f.hp = clampf(to, 0.0, f.stats.hp)
	if f.node == player:
		Game.hp = f.hp
	elif f.mine:
		f.toy.hp = f.hp
	_fill(f, false)


func _finish(result: String, home: Vector3, home_heading: float, foe_home: Vector3) -> void:
	match result:
		"win":
			var gain := 0
			for f in foes:
				gain += Game.SPECIES[f.species].xp + 2 * f.level
			Sound.finale("win")
			var mine := Game.xp_share(gain, me.has("dealt"))
			message.text = "You won! You got %d XP." % mine
			var before := Game.level
			var ups: Array[String] = []
			for f in my_toys:
				if Game.add_toy_xp(f.toy, Game.xp_share(roundi(gain * Game.keepsake().get("toy_xp", 1.0)), f.has("dealt"))):
					ups.append("Your %s is now level %d!" % [f.name, f.toy.level])
					if Game.milestone_due(f.toy) and f.level / Game.MILESTONE_EVERY < f.toy.level / Game.MILESTONE_EVERY:
						ups.append("A milestone! Pick a bonus for your %s in the Toy Box (T)." % f.name)
			var pay := 0 if foe.species in Game.pals else Game.gold_for(foe.species, foe.level, foes.size() - 1)
			var loot := {"scrap": {}, "sheets": []} if Game.SPECIES[foe.species].type == "owner" else Game.take_loot(foes.map(func(f): return f.species), foes.map(func(f): return f.level))      # toy owners only leave gold
			Game.gold += pay
			Game.add_xp(mine)                # this also saves
			await _pause(1.3)
			if loot.scrap:
				message.text = "They left some scrap: %s." % Game.scrap_text(loot.scrap)
				await _pause(1.5)
			if pay:
				Sound.play("gold")
				message.text = "You earned %d gold!" % pay
				await _pause(1.3)
			for s in loot.sheets:
				Sound.play("item")
				message.text = "You found a level %d blueprint: %s! Build it at the workbench (C)." % [s[1], Game.SPECIES[s[0]].name]
				await _pause(1.9)
			if Game.level > before:
				ups.push_front("Level up! You are now level %d." % Game.level)
			for line in ups:
				Sound.play("level")
				message.text = line
				await _pause(1.3)
		"lose":
			Sound.finale("lose")
			await _pause(0.6)            # let the wobble finish first
			var tw := create_tween()
			tw.tween_property(player.model, "rotation:x", -PI / 2, 0.6).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
			message.text = "Your nutcracker toppled over! " + (Game.SPECIES[foe.species].name + " helps you up." if _friendly() else "Time for a rest...")
			await _pause(2.2)

	await _fade_to(1.0)
	player.model.rotation.x = 0.0
	player.model.rotation.z = 0.0
	for f in my_toys:
		f.node.queue_free()
	my_toys.clear()
	if _friendly():
		Game.hp = maxf(Game.hp, 1.0)      # back on your feet, but no better than that
	elif result == "lose":
		Game.hp = Game.my_stats().hp
		var up_there := ["Village/Hideout", "Village/PassRat"].map(func(n: String) -> Node: return room.get_node(n)).filter(func(n: Node) -> bool: return n.rests_here(home))
		if up_there:
			home = up_there[0].rest()
			home_heading = PI
		else:                                # the last place you came by
			var h := Wild.Map.haven(Game.haven, home)
			home = room.get_node("Doors")._clear_spot(player, Vector3(h.at[0], Wild.Map.climb(h.at[0], h.at[1]) + 0.07, h.at[1]), Vector3(0.9, 0, 0))
			home_heading = deg_to_rad(h.face)
			room.get_node("Inventory").show_toast(h.woke, 4.5)
	if result == "win":
		foe.queue_free()
	else:
		foe.global_position = foe_home
		foe.reset_physics_interpolation()
		foe.model.play("Idle")
		foe.line_up()
		foe.calm = 5.0                   # leaves you alone for a moment
		foe.fierce = false               # and has had its fun
		foe.frozen = false
	Game.save_game()                     # how the toys came out of it
	over.emit(result)
	foe = null
	foes.clear()
	_pause_room(false)
	arena.visible = false
	room.get_node("Village").visible = true
	player.global_position = home
	player.reset_physics_interpolation()
	player.velocity = Vector3.ZERO
	player.heading = home_heading
	layer.visible = false
	room.get_node("CameraRig/Camera3D").current = true
	player.controlled = true
	Game.in_battle = false
	Game.save_game()
	Game.changed.emit()
	await _fade_to(0.0)


# ---------- helpers ----------

func _pause(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _face(f: Dictionary, h: float) -> void:
	if f.leader:
		f.node.heading = h
		f.node.model.rotation.y = h
	else:
		f.node.rotation.y = h


func _walk(f: Dictionary, on: bool) -> void:
	if f.node == player:
		player.puppet_walk = on
	else:
		f.body.play("Walk" if on else "Idle")


## Everyone else steps out of view while you fight, and the room's own keys and cards are off.
func _pause_room(on: bool) -> void:
	if on:
		_hidden.clear()
		for g in [&"nutcrackers", &"minis", &"wild"]:
			for n in get_tree().get_nodes_in_group(g):
				if n != player and n != foe:
					_hidden.append(n)
		_hidden.append_array([room.get_node("XPOrbs"), room.get_node("Menu"), room.get_node("Inventory"), room.get_node("ToyBox"), room.get_node("Workbench"), room.get_node("Quests"), room.get_node("Zeppelin"), room.get_node("Shop"),
				room.get_node("HUD"), room.get_node("Talk"), room.get_node("CameraRig"), room.get_node("ToyTrain")])
	for n in _hidden:
		if not is_instance_valid(n):
			continue
		n.process_mode = Node.PROCESS_MODE_DISABLED if on else Node.PROCESS_MODE_ALWAYS if n.name in [&"Menu", &"Inventory", &"ToyBox", &"Workbench", &"Quests", &"Zeppelin"] else Node.PROCESS_MODE_INHERIT      # (these work while the game is paused)
		if "visible" in n:
			n.visible = not on
	if on:
		room.get_node("Menu").close()
		room.get_node("Inventory").panel.visible = false
		room.get_node("ToyBox").panel.visible = false
		room.get_node("Workbench").panel.visible = false
		room.get_node("Quests").panel.visible = false
		room.get_node("Zeppelin").panel.visible = false
		room.get_node("Shop").panel.visible = false
		room.get_node("Lessons").panel.visible = false
		room.get_node("Talk").card.visible = false
		for b in room.get_node("Talk").bubbles.values():
			b.visible = false
		room.card.visible = false
	else:
		room.get_node("CameraRig").dragging = false
	room.set_process(not on)
	room.set_process_unhandled_input(not on)


func _fade_to(a: float) -> void:
	var tw := create_tween()
	tw.tween_property(fade, "color:a", a, 0.25)
	await tw.finished


func _pop(text: String, at: Vector3, color: Color) -> void:
	var l := _label3d(text, color)
	room.add_child(l)
	l.global_position = at
	var tw := l.create_tween()
	tw.tween_property(l, "position:y", at.y + 0.35, 0.8).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(l, "transparency", 1.0, 0.3).set_delay(0.6)
	tw.tween_callback(l.queue_free)


func _label3d(text: String, color: Color) -> Label3D:
	var l := Label3D.new()
	l.text = text
	l.font_size = 110
	l.outline_size = 30
	l.pixel_size = 0.003
	l.modulate = color
	l.outline_modulate = Color(0.1, 0.2, 0.3)
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	return l


# ---------- screen ----------

func _build_ui() -> void:
	var top := CanvasLayer.new()
	top.layer = 10
	add_child(top)
	fade = ColorRect.new()
	fade.color = Color(0.9, 0.97, 1.0, 0.0)
	fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_child(fade)

	layer = CanvasLayer.new()
	layer.layer = 5
	layer.visible = false
	add_child(layer)
	left = VBoxContainer.new()
	left.position = Vector2(24, 20)
	layer.add_child(left)
	right = VBoxContainer.new()
	right.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	right.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	right.offset_left = -24
	right.offset_right = -24
	right.offset_top = 20
	layer.add_child(right)
	for b: VBoxContainer in [left, right]:
		b.add_theme_constant_override("separation", 8)

	var bottom := Kit.toy_board(Kit.RED)
	bottom.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	bottom.grow_horizontal = Control.GROW_DIRECTION_BOTH
	bottom.grow_vertical = Control.GROW_DIRECTION_BEGIN
	bottom.offset_top = -14
	bottom.offset_bottom = -14
	layer.add_child(bottom)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 8)
	bottom.add_child(col)
	message = Kit.label("", 21)
	message.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	message.custom_minimum_size.x = 740
	col.add_child(message)
	grid = GridContainer.new()
	grid.columns = 4
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	for s in ["h_separation", "v_separation"]:
		grid.add_theme_constant_override(s, 10)
	col.add_child(grid)
	for i in 5:
		var b := Kit.block("", 18)
		b.pressed.connect(choose.bind(i))
		grid.add_child(b)
		buttons.append(b)


## Leaders get a full card; toys a slim one.
func _make_card(f: Dictionary, parent: Control) -> void:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Kit.note(Kit.BLUE if parent == left else Kit.RED, 14 if f.leader else 9))
	var col := VBoxContainer.new()
	p.add_child(col)
	f.card = {"title": Kit.label("", 20 if f.leader else 15), "bar": Kit.bar(), "num": Kit.label("", 16), "tags": Kit.label("", 13)}
	f.card.tags.visible = false
	if f.leader:
		for k in ["title", "bar", "num"]:
			col.add_child(f.card[k])
	else:
		f.card.bar.custom_minimum_size = Vector2(240, 10)
		var row := HBoxContainer.new()
		f.card.title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(f.card.title)
		f.card.num.add_theme_font_size_override("font_size", 14)
		row.add_child(f.card.num)
		col.add_child(row)
		col.add_child(f.card.bar)
	col.add_child(f.card.tags)
	parent.add_child(p)
	_fill(f, true)


func _fill(f: Dictionary, instant: bool) -> void:
	var c: Dictionary = f.card
	c.title.text = "%s   Lv %d   %s" % [f.name, f.level, Game.type_name(f.species)]
	c.num.text = "%s%d / %d" % ["Health  " if f.leader else "", ceili(f.hp), int(f.stats.hp)]
	var tags: Array[String] = []
	if f.guard or f.charged:
		tags.append("Braced" if f.guard else "Next hit +50%")
	if f.dizzy > 0.0:
		tags.append("Dizzy, may miss" if f.dizzy < 1.0 else "Hugged, will miss")
	if f.snow > 0:
		tags.append("Blizzard, may miss")
	if f.late > 0 or f.open > 0:
		tags.append("Slowed")
	if f.rouse > 0:
		tags.append("Fired up, +50%")
	if f.rattle > 0:
		tags.append("Rattled, -50%")
	if f.burn > 0:
		tags.append("Smoldering")
	if f.has("heap"):
		tags.append("In pieces")
	if plan and _aimed_at().any(func(t): return is_same(t, f)):
		tags.append("Targeted")
	c.tags.text = ", ".join(tags)
	c.tags.visible = not tags.is_empty() and f.hp > 0.0
	_glimmer(f)
	c.bar.max_value = f.stats.hp
	c.bar.step = 0.01
	if instant:
		c.bar.value = f.hp
	else:
		create_tween().tween_property(c.bar, "value", f.hp, 0.3)


## "main" = Fight / Toys / Bag / Run, "bag" = things to use up, "patients" = which of yours gets it, "toys" = pick a party member, "moves" = what who can do, "targets" = one of theirs, "off" = nothing to choose now.
func _menu(which: String, who := {}, using := "") -> void:
	_waiting = which != "off"
	grid.visible = _waiting                  # a clear view while the moves play out
	if which == "off":
		_show_signs()
		for b in buttons:
			b.disabled = true
		return
	grid.columns = _standing(foes).size() + 1 if which == "targets" else my_toys.size() + 2 if which == "patients" else Game.battle_goods().size() + 1 if which == "bag" else 4
	for i in buttons.size():
		buttons[i].visible = i < grid.columns
	for b in buttons:
		var slim := Vector2(145 if grid.columns == 5 else 177, 60)
		b.custom_minimum_size = {"bag": Vector2(240, 60), "patients": slim, "moves": Vector2(205, 60), "toys": Vector2(177, 60), "targets": slim, "main": Vector2(177, 44)}[which]
		b.add_theme_font_size_override("font_size", 18 if which == "main" else 16)
	if which == "moves":
		var ids := Game.moves_of(who.species)
		for i in ids.size():
			var m: Dictionary = Game.MOVES[ids[i]]
			var left_to_go := Game.ready_in(who, ids[i])
			var note: String = m.note if left_to_go == 0 else "winding up: %d round%s" % [left_to_go, "" if left_to_go == 1 else "s"]
			_button(i, "%d  %s%s\n%s" % [i + 1, "★ " if m.has("rest") else "", m.name, note], ids[i], left_to_go == 0, Kit.ORANGE if m.has("rest") else Kit.RED)
		_button(3, "4  Back", "back", true)
		return
	if which == "toys":
		for i in 3:
			var has := i < my_toys.size()
			_button(i, "%s  %s\n%s" % [i + 1, my_toys[i].name, "Lv %d  %s" % [my_toys[i].level, _odds(my_toys[i])] if my_toys[i].down == 0 else "in pieces"] if has else "%d  (empty)" % (i + 1), str(i), has and my_toys[i].hp > 0.0 and my_toys[i].down == 0, Game.MATERIALS[Game.SPECIES[my_toys[i].species].type].color if has else Kit.WOOD)
		_button(3, "4  Back", "back", true)
		return
	if which == "targets":
		var up := _standing(foes)
		for i in up.size():
			var bonus := "  +%d%%" % roundi((Game.STRONG - 1.0) * 100.0) if Game.beats(who.species, up[i].species) else ""
			_button(i, "%d  %s\nLv %d  %s" % [i + 1, up[i].name, up[i].level, Game.type_name(up[i].species) + bonus], str(i), true, Game.MATERIALS.get(Game.SPECIES[up[i].species].type, Game.OWNER).color)
		_button(up.size(), "%d  Back" % (up.size() + 1), "back", true)
		return
	if which == "bag":
		var i := 0
		for n: String in Game.battle_goods():
			var got: int = Game.consumables.get(n, 0)
			_button(i, "%d  %s x%d\n%s" % [i + 1, n, got, Game.CONSUMABLES[n].note], n, got > 0 and not (Game.CONSUMABLES[n].has("storm") and _snowing()), Kit.GREEN)
			i += 1
		_button(i, "%d  Back" % (i + 1), "back", true)
		return
	if which == "patients":
		var team := [me] + my_toys
		for i in team.size():
			_button(i, "%d  %s\n%s" % [i + 1, "You" if i == 0 else team[i].name, "%d / %d" % [ceili(team[i].hp), int(team[i].stats.hp)] if team[i].hp > 0.0 else "out of action"], str(i), Game.can_use(using, team[i].hp, team[i].stats.hp, i > 0), Game.MATERIALS.get(Game.SPECIES[team[i].species].type, Game.OWNER).color)
		_button(team.size(), "%d  Back" % (team.size() + 1), "back", true)
		return
	var fit := my_toys.any(func(f): return f.hp > 0.0 and f.down == 0)
	_button(0, "1  Fight", "fight", true, Kit.RED)
	_button(1, "2  Toys" if not my_toys.is_empty() else "2  No toys yet", "toys", fit, Kit.BLUE)
	var full: bool = Game.battle_goods().any(func(n): return Game.consumables.get(n, 0) > 0)
	_button(2, "3  Bag" if full else "3  Bag (empty)", "bag", full, Kit.GREEN)
	_button(3, "4  Run" if _friendly() else "4  Run  %d%%" % mini(roundi(_run_chance() * 100.0), 100), "run", true, Kit.ORANGE)


func _run_chance() -> float:
	return Game.run_chance(_standing([me] + my_toys).filter(func(f): return f.down == 0), _standing(foes), _tries)


## A toy's type, and how it does against those still standing.
func _odds(f: Dictionary) -> String:
	var them := _standing(foes)
	return Game.type_name(f.species) + (", strong here" if them.any(func(t): return Game.beats(f.species, t.species)) else ", weak here" if them.any(func(t): return Game.beats(t.species, f.species)) else "")


func _button(i: int, text: String, action: String, on: bool, color := Kit.WOOD) -> void:
	buttons[i].text = text
	Kit.paint(buttons[i], color)
	buttons[i].disabled = not on
	actions[i] = action


func choose(i: int) -> void:
	if _waiting and not buttons[i].disabled:
		_waiting = false
		var action := actions[i]
		Kit.tap(buttons[i])
		await get_tree().create_timer(0.09, false).timeout      # time to see the block go down
		chosen.emit(action)


func _unhandled_input(event: InputEvent) -> void:
	if _waiting and event is InputEventKey and event.pressed and not event.echo:
		var n := [KEY_1, KEY_2, KEY_3, KEY_4, KEY_5].find(event.physical_keycode)
		var shown := buttons.filter(func(b): return b.visible)      # the numbers follow what is on screen
		if n >= 0 and n < shown.size():
			choose(buttons.find(shown[n]))
			get_viewport().set_input_as_handled()

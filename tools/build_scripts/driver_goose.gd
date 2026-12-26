extends Node
func _ready() -> void:
	for i in 20: await get_tree().physics_frame
	seed(3); call(OS.get_environment("NC_PART"))
func shot(n: String) -> void:
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("res://shots/" + n + ".png")
func wait(n: int) -> void:
	for i in n: await get_tree().physics_frame
func play() -> void:
	var r = get_tree().current_scene; var b = r.get_node("Battle")
	print("wild: ", get_tree().get_nodes_in_group(&"wild").map(func(w): return w.species))
	for w in get_tree().get_nodes_in_group(&"wild"): w.free()
	for s in ["goose", "bear"]: Game.add_toy(s, 3)
	Game.scrap["plastic"] = 4; Game.scrap["glass"] = 1; Game.save_game(); Game.load_game(); print("old plastic moved: ", Game.scrap)
	Game.sheets["goose"] = 1; Game.scrap["tin"] = 1; Game.changed.emit()
	b._spawn("goose"); var w = get_tree().get_nodes_in_group(&"wild")[-1]
	w.global_position = Vector3(0, 0.02, 3.2); w.frozen = true; w.model.rotation.y = 0.6
	var cam := Camera3D.new(); r.add_child(cam); cam.fov = 32; cam.look_at_from_position(Vector3(0.1, 0.75, 4.9), Vector3(0, 0.33, 3.2)); cam.current = true
	await wait(30); await shot("b0"); cam.free()
	r.get_node("Workbench").toggle(); await wait(20); await shot("b1"); r.get_node("Workbench").toggle()
	b.start(w, false)
	while not b._waiting: await get_tree().physics_frame
	b.choose(1); await wait(3); b.choose(0); await wait(5); await shot("b3")
	b.choose(2)
	for i in 14:
		await wait(12); await shot("c%02d" % i)
	while not b._waiting: await get_tree().physics_frame
	print("rest ", b.my_toys[0].rest, " foe ", b.foes[0].hp, " dizzy ", b.foes[0].dizzy)
	b.me.dizzy = 0.5; b._fill(b.me, false); await wait(20); await shot("d0"); b.me.dizzy = 0.0
	b.foes[0].hp = 1.0
	var n := 0
	while Game.in_battle and n < 3000:
		await wait(5); n += 5
		if b._waiting: b.choose(0)
	print("after: battle ", Game.in_battle, " scrap ", Game.scrap, " sheets ", Game.sheets)
	print("build ", Game.build("goose"), " ", Game.toys[-1].species, " ", Game.scrap, " parts ", Game.parts_of("goose"))
	print("DONE play"); get_tree().quit()
func rules() -> void:
	var wins := {}; var N := 300
	for lv in [1, 3, 6]:
		for a in ["goose", "bear", "train", "windup_rat", "fairy", "rat"]:
			for c in ["goose", "bear", "train", "windup_rat", "fairy", "rat"]:
				if a == c: continue
				for k in N:
					var x := duel(a, c, lv)
					wins[a] = wins.get(a, 0.0) + (100.0 / (N * 15) if x else 0.0)
	print("dizzy attacks ", tries, " missed ", misses); print("one-on-one win % ", wins); print("DONE rules"); get_tree().quit()
var tries := 0
var misses := 0
func duel(a: String, c: String, lv: int) -> bool:
	var f := []
	for s in [a, c]:
		var d := {"species": s, "stats": Game.stats(s, lv), "hp": float(Game.stats(s, lv).hp)}; d.merge(Game.battle_state()); f.append(d)
	for r in 60:
		var m := [Game.pick_move(f[0]), Game.pick_move(f[1])]
		var o := [0, 1] if Game.goes_first(f[0], m[0], f[1], m[1]) else [1, 0]
		for i in o:
			if f[i].hp <= 0: continue
			Game.spend(f[i], m[i]); var mv: Dictionary = Game.MOVES[m[i]]
			if not mv.has("power"): Game.brace(f[i]); continue
			for h in mv.get("hits", 1):
				var hit := Game.roll_hit(f[i], f[1 - i], m[i]); f[1 - i].hp -= hit.dmg; tries += int(f[i].dizzy > 0); misses += int(hit.has("missed"))
				if hit.dmg > 0 and mv.has("dizzy"): f[1 - i].dizzy = mv.dizzy
			f[i].dizzy = 0.0
			f[i].charged = false; f[i].hp = minf(f[i].stats.hp, f[i].hp + f[i].stats.hp * mv.get("heal", 0.0))
		if f[0].hp <= 0 or f[1].hp <= 0: break
		for x in f: Game.end_round(x)
	return f[1].hp <= 0

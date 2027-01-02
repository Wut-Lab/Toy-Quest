extends Node
# Run by game_guide.ps1 inside a copy of the game: takes a picture of everything and writes the game's own numbers and words to data.json.
var title = load("res://title.gd")
var r: Node
var box: SubViewport
var cam: Camera3D
var layer_on: Array = []

func _ready() -> void:
	title.seen = true
	DirAccess.make_dir_recursive_absolute("res://out")
	for i in 60: await get_tree().physics_frame
	r = get_tree().current_scene; seed(5)
	data()
	if OS.get_environment("NC_PART") == "things": await things()
	elif OS.get_environment("NC_PART") == "map": await map()
	else: await places()
	print("DONE export"); get_tree().quit()

func wait(n: int) -> void:
	for i in n: await get_tree().physics_frame

func data() -> void:
	var M = load("res://village/village_map.gd").data
	var mats := {}
	for k in Game.MATERIALS: mats[k] = {"name": Game.MATERIALS[k].name, "color": "#" + Game.MATERIALS[k].color.to_html(false)}
	var sp := {}
	for k in Game.SPECIES:
		sp[k] = {}
		for q in Game.SPECIES[k]:
			if q in ["name", "type", "role", "hp", "atk", "def", "spd", "luck", "charm", "special", "up", "rarity", "cost", "drops", "chases", "xp", "gold", "shout"]: sp[k][q] = Game.SPECIES[k][q]
	var pay := [Game.gold_for("rat", 1, 0), Game.gold_for("rat", 2, 0), Game.gold_for("rat", 1, 1)]
	var d := {"species": sp, "milestones": Game.MILESTONES, "moves": Game.MOVES, "weapons": Game.WEAPONS, "keepsakes": Game.KEEPSAKES, "upgrades": Game.UPGRADES, "consumables": Game.CONSUMABLES, "crate": Game.CRATE, "bundle": Game.BUNDLE, "materials": mats, "owner": {"name": Game.OWNER.name, "color": "#" + Game.OWNER.color.to_html(false)}, "beats": Game.BEATS, "team": Game.TEAM,
		"stats": Game.STAT_NAMES, "strong": Game.STRONG, "paths": Game.PATHS, "levels": M.levels, "tickets": Game.TICKETS, "orb": Game.ORB_PRICE, "orbs": M.orbs.size(), "orb_xp": r.get_node("Shop").ORB_XP, "pay": pay, "trade": Game.TRADE, "sheet": Game.SHEET_CHANCE, "second_scrap": Game.SECOND_SCRAP, "party": Game.PARTY_MAX, "npcs": M.npcs, "orders": M.orders}
	var f := FileAccess.open("res://out/data.json", FileAccess.WRITE); f.store_string(JSON.stringify(d, " ", false))

# ---------- one thing at a time, on nothing at all
func things() -> void:
	box = SubViewport.new(); box.own_world_3d = true; box.transparent_bg = true; box.size = Vector2i(1000, 1000); box.msaa_3d = Viewport.MSAA_4X; box.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(box)
	var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color(0.62, 0.68, 0.76); e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color(0.85, 0.9, 1.0); e.environment.ambient_light_energy = 0.5; e.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC; box.add_child(e)
	for l in [[Vector3(-38, 32, 0), 1.25, Color(1, 0.95, 0.86)], [Vector3(-12, -65, 0), 0.4, Color(0.8, 0.88, 1.0)]]:
		var s := DirectionalLight3D.new(); s.rotation_degrees = l[0]; s.light_energy = l[1]; s.light_color = l[2]; s.shadow_enabled = l[1] > 1.0; box.add_child(s)
	cam = Camera3D.new(); cam.fov = 26; box.add_child(cam); cam.current = true
	for k in Game.SPECIES:
		if Game.SPECIES[k].has("scene"):
			var b = load("res://toy_body.gd").new(); b.setup(k); await snap("toy_" + k, b, 0.5)
	for k in [["goldfinch", "nutcracker_goldfinch_game"], ["cardinal", "nutcracker_red_game"], ["bluejay", "nutcracker_blue_game"]]: await snap("player_" + k[0], idle(k[1] + ".glb"), 0.42)
	for k in ["green", "red", "blue", "guide"]: await snap("npc_" + k, idle("nutcracker_mini_%s.glb" % k), 0.42)
	await snap("npc_gregg", idle("gregg.glb"), 0.42); await snap("npc_tin", idle("tin.glb"), 0.42); await snap("npc_brass", idle("brass.glb"), 0.42); await snap("face_peppercorn", idle("peppercorn.glb"), 0.3, 0.0, Rect2i(230, 40, 560, 560))
	await snap("face_minnow", idle("nutcracker_mini_blue.glb"), 0.3, 0.0, Rect2i(230, 40, 560, 560))
	for n in ["thimble", "bodkin", "bertram", "scarf_purple", "scarf_red", "scarf_yellow"]: await snap("npc_" + n, idle(n + ".glb"), 0.42)
	for n in ["old_lady", "old_gentleman"]: await snap("npc_" + n, idle(n + ".glb"), 0.42)
	await snap("npc_goddard", idle("goddard.glb"), 0.52)
	await snap("npc_dill", idle("dill.glb"), 0.42)
	var wheat = load("res://toy_body.gd").new(); wheat.setup("yeti"); wheat.find_child("YetiHead", true, false).add_child(part(load("res://village/home_kit.glb").instantiate(), "wheat_hat")); await snap("npc_wheat", wheat, 0.5)
	var yam = load("res://toy_body.gd").new(); yam.setup("yeti"); yam.find_child("YetiHead", true, false).add_child(part(load("res://village/home_kit.glb").instantiate(), "yam_hat")); await snap("npc_yam", yam, 0.5)
	for n in ["tin", "brass", "viola", "thimble", "dill"]: await snap("face_" + n, idle(n + ".glb"), 0.3, 0.0, Rect2i(230, 40, 560, 560))
	var kit = load("res://village/post_kit.glb").instantiate(); var post := idle("nutcracker_mini_blue.glb"); post.find_child("Head", true, false).add_child(part(kit, "post_letter")); await snap("npc_post", post, 0.42)
	post = idle("nutcracker_mini_blue.glb"); post.find_child("Head", true, false).add_child(part(kit, "post_letter")); await snap("face_post", post, 0.3, 0.0, Rect2i(230, 40, 560, 560))
	await snap("item_letter", part(kit, "rat_letter"), 0.3); await snap("item_postbox", part(kit, "post_box"), 0.45)
	for k in ["sword", "scepter", "candy_cane"]: await snap("item_" + k, load("res://%s.tscn" % k).instantiate(), 0.3, 0.6)
	var all = load("res://keepsakes.glb").instantiate()
	for k in Game.KEEPSAKES: await snap("item_" + k.to_lower().replace(" ", "_"), part(all, k.replace(" ", "")), {"Worn Key": 2.06, "Music Box": PI + 0.4}.get(k, 0.4))
	var skates = load("res://roller_skates.glb").instantiate(); await snap("item_roller_skates", part(skates, "SkateL"), 0.75)
	await snap("item_parcel", part(load("res://village/post_kit.glb").instantiate(), "parcel"), 0.45)
	var glb := GLTFDocument.new(); var glb_state := GLTFState.new(); glb.append_from_file("C:/BlenderAndAI/assets/models/patch_kit.glb", glb_state); await snap("item_patch_kit", glb.generate_scene(glb_state), 0.45)      # (the games only need its picture)
	glb = GLTFDocument.new(); glb_state = GLTFState.new(); glb.append_from_file("C:/BlenderAndAI/assets/models/spare_spring.glb", glb_state); await snap("item_spare_spring", glb.generate_scene(glb_state), 0.45)
	glb = GLTFDocument.new(); glb_state = GLTFState.new(); glb.append_from_file("C:/BlenderAndAI/assets/models/snow_globe.glb", glb_state); await snap("item_snow_globe", glb.generate_scene(glb_state), 0.3)
	var stall := part(load("res://market_inside.glb").instantiate(), "Birdseed"); await snap("item_birdseed", stall, 0.3)
	for k in ["PepperSpray", "MysteryCrate", "BundlePlush", "BundleGlass", "BundleTin", "BundleWood", "BundlePaper"]: await snap("item_" + {"MysteryCrate": "mystery_crate", "PepperSpray": "pepper_spray"}.get(k, k.trim_prefix("Bundle").to_lower() + "_bundle"), part(load("res://market_inside.glb").instantiate(), k), 0.35)
	var orb = load("res://xp_orb.tscn").instantiate(); await snap("item_xp_orb", orb, 0.0)
	# the rat soldiers' hideout (village/hideout.gd)
	await snap("item_mini-zeppelin", load("res://mini_zeppelin.glb").instantiate(), -0.95)
	var page := part(load("res://hutclocks_inside.glb").instantiate(), "HutPage"); page.transform = Transform3D(Basis(Vector3.RIGHT, 1.25), Vector3.ZERO); await snap("item_airship_page", page, 0.25)
	await snap("item_airship_parts", part(load("res://hutboss_inside.glb").instantiate(), "HutParts"), 0.35)
	await snap("face_lieutenant_rind", idle("rat_captain.glb"), 0.3, 0.0, Rect2i(190, 30, 620, 620)); await snap("face_ticker", idle("rat_soldier.glb"), 0.3, 0.0, Rect2i(230, 40, 560, 560))
	# faces for the talks (icons.gd makes the small pictures out of these)
	await snap("face_howard", idle("nutcracker_mini_guide.glb"), 0.3, 0.0, Rect2i(195, 225, 510, 510)); await snap("face_marbles", idle("friend.glb"), 0.3, 0.0, Rect2i(230, 40, 560, 560))

func idle(file: String) -> Node3D:
	var m: Node3D = load("res://" + file).instantiate(); var a: AnimationPlayer = m.find_children("*", "AnimationPlayer", true, false)[0]
	for n in a.get_animation_list():
		if n.contains("Idle"): a.autoplay = n
	return m

func part(kit: Node, n: String) -> Node3D:
	return kit.find_child(n, true, false).duplicate()

func bounds(n: Node3D) -> AABB:
	var all := AABB(); var any := false
	for m in n.find_children("*", "MeshInstance3D", true, false) + ([n] if n is MeshInstance3D else []):
		if m.is_visible_in_tree():
			var b: AABB = m.global_transform * m.get_aabb(); all = all.merge(b) if any else b; any = true
	return all

func snap(file: String, n: Node3D, yaw: float, tilt := 0.0, only := Rect2i()) -> void:
	box.add_child(n); await wait(12)
	if tilt: n.rotation.z = tilt; await wait(2)
	var b := bounds(n); var c := b.get_center(); var far := b.size.length() * 0.5 / sin(deg_to_rad(13)) * 1.25; var img: Image
	for go in 2:                          # once to find it, once to fill the picture with it
		cam.look_at_from_position(c + Vector3(sin(yaw), 0.16, cos(yaw)).normalized() * far, c); cam.near = far * 0.02; cam.far = far * 4.0
		await wait(4); await RenderingServer.frame_post_draw; img = box.get_texture().get_image(); var u := img.get_used_rect(); if u.size.x == 0: print("EMPTY ", file); break
		if go == 0:
			var off := Vector2(u.get_center()) - Vector2(500, 500); var per := 2.0 * far * tan(deg_to_rad(13)) / 1000.0
			c += cam.global_basis.x * off.x * per - cam.global_basis.y * off.y * per; far *= maxf(u.size.x, u.size.y) / 900.0
	if only.size.x: img = img.get_region(only)
	img.resize(480, 480, Image.INTERPOLATE_LANCZOS); img.save_webp("res://out/%s.webp" % file, true, 0.86); print("pic ", file, " ", img.get_used_rect().size); n.queue_free(); await wait(1)

# ---------- places, seen in the game itself
func places() -> void:
	for w in get_tree().get_nodes_in_group(&"wild"): w.calm = 9999.0      # no battle gets into the pictures
	Game.heard.assign([0, 1, 2, 3, 4]); var p = r.get_node("RedPlayer"); var M = load("res://village/village_map.gd").data; var a: Array = M.trail; var b: Array = M.trail2; var e: Array = M.orders.ends[2]
	for l: CanvasLayer in r.find_children("*", "CanvasLayer", true, false):
		if l.visible: l.visible = false; layer_on.append(l)
	var c := Camera3D.new(); c.fov = 55; r.add_child(c); c.current = true; c.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	for k in [["village", Vector3(0, 0.05, 0), Vector3(1.2, 3.4, 11.5), Vector3(0, 1.6, 0)], ["stall", Vector3(0.6, 0.05, 3.6), Vector3(-0.9, 1.75, 7.6), Vector3(2.9, 0.95, 6.1)], ["path", at(a[14]), at(a[20]) + Vector3(0, 1.7, 0), at(a[34]) + Vector3(0, 0.8, 0)],
			["market", Vector3(57.6, 0.05, 74.4), Vector3(61.4, 2.7, 73.6), Vector3(51.0, 3.3, 78.2)], ["clockshop", Vector3(56.0, 0.05, 88.0), Vector3(61.6, 2.5, 89.6), Vector3(50.8, 5.2, 85.0)], ["clockroom", Vector3(1639.0, 0.05, 1.0), Vector3(1642.2, 2.4, 3.6), Vector3(1638.6, 1.2, -1.6)],
			["brass", Vector3(185.6, 9.05, 52.6), Vector3(182.6, 11.6, 56.4), Vector3(187.6, 10.1, 47.0)], ["passroad", Vector3(202.6, 5.35, 82.0), Vector3(198.0, 7.7, 85.6), Vector3(208.6, 5.6, 74.5)], ["hideout", Vector3(236.4, 11.55, 73.4), Vector3(232.6, 13.9, 71.2), Vector3(243.0, 13.1, 73.6)], ["northfork", Vector3(229.9, 11.6, 37.4), Vector3(231.0, 14.3, 42.0), Vector3(226.8, 12.9, 28.5)], ["yetiden", Vector3(238.6, 12.45, 20.2), Vector3(234.4, 14.9, 26.0), Vector3(242.0, 12.9, 12.0)], ["mendshop", Vector3(126.1, 0.05, 3.9), Vector3(128.4, 2.3, 2.7), Vector3(124.6, 2.5, 7.4)], ["farm", Vector3(127.2, 0.05, 3.2), Vector3(129.6, 3.0, 6.6), Vector3(125.6, 1.0, -0.8)], ["oldhome", Vector3(3920.2, 0.05, 1.5), Vector3(3920.0, 2.5, 3.0), Vector3(3920.3, 1.1, -1.8)], ["quiethome", Vector3(4040.1, 0.05, 0.6), Vector3(4041.0, 2.5, 2.8), Vector3(4039.4, 1.0, -1.6)], ["northpath", Vector3(130.4, 0.05, -44.0), Vector3(133.6, 2.4, -38.5), Vector3(130.6, 1.5, -50.0)], ["dillhome", Vector3(3799.7, 0.05, 1.0), Vector3(3802.9, 2.5, 2.3), Vector3(3799.0, 0.9, -1.2)], ["nightshop", Vector3(3559.2, 0.05, 1.5), Vector3(3557.4, 2.5, 2.6), Vector3(3561.2, 1.1, -1.4)], ["lanternwood", Vector3(115.6, 0.05, -11.0), Vector3(113.0, 2.2, -3.0), Vector3(116.5, 1.4, -16.0)], ["northgate", Vector3(150.2, 0.35, 4.0), Vector3(160.2, 3.3, 5.0), Vector3(141.0, 1.7, 3.6)], ["hutroom", Vector3(3438.6, 0.05, 2.2), Vector3(3443.4, 2.4, 2.9), Vector3(3439.9, 0.9, -1.9)], ["passledge", Vector3(177.9, 9.05, 63.9), Vector3(181.6, 11.6, 63.9), Vector3(168.0, 7.4, 64.8)], ["westroad", Vector3(31.5, 0.05, 67.1), Vector3(37.4, 2.7, 62.5), Vector3(26, 1.9, 70.38)], ["forest", Vector3(1760.0, 0.05, 8.4), Vector3(1760.4, 2.3, 12.6), Vector3(1760.2, 0.8, 4.0)], ["greatclock", Vector3(1768.6, 0.05, 9.9), Vector3(1766.9, 1.9, 9.7), Vector3(1772.3, 1.75, 8.5)], ["ledge", Vector3(11.2, 3.45, 67.4), Vector3(9.5, 6.4, 56.5), Vector3(12.4, 3.6, 69.0)], ["yard", Vector3(45.2, 0.05, 82.8), Vector3(46.8, 5.4, 91.6), Vector3(43.4, 0.6, 79)], ["park", Vector3(68.2, 0.05, 92.5), Vector3(68.2, 4.4, 99.6), Vector3(68.2, 1.1, 90)], ["lawn", Vector3(79.2, 0.05, 108), Vector3(81.7, 3.2, 116.5), Vector3(73.2, 1.8, 106)], ["station", Vector3(78, 0.05, 2), Vector3(73.8, 3.0, 5.6), Vector3(87, 1.3, -1.6)], ["waiting", Vector3(319.2, 0.05, 0.9), Vector3(321.4, 2.5, 6.2), Vector3(319.7, 1.35, -1.5)], ["home", Vector3(439.7, 0.05, 0.6), Vector3(441.7, 2.5, 5.9), Vector3(439.75, 1.3, -1.5)], ["pip", Vector3(559.8, 0.05, 1.0), Vector3(561.8, 2.5, 6.4), Vector3(559.6, 1.3, -1.5)], ["maple", Vector3(679.6, 0.05, 1.2), Vector3(681.7, 2.5, 6.0), Vector3(679.6, 1.3, -1.5)], ["figgy", Vector3(799.6, 0.05, 0.8), Vector3(801.7, 2.5, 5.8), Vector3(799.8, 1.3, -1.5)], ["square", Vector3(77.4, 0.05, 66.5), Vector3(78.4, 7, 56), Vector3(75.4, 8.5, 77)], ["bridge", Vector3(87.5, 0.05, 69.3), Vector3(82.5, 3.4, 69.0), Vector3(104, 5.6, 69.3)], ["clocktower", Vector3(73.6, 0.05, 71.0), Vector3(70.3, 2.6, 66.8), Vector3(71.9, 2.7, 74)], ["postoffice", Vector3(1039.6, 0.05, 1.5), Vector3(1041.7, 2.5, 6.4), Vector3(1039.8, 1.3, -1.5)], ["hall", Vector3(1159.6, 0.05, 1.2), Vector3(1161.7, 2.5, 6.2), Vector3(1159.6, 1.3, -1.5)], ["library", Vector3(1278.8, 0.05, 1.2), Vector3(1281.5, 2.5, 6.0), Vector3(1279.6, 1.3, -1.5)], ["lookout", Vector3(1399.6, 0.05, 1.0), Vector3(1401.7, 2.5, 5.8), Vector3(1399.7, 1.3, -1.5)], ["ours", Vector3(-15.9, 0.05, -1.6), Vector3(-12.6, 2.5, 1.7), Vector3(-17.2, 2.9, -6.0)], ["bench", Vector3(-9.9, 0.05, -5.2), Vector3(-6.6, 1.7, -2.5), Vector3(-8.4, 1.1, -6.9)], ["shop", Vector3(1519.6, 0.05, 1.3), Vector3(1521.7, 2.5, 6.2), Vector3(1519.8, 1.3, -1.5)], ["pass", Vector3(146.5, 0.05, 69.3), Vector3(138.0, 2.6, 69.9), Vector3(155, 7.0, 69.3)], ["post", Vector3(90.6, 0.5, 5.8), Vector3(91.2, 1.75, 4.7), Vector3(91.75, 1.1, 1.8)],
			["howard", Vector3(-17.0, 0.05, 2.0), Vector3(-12.9, 2.3, -1.6), Vector3(-17.4, 2.5, 6.0)], ["howardroom", Vector3(2960.6, 0.05, 0.5), Vector3(2962.2, 2.5, 4.0), Vector3(2959.2, 1.2, -1.6)], ["garden", Vector3(-23.2, 0.05, 1.2), Vector3(-20.6, 2.7, 1.9), Vector3(-26.8, 1.3, -0.2)],
			["pond", Vector3(-1.5, 0.05, -32.9), Vector3(4.6, 3.6, -29.0), Vector3(-3.4, 0.4, -40.0)], ["southroad", Vector3(0.2, 0.05, 25.4), Vector3(2.0, 2.7, 21.6), Vector3(-1.6, 1.3, 31.0)], ["repair2", Vector3(-4.6, 0.05, 33.4), Vector3(-1.6, 2.6, 29.0), Vector3(-7.2, 2.6, 36.5)],
			["repair", Vector3(66.6, 0.05, 98.6), Vector3(64.9, 2.5, 95.4), Vector3(68.7, 3.1, 104.0)], ["repairroom", Vector3(2721.0, 0.05, 0.6), Vector3(2723.3, 2.6, 2.8), Vector3(2719.3, 0.9, -0.9)], ["marketroom", Vector3(1880.9, 0.05, 1.4), Vector3(1882.6, 2.5, 3.1), Vector3(1878.6, 1.1, -1.4)], ["clocktowerroom", Vector3(1998.6, 0.05, 0.9), Vector3(2001.6, 2.6, 3.3), Vector3(1999.4, 1.7, -2.0)], ["clockloft", Vector3(2238.7, 0.05, 1.0), Vector3(2242.4, 2.3, 2.6), Vector3(2238.8, 2.0, -1.4)], ["nine1", Vector3(2360.6, 0.05, 1.2), Vector3(2362.6, 2.3, 2.3), Vector3(2358.4, 0.9, -1.4)], ["nine2", Vector3(2479.4, 0.05, 1.5), Vector3(2478, 2.3, 2.4), Vector3(2481.3, 0.8, -0.9)], ["nine3", Vector3(2600.4, 0.05, 0.6), Vector3(2597.8, 2.4, 2.2), Vector3(2601.2, 1.0, -1.6)], ["hickory", Vector3(2118.6, 0.05, 0.6), Vector3(2122.6, 2.5, 3.1), Vector3(2119.4, 0.9, -1.2)],
			["path2", at(b[12]), at(b[16]) + Vector3(0, 1.7, 0), at(b[32]) + Vector3(0, 0.8, 0)], ["trees", Vector3(e[0] - 3, 0.05, e[1] - 6), Vector3(e[0] + 0.4, 1.7, e[1] - 5.2), Vector3(e[0], 1.2, e[1] + 1)]]:
		p.global_position = k[1]; p.reset_physics_interpolation(); c.look_at_from_position(k[2], k[3]); await wait(45); await shoot(k[0])
	for s in ["bear", "dove", "train"]: Game.add_toy(s, 3)
	Game.level = 3; Game.hp = Game.my_stats().hp; p.global_position = Vector3(40, 0.05, 0)
	for l in layer_on: l.visible = true
	await wait(20); var foe = get_tree().get_nodes_in_group(&"wild").filter(func(w): return w.species == "fairy" or w.species == "windup_rat" and w.path == 0)[0]; var B = r.get_node("Battle"); B.start(foe, false)
	while not B._waiting: await wait(1)
	await wait(20); await shoot("battle")

func at(q: Array) -> Vector3:
	return Vector3(q[0], 0.05, q[1])

func shoot(file: String) -> void:
	await RenderingServer.frame_post_draw; var img := get_viewport().get_texture().get_image(); img.resize(1000, 563, Image.INTERPOLATE_LANCZOS); img.save_webp("res://out/place_%s.webp" % file, true, 0.8); print("place ", file)

# ---------- the world from straight above, for the Mini-Zeppelin's map (zeppelin.gd): icons/world_map.webp shows what "view" in the map data says
func map() -> void:
	var v: Array = load("res://village/village_map.gd").data.hideout.fly.view
	for l: CanvasLayer in r.find_children("*", "CanvasLayer", true, false): l.visible = false
	for g: GeometryInstance3D in r.find_children("*", "GeometryInstance3D", true, false): g.visibility_range_end = 0.0; g.visibility_range_begin = 0.0; g.lod_bias = 8.0
	for w: WorldEnvironment in r.find_children("*", "WorldEnvironment", true, false): w.environment.fog_enabled = false; w.environment.volumetric_fog_enabled = false; w.environment.glow_enabled = false; w.environment.background_mode = Environment.BG_COLOR; w.environment.background_color = Color(0.255, 0.270, 0.125)
	for s: DirectionalLight3D in r.find_children("*", "DirectionalLight3D", true, false): s.directional_shadow_max_distance = 320.0
	r.get_node("CameraRig").process_mode = Node.PROCESS_MODE_DISABLED
	box = SubViewport.new(); box.size = Vector2i(2700, 1800); box.msaa_3d = Viewport.MSAA_4X; box.positional_shadow_atlas_size = 2048; box.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(box); box.world_3d = r.get_world_3d()
	cam = Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = v[3] - v[2]; cam.near = 1.0; cam.far = 260.0; box.add_child(cam); cam.global_position = Vector3((v[0] + v[1]) / 2.0, 150, (v[2] + v[3]) / 2.0); cam.rotation.x = -PI / 2; cam.current = true
	await wait(60); await RenderingServer.frame_post_draw; var img := box.get_texture().get_image(); img.convert(Image.FORMAT_RGB8); img.resize(1260, 840, Image.INTERPOLATE_LANCZOS)
	for y in img.get_height():            # like an old print: a little of its colour gone, warm, and darker towards the edges
		for x in img.get_width():
			var q := img.get_pixel(x, y); var gray := q.get_luminance(); var e := minf(minf(x, img.get_width() - x), minf(y, img.get_height() - y)) / 90.0
			var k := lerpf(0.62, 1.0, clampf(e, 0.0, 1.0)); img.set_pixel(x, y, q.lerp(Color(gray * 1.10 + 0.05, gray * 1.0 + 0.03, gray * 0.78), 0.38) * Color(k, k, k))
	img.save_webp("res://out/world_map.webp", true, 0.82); print("map")

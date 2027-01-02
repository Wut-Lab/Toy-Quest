extends CanvasLayer
## The bag. Everything in it, in use or not, belongs to you (the save file), whichever nutcracker you play as: they are only costumes.
## On the left stands the one you're controlling, with your health, weapon and keepsake.
## On the right are the sections (SECTIONS). "I" (or Bag in the menu) opens and closes it; Esc also closes it.
## An equipped weapon is in the hand of the nutcracker you're controlling, in place of the birdhouse, and moves along when you switch.
## Consumables are used up: you pick one, then who gets it.
## Blueprints and materials are only shown here; the Workbench builds and trades with them.

const Kit := preload("res://ui_kit.gd")
const Hideout := preload("res://village/hideout.gd")
const INK := Color(0.04, 0.15, 0.2)
const LINE := Color(0.31, 0.84, 1.0)

var items: Array[Dictionary] = []     # the weapons you own: {name, scene}; Game.weapon is the one in use
var player: Node3D                    # the nutcracker you're controlling
var panel: PanelContainer
var list: VBoxContainer
var tabs: HBoxContainer
var who_is: VBoxContainer             # his name, health and what he has on
var portrait: SubViewport             # draws only him, and only while the bag is open
var _eye: Camera3D
var _lamp: SpotLight3D
const SECTIONS := ["Weapons", "Keepsakes", "Upgrades", "Consumables", "Blueprints", "Materials"]
var tab := 0                          # which of them is open
var using := ""                       # the consumable you are picking somebody for
var toast: Label
var _toast_tween: Tween


func _ready() -> void:
	layer = 3
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_TOP_WIDE)   # near the top, so he stays in view
	center.offset_top = 16
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	panel = Kit.toy_board(Kit.BLUE)
	panel.custom_minimum_size.x = 800
	panel.visible = false
	center.add_child(panel)

	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 14)
	panel.add_child(col)
	var head := HBoxContainer.new()
	col.add_child(head)
	var title := _label("Bag", 26)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	var close := _button("Close", 16)
	close.pressed.connect(toggle)
	head.add_child(close)
	var cols := HBoxContainer.new()
	cols.add_theme_constant_override("separation", 20)
	col.add_child(cols)
	var left := VBoxContainer.new()
	left.custom_minimum_size.x = 190
	left.add_theme_constant_override("separation", 10)
	left.add_child(_make_portrait())
	who_is = VBoxContainer.new()
	who_is.add_theme_constant_override("separation", 4)
	left.add_child(who_is)
	cols.add_child(left)
	var right := VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_theme_constant_override("separation", 14)
	cols.add_child(right)
	tabs = HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 4)
	right.add_child(tabs)
	var scroll := ScrollContainer.new()   # always the same height, so the window stays put when you change sections
	scroll.custom_minimum_size.y = 330
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	right.add_child(scroll)
	list = VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 8)
	scroll.add_child(list)

	toast = _label("", 20)
	toast.add_theme_stylebox_override("normal", Kit.note())
	toast.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 40)
	toast.grow_horizontal = Control.GROW_DIRECTION_BOTH
	toast.grow_vertical = Control.GROW_DIRECTION_BEGIN
	toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	toast.modulate.a = 0.0
	add_child(toast)

	get_parent().switched.connect(_on_switched)
	Game.changed.connect(_refresh)
	_restore()
	_refresh()


func _on_switched(p: Node3D) -> void:
	player = p
	_refresh()


func toggle() -> void:
	panel.visible = not panel.visible
	using = ""
	if panel.visible:
		get_node("../Menu").close()
		get_node("../ToyBox").panel.visible = false
		get_node("../Workbench").panel.visible = false
		get_node("../Shop").panel.visible = false
		get_node("../Lessons").panel.visible = false
		_refresh()


## Put back what was in the bag when the game was last saved.
func _restore() -> void:
	for saved: String in Game.bag:
		for p in get_tree().get_nodes_in_group(&"pickups"):
			if p.item_name == saved and not p.is_queued_for_deletion():
				items.append({"name": p.item_name, "scene": p.item_scene})
				p.queue_free()


func _save() -> void:
	Game.bag = items.map(func(i: Dictionary) -> String: return i.name)
	Game.save_game()


func add_item(item_name: String, scene: PackedScene) -> bool:
	items.append({"name": item_name, "scene": scene})
	_refresh()
	_save()
	show_toast("%s added to your bag" % item_name)
	return true


func show_toast(text: String, time := 2.0) -> void:
	toast.text = text
	toast.modulate.a = 1.0
	if _toast_tween:
		_toast_tween.kill()
	_toast_tween = create_tween()
	_toast_tween.tween_interval(time)
	_toast_tween.tween_property(toast, "modulate:a", 0.0, 0.4)


## Take a weapon in hand, or put it away if it is there already.
func use_item(item: Dictionary) -> void:
	Game.weapon = "" if Game.weapon == item.name else item.name
	_refresh()
	_save()


## The weapon in use is in the hand of the nutcracker you play as; the others hold their birdhouses.
func _arm() -> void:
	var mine: PackedScene = null
	for item in items:
		if item.name == Game.weapon:
			mine = item.scene
	for who in get_tree().get_nodes_in_group(&"nutcrackers"):
		var now: String = who.held.scene_file_path if who.held else ""
		var want: String = mine.resource_path if mine and who == player else ""
		if now != want:
			if want:
				who.equip(mine)
			else:
				who.unequip()


const ME := 1 << 9                    ## the render layer only the shown nutcracker is on

func _make_portrait() -> Control:
	var frame := PanelContainer.new()
	var back := _box(Color(0.62, 0.76, 0.84), 12, 3)
	back.border_color = Kit.RULE
	back.set_border_width_all(3)
	frame.add_theme_stylebox_override("panel", back)
	var view := SubViewportContainer.new()
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(view)
	portrait = SubViewport.new()
	portrait.size = Vector2i(180, 230)
	portrait.transparent_bg = true
	portrait.msaa_3d = Viewport.MSAA_4X
	portrait.render_target_update_mode = SubViewport.UPDATE_DISABLED
	view.add_child(portrait)
	_eye = Camera3D.new()
	_eye.cull_mask = ME
	_eye.fov = 25.5
	_eye.far = 12.0
	_eye.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	var air: Environment = get_node("../WorldEnvironment").environment.duplicate()      # the same light and shine as outside, a bit brighter
	air.background_mode = Environment.BG_CLEAR_COLOR
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color(0.9, 0.93, 1.0)
	air.ambient_light_energy = 0.55
	air.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	air.fog_enabled = false
	air.glow_enabled = false
	_eye.environment = air
	portrait.add_child(_eye)
	_lamp = SpotLight3D.new()             # shines on him from the front, only while the bag is open
	_lamp.light_cull_mask = ME
	_lamp.light_energy = 5.0
	_lamp.light_color = Color(1.0, 0.95, 0.86)
	_lamp.spot_range = 9.0
	_lamp.spot_angle = 28.0
	_lamp.position = Vector3(1.4, 1.3, 0)
	_lamp.rotation = Vector3(-0.2, 0.27, 0)
	_lamp.visible = false
	_eye.add_child(_lamp)
	return frame


var _open := 0.0                      # how long the bag has been open

## Follows him while the bag is open. Starts at his front, then goes slowly round him, so what is on his back shows too.
func _process(delta: float) -> void:
	var on := panel.visible and visible and player != null
	portrait.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
	_lamp.visible = on
	_open = _open + delta if on else 0.0
	if on:
		var at := player.get_global_transform_interpolated().origin
		var a: float = player.shown_heading() + 0.3 + maxf(0.0, _open - 1.5) * 0.55
		_eye.look_at_from_position(at + Vector3(sin(a) * 5.0, 1.45, cos(a) * 5.0), at + Vector3(0, 1.0, 0))


## Puts him, and whatever he holds, on the layer the portrait sees; the other two off it.
func _mark() -> void:
	for who in get_tree().get_nodes_in_group(&"nutcrackers"):
		for m: VisualInstance3D in who.find_children("*", "VisualInstance3D", true, false):
			m.layers = m.layers | ME if who == player else m.layers & ~ME


func _refresh() -> void:
	_arm()
	for who in get_tree().get_nodes_in_group(&"nutcrackers"):
		who.show_keepsake()               # before _mark, so the portrait sees it
	_mark()
	if not panel.visible:
		return
	for box in [list, tabs, who_is]:
		for c in box.get_children():
			box.remove_child(c)
			c.queue_free()
	if player:
		var most: float = Game.my_stats().hp
		who_is.add_child(_label(player.display_name, 20))
		who_is.add_child(_label("Lv %d      Health %d / %d" % [Game.level, ceili(Game.hp), most], 15))
		who_is.add_child(Kit.toy_bar(Game.hp, most))
		var s: Dictionary = Game.my_stats()
		who_is.add_child(_label("Attack %d    Defense %d\nSpeed %d    Luck %d\nCharm %d" % [roundi(s.atk), roundi(s.def), roundi(s.spd), roundi(s.luck), roundi(s.charm)], 15))
		who_is.add_child(_label("Weapon:  %s" % (Game.weapon if Game.weapon else "None"), 16))
		who_is.add_child(_label("Keepsake:  %s" % (Game.worn if Game.worn else "None"), 16))
		if Game.mail:
			who_is.add_child(_label("Letter for:  %s" % Game.mail, 16))
		if Game.seed_left > 0.0:
			who_is.add_child(_label("Birdseed:  %d min left" % ceili(Game.seed_left / 60.0), 16))
		if Game.spray_left > 0.0:
			who_is.add_child(_label("Pepper Spray:  %d min left" % ceili(Game.spray_left / 60.0), 16))
	for i in SECTIONS.size():
		var b := _button(SECTIONS[i], 14)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		Kit.paint(b, Kit.BLUE, i == tab)
		b.pressed.connect(func() -> void: tab = i; using = ""; _refresh())
		tabs.add_child(b)
	match tab:
		0:
			for item in items:
				_row(item.name, Game.WEAPONS[item.name].note, "Unequip" if item.name == Game.weapon else "Equip", use_item.bind(item))
		1:
			for n in Game.keepsakes:
				_row(n, Game.KEEPSAKES[n].note, "Take off" if n == Game.worn else "Wear", Game.wear.bind(n))
		2:
			for n in Game.upgrades:
				_strip(n, Game.UPGRADES[n].note, Kit.item(n)).add_child(_label("Always on", 15))
		3:
			_consumables()
		4:
			var plan: Dictionary = Hideout.Map.data.hideout
			for i: int in Hideout.pages():
				_strip(plan.pages[i], plan.pagenote[i], "airship_page")
			for s in Game.SPECIES:
				if Game.sheets_of(s) > 0:
					_blueprint(s)
		5:
			if Hideout.has_parts():
				_strip(Hideout.Map.data.hideout.partsname, Hideout.Map.data.hideout.partsnote, "airship_parts")
			for m in Game.MATERIALS:
				_material(m)
	if list.get_child_count() == 0:
		var none := _label(["No weapons yet. The market stall in the village sells them.", "No keepsakes yet. The keepsake shop in Minute City sells them.",
				"No upgrades yet. You earn them at big moments in the story.", "Nothing to use yet. The market stall in the village sells Patch Kits, and treasure chests hold things too.", "No blueprints yet. Beat a wild toy to get its blueprint."][tab], 17)
		none.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		list.add_child(none)
	elif tab >= 4:
		list.add_child(_label("Build toys at the Workbench (C)." if tab == 4 else "Trade and build at the Workbench (C).", 15))
	panel.reset_size()


## A line on a slightly darker strip: a picture if there is one, a name with a note under it, and room at the right.
func _strip(title: String, note: String, pic := "") -> HBoxContainer:
	var strip := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.35, 0.22, 0.08, 0.09)
	sb.set_corner_radius_all(10)
	sb.set_content_margin_all(8)
	sb.content_margin_left = 12
	strip.add_theme_stylebox_override("panel", sb)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	strip.add_child(row)
	if pic:
		row.add_child(Kit.picture(pic, 52))
	var text := VBoxContainer.new()
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	text.alignment = BoxContainer.ALIGNMENT_CENTER
	text.add_theme_constant_override("separation", 0)
	text.add_child(_label(title, 18))
	if note:
		text.add_child(_label(note, 15))
	row.add_child(text)
	list.add_child(strip)
	return row


func _row(title: String, note: String, action: String, what: Callable, more := "") -> void:
	var b := _button(action, 17)
	b.custom_minimum_size.x = 104
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.pressed.connect(what)
	_strip(title + more, note, Kit.item(title)).add_child(b)


## What you can use up; once you have picked one, your nutcrackers and the toys in your party.
func _consumables() -> void:
	if Game.consumables.get(using, 0) == 0:
		using = ""
	if using == "":
		for n: String in Game.CONSUMABLES:
			if Game.consumables.get(n, 0) > 0 and Game.CONSUMABLES[n].has("storm"):
				_strip(n + "   x%d" % Game.consumables[n], Game.CONSUMABLES[n].note, Kit.item(n)).add_child(_label("In battle", 15))
			elif Game.consumables.get(n, 0) > 0:
				_row(n, Game.CONSUMABLES[n].note, "Use", (_scatter if Game.for_the_road(n) else _pick).bind(n), "   x%d" % Game.consumables[n])
		return
	var head := HBoxContainer.new()
	var ask := _label("Use a %s on whom?   (you have %d)" % [using, Game.consumables[using]], 17)
	ask.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(ask)
	var back := _button("Back", 15)
	back.pressed.connect(_pick.bind(""))
	head.add_child(back)
	list.add_child(head)
	_patient("You", player.display_name.to_lower().replace(" ", ""), Game.hp, Game.my_stats().hp, {})
	for t in Game.party_toys():
		_patient(Game.SPECIES[t.species].name, t.species, t.hp, Game.toy_stats(t).hp, t)


func _scatter(n: String) -> void:
	Sound.play("item")
	Game.scatter(n)
	if Game.CONSUMABLES[n].has("spray"):
		show_toast("Achoo! For %d minutes, wild toys walk away from you." % ceili(Game.spray_left / 60.0), 5.0)
		return
	var here: bool = get_node("../Battle").refill()
	show_toast(("You scatter the birdseed. For %d minutes, Uncommon and Rare toys are more likely on every road" + (", and one more toy comes to this one!" if here else "!")) % ceili(Game.seed_left / 60.0), 5.0)


func _pick(n: String) -> void:
	using = n
	_refresh()


func _patient(title: String, pic: String, health: float, most: float, t: Dictionary) -> void:
	var b := _button("Use", 17)
	b.custom_minimum_size.x = 104
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.disabled = not Game.can_use(using, health, most, not t.is_empty())
	b.pressed.connect(_mend.bind(t))
	_strip(title, "Health  %d / %d" % [ceili(health), roundi(most)] if health >= 1.0 else "Out of action", pic).add_child(b)


## t = the toy that gets it, or nothing for the nutcrackers.
func _mend(t: Dictionary) -> void:
	if t:
		t.hp = Game.use_up(using, t.hp, Game.toy_stats(t).hp)
	else:
		Game.hp = Game.use_up(using, Game.hp, Game.my_stats().hp)
	Sound.play("heal")
	Game.save_game()
	Game.changed.emit()                   # this also shows the bag anew


func _blueprint(s: String) -> void:
	var cost: Dictionary = Game.SPECIES[s].cost
	var needs: Array = cost.keys().map(func(m): return "%s %d/%d" % [Game.MATERIALS[m].name, Game.scrap[m], cost[m]])
	var row := _strip("%s   Lv %s" % [Game.SPECIES[s].name, ", ".join(Game.sheets[s])], "Needs  " + "   ".join(needs), s)
	var ready := Game.can_build(s)
	var l := _label("Ready to build" if ready else "Need more", 15)
	l.add_theme_color_override("font_color", Kit.GREEN if ready else Color(INK, 0.6))
	row.add_child(l)


func _material(m: String) -> void:
	var row := _strip(Game.MATERIALS[m].name, "")
	var dot := Panel.new()                # a chip in the material's colour
	dot.custom_minimum_size = Vector2(26, 26)
	dot.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var sb := StyleBoxFlat.new()
	sb.bg_color = Game.MATERIALS[m].color
	sb.border_color = Game.MATERIALS[m].color.darkened(0.35)
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(6)
	dot.add_theme_stylebox_override("panel", sb)
	row.add_child(dot)
	row.move_child(dot, 0)
	row.add_child(_label(str(Game.scrap[m]), 22))


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode == KEY_I or (event.physical_keycode == KEY_ESCAPE and panel.visible):
			toggle()
			get_viewport().set_input_as_handled()
		elif panel.visible and event.physical_keycode in [KEY_TAB, KEY_Q]:      # the game is paused, but the next nutcracker can still step up
			get_parent().next()
			get_viewport().set_input_as_handled()


func _label(text: String, size: int) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", INK)
	return l


func _button(text: String, size: int) -> Button:
	return Kit.block(text, size, Kit.BLUE)


func _box(color: Color, radius: int, margin: int) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = color
	sb.border_color = LINE
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(radius)
	sb.set_content_margin_all(margin)
	return sb

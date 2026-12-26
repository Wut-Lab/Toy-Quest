extends CanvasLayer
## The bag, shared by the three nutcrackers. At the top stands the one you're controlling; two slots beside him show the weapon he holds and the keepsake
## he wears; clicking one lists everything you own that fits it.
## "I" (or Bag in the menu) opens and closes it; Esc also closes it. The game keeps running.
## Each weapon has an Equip / Unequip button. Equipping puts the item in the hand of the
## nutcracker you're controlling, in place of the birdhouse; unequipping brings the birdhouse back.
## Keepsakes (see game_state.gd) are worn by all three together, as they share their level and health.

const INK := Color(0.04, 0.15, 0.2)
const LINE := Color(0.31, 0.84, 1.0)

var items: Array[Dictionary] = []     # {name, scene, holder}: holder = the nutcracker using it, or null
var player: Node3D                    # the nutcracker you're controlling
var panel: PanelContainer
var list: VBoxContainer
var slots: VBoxContainer
var portrait: SubViewport             # draws only him, and only while the bag is open
var _eye: Camera3D
var _lamp: SpotLight3D
var tab := 0                          # 0 = weapons, 1 = keepsakes
var toast: Label
var _toast_tween: Tween


func _ready() -> void:
	layer = 3
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_TOP_WIDE)   # near the top, so he stays in view
	center.offset_top = 16
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	panel = PanelContainer.new()
	panel.custom_minimum_size.x = 520
	panel.add_theme_stylebox_override("panel", _box(Color(0.96, 0.98, 0.99, 0.93), 16, 18))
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
	var gear := HBoxContainer.new()
	gear.add_theme_constant_override("separation", 12)
	gear.add_child(_make_portrait())
	slots = VBoxContainer.new()
	slots.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	slots.add_theme_constant_override("separation", 10)
	gear.add_child(slots)
	col.add_child(gear)
	col.add_child(HSeparator.new())
	list = VBoxContainer.new()
	list.add_theme_constant_override("separation", 10)
	col.add_child(list)

	toast = _label("", 20)
	toast.add_theme_stylebox_override("normal", _box(Color(0.96, 0.99, 1.0, 0.92), 10, 10))
	toast.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 40)
	toast.grow_horizontal = Control.GROW_DIRECTION_BOTH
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
	if panel.visible:
		get_node("../Menu").close()
		get_node("../ToyBox").panel.visible = false
		get_node("../Workbench").panel.visible = false
		get_node("../Shop").panel.visible = false
		get_node("../Lessons").panel.visible = false


## Put back what was in the bag (and in whose hand) when the game was last saved.
func _restore() -> void:
	for saved in Game.bag:
		for p in get_tree().get_nodes_in_group(&"pickups"):
			if p.item_name == saved.name and not p.is_queued_for_deletion():
				var item := {"name": p.item_name, "scene": p.item_scene, "holder": null}
				var who := get_parent().get_node_or_null(NodePath(str(saved.holder))) if saved.holder else null
				if who:
					item.holder = who
					who.equip(p.item_scene)
				items.append(item)
				p.queue_free()


func _save() -> void:
	Game.bag = items.map(func(i): return {"name": i.name, "holder": String(i.holder.name) if i.holder else ""})
	Game.save_game()


func add_item(item_name: String, scene: PackedScene) -> bool:
	items.append({"name": item_name, "scene": scene, "holder": null})
	_refresh()
	_save()
	show_toast("%s added to your bag" % item_name)
	return true


func show_toast(text: String) -> void:
	toast.text = text
	toast.modulate.a = 1.0
	if _toast_tween:
		_toast_tween.kill()
	_toast_tween = create_tween()
	_toast_tween.tween_interval(2.0)
	_toast_tween.tween_property(toast, "modulate:a", 0.0, 0.4)


func use_item(item: Dictionary) -> void:
	if item.holder == player:             # already in his hand: put it away
		player.unequip()
		item.holder = null
	else:
		if item.holder:                   # another nutcracker has it: take it from him
			item.holder.unequip()
		for other in items:               # one hand, one item
			if other.holder == player:
				other.holder = null
		item.holder = player
		player.equip(item.scene)
	_refresh()
	_save()


const ME := 1 << 9                    ## the render layer only the shown nutcracker is on

func _make_portrait() -> Control:
	var frame := PanelContainer.new()
	frame.add_theme_stylebox_override("panel", _box(Color(0.62, 0.76, 0.84), 12, 2))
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
	for who in get_tree().get_nodes_in_group(&"nutcrackers"):
		who.show_keepsake()               # before _mark, so the portrait sees it
	_mark()
	for box in [list, slots]:
		for c in box.get_children():
			box.remove_child(c)
			c.queue_free()
	var held := ""
	for item in items:
		if item.holder and item.holder == player:
			held = item.name
	for i in 2:
		var on: String = [held, Game.worn][i]
		var b := _button("%s\n%s" % [["Weapon", "Keepsake"][i], on if on else "None"], 18)
		b.size_flags_vertical = Control.SIZE_EXPAND_FILL
		if i == tab:
			for state in ["normal", "hover"]:
				b.add_theme_stylebox_override(state, b.get_theme_stylebox("pressed"))
		b.pressed.connect(func() -> void: tab = i; _refresh())
		slots.add_child(b)
	if tab == 0:
		if items.is_empty():
			list.add_child(_label("No weapons yet. The market stall in the village sells them.", 18))
		for item in items:
			var note: String = Game.WEAPONS[item.name].note
			if item.holder and item.holder != player:
				note += "  - %s has it" % item.holder.display_name
			_row(item.name, note, "Unequip" if item.holder and item.holder == player else "Equip", use_item.bind(item))
	else:
		if Game.keepsakes.is_empty():
			list.add_child(_label("No keepsakes yet. The shop at the station sells them.", 18))
		for n in Game.keepsakes:
			_row(n, Game.KEEPSAKES[n].note, "Take off" if n == Game.worn else "Wear", Game.wear.bind(n))
	panel.reset_size()


func _row(title: String, note: String, action: String, what: Callable) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	var l := _label("%s  (%s)" % [title, note], 18)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(l)
	var b := _button(action, 18)
	b.custom_minimum_size.x = 110
	b.pressed.connect(what)
	row.add_child(b)
	list.add_child(row)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode == KEY_I or (event.physical_keycode == KEY_ESCAPE and panel.visible):
			toggle()
			get_viewport().set_input_as_handled()


func _label(text: String, size: int) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", INK)
	return l


func _button(text: String, size: int) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", size)
	for c in ["font_color", "font_hover_color", "font_pressed_color"]:
		b.add_theme_color_override(c, INK)
	b.add_theme_stylebox_override("normal", _box(Color(0.96, 0.99, 1.0, 0.9), 10, 10))
	b.add_theme_stylebox_override("hover", _box(Color(0.82, 0.96, 1.0, 0.95), 10, 10))
	b.add_theme_stylebox_override("pressed", _box(Color(0.75, 0.94, 1.0), 10, 10))
	return b


func _box(color: Color, radius: int, margin: int) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = color
	sb.border_color = LINE
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(radius)
	sb.set_content_margin_all(margin)
	return sb

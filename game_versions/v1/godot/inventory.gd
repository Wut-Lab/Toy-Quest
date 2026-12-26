extends CanvasLayer
## Simple inventory list, shared by the three nutcrackers.
## "I" (or the Bag button) opens and closes it; Esc also closes it. The game keeps running.
## Each item has an Equip / Unequip button. Equipping puts the item in the hand of the
## nutcracker you're controlling, in place of the birdhouse; unequipping brings the birdhouse back.

const INK := Color(0.04, 0.15, 0.2)
const LINE := Color(0.31, 0.84, 1.0)

var items: Array[Dictionary] = []     # {name, scene, holder}: holder = the nutcracker using it, or null
var player: Node3D                    # the nutcracker you're controlling
var panel: PanelContainer
var list: VBoxContainer
var toast: Label
var _toast_tween: Tween


func _ready() -> void:
	layer = 3
	var bag := _button("Bag   I", 20)
	bag.position = Vector2(24, 16)
	bag.pressed.connect(toggle)
	add_child(bag)

	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_TOP_WIDE)   # near the top, so he stays in view
	center.offset_top = 16
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	panel = PanelContainer.new()
	panel.custom_minimum_size.x = 420
	panel.add_theme_stylebox_override("panel", _box(Color(0.96, 0.98, 0.99, 0.93), 16, 18))
	panel.visible = false
	center.add_child(panel)

	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 14)
	panel.add_child(col)
	var head := HBoxContainer.new()
	col.add_child(head)
	var title := _label("Inventory", 26)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	var close := _button("Close", 16)
	close.pressed.connect(toggle)
	head.add_child(close)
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
	_refresh()


func _on_switched(p: Node3D) -> void:
	player = p
	_refresh()


func toggle() -> void:
	panel.visible = not panel.visible


func add_item(item_name: String, scene: PackedScene) -> bool:
	items.append({"name": item_name, "scene": scene, "holder": null})
	_refresh()
	toast.text = "%s added to your bag" % item_name
	toast.modulate.a = 1.0
	if _toast_tween:
		_toast_tween.kill()
	_toast_tween = create_tween()
	_toast_tween.tween_interval(2.0)
	_toast_tween.tween_property(toast, "modulate:a", 0.0, 0.4)
	return true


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


func _refresh() -> void:
	for c in list.get_children():
		list.remove_child(c)
		c.queue_free()
	if items.is_empty():
		list.add_child(_label("Your bag is empty.", 18))
	for item in items:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 12)
		var text: String = item.name
		if item.holder and item.holder != player:
			text += "  (%s has it)" % item.holder.display_name
		var l := _label(text, 20)
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(l)
		var b := _button("Unequip" if item.holder and item.holder == player else "Equip", 18)
		b.custom_minimum_size.x = 110
		b.pressed.connect(use_item.bind(item))
		row.add_child(b)
		list.add_child(row)
	panel.reset_size()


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

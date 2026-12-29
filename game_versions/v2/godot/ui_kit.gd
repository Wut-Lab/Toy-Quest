extends RefCounted
## Shared look of the menus, windows and battles: painted boards and wooden letter blocks.

const INK := Color(0.04, 0.15, 0.2)


static func box(color: Color, radius := 12, margin := 12) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = color
	sb.border_color = GOLD
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(radius)
	sb.set_content_margin_all(margin)
	return sb


static func label(text: String, size: int) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", INK)
	return l


static func bold() -> Font:
	var f := FontVariation.new()
	f.base_font = ThemeDB.fallback_font
	f.variation_embolden = 1.0
	return f


static func bar() -> ProgressBar:
	var p := toy_bar(0, 1)
	p.custom_minimum_size = Vector2(240, 16)
	return p


## A block of wood: a soft shadow, a dark lower edge to stand on, painted edges and a face with grain.
class Wood extends StyleBox:
	const EDGE := 4.0
	const GRAIN_PIC := preload("res://icons/grain.webp")
	var grain := 1.0
	var down := 0                     # how far it is pressed in
	var at := Vector2.ZERO            # which piece of the grain it shows, so that no two look the same
	var _shade := StyleBoxFlat.new()
	var _low := StyleBoxFlat.new()
	var _top := StyleBoxFlat.new()

	func _init(face := Color.WHITE, edge := Color.BLACK) -> void:
		for sb: StyleBoxFlat in [_shade, _low, _top]:
			sb.set_corner_radius_all(9)
		_shade.draw_center = false
		_shade.shadow_color = Color(0.1, 0.05, 0.02, 0.4)
		_shade.shadow_size = 6
		_low.bg_color = edge.darkened(0.45)
		_top.bg_color = face
		_top.border_color = edge
		_top.set_border_width_all(int(EDGE))

	func _draw(item: RID, rect: Rect2) -> void:
		_shade.draw(item, Rect2(rect.position + Vector2(0, 6 - down), rect.size))
		_low.draw(item, Rect2(rect.position + Vector2(0, 4), rect.size))
		var top := Rect2(rect.position + Vector2(0, down), rect.size)
		_top.draw(item, top)
		var face := top.grow(-EDGE - 1.0)
		if face.size.x <= 0.0 or face.size.y <= 0.0:
			return
		var pic := GRAIN_PIC.get_size()
		var part := face.size.min(pic)
		RenderingServer.canvas_item_add_texture_rect_region(item, face, GRAIN_PIC.get_rid(), Rect2(at.min(pic - part), part), Color(1, 1, 1, grain))
		RenderingServer.canvas_item_add_rect(item, Rect2(face.position + Vector2(3, -1), Vector2(face.size.x - 6, 1.5)), Color(1, 1, 1, 0.45 * grain))


# ------------------------------------------------ the painted-toy look: boards in the colours of the station signs, buttons like wooden letter blocks
const IVORY := Color("fff5dc")
const BOARD := Color("f6e8c9")
const GOLD := Color("eeb43a")
const RED := Color("b9261f")
const GREEN := Color("23703a")
const BLUE := Color("2358b0")
const WOOD := Color("9a5f2c")
const ORANGE := Color("b56a0c")
const FACE := Color("f5dfb4")           ## the bare wood of a letter block
const GRAIN := Color("3a2413")          ## what is written on it
const RULE := Color("d9c69c")


## A painted board with a thick frame and a gold pin in each corner.
static func toy_board(frame := RED) -> PanelContainer:
	var p := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = BOARD
	sb.border_color = frame
	sb.set_border_width_all(9)
	sb.set_corner_radius_all(18)
	sb.set_content_margin_all(20)
	sb.shadow_color = Color(0.1, 0.05, 0.02, 0.35)
	sb.shadow_size = 6
	sb.shadow_offset = Vector2(0, 4)
	p.add_theme_stylebox_override("panel", sb)
	p.draw.connect(func() -> void:
		for c in [Vector2(10, 10), Vector2(p.size.x - 10, 10), Vector2(10, p.size.y - 10), p.size - Vector2(10, 10)]:
			p.draw_circle(c, 5.5, GOLD.darkened(0.35), true, -1.0, true)
			p.draw_circle(c - Vector2(0, 1), 4.5, GOLD, true, -1.0, true))
	return p


## A line across a board.
static func rule() -> ColorRect:
	var r := ColorRect.new()
	r.color = RULE
	r.custom_minimum_size.y = 3
	return r


## A wooden letter block to press, with edges in "color".
static func block(text: String, size: int, color := BLUE) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(func() -> void: Sound.play("click"))
	b.add_theme_font_size_override("font_size", size)
	b.button_down.connect(func() -> void: _squash(b, 0.94, 0.05))
	b.button_up.connect(func() -> void: _squash(b, 1.0, 0.25))
	paint(b, color)
	return b


## A press: the block shrinks a little, then springs back.
static func _squash(b: Button, to: float, time: float) -> void:
	if not b.is_inside_tree():
		return
	if b.has_meta(&"squash"):
		b.get_meta(&"squash").kill()
	b.pivot_offset = b.size * 0.5
	var tw := b.create_tween().set_trans(Tween.TRANS_BACK if to == 1.0 else Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(b, "scale", Vector2(to, to), time)
	b.set_meta(&"squash", tw)


## The same for a block that is chosen with a key.
static func tap(b: Button) -> void:
	b.scale = Vector2(0.92, 0.92)
	_squash(b, 1.0, 0.25)


## What people say, and short messages: a small board without pins.
static func note(edge := WOOD, margin := 10) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = BOARD
	sb.border_color = edge
	sb.set_border_width_all(4)
	sb.set_corner_radius_all(12)
	sb.set_content_margin_all(margin)
	sb.shadow_color = Color(0.1, 0.05, 0.02, 0.35)
	sb.shadow_size = 5
	sb.shadow_offset = Vector2(0, 3)
	return sb


## A block with a picture. "key" = the shortcut shown on a small cap at the right.
static func toy_button(text: String, icon: String, color: Color, key := "", size := 20) -> Button:
	var b := block(text, size, color)
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.add_theme_constant_override("h_separation", 10)
	b.add_theme_constant_override("icon_max_width", size + 6)
	if icon != "":
		b.icon = load("res://icons/%s.svg" % icon)
	if key != "":
		var cap := Label.new()
		cap.text = key
		cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		cap.add_theme_font_size_override("font_size", size - 5)
		cap.add_theme_color_override("font_color", IVORY)
		var sb := StyleBoxFlat.new()
		sb.bg_color = color
		sb.set_corner_radius_all(6)
		sb.content_margin_left = 8
		sb.content_margin_right = 8
		cap.add_theme_stylebox_override("normal", sb)
		b.add_child(cap)
		cap.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT, Control.PRESET_MODE_MINSIZE, 12)
		cap.grow_horizontal = Control.GROW_DIRECTION_BEGIN
		cap.grow_vertical = Control.GROW_DIRECTION_BOTH
	return b


## The edges of a block. It stands on a dark lower edge; pressed, it sinks onto it. "on" = the one that is chosen: painted all over.
static func paint(b: Button, color: Color, on := false) -> void:
	for state in ["normal", "hover", "pressed", "disabled"]:
		var edge := color.lerp(RULE, 0.55) if state == "disabled" else color
		var sb := Wood.new(color if on else FACE.lerp(BOARD, 0.6) if state == "disabled" else FACE.lightened(0.45) if state == "hover" else FACE, edge)
		sb.grain = 0.35 if state == "disabled" else 0.75 if on else 0.5
		sb.down = 3 if state == "pressed" else 0
		sb.at = Vector2(hash(b.text) % 200, hash(b.text) / 200 % 90)
		sb.content_margin_left = 13
		sb.content_margin_right = 13
		sb.content_margin_top = 8 + sb.down
		sb.content_margin_bottom = 8 - sb.down
		b.add_theme_stylebox_override(state, sb)
	var ink := (GRAIN if color.get_luminance() > 0.4 else IVORY) if on else GRAIN
	for c in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(c, ink)
	b.add_theme_color_override("font_disabled_color", Color(GRAIN, 0.5))
	for c in ["icon_normal_color", "icon_hover_color", "icon_pressed_color", "icon_focus_color", "icon_hover_pressed_color"]:
		b.add_theme_color_override(c, ink if on else color)


## A small picture of a toy or a nutcracker (icons/pic_*.webp).
static func picture(of: String, size: float) -> TextureRect:
	var t := TextureRect.new()
	t.texture = load("res://icons/pic_%s.webp" % of)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(size, size)
	return t


## The same for things in a shop or bag, by the name they go by.
static func item(n: String) -> String:
	return n.to_lower().replace(" ", "_")


## A light-blue frame for a picture.
static func framed(what: Control, margin := 6) -> PanelContainer:
	var p := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.62, 0.76, 0.84)
	sb.border_color = RULE
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(12)
	sb.set_content_margin_all(margin)
	p.add_theme_stylebox_override("panel", sb)
	p.add_child(what)
	return p


## A health bar for the painted boards.
static func toy_bar(value: float, most: float) -> ProgressBar:
	var p := ProgressBar.new()
	p.show_percentage = false
	p.custom_minimum_size = Vector2(120, 12)
	p.max_value = most
	p.value = value
	for part in [["background", RULE], ["fill", Color("2f9a4c")]]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = part[1]
		sb.set_corner_radius_all(6)
		p.add_theme_stylebox_override(part[0], sb)
	return p

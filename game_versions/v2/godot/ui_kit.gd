extends RefCounted
## Shared look for the battle screen and the Toy Box (matches the inventory panel).

const INK := Color(0.04, 0.15, 0.2)
const LINE := Color(0.31, 0.84, 1.0)


static func box(color: Color, radius := 12, margin := 12) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = color
	sb.border_color = LINE
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(radius)
	sb.set_content_margin_all(margin)
	return sb


static func panel() -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", box(Color(0.96, 0.98, 0.99, 0.93), 14, 14))
	return p


static func label(text: String, size: int) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", INK)
	return l


static func button(text: String, size: int) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(func() -> void: Sound.play("click"))
	b.add_theme_font_size_override("font_size", size)
	for c in ["font_color", "font_hover_color", "font_pressed_color"]:
		b.add_theme_color_override(c, INK)
	b.add_theme_color_override("font_disabled_color", Color(INK, 0.4))
	b.add_theme_stylebox_override("normal", box(Color(0.96, 0.99, 1.0, 0.92), 10, 10))
	b.add_theme_stylebox_override("hover", box(Color(0.82, 0.96, 1.0, 0.95), 10, 10))
	b.add_theme_stylebox_override("pressed", box(Color(0.75, 0.94, 1.0), 10, 10))
	b.add_theme_stylebox_override("disabled", box(Color(0.86, 0.9, 0.92, 0.8), 10, 10))
	return b


static func bar() -> ProgressBar:
	var p := ProgressBar.new()
	p.show_percentage = false
	p.custom_minimum_size = Vector2(240, 16)
	var back := box(Color(0.8, 0.86, 0.89), 8, 0)
	var fill := box(Color(0.25, 0.78, 0.42), 8, 0)
	fill.set_border_width_all(0)
	p.add_theme_stylebox_override("background", back)
	p.add_theme_stylebox_override("fill", fill)
	return p

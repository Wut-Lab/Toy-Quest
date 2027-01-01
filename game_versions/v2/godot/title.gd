extends CanvasLayer
## The title screen and the main menu (Play, New Game, Options, Credits, Quit; Play and New Game show the three save files), drawn over the empty village.
## It opens when the game starts and from "Main menu" in the game's own menu, which also opens the Options page over the paused game. The credits come from credits.json (credits.py).

const Kit := preload("res://ui_kit.gd")
const TITLE := "Title"                ## placeholder
const CONTROLS := [["W A S D", "Walk and turn"], ["Shift", "Run"], ["Space", "Jump"], ["E", "Bonk, talk, open, sit"], ["F", "Switch to a nutcracker beside you"],
		["Tab", "Next nutcracker"], ["M", "Menu"], ["J", "Quests"], ["Z", "Mini-Zeppelin, once you have it"], ["Mouse", "Drag to look, wheel to zoom"], ["1 2 3 4", "Choose in battles"]]

static var seen := false              # already past it: starting over goes straight back into the game
static var again := false             # back from the game: straight to the main menu

var page := ""                        # start, menu, files, sure, options, credits ("" = playing)
var over := false                     # only the Options page is up, over the paused game
var _cam: Camera3D
var _root: Control
var _pages := {}
var _hidden: Array = []
var _t := 0.0
var _notices: RichTextLabel
var _files: VBoxContainer             # the insides of two pages that are filled when they open
var _sure: VBoxContainer
var _anew := false                    # picking a file for a new game


func _ready() -> void:
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	if not seen:
		_open.call_deferred()


func _open() -> void:
	var room := get_parent()
	_build()
	for l: CanvasLayer in room.find_children("*", "CanvasLayer", true, false):
		if l != self and l.visible:
			l.visible = false
			_hidden.append(l)
	_player().controlled = false
	_cam = Camera3D.new()
	_cam.fov = 50
	_cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(_cam)
	_cam.current = true
	_process(0.0)
	Sound.menu = true
	visible = true
	go("menu" if again else "start")


func _player() -> Node3D:
	return get_parent().get_node(get_parent().players[get_parent().active])


## Is the title screen up, with its view of the village?
func up() -> bool:
	return _cam != null


## A slow drift over the crossing, with nobody about.
func _process(delta: float) -> void:
	if _cam == null:
		return
	_t += delta
	var x := sin(_t * 0.16) * 1.1
	_people(false)
	_cam.look_at_from_position(Vector3(-9.0, 3.2 + 0.12 * sin(_t * 0.11), 0.6 + x * 0.5), Vector3(4.0, 1.9, -0.8 + x * 0.2))


func _people(on: bool) -> void:
	for g in [&"nutcrackers", &"minis"]:
		for m: Node3D in get_tree().get_nodes_in_group(g):
			m.visible = on


## Options, from the game's own menu. Back leads back to that menu.
func options_only() -> void:
	over = true
	_build()
	visible = true
	go("options")


func go(to: String) -> void:
	if over and to != "options":
		over = false
		page = ""
		visible = false
		_root.queue_free()
		return
	page = to
	for p in _pages:
		_pages[p].visible = p == to
	var first: Control = _pages[to].find_child("First", true, false)
	if first:
		first.grab_focus()


func play() -> void:
	seen = true
	get_parent().resume()
	page = ""
	Sound.menu = false
	for l in _hidden:
		if is_instance_valid(l):
			l.visible = true
	_hidden.clear()
	_player().controlled = true
	_people(true)
	get_node("../CameraRig/Camera3D").current = true
	_cam.queue_free()
	_cam = null
	var out := create_tween()
	out.tween_property(_root, "modulate:a", 0.0, 0.35)
	out.tween_callback(func() -> void:
		visible = false
		_root.queue_free())


## Nothing gets through to the game underneath. This node comes last in the room, so it hears of every key first.
func _unhandled_input(event: InputEvent) -> void:
	if page == "":
		return
	get_viewport().set_input_as_handled()
	if page == "start":
		if (event is InputEventKey and event.pressed and not event.echo) or (event is InputEventJoypadButton and event.pressed):
			_begin()
	elif event is InputEventKey and event.pressed and event.physical_keycode == KEY_ESCAPE:
		go({"menu": "start", "sure": "files"}.get(page, "menu"))


func _begin() -> void:
	Sound.play("click")
	go("menu")


# ---------- the pages ----------

func _build() -> void:
	_pages.clear()
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_STOP
	_root.gui_input.connect(func(e: InputEvent) -> void:
		if page == "start" and e is InputEventMouseButton and e.pressed:
			_begin())
	add_child(_root)
	var shade := TextureRect.new()        # darker on the left, so the words are easy to read
	var g := GradientTexture2D.new()
	g.gradient = Gradient.new()
	g.gradient.colors = PackedColorArray([Color(0.03, 0.07, 0.12, 0.8), Color(0.03, 0.07, 0.12, 0.0)])
	g.fill_to = Vector2(0.75, 0)
	shade.texture = g
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(shade)

	var start := _column("start")
	var tip := _light("Press any key", 26)
	start.add_child(tip)
	var blink := tip.create_tween().set_loops()
	blink.tween_property(tip, "modulate:a", 0.35, 0.9)
	blink.tween_property(tip, "modulate:a", 1.0, 0.9)

	var menu := _column("menu")
	for e in [["Play", _choose.bind(false), Kit.GREEN], ["New Game", _choose.bind(true), Kit.BLUE], ["Options", go.bind("options"), Kit.ORANGE], ["Credits", go.bind("credits"), Kit.RED], ["Quit", get_tree().quit, Kit.WOOD]]:
		var b := _button(e[0], e[1], e[2])
		b.custom_minimum_size = Vector2(260, 58)
		if e[0] == "Play":
			b.name = "First"
		menu.add_child(b)

	_files = _sheet("files", "", 0.14)
	_sure = _sheet("sure", "New Game", 0.24)
	_options(_sheet("options", "Options"))
	_credits(_sheet("credits", "Credits"))


## The big title with something under it.
func _column(p: String) -> VBoxContainer:
	var box := VBoxContainer.new()
	box.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE)
	box.offset_left = 90
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_theme_constant_override("separation", 14)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(box)
	_pages[p] = box
	var t := _light(TITLE, 110)
	t.add_theme_constant_override("outline_size", 22)
	box.add_child(t)
	return box


## A panel with a header, a scrolling body and a way back. Returns the body.
func _sheet(p: String, head: String, gap := 0.07) -> VBoxContainer:
	var panel := Kit.toy_board(Kit.ORANGE)
	panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	panel.anchor_left = 0.14
	panel.anchor_right = 0.86
	panel.anchor_top = gap
	panel.anchor_bottom = 1.0 - gap
	_root.add_child(panel)
	_pages[p] = panel
	var all := VBoxContainer.new()
	all.add_theme_constant_override("separation", 12)
	panel.add_child(all)
	var top := HBoxContainer.new()
	all.add_child(top)
	var h := Kit.label(head, 34)
	h.name = "Head"
	h.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(h)
	var back := _button("Back", go.bind("menu"))
	back.name = "First"
	back.custom_minimum_size = Vector2(120, 46)
	top.add_child(back)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	all.add_child(scroll)
	var body := VBoxContainer.new()
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", 10)
	scroll.add_child(body)
	return body


# ---------- the three save files ----------

func _choose(anew: bool) -> void:
	_anew = anew
	if range(Game.FILES).all(func(n: int) -> bool: return Game.file_info(n).is_empty()):
		_start(0, true)                   # nothing saved yet, so there is nothing to choose
		return
	_pages.files.find_child("Head", true, false).text = "New Game: pick a file" if anew else "Pick a file"
	_empty(_files)
	for n in Game.FILES:
		var info: Dictionary = Game.file_info(n)
		var b := _button("File %d\n%s" % [n + 1, info.get("text", "Empty")], _pick.bind(n), Kit.GREEN)
		b.add_theme_font_size_override("font_size", 20)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.size_flags_horizontal = Control.SIZE_FILL
		b.custom_minimum_size.y = 108
		b.disabled = not anew and not info.get("ok", true)
		_files.add_child(b)
	go("files")
	_files.get_child(Game.file).grab_focus()


func _pick(n: int) -> void:
	var info: Dictionary = Game.file_info(n)
	if not _anew or info.is_empty():
		_start(n, info.is_empty())
		return
	_empty(_sure)
	_sure.add_child(Kit.label("Erase File %d and start over?" % (n + 1), 28))
	_sure.add_child(Kit.label(info.text, 20))
	_sure.add_child(Kit.label("Are you sure? This save will be deleted for good.", 20))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 16)
	_sure.add_child(row)
	var keep := _button("Keep it", go.bind("files"))
	var erase := _button("Erase and start", _start.bind(n, true), Kit.RED)
	for b in [keep, erase]:
		b.custom_minimum_size = Vector2(220, 56)
		row.add_child(b)
	go("sure")
	keep.grab_focus()


func _start(n: int, anew: bool) -> void:
	if not anew and n == Game.file:       # the village was built from this one already
		play()
		return
	seen = true
	page = ""
	Sound.menu = false
	if anew:
		Game.start_over(n)
	else:
		Game.open_file(n)


func _empty(body: VBoxContainer) -> void:
	for c in body.get_children():
		body.remove_child(c)
		c.queue_free()


func _options(body: VBoxContainer) -> void:
	for music: bool in [true, false]:
		var row := _row(body, "Music" if music else "Sounds")
		var s := HSlider.new()
		s.max_value = 100
		s.step = 5
		s.custom_minimum_size = Vector2(300, 40)
		s.value = Sound.volume(music) * 100.0
		s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		s.add_theme_stylebox_override("slider", _bar(Kit.RULE))
		s.add_theme_stylebox_override("grabber_area", _bar(Kit.BLUE))
		s.add_theme_stylebox_override("grabber_area_highlight", _bar(Kit.BLUE))
		for i in ["grabber", "grabber_highlight"]:
			s.add_theme_icon_override(i, _knob())
		row.add_child(s)
		var n := Kit.label("%d%%" % s.value, 20)
		n.custom_minimum_size.x = 70
		row.add_child(n)
		s.value_changed.connect(func(v: float) -> void:
			Sound.set_volume(music, v / 100.0)
			n.text = "%d%%" % v
			if not music:
				Sound.play("gold"))
	var quality := get_node("../Quality")
	_levels(_row(body, "Graphics"), quality.shown, quality.choose)
	_levels(_row(body, "Water"), func() -> int: return Sound.water, func(i: int) -> void: get_node("../Village/Pond").choose_water(i))
	var full := _row(body, "Full screen")
	var b := _button("On" if Sound.full_screen else "Off", func() -> void: pass)
	b.custom_minimum_size = Vector2(120, 46)
	b.pressed.connect(func() -> void:
		Sound.set_full_screen(not Sound.full_screen)
		b.text = "On" if Sound.full_screen else "Off")
	full.add_child(b)
	body.add_child(Kit.rule())
	body.add_child(Kit.label("Controls", 26))
	for c in CONTROLS:
		_row(body, c[0]).add_child(Kit.label(c[1], 20))


## Low, Medium and High side by side; "now" tells which one it is, "choose" gets the one that is picked.
func _levels(row: Control, now: Callable, choose: Callable) -> void:
	var three: Array[Button] = []
	var mark := func() -> void:
		for i in 3:
			Kit.paint(three[i], Kit.BLUE, i == now.call())
	for i in 3:
		var c := _button(["Low", "Medium", "High"][i], func() -> void: pass)
		c.custom_minimum_size = Vector2(120, 46)
		c.pressed.connect(func() -> void:
			choose.call(i)
			mark.call())
		three.append(c)
		row.add_child(c)
	mark.call()


func _knob() -> Texture2D:
	var t := GradientTexture2D.new()
	t.gradient = Gradient.new()
	t.gradient.offsets = PackedFloat32Array([0.0, 0.86, 1.0])
	t.gradient.colors = PackedColorArray([Kit.RED, Kit.RED, Color(Kit.RED, 0.0)])
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(1.0, 0.5)
	t.width = 26
	t.height = 26
	return t


func _bar(color: Color) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = color
	sb.set_corner_radius_all(6)
	sb.content_margin_top = 6
	sb.content_margin_bottom = 6
	return sb


func _row(body: VBoxContainer, text: String) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 16)
	var l := Kit.label(text, 20)
	l.custom_minimum_size.x = 170
	row.add_child(l)
	body.add_child(row)
	return row


func _credits(body: VBoxContainer) -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://credits.json"))
	var out := ""
	var i := 0
	for s in d.sections:
		i += 1
		out += "[font_size=28][b]%d.  %s[/b][/font_size]\n" % [i, s.title]
		var k := 0
		for e in s.items:
			k += 1
			out += "[indent][font_size=20][b]%d.%d  %s[/b][/font_size]\n[indent]" % [i, k, e.head]
			for line in e.lines:
				out += line + "\n"
			if e.has("url"):
				out += "[url=https://%s][color=#0b6b8a]%s[/color][/url]\n" % [e.url, e.url]
			out += "[/indent][/indent][font_size=8]\n[/font_size]"
		out += "\n"
	out += "[font_size=28][b]%d.  License Texts[/b][/font_size]\n" % (i + 1)
	for l in d.licenses:
		out += "[indent][font_size=20][b]%s[/b][/font_size]\n[font_size=14]%s[/font_size][/indent]\n\n" % [l.head, l.text]
	body.add_child(_text(out))
	var more := _button("Show the notices for the parts inside Godot", func() -> void: pass)
	more.custom_minimum_size.y = 48
	more.pressed.connect(func() -> void:
		if _notices == null:
			_notices = _text(_godot_parts())
			body.add_child(_notices)
			more.queue_free())
	body.add_child(more)


## Everything Godot itself is built from, as Godot tells it.
func _godot_parts() -> String:
	var out := "[font_size=20][b]Parts inside Godot[/b][/font_size]\n[font_size=14]"
	for c in Engine.get_copyright_info():
		out += "\n[b]%s[/b]\n" % c.name
		for p in c.parts:
			out += "[indent]© %s\nLicense: %s[/indent]\n" % ["\n© ".join(p.copyright).replace("[", "[lb]"), p.license]
	var all := Engine.get_license_info()
	for l in all:
		out += "\n\n[b]%s[/b]\n%s\n" % [l, String(all[l]).replace("[", "[lb]")]
	return out + "[/font_size]"


func _text(bb: String) -> RichTextLabel:
	var r := RichTextLabel.new()
	r.bbcode_enabled = true
	r.fit_content = true
	r.scroll_active = false
	r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r.mouse_filter = Control.MOUSE_FILTER_PASS
	r.add_theme_color_override("default_color", Kit.INK)
	for n in ["normal_font_size", "bold_font_size"]:
		r.add_theme_font_size_override(n, 18)
	r.text = bb
	r.meta_clicked.connect(func(m: Variant) -> void: OS.shell_open(str(m)))
	return r


func _light(text: String, size: int) -> Label:
	var l := Kit.label(text, size)
	l.add_theme_color_override("font_color", Color(1.0, 0.96, 0.86))
	l.add_theme_color_override("font_outline_color", Color(0.06, 0.12, 0.2, 0.9))
	l.add_theme_constant_override("outline_size", 10)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


func _button(text: String, what: Callable, color := Kit.ORANGE) -> Button:
	var b := Kit.block(text, 24, color)
	b.focus_mode = Control.FOCUS_ALL
	b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	var ring := Kit.box(Color(0, 0, 0, 0), 10, 10)
	ring.border_color = Color(1.0, 0.8, 0.3)
	ring.set_border_width_all(3)
	ring.set_expand_margin_all(4)         # round the outside, so the colour of the edge still shows
	b.add_theme_stylebox_override("focus", ring)
	b.pressed.connect(what)
	return b

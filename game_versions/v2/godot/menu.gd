extends CanvasLayer
## The Menu button (top left, or "M"). It drops down a list with everything you can open.
## To add an entry: add a line to ENTRIES. The node must have a toggle() and a "panel".

const Kit := preload("res://ui_kit.gd")
const ENTRIES := [["Bag", "I", "Inventory"], ["Toys", "T", "ToyBox"], ["Craft", "C", "Workbench"]]      # text, shortcut, node

var open_button: Button
var panel: PanelContainer


func _ready() -> void:
	layer = 3
	open_button = Kit.button("Menu   M", 20)
	open_button.position = Vector2(24, 16)
	open_button.pressed.connect(toggle)
	add_child(open_button)
	panel = Kit.panel()
	panel.position = Vector2(24, 72)
	panel.custom_minimum_size.x = 190
	panel.visible = false
	add_child(panel)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 8)
	panel.add_child(list)
	for e in ENTRIES:
		var b: Button = Kit.button("%s   %s" % [e[0], e[1]], 20)
		b.pressed.connect(func() -> void: get_node("../" + e[2]).toggle())
		list.add_child(b)
	for music: bool in [true, false]:
		var b: Button = Kit.button("", 20)
		var show := func() -> void: b.text = "%s %s" % ["Music" if music else "Sounds", "on" if (Sound.music_on if music else Sound.sounds_on) else "off"]
		b.pressed.connect(func() -> void:
			Sound.switch(music)
			show.call())
		show.call()
		list.add_child(b)
	var home := Kit.button("Main menu", 20)
	home.pressed.connect(func() -> void:
		Game.save_game()
		preload("res://title.gd").seen = false
		preload("res://title.gd").again = true
		get_tree().reload_current_scene())
	list.add_child(home)
	var quit := Kit.button("Quit", 20)
	quit.pressed.connect(func() -> void:
		Game.save_game()
		get_tree().quit())
	list.add_child(quit)


func toggle() -> void:
	panel.visible = not panel.visible
	if panel.visible:                     # one thing open at a time
		for e in ENTRIES:
			get_node("../" + e[2]).panel.visible = false
		get_node("../Shop").panel.visible = false
		get_node("../Lessons").panel.visible = false


func close() -> void:
	panel.visible = false


## A click anywhere else closes the list.
func _input(event: InputEvent) -> void:
	if panel.visible and event is InputEventMouseButton and event.pressed \
			and not panel.get_global_rect().has_point(event.position) and not open_button.get_global_rect().has_point(event.position):
		close()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode == KEY_M or (event.physical_keycode == KEY_ESCAPE and panel.visible):
			toggle()
			get_viewport().set_input_as_handled()

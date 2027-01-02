extends Node
## Come up to a mini nutcracker and the action key (E) becomes "Talk": a card shows above its head,
## and pressing E (or clicking the card) makes it say its line in a speech bubble.

const Kit := preload("res://ui_kit.gd")
const Switcher := preload("res://character_switcher.gd")
const HEARD := 20.0                   ## from further away their words are not shown
const BUBBLE_WIDTH := 340.0           ## speech wraps at this many pixels

@export var talk_range := 1.4         ## metres between centres (they bump at about 0.65)
@export var card_height := 1.8        ## card sits this far above the mini's feet

var player: Node3D
var nearby: Node3D                    # the mini you would talk to
var card: Button
var bubbles := {}                     # mini -> speech bubble


func _ready() -> void:
	add_to_group(&"talk")
	var layer := CanvasLayer.new()
	layer.layer = 2
	add_child(layer)
	card = Switcher.make_card("Talk   E")
	card.pressed.connect(talk)
	layer.add_child(card)
	for m in get_tree().get_nodes_in_group(&"minis"):
		var b := Button.new()
		b.focus_mode = Control.FOCUS_NONE
		b.visible = false
		b.add_theme_color_override("font_color", Kit.GRAIN)
		b.add_theme_stylebox_override("normal", Kit.note())
		b.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_theme_font_size_override("font_size", 22)
		layer.add_child(b)
		_fill(b, m.line)
		bubbles[m] = b
	var room := get_parent()
	room.switched.connect(func(p: Node3D) -> void: player = p)


func _fill(b: Button, text: String) -> void:
	b.autowrap_mode = TextServer.AUTOWRAP_OFF
	b.custom_minimum_size.x = 0.0
	b.text = text
	if b.get_minimum_size().x > BUBBLE_WIDTH:          # long lines wrap inside the bubble
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.custom_minimum_size.x = BUBBLE_WIDTH


## Somebody has left for good.
func forget(m: Node3D) -> void:
	if bubbles.has(m):
		bubbles[m].queue_free()
		bubbles.erase(m)
	if nearby == m:
		nearby = null


## Have somebody say something without being asked.
func say(m: Node3D, text: String, time := 3.0) -> void:
	Sound.play(m.voice if "voice" in m else "talk")
	_fill(bubbles[m], text)
	m.look_at_body = player
	m.talk_left = time
	m.wait = time + 0.4


## Seconds a line stays up: long ones take longer to read.
func reading_time(text: String) -> float:
	return clampf(text.length() * 0.05, 2.2, 7.0)


## Talk to the mini next to you. Returns false when there is nobody to talk to (E then bonks).
func talk() -> bool:
	var box: Node = get_node("../Lessons")
	if box.panel.visible and not box._asked.is_empty():
		box.press()                       # he is telling you something, or waiting for your answer
		return true
	if nearby == null:
		return false
	if nearby.name != Game.mail and get_node("../Village/Orders").farm.tells(nearby):      # Dill has something to ask before he chats with Wheat
		get_node("../CameraRig").show_beside(nearby.global_position)
		return true
	for couple in get_tree().get_nodes_in_group(&"couples"):      # a couple on a bench talk to each other
		if couple.tells(nearby):
			get_node("../CameraRig").show_beside(nearby.global_position)
			return true
	if nearby.lessons:
		get_node("../Lessons").toggle(nearby)
		if not get_node("../Lessons").panel.visible:
			return true
	nearby.talk(player)
	if not nearby.lessons:
		var text: String = get_node("../Village/Orders").answer(nearby)      # their part in the rat soldiers' story, or just their line
		if text:
			say(nearby, text, reading_time(text) if text == nearby.line else 5.0)
	get_node("../CameraRig").show_beside(nearby.global_position)
	return true


func _process(_delta: float) -> void:
	nearby = null
	if player:
		var best := talk_range
		for m: Node3D in bubbles:
			var d := m.global_position - player.global_position
			if m.sits and not "species" in m:                    # from in front of the bench, as free seats are measured; or the one beside her would win
				d += Vector3(sin(m.face), 0, cos(m.face)) * 0.5
			var flat := Vector2(d.x, d.z).length()
			if flat < best and absf(d.y) < 0.6:
				best = flat
				nearby = m
		var keeper: String = get_node("../Shop").keeper_at(player.global_position)      # at Barley's or Wick's counter you shop, unless you have a letter for them
		if keeper:
			nearby = get_node("../Village/" + keeper) if Game.mail == keeper else null
		if get_node("../Doors").busy or get_node("../Doors").nearer(best):
			nearby = null                 # a door closer by wins
		elif get_node("../Benches").nearer(best):
			nearby = null                 # and so does a free seat
	for m: Node3D in bubbles:
		m.set_near(player if m == nearby else null)
		_place(bubbles[m], m, m.talk_left > 0.0 and player != null and m.global_position.distance_to(player.global_position) < HEARD)
	var under: bool = nearby != null and nearby.talk_left > 0.0 and not nearby.lessons.is_empty()      # a teacher can be asked while he speaks
	_place(card, nearby, nearby != null and not _with_each_other(nearby) and (under or nearby.talk_left <= 0.0) and not get_node("../Lessons").panel.visible)
	if under and card.visible:
		var b: Button = bubbles[nearby]
		card.position = b.position + Vector2((b.size.x - card.size.x) * 0.5, b.size.y + 6.0)


## Is this one of a couple who are talking to each other?
func _with_each_other(who: Node3D) -> bool:
	return get_tree().get_nodes_in_group(&"couples").any(func(c: Node) -> bool: return c.speaking() and who in c.pair)


func _place(c: Button, over: Node3D, on: bool) -> void:
	var cam := get_viewport().get_camera_3d()
	if not on or cam == null:
		c.visible = false
		return
	var at := over.get_global_transform_interpolated().origin + Vector3(0, card_height + over.card_up, 0)
	c.visible = not cam.is_position_behind(at)
	if c.visible:
		c.reset_size()
		c.position = cam.unproject_position(at) - Vector2(c.size.x * 0.5, c.size.y)
		c.position = c.position.clamp(Vector2(8, 8), get_viewport().get_visible_rect().size - c.size - Vector2(8, 8))      # never off the screen

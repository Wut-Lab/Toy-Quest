extends Node
## Come up to a mini nutcracker and the action key (E) becomes "Talk": a card shows above its head,
## and pressing E (or clicking the card) makes it say its line in a speech bubble.

const Switcher := preload("res://character_switcher.gd")

@export var talk_range := 1.0         ## metres between centres (they bump at about 0.52)
@export var card_height := 1.0        ## card sits this far above the mini's feet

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
		var b: Button = Switcher.make_card("")
		b.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_theme_font_size_override("font_size", 30)
		layer.add_child(b)
		bubbles[m] = b
	var room := get_parent()
	room.switched.connect(func(p: Node3D) -> void: player = p)


## Talk to the mini next to you. Returns false when there is nobody to talk to (E then bonks).
func talk() -> bool:
	if nearby == null:
		return false
	nearby.talk(player)
	get_node("../CameraRig").show_beside(nearby.global_position)
	return true


func _process(_delta: float) -> void:
	nearby = null
	if player:
		var best := talk_range
		for m: Node3D in bubbles:
			var d := m.global_position - player.global_position
			var flat := Vector2(d.x, d.z).length()
			if flat < best and absf(d.y) < 0.6:
				best = flat
				nearby = m
	for m: Node3D in bubbles:
		m.set_near(player if m == nearby else null)
		bubbles[m].text = m.line
		_place(bubbles[m], m, m.talk_left > 0.0)
	_place(card, nearby, nearby != null and nearby.talk_left <= 0.0)


func _place(c: Button, over: Node3D, on: bool) -> void:
	var cam := get_viewport().get_camera_3d()
	c.visible = on and cam != null and not cam.is_position_behind(over.global_position + Vector3(0, card_height, 0))
	if c.visible:
		c.reset_size()
		c.position = cam.unproject_position(over.global_position + Vector3(0, card_height, 0)) - Vector2(c.size.x * 0.5, c.size.y)

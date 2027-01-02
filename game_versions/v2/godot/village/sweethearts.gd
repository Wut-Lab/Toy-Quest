extends Node3D
## A couple on a bench in Lantern Village: Violet and Forest, or the old couple, Heather and Sage. They talk to each other as soon as
## you come near, once per visit, and whenever you talk to one of them. Little hearts rise between them now and then.
## Dill the farmer and Wheat the yeti chat in the same way, without the hearts.
## Who they are and what they say: "sweets" in the map, one of these nodes for each couple (layout.py). The web version: sweethearts.js.

const Map := preload("res://village/village_map.gd")
const PAUSE := 0.35                   ## seconds between one of them and the other

var w: Dictionary                     # one entry of Map.data.sweets, set before it is added
var pair: Array[Node3D] = []
var chat: Array = []                  # what they are saying to each other, [who, words] in turn; empty = nothing
var _turn := 0                        # who is speaking: a line of it
var _rest := 0.0
var _all := 0                         # how many chats there were to pick from
var _next := 1                        # the first chat is for somebody who says hello
var _met := false
var _near := false
var _heart_in := 1.0
var _heart: ImageTexture


func _ready() -> void:
	add_to_group(&"couples")
	for n: String in w.who:
		pair.append(get_parent().get_node(n))
	global_position = (pair[0].global_position + pair[1].global_position) * 0.5
	_heart = _draw_heart()


func _talk() -> Node:
	return get_tree().current_scene.get_node("Talk")


## You talk to one of them: they begin, or go on to the next line. False when it is somebody else.
func tells(who: Node3D) -> bool:
	if who not in pair:
		return false
	if chat:
		_go_on()
	else:
		_begin(not _met)
		_met = true
	return true


func speaking() -> bool:
	return not chat.is_empty()


func _begin(hello := false) -> void:
	var all: Array = w.more if w.has("more") and int(w.more_at) in Game.heard else w.chats      # somebody else has moved in
	if hello or _all != all.size():
		_all = all.size()
		_next = 1
		chat = all[0]
	else:
		chat = all[_next]
		_next = 1 + _next % (all.size() - 1)
	_turn = -1
	_go_on()


func _go_on() -> void:
	if _turn >= 0:
		pair[int(chat[_turn][0])].talk_left = 0.0
	_turn += 1
	if _turn >= chat.size():
		chat = []
		return
	var who := pair[int(chat[_turn][0])]
	who.talk(_talk().player)
	_talk().say(who, "%s: %s" % [who.name, chat[_turn][1]], _talk().reading_time(chat[_turn][1]))
	_rest = PAUSE


func _process(delta: float) -> void:
	var player: Node3D = _talk().player
	if player == null:
		return
	var d := player.global_position.distance_to(global_position)
	if d > w.far:
		_near = false
		if chat:
			_turn = chat.size() - 1
			_go_on()
	elif d < w.near and not _near:
		_near = true
		if chat.is_empty():
			_begin()
	if chat and pair[int(chat[_turn][0])].talk_left <= 0.0:
		_rest -= delta
		if _rest <= 0.0:
			_go_on()
	if w.has("plain"):                 # good friends: no hearts
		return
	_heart_in -= delta
	if _heart_in <= 0.0 and d < 22.0:
		_heart_in = randf_range(1.2, 2.0) if chat else randf_range(3.5, 6.0)
		_float_heart()


func _float_heart() -> void:
	var h := Sprite3D.new()
	h.texture = _heart
	h.pixel_size = randf_range(0.0024, 0.0036)
	h.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	h.modulate.a = 0.0
	add_child(h)
	h.position = Vector3(randf_range(-0.12, 0.12), 1.45, randf_range(-0.12, 0.12))
	var side := randf_range(-0.16, 0.16)
	var t := h.create_tween().set_parallel()
	t.tween_property(h, "position", h.position + Vector3(side, 0.75, side), 2.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	t.tween_property(h, "modulate:a", 0.95, 0.35)
	t.tween_property(h, "modulate:a", 0.0, 0.9).set_delay(1.7)
	t.chain().tween_callback(h.queue_free)


## A red heart with a darker rim, like one cut out of painted wood.
func _draw_heart() -> ImageTexture:
	var img := Image.create(64, 64, true, Image.FORMAT_RGBA8)
	for y in 64:
		for x in 64:
			var p := Vector2((x - 31.5) / 25.0, (34.0 - y) / 25.0)
			var k := pow(p.x * p.x + p.y * p.y - 0.72, 3.0) - 1.15 * p.x * p.x * p.y * p.y * p.y      # below 0 = inside
			var c := Color(0.90, 0.13, 0.20) if k < -0.05 else Color(0.55, 0.03, 0.09)
			c.a = clampf(0.5 - k * 14.0, 0.0, 1.0)
			img.set_pixel(x, y, c)
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)

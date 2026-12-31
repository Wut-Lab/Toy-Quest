extends Node
## Howard where he doesn't block the road (see gate.gd for that): at the house he welcomes a new player by himself, and near the shops
## he calls out once, as long as you have heard none of his tips there. His words are in the map (layout.py). The web page has the same in tips.js.

const Lessons := preload("res://lessons.gd")
const CALLS := 5.5                    ## metres

var guide: Node3D
var words: Dictionary                 ## {welcome: true} or {call: what he calls out}
var _wait := 1.0                      # seconds before he welcomes you
var _called := false


func _process(delta: float) -> void:
	var room := get_tree().current_scene
	if room == null or not room.has_node("Lessons") or Game.in_battle or get_tree().paused or (room.has_node("Title") and room.get_node("Title").visible):
		return
	var me: Node3D = room.get_node(room.players[room.active])
	var box: Node = room.get_node("Lessons")
	if me.guided or box.panel.visible or me.global_position.distance_to(guide.global_position) > CALLS:
		return
	if words.has("welcome"):
		_wait -= delta
		if Game.heard.is_empty() and _wait < 0.0:
			for l: Dictionary in guide.lessons:
				Game.heard.append(int(l.id))
			Game.save_game()
			box.story(guide, guide.lessons.map(func(l: Dictionary) -> String: return l.text), Callable(), "Let's go!")
			room.get_node("CameraRig").show_beside(guide.global_position)
	elif not _called and Lessons.count(guide) == 0:
		_called = true
		room.get_node("Talk").say(guide, "Howard: " + words.call, 5.0)

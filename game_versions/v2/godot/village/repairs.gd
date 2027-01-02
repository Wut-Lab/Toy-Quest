extends Node
## The toy repair shops: one in Minute City, one on the short cut to the village. Toys don't get better by themselves; whoever is behind
## the desk has all of yours mended, for nothing: the hurt ones and those that are out of action, in the party or not. The other one, at
## the table, does the hammering.
## Bertram at the station (bertram.gd) works the same way, but he only gets them back to a part of their health ("share").
## The words are in the map ("repairs", layout.py). The web page has the same in repairs.js.

const Map := preload("res://village/village_map.gd")

var m: Dictionary                     # the words both shops share, and those of the shop you are in


func _room() -> Node:
	return get_tree().current_scene


func _somebody(n: String) -> Node3D:
	return get_parent().get_node(NodePath(n))


## Whoever is behind a desk talks in the window at the bottom. Returns false when it is somebody else.
func tells(who: Node3D) -> bool:
	var shops: Array = Map.data.repairs.shops.filter(func(q: Dictionary) -> bool: return q.desk == who.name)
	if shops.is_empty():
		return false
	m = Map.data.repairs.merged(shops[0], true)
	if int(m.id) in Game.heard:
		_look_over()
	else:
		Game.heard.append(int(m.id))
		Game.save_game()
		_story(m.hello, _look_over, "Next")
	return true


func _story(pages: Array, then := Callable(), last := "Bye") -> void:
	_room().get_node("Lessons").story(_somebody(m.desk), pages, then, last)


func _look_over() -> void:
	var hurt := Game.hurt_toys(m.get("share", 1.0))
	if Game.toys.is_empty():
		_story([m.none])
	elif hurt.is_empty():
		_story([m.fine])
	else:
		_somebody(m.desk).talk_left = 0.0     # no speech bubble: the words are in the window
		var words: String = m.one if hurt.size() == 1 else m.many % hurt.size()
		_room().get_node("Lessons").ask(_somebody(m.desk), words, [[m.yes, _mend], [m.no, _story.bind([m.later])]])


func _mend() -> void:
	Game.mend_toys(m.get("share", 1.0))
	Game.save_game()
	_room().get_node("Talk").say(_somebody(m.bench), "%s: %s" % [m.bench, m.tap], 1.6)
	for i in 3:
		Sound.play("bonk")
		await get_tree().create_timer(0.4).timeout
	Sound.play("upgrade")
	_room().get_node("Inventory").show_toast(m.toast, 4.0)
	if _room().get_node("Doors").home() == m.room and not _room().get_node("Lessons").panel.visible:      # (somebody in a hurry may have left)
		_story([m.done])

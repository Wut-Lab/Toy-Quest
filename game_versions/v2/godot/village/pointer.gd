extends CanvasLayer
## Shows new players where to go at the station until the second path is open: the letter floats over whoever comes next
## in the rat soldiers' story (later on the parcel floats over Post, while you carry it), and a small line under the Menu button says what to do, with an arrow that points the way.
## The words and places are in the map (layout.py). The web page has the same in showGoal().

const Map := preload("res://village/village_map.gd")
const Kit := preload("res://ui_kit.gd")
const PANELS: Array[String] = ["Menu", "Inventory", "ToyBox", "Workbench", "Shop", "Lessons"]      ## the line makes room for these

var letter: Node3D                    ## the letter and the parcel; the village hands them over
var parcel: Node3D
var mark := Node3D.new()
var line: PanelContainer
var words: Label
var arrow := Polygon2D.new()


func _ready() -> void:
	layer = 2
	mark.add_child(letter)
	mark.add_child(parcel)
	parcel.scale = Vector3.ONE * 1.5
	parcel.position.y = -0.2              # it stands on its bottom, the letter hangs by its middle
	mark.visible = false
	for m in mark.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mark)
	line = PanelContainer.new()
	line.add_theme_stylebox_override("panel", Kit.box(Color(0.96, 0.99, 1.0, 0.92), 10, 10))
	line.position = Vector2(24, 72)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.visible = false
	add_child(line)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	line.add_child(row)
	var place := Control.new()
	place.custom_minimum_size = Vector2(24, 24)
	place.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(place)
	arrow.polygon = PackedVector2Array([Vector2(0, -11), Vector2(9, 9), Vector2(0, 4), Vector2(-9, 9)])
	arrow.color = Color(0.68, 0.035, 0.05)
	arrow.position = Vector2(12, 12)
	place.add_child(arrow)
	words = Kit.label("", 18)
	row.add_child(words)


func _process(_delta: float) -> void:
	var o: Dictionary = Map.data.orders
	var room := get_tree().current_scene
	var cam := get_viewport().get_camera_3d()
	var on: bool = (Game.orders < 2 or Game.parcel) and not Game.in_battle and room != null and cam != null
	var p := Vector3.ZERO
	if on:
		p = room.get_node(room.players[room.active]).global_position
		on = p.x > o.near
	line.visible = on and not o.goals.is_empty() and not Game.parcel and not PANELS.any(func(n: String) -> bool: return room.get_node(n).panel.visible)
	mark.visible = on
	if not on:
		return
	var to: Vector3
	if Game.orders == 0 or Game.parcel:
		to = get_parent().get_node(NodePath(o.from)).global_position
	else:
		to = Vector3((o.rats[0][0] + o.rats[1][0]) * 0.5, 0, o.rats[0][1])
	mark.visible = Vector2(to.x - p.x, to.z - p.z).length() > 2.4         # close by, the "Talk" card takes over
	mark.position = to + Vector3(0, 2.05 + sin(Time.get_ticks_msec() * 0.003) * 0.07, 0)
	mark.rotation.y = atan2(cam.global_position.x - to.x, cam.global_position.z - to.z)
	letter.visible = not Game.parcel
	parcel.visible = Game.parcel
	if o.goals.is_empty() or Game.parcel:                # the line is switched off (layout.py)
		return
	words.text = o.goals[Game.orders]
	line.reset_size()
	# the platform is only reached by its steps, so the arrow leads there first
	var up: bool = p.x > o.steps[0]
	if up != (Game.orders == 0):
		to = Vector3(o.steps[0] + (-0.9 if up else 0.9), 0, o.steps[1])
	var ahead := -cam.global_basis.z
	var way := Vector2(to.x - p.x, to.z - p.z)
	arrow.rotation = atan2(way.dot(Vector2(-ahead.z, ahead.x)), way.dot(Vector2(ahead.x, ahead.z)))

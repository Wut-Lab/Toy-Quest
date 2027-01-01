extends CanvasLayer
## The big moment when you earn a permanent upgrade: the game stands still, the thing turns in front of the camera and a card
## tells what it does. It is yours once you close the card. The web page has the same in Reward.

signal closed

const Kit := preload("res://ui_kit.gd")
const SIZE := 0.95                    ## metres across, for the whole thing
const AHEAD := 1.2                    ## metres in front of the camera
const LIFT := 0.45                    ## so far above the middle of the picture
const GRACE := 0.7                    ## seconds before a key closes the card, so that nobody misses it

var upgrade: String                   ## a name in Game.UPGRADES; set it before adding this to the tree
var _show := Node3D.new()
var _fit := 1.0                      # the scale at which it is SIZE metres across
var _age := 0.0


func _ready() -> void:
	layer = 8
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().paused = true
	Sound.play("upgrade")
	_line_up(load(Game.UPGRADES[upgrade].model).instantiate(), Game.UPGRADES[upgrade].get("whole", false))
	var shield := Control.new()           # no clicks on whatever is behind the card
	shield.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(shield)
	var low := CenterContainer.new()
	low.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	low.grow_vertical = Control.GROW_DIRECTION_BEGIN
	low.offset_bottom = -28
	add_child(low)
	var board := Kit.toy_board(Kit.BLUE)
	board.custom_minimum_size.x = 460
	low.add_child(board)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 8)
	board.add_child(list)
	var note: String = Game.UPGRADES[upgrade].note
	for line in [[upgrade + "!", 30], [note[0].to_upper() + note.substr(1), 20], ["Yours for good", 16]]:
		var l := Kit.label(line[0], line[1])
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		list.add_child(l)
	var done := Kit.block("Hooray!", 20, Kit.GREEN)
	done.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	done.custom_minimum_size.x = 160
	done.pressed.connect(close)
	list.add_child(done)


## The model's parts side by side (a pair of skates), or whole = as they belong together, turning about their middle.
func _line_up(model: Node3D, whole: bool) -> void:
	var parts := model.find_children("*", "MeshInstance3D", true, false)
	var row := Node3D.new()
	var wide := 0.0
	var all := AABB()
	for m: MeshInstance3D in parts:
		var b := m.get_aabb()
		var own := Transform3D(Basis(), m.position) if whole else Transform3D(Basis(), Vector3(wide - b.position.x, 0, 0))
		m.owner = null
		m.get_parent().remove_child(m)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.transform = own
		row.add_child(m)
		if whole:
			b.position += m.position
		else:
			b.position.x = wide
		all = b if all.size == Vector3.ZERO else all.merge(b)
		wide += b.size.x * 1.15
	model.free()
	row.position = -all.get_center()
	_show.add_child(row)
	_fit = SIZE / all.size.length()
	add_child(_show)


func _process(delta: float) -> void:
	_age += delta
	var cam := get_viewport().get_camera_3d()
	var turn := Basis(cam.global_basis.x, 0.3) * cam.global_basis * Basis(Vector3.UP, 0.6 + _age * 1.5)      # seen a little from above
	var grow := ease(minf(_age / 0.45, 1.0), 0.3)
	_show.global_transform = Transform3D(turn.scaled(Vector3.ONE * _fit * maxf(grow, 0.01)),
			cam.global_position - cam.global_basis.z * AHEAD + cam.global_basis.y * LIFT)


func _input(event: InputEvent) -> void:
	if event is InputEventKey:            # nothing gets through to the game underneath
		get_viewport().set_input_as_handled()
		if event.pressed and not event.echo and event.physical_keycode in [KEY_ENTER, KEY_KP_ENTER, KEY_SPACE, KEY_E, KEY_ESCAPE]:
			close()


func close() -> void:
	if _age < GRACE or is_queued_for_deletion():
		return
	Game.gain_upgrade(upgrade)            # this also saves
	get_tree().paused = false
	closed.emit()
	queue_free()

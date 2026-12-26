extends Node3D
## Scatters XP orbs at random spots every time the game starts, and keeps the
## "XP" tally in the top-right corner. The count lives only in memory, so it
## starts at 0 each time the game is opened.

@export var orb_scene: PackedScene = preload("res://xp_orb.tscn")
@export var orb_count := 5
@export var room_half := 5.2          ## keep orbs this far inside the walls (room is 12 x 12)
@export var hover := 0.45             ## orb height above whatever it sits on
@export var counter_path: NodePath = ^"../HUD/XPCounter"

## Box tops orbs may sit on: centre x, centre z, half sizes, top height (matches the scene's boxes)
const BOXES := [
	{"x": -1.3, "z": 2.4, "hx": 0.8, "hz": 0.8, "top": 0.5},
	{"x": 1.5, "z": 3.0, "hx": 1.2, "hz": 0.8, "top": 0.8},
	{"x": -2.885, "z": -4.4, "hx": 1.235, "hz": 0.24, "top": 0.0},   # the toy train: keep off
]

var xp := 0
@onready var counter: Label = get_node_or_null(counter_path)


func _ready() -> void:
	randomize()
	_update_counter(false)
	var placed: Array[Vector3] = []
	var avoid: Array[Vector3] = []
	for n in get_tree().get_nodes_in_group(&"nutcrackers"):
		avoid.append((n as Node3D).global_position)
	var item_spots: Array[Vector3] = []
	for n in get_tree().get_nodes_in_group(&"pickups"):
		item_spots.append((n as Node3D).global_position)
	var tries := 0
	while placed.size() < orb_count and tries < 500:
		tries += 1
		var p := Vector3(randf_range(-room_half, room_half), 0.0, randf_range(-room_half, room_half))
		if _too_close(p, avoid, 1.3) or _too_close(p, placed, 1.2) or _too_close(p, item_spots, 0.6):
			continue
		var y := 0.0
		var ok := true
		for b in BOXES:
			var dx := absf(p.x - b.x)
			var dz := absf(p.z - b.z)
			if dx < b.hx - 0.25 and dz < b.hz - 0.25:
				y = b.top                 # well on top of a box: sit on it
			elif dx < b.hx + 0.3 and dz < b.hz + 0.3:
				ok = false                # too near a box edge: try again
		if not ok:
			continue
		p.y = y
		placed.append(p)
	for p in placed:
		var orb: Node3D = orb_scene.instantiate()
		add_child(orb)
		orb.global_position = p + Vector3(0, hover, 0)
		orb.collected.connect(_on_collected)


func _too_close(p: Vector3, pts: Array[Vector3], d: float) -> bool:
	for q in pts:
		if Vector2(p.x - q.x, p.z - q.z).length() < d:
			return true
	return false


func _on_collected() -> void:
	xp += 1
	_update_counter(true)


func _update_counter(bump: bool) -> void:
	if counter == null:
		return
	counter.text = "XP  %d" % xp
	if bump:
		counter.pivot_offset = counter.size * Vector2(1.0, 0.5)
		counter.scale = Vector2.ONE * 1.35
		create_tween().tween_property(counter, "scale", Vector2.ONE, 0.25) \
				.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

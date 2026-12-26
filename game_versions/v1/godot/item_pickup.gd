extends Node3D
## An item waiting in the room. Any nutcracker that runs into it picks it up,
## and it goes into the shared inventory. Place this node on the surface it belongs to.

@export var item_name := "Sword"
@export var item_scene: PackedScene
@export var hover := 0.2              ## gap between the surface and the bottom of the item's grip area
@export var reach := 0.45             ## metres from his centre (he is 0.3 wide)
@export var inventory_path: NodePath = ^"../Inventory"

var _t := 0.0
var _item: Node3D
@onready var inventory: Node = get_node(inventory_path)


func _ready() -> void:
	_item = item_scene.instantiate()
	add_child(_item)
	var glow := OmniLight3D.new()
	glow.light_color = Color(1.0, 0.82, 0.4)
	glow.light_energy = 0.7
	glow.omni_range = 0.9
	glow.position.y = 0.15
	add_child(glow)


func _process(delta: float) -> void:
	_t += delta
	_item.position.y = hover + sin(_t * 2.0) * 0.03
	_item.rotation.y = _t * 0.9
	if inventory.player and _item.gem != inventory.player.gem_color:
		_item.set_gem(inventory.player.gem_color)
	for n in get_tree().get_nodes_in_group(&"nutcrackers"):
		var d: Vector3 = (n as Node3D).global_position - global_position
		if Vector2(d.x, d.z).length() < reach and absf(d.y) < 0.45:
			if inventory.add_item(item_name, item_scene):
				queue_free()
			return

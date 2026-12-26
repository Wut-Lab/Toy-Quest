extends Node3D
## An item for sale. shop.gd shows it on the market stall's counter when its turn comes;
## buying it in the shop puts it into the shared inventory.

@export var item_name := "Sword"
@export var item_scene: PackedScene
@export var hover := 0.2              ## gap between the surface and the bottom of the item's grip area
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
	if not visible:
		return
	_t += delta
	_item.position.y = hover + sin(_t * 2.0) * 0.03
	_item.rotation.y = _t * 0.9
	if inventory.player and _item.gem != inventory.player.gem_color:
		_item.set_gem(inventory.player.gem_color)

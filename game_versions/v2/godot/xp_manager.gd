extends Node3D
## Keeps the level, XP and health readout in the top-right corner. XP itself is kept and saved by
## game_state.gd; the orbs on the market stall are placed here by shop.gd.

@export var counter_path: NodePath = ^"../HUD/XPCounter"

@onready var counter: Label = get_node_or_null(counter_path)


func _ready() -> void:
	Game.changed.connect(_update_counter.bind(false))
	Game.levelled_up.connect(_on_level_up)
	_update_counter(false)


## XP was bought: the readout gives a little jump.
func bump() -> void:
	_update_counter(true)


func _update_counter(bump: bool) -> void:
	if counter == null:
		return
	_write()
	if bump:
		counter.pivot_offset = counter.size * Vector2(1.0, 0.5)
		counter.scale = Vector2.ONE * 1.35
		create_tween().tween_property(counter, "scale", Vector2.ONE, 0.25) \
				.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _on_level_up(lv: int) -> void:
	if not Game.in_battle:
		get_node("../Inventory").show_toast("Level up! You are now level %d" % lv)


var _next := 0.0

func _process(delta: float) -> void:
	_next -= delta
	if _next <= 0.0:                      # health creeps back up between battles
		_next = 0.1
		_write()


func _write() -> void:
	if counter:
		counter.text = "Lv %d    %s\nHealth %d / %d\nGold %d" % [Game.level, "Top level" if Game.level == Game.LEVEL_MAX else "XP %d / %d" % [Game.xp, Game.xp_needed(Game.level)],
				ceili(Game.hp), Game.my_stats().hp, Game.gold]

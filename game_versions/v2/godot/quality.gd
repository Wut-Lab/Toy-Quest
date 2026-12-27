extends Node
## Keeps the game smooth on slower computers. When the picture stays below about 48 frames a second, it steps the
## graphics down one level at a time (fewer pixels, simpler shadows). If a step doesn't help, it is taken back.
## That stops as soon as the player picks Low, Medium or High in Options.

const WINDOW := 2.0                   ## seconds measured at a time
const SCALE := [1.0, 0.85, 0.7, 0.55]       ## share of the pixels drawn, each way, per level
const SHADOWS := [36.0, 30.0, 24.0, 18.0]   ## metres at which the sun's shadows end

const CHOICES := [3, 1, 0]            ## the level behind Low, Medium and High

static var level := 0                 # kept when the game starts over
static var settled := false           # a step brought nothing: leave it alone
var _time := -4.0                     # the first seconds are always slow
var _frames := 0
var _slow := 0
var _before := 0.0                    # seconds per frame before the last step (0 = none to judge)


func _ready() -> void:
	if Sound.graphics >= 0:
		level = CHOICES[Sound.graphics]
		settled = true
	if level:
		_apply()


func choose(which: int) -> void:
	Sound.set_graphics(which)
	level = CHOICES[which]
	settled = true
	_apply()


## Low 0, Medium 1 or High 2: what it looks like right now.
func shown() -> int:
	return [2, 1, 1, 0][level]


func _process(delta: float) -> void:
	if settled or DisplayServer.get_name() == "headless":
		return
	if delta > 0.25 or not get_window().has_focus():      # paused or loading: start measuring again
		_time = 0.0
		_frames = 0
		return
	_time += delta
	if _time < 0.0:
		return
	_frames += 1
	if _time >= WINDOW:
		judge(_time / _frames)
		_time = 0.0
		_frames = 0


func judge(took: float) -> void:
	if _before > 0.0 and took > _before * 0.95:
		level -= 1
		_before = 0.0
		settled = true
		_apply()
		return
	_before = 0.0
	var rate := DisplayServer.screen_get_refresh_rate()
	var goal := minf(60.0, rate if rate > 0.0 else 60.0) * 0.8
	_slow = _slow + 1 if took > 1.0 / goal else 0
	if _slow >= 2 and level < SCALE.size() - 1:
		_slow = 0
		_before = took
		level += 1
		_apply()


func _apply() -> void:
	var view := get_viewport()
	view.scaling_3d_scale = SCALE[level]
	view.msaa_3d = Viewport.MSAA_2X if level < 2 else Viewport.MSAA_DISABLED
	$"../KeyLight".directional_shadow_max_distance = SHADOWS[level]
	for l: OmniLight3D in get_tree().get_nodes_in_group(&"lamps"):
		l.shadow_enabled = level < 1

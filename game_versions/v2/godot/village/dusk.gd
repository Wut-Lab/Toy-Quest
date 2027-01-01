extends Node
## It is always dusk in Lantern Village. The further you come down from the mountain pass, the more the sky and the sun fade (Map.dusk);
## lamps and lanterns keep their light. The web page has the same in dusk.js.

const Map := preload("res://village/village_map.gd")
const SKY_TOP := Color(0.035, 0.05, 0.14)
const SKY_LOW := Color(0.30, 0.19, 0.27)
const SHADE := Color(0.42, 0.50, 0.86)          ## what reaches the shadows
const MIST := Color(0.10, 0.10, 0.17)
const MOONLIGHT := Color(0.60, 0.70, 1.0)

var _now := 0.0
var _day := {}                        # how it looks by day
var _paint: ProceduralSkyMaterial
var _air: Environment
@onready var _doors: Node = $"../../Doors"
@onready var _sun: DirectionalLight3D = $"../../KeyLight"


func _ready() -> void:
	process_priority = 20                 # after the doors, which set the light of rooms and bring the daylight back
	_air = $"../../WorldEnvironment".environment
	_paint = _air.sky.sky_material
	_day = {"top": _paint.sky_top_color, "low": _paint.sky_horizon_color, "under": _paint.ground_horizon_color, "shade": _air.ambient_light_color, "soft": _air.ambient_light_energy,
			"mist": _air.fog_light_color, "thick": _air.fog_density, "sun": _sun.light_energy, "glow": _sun.light_color}


func _process(_delta: float) -> void:
	if Game.in_battle or _doors.inside:   # a battle keeps the light of the place it began in; rooms have their own
		return
	var eye := get_viewport().get_camera_3d()
	var t := Map.dusk(eye.global_position) if eye else 0.0
	if t > 0.0 or _now > 0.0:
		_sun.light_energy = lerpf(_day.sun, 0.10, t)
		_sun.light_color = _day.glow.lerp(MOONLIGHT, t)
	if absf(t - _now) < 0.01 and (t == _now or t > 0.0 and t < 1.0):
		return                                # the sky is only painted again when it makes a difference
	_now = t
	_paint.sky_top_color = _day.top.lerp(SKY_TOP, t)
	_paint.sky_horizon_color = _day.low.lerp(SKY_LOW, t)
	_paint.ground_horizon_color = _day.under.lerp(SKY_LOW, t)
	_air.ambient_light_color = _day.shade.lerp(SHADE, t)
	_air.ambient_light_energy = lerpf(_day.soft, 0.30, t)
	_air.fog_light_color = _day.mist.lerp(MIST, t)
	_air.fog_density = lerpf(_day.thick, 0.012, t)

@tool
extends Node3D
## Sword with a colour-changing gem. Origin = middle of the grip, blade points up (+Y).
## Pick the gem in the Inspector, or call set_gem("Red") when a nutcracker takes the sword.

const COLORS := {
	"Green": Color(0.05, 0.56, 0.25),
	"Red": Color(0.72, 0.04, 0.09),
	"Blue": Color(0.06, 0.25, 0.77),
}

var part := "SwordGem"               # the mesh that takes the colour

@export_enum("Green", "Red", "Blue") var gem := "Green":
	set(v):
		gem = v
		_paint()


func _ready() -> void:
	_paint()


func set_gem(color_name: String) -> void:
	if COLORS.has(color_name):
		gem = color_name


func _paint() -> void:
	var mesh := find_child(part, true, false) as MeshInstance3D
	if mesh == null:
		return
	var m := StandardMaterial3D.new()
	m.albedo_color = COLORS[gem]
	m.roughness = 0.06
	m.clearcoat_enabled = true
	m.emission_enabled = true
	m.emission = COLORS[gem]
	m.emission_energy_multiplier = 0.25
	mesh.material_override = m
	# the plain room gives polished steel nothing to reflect, so brighten the blade a little
	var blade := find_child("Blade", true, false) as MeshInstance3D
	if blade and blade.material_override == null:
		var s := StandardMaterial3D.new()
		s.albedo_color = Color(0.93, 0.95, 0.98)
		s.metallic = 0.55
		s.roughness = 0.22
		blade.material_override = s

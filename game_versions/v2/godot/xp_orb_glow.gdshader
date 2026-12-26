shader_type spatial;
// Soft halo around the XP orb: strongest at the centre, fading to nothing at the rim.
// Mixed (not added) so it still reads against the bright white room.
render_mode blend_mix, unshaded, depth_draw_never, cull_back, shadows_disabled;

uniform vec4 glow_color : source_color = vec4(0.1, 0.9, 0.32, 1.0);
uniform float energy = 1.3;
uniform float opacity = 0.7;
uniform float power = 1.6;

void fragment() {
	float facing = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	ALBEDO = glow_color.rgb * energy;
	ALPHA = pow(facing, power) * opacity;
}

// Digital room surface: soft white/grey panels with faint glowing gridlines.
// The grid is in world space, so floor, walls and ceiling line up at the corners.
shader_type spatial;

uniform vec3 base_color : source_color = vec3(0.86, 0.88, 0.9);
uniform vec3 panel_tint : source_color = vec3(0.74, 0.76, 0.79);  // alternate panels, slightly greyer
uniform vec3 line_color : source_color = vec3(0.45, 0.85, 1.0);
uniform float cell_size = 1.0;          // major grid, metres
uniform float subdivisions = 4.0;       // minor lines per major cell
uniform float line_width = 0.012;       // in cell units
uniform float glow_width = 0.03;        // soft halo around each major line
uniform float line_energy = 0.9;        // emission strength of major lines (>1 blooms)
uniform float minor_energy = 0.12;
uniform float pulse_speed = 0.6;

varying vec3 wpos;
varying vec3 wnrm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

// distance (in cell units) to the nearest grid line along each axis
vec2 line_dist(vec2 p) {
	return abs(fract(p + 0.5) - 0.5);
}

float crisp_line(vec2 p, float w) {
	vec2 d = line_dist(p);
	vec2 fw = fwidth(p);
	vec2 l = 1.0 - smoothstep(vec2(w), vec2(w) + fw * 1.5, d);
	return max(l.x, l.y);
}

void fragment() {
	vec3 n = abs(wnrm);
	vec2 uv = n.y > 0.5 ? wpos.xz : (n.x > 0.5 ? wpos.zy : wpos.xy);
	vec2 p = uv / cell_size;

	float major = crisp_line(p, line_width);
	vec2 d = line_dist(p);
	float halo = exp(-min(d.x, d.y) / glow_width) * 0.35;
	float minor = crisp_line(p * subdivisions, line_width * subdivisions * 0.6);

	// checker of very slightly different panels
	vec2 cellid = floor(p);
	float checker = mod(cellid.x + cellid.y, 2.0);
	vec3 col = mix(base_color, panel_tint, checker * 0.35);

	float pulse = 0.85 + 0.15 * sin(TIME * pulse_speed + (uv.x + uv.y) * 0.4);
	float glow = (major + halo) * line_energy * pulse + minor * minor_energy;

	ALBEDO = mix(col, line_color, clamp(major + minor * 0.25, 0.0, 1.0) * 0.35);
	ROUGHNESS = 0.35;
	SPECULAR = 0.4;
	EMISSION = line_color * glow;
}

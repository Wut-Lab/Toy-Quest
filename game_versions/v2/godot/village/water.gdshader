shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// The pond's water (the web page has the same in pond.js): light and clear at the shore, deep in the middle, a soft edge of foam that laps
// at the shore and round the stepping stones, ripples, and on High a true reflection of the trees and the sky (pond.gd takes that picture).
uniform sampler2D waves : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D mirror : source_color, filter_linear, repeat_disable;
uniform int detail = 2;               // 0 low, 1 medium, 2 high
uniform vec2 middle;
uniform vec2 size;
uniform vec3 stones[10];
const vec3 SUN = vec3(-0.750, 0.450, 0.485);
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec3 water(vec2 p, vec3 v, vec2 screen, float t, out float alpha) {
	vec2 u = (p - middle) / size;
	float a = atan(u.y, u.x);
	float d = (1.0 - length(u) / (1.0 + 0.06 * sin(3.0 * a + 0.8) + 0.035 * sin(5.0 * a + 2.1))) * 8.0;      // about how many metres from the shore
	float slow = texture(waves, p / 6.0 + vec2(0.004, -0.003) * t).x - 0.5;
	vec2 n = vec2(0.0);
	if (detail > 0) {
		n = texture(waves, p / 3.1 + vec2(0.012, 0.007) * t).xy + texture(waves, p.yx / 1.7 + vec2(-0.017, 0.011) * t).xy - 1.0;
	}
	vec3 up = normalize(vec3(n.x * 0.30, 1.0, n.y * 0.30));
	vec3 c = mix(vec3(0.075, 0.150, 0.115), vec3(0.010, 0.050, 0.070), smoothstep(0.1, 3.6, d + slow * 1.5));
	if (detail == 2) {                // light that dances on the bottom, where it is shallow
		c += vec3(0.11, 0.12, 0.06) * smoothstep(0.10, 0.0, abs(n.x + n.y * 0.6)) * (1.0 - smoothstep(0.2, 2.4, d));
	}
	vec3 r = reflect(-v, up);
	vec3 sky = mix(vec3(0.030, 0.055, 0.040), mix(vec3(0.46, 0.27, 0.25), vec3(0.11, 0.12, 0.27), smoothstep(0.25, 0.9, r.y)), smoothstep(0.16, 0.42, r.y + slow * 0.25));
	if (detail == 2) {
		sky = texture(mirror, clamp(vec2(screen.x, 1.0 - screen.y) + n * vec2(0.030, 0.045), 0.002, 0.998)).rgb;
	}
	c = mix(c, sky, 0.10 + 0.78 * pow(1.0 - max(dot(up, v), 0.0), 2.6));
	if (detail > 0) {
		c += vec3(1.0, 0.72, 0.45) * pow(max(dot(r, SUN), 0.0), 260.0) * 1.3;
	}
	float lap = 0.17 + 0.07 * sin(t * 0.9 + slow * 14.0);
	float foam = 0.7 - 0.7 * smoothstep(lap * 0.35, lap, d + slow * 0.10);
	float band = fract(d * 1.1 + t * 0.10 + slow * 0.9);
	foam += smoothstep(0.09, 0.0, abs(band - 0.5)) * (1.0 - smoothstep(0.3, 1.5, d)) * 0.45;
	for (int i = 0; i < 10; i++) {
		float e = length(p - stones[i].xy) - stones[i].z + slow * 0.08;
		float ring = fract(t * 0.22 + float(i) * 0.37);
		foam += smoothstep(0.07, 0.0, abs(e - 0.03)) * 0.55 + smoothstep(0.035, 0.0, abs(e - 0.05 - ring * 0.55)) * (1.0 - ring) * 0.40;
	}
	foam = clamp(foam, 0.0, 1.0) * 0.55;
	alpha = clamp(mix(0.62, 1.0, smoothstep(0.0, 1.1, d)) + foam, 0.0, 1.0);
	return mix(c, vec3(0.62, 0.62, 0.60), foam);
}

void fragment() {
	float alpha;
	vec3 eye = (INV_VIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	ALBEDO = water(world.xz, normalize(eye - world), SCREEN_UV, TIME, alpha);
	ALPHA = alpha;
}

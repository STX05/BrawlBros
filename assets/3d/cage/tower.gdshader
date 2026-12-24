shader_type spatial;
render_mode unshaded, fog_disabled;
// Office tower at night: a few lit windows. UV is in metres.

uniform vec3 wall : source_color = vec3(0.05, 0.055, 0.1);

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453);
}

void fragment() {
	vec2 cell = UV / vec2(0.7, 1.0);
	vec2 at = abs(fract(cell) - 0.5);
	float window = step(at.x, 0.36) * step(at.y, 0.26);
	float lit = step(0.72, hash(floor(cell))) * (0.4 + 0.6 * hash(floor(cell) + 5.0));
	ALBEDO = wall * (1.0 + 0.3 * window) + vec3(0.62, 0.66, 0.8) * window * lit * 0.55;
}

shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_opaque;
// Streaks rushing out from the centre, tinted with the fighter's colour.

uniform vec4 accent : source_color = vec4(1.0, 0.6, 0.2, 1.0);
uniform float strength = 1.0;

float hash(float n) {
	return fract(sin(n * 91.345) * 47453.5453);
}

void fragment() {
	vec2 p = (UV - 0.5) * vec2(1.9, 1.0);
	float r = length(p);
	float slice = floor((atan(p.y, p.x) / 6.28318 + 0.5) * 150.0);
	float seed = hash(slice);
	float run = fract(r * 1.3 - TIME * (1.2 + seed * 2.0) + seed * 7.0);
	float line = smoothstep(0.55, 1.0, run) * step(0.45, seed) * smoothstep(0.1, 0.45, r);
	float glow = smoothstep(0.62, 0.0, r);
	vec3 base = mix(vec3(0.015, 0.01, 0.03), accent.rgb * 0.5, glow);
	ALBEDO = base + accent.rgb * line * 0.9;
	ALPHA = strength;
}

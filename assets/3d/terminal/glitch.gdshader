shader_type canvas_item;
// Torn green and white bars while the scene changes. 1 = nothing else is visible.
uniform float amount = 0.0;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	float beat = floor(TIME * 40.0);
	float bar = hash(vec2(floor(UV.y * 26.0), beat));
	float bit = hash(vec2(floor(UV.x * 90.0), floor(UV.y * 52.0) + beat));
	float cover = step(1.0 - amount, bar) * step(0.25, bit + amount * 0.6);
	COLOR = vec4(mix(vec3(0.0, 0.05, 0.03), vec3(0.25, 1.0, 0.55), step(0.72, bit)), cover);
}

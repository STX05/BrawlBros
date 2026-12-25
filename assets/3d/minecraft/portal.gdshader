shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// The purple swirl of a portal, in pixels. `open` lets it grow from the middle.
uniform vec2 pixels = vec2(32.0, 48.0);
uniform float open = 1.0;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	vec2 at = (floor(UV * pixels) + 0.5) / pixels - 0.5;
	float now = floor(TIME * 12.0) / 12.0;
	float far = length(at * vec2(0.8, 1.2));
	float turn = atan(at.y, at.x);
	float wave = sin(turn * 2.0 + far * 17.0 - now * 5.0) * 0.5 + 0.5;
	float grain = noise(at * 13.0 + vec2(now * 1.3, -now * 0.7));
	float light = floor((wave * 0.55 + grain * 0.55) * 7.0) / 7.0;
	ALBEDO = mix(vec3(0.16, 0.02, 0.4), vec3(0.72, 0.32, 1.0), light) + vec3(0.35, 0.25, 0.4) * smoothstep(0.75, 1.0, light);
	ALPHA = step(far, open * 0.75) * (0.72 + 0.28 * light);
}

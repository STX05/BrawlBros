shader_type spatial;
render_mode unshaded, fog_disabled;
// The long screen between the stands: bursts of light on a line. UV is in metres.

uniform float height = 1.0;

float hash(float n) {
	return fract(sin(n * 91.7) * 43758.5453);
}

void fragment() {
	vec2 p = UV;
	float cell = floor(p.x / 2.54 + 0.5);
	vec2 q = vec2(p.x - cell * 2.54, p.y - height * 0.5);
	bool cool = mod(cell, 2.0) > 0.5;
	float pulse = 0.75 + 0.25 * sin(TIME * 2.2 + cell * 1.9);
	float angle = atan(q.y, q.x);
	float spoke = floor((angle + PI) / TAU * 26.0);
	float ray = hash(spoke + cell * 31.0) * 0.75 + 0.2;
	float far = length(q * vec2(0.62, 1.0));
	float burst = smoothstep(ray * 0.62, 0.0, far) * pulse;
	vec3 color = mix(vec3(0.1, 0.03, 0.13), vec3(0.17, 0.05, 0.2), hash(floor(p.x * 1.7) + floor(p.y * 5.0) * 13.0));
	color += (cool ? vec3(0.42, 0.3, 1.0) : vec3(1.0, 0.2, 0.14)) * burst * 1.3;
	color += vec3(1.0, 0.55, 0.4) * smoothstep(0.17, 0.0, far) * pulse * (cool ? 0.3 : 1.1);
	color += vec3(1.0, 0.12, 0.18) * (exp(-abs(q.y) * 26.0) * 1.2 + exp(-abs(q.y) * 7.0) * 0.25);
	// Lamps of the screen, only where they are big enough to see.
	vec2 lamp = abs(fract(p * 14.0) - 0.5);
	float fade = clamp(1.0 - max(fwidth(p.x), fwidth(p.y)) * 18.0, 0.0, 1.0);
	color *= mix(1.0, 1.25 - smoothstep(0.2, 0.5, max(lamp.x, lamp.y)) * 0.7, fade);
	ALBEDO = color * 0.95;
}

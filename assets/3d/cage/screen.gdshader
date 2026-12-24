shader_type spatial;
render_mode unshaded, fog_disabled;
// Big screen: rays racing out of the middle.

uniform vec2 centre = vec2(0.5, 0.5);
uniform vec2 shape = vec2(1.6, 1.0);

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void fragment() {
	vec2 q = (UV - centre) * shape;
	float far = length(q);
	float turn = (atan(q.y, q.x) + PI) / TAU;
	vec3 color = mix(vec3(0.16, 0.02, 0.09), vec3(0.05, 0.03, 0.14), smoothstep(0.0, 0.9, far));
	for (int layer = 0; layer < 3; layer++) {
		float count = 34.0 + float(layer) * 23.0;
		float spoke = floor(turn * count);
		float across = abs(fract(turn * count) - 0.5);
		float seed = hash(vec2(spoke, float(layer)));
		float run = fract(log(far + 0.03) * 0.55 - TIME * (0.16 + seed * 0.22) + seed * 9.0);
		float ray = smoothstep(0.42, 0.05, across) * smoothstep(0.35, 1.0, run) * smoothstep(0.05, 0.3, far) * step(0.35, seed);
		vec3 hue = seed > 0.8 ? vec3(0.4, 0.42, 1.0) : (seed > 0.62 ? vec3(1.0, 0.3, 0.75) : vec3(1.0, 0.13, 0.17));
		color += hue * ray * 0.75;
	}
	color += vec3(1.0, 0.35, 0.45) * exp(-far * 9.0) * 0.8;
	vec2 lamp = abs(fract(UV * shape * 60.0) - 0.5);
	float fade = clamp(1.0 - fwidth(UV.y) * 90.0, 0.0, 1.0);
	color *= mix(1.0, 1.2 - smoothstep(0.2, 0.5, max(lamp.x, lamp.y)) * 0.6, fade);
	ALBEDO = color * 0.9;
}

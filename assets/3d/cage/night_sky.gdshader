shader_type sky;
// Heavy clouds over the city, lit from below by the arena.

uniform vec3 high : source_color = vec3(0.035, 0.05, 0.11);
uniform vec3 low : source_color = vec3(0.2, 0.13, 0.24);
uniform vec3 cloud : source_color = vec3(0.24, 0.2, 0.32);

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void sky() {
	float up = max(EYEDIR.y, 0.0);
	vec3 color = mix(low, high, smoothstep(0.02, 0.4, up));
	vec2 p = EYEDIR.xz / (up + 0.22) * 1.6 + TIME * 0.006;
	float puffs = noise(p) * 0.5 + noise(p * 2.1) * 0.27 + noise(p * 4.3) * 0.15 + noise(p * 9.0) * 0.08;
	color = mix(color, cloud, smoothstep(0.42, 0.78, puffs) * 0.75);
	COLOR = color;
}

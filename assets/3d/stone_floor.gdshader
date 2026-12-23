shader_type spatial;
// Worn courtyard paving, computed from world position.

uniform vec3 light_stone : source_color = vec3(0.36, 0.35, 0.36);
uniform vec3 dark_stone : source_color = vec3(0.21, 0.21, 0.24);
uniform vec3 gap : source_color = vec3(0.07, 0.07, 0.09);
uniform vec2 tile = vec2(1.5, 1.0);

varying vec3 world;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = world.xz / tile;
	p.x += 0.5 * mod(floor(p.y), 2.0);
	vec2 id = floor(p);
	vec2 edge = min(fract(p), 1.0 - fract(p)) * tile;
	float soft = max(fwidth(world.z), fwidth(world.x));
	float line = smoothstep(0.012, 0.03 + soft, min(edge.x, edge.y));
	float grain = noise(world.xz * 3.0) * 0.6 + noise(world.xz * 14.0) * 0.4;
	vec3 stone = mix(dark_stone, light_stone, clamp(hash(id) * 0.6 + grain * 0.5, 0.0, 1.0));
	ALBEDO = mix(gap, stone, line);
	ROUGHNESS = 0.92 - 0.15 * grain;
}
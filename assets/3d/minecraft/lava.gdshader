shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Lava in blocks of 16 pixels that creeps along, a new picture every tenth of a second.
uniform vec2 flow = vec2(0.12, 0.05);
uniform float bright = 1.15;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(41.3, 289.1))) * 45758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

varying vec3 spot;
varying vec3 way;

void vertex() {
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	way = abs(normalize(mat3(MODEL_MATRIX) * NORMAL));
}

void fragment() {
	vec2 at = way.y > 0.5 ? spot.xz : (way.z > 0.5 ? spot.xy : spot.zy);
	at = floor(at * 16.0) / 16.0;
	float now = floor(TIME * 10.0) / 10.0;
	float a = noise(at * 0.9 + flow * now * 4.0);
	float b = noise(at * 2.3 - flow.yx * now * 5.0 + 7.0);
	float c = noise(at * 5.0 + now * 0.35);
	float heat = floor((a * 0.55 + b * 0.3 + c * 0.15) * 9.0) / 9.0;
	vec3 colour = mix(vec3(0.62, 0.1, 0.01), vec3(0.96, 0.33, 0.04), smoothstep(0.22, 0.5, heat));
	colour = mix(colour, vec3(1.0, 0.78, 0.25), smoothstep(0.52, 0.78, heat));
	ALBEDO = colour * bright;
}

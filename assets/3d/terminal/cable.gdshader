shader_type spatial;
render_mode cull_disabled;
// A cylinder drawn as a cable that whips along +Z, with a plug at its end and
// current running through it.
uniform float reach = 1.75;
uniform vec3 current : source_color = vec3(0.25, 1.0, 0.6);
varying float along;

void vertex() {
	along = VERTEX.y + 0.5;
	float thick = 0.016 + 0.034 * smoothstep(0.93, 0.95, along) + 0.016 * (1.0 - smoothstep(0.0, 0.05, along));
	vec2 round = normalize(VERTEX.xz + vec2(1e-5)) * thick;
	float swing = along * along;
	vec2 wave = vec2(sin(along * 9.0 - TIME * 38.0), cos(along * 7.0 - TIME * 31.0)) * vec2(0.13, 0.09) * swing;
	VERTEX = vec3(round + wave, along * reach);
	NORMAL = vec3(normalize(round), 0.0);
}

void fragment() {
	float plug = step(0.94, along);
	float pulse = smoothstep(0.82, 1.0, sin(along * 22.0 - TIME * 60.0));
	ALBEDO = mix(vec3(0.88), vec3(0.16), plug);
	ROUGHNESS = 0.45;
	EMISSION = current * pulse * (1.0 - plug) * 1.6;
}

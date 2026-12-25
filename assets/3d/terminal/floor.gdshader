shader_type spatial;
// Black glass with a green grid that fades out in the distance.
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float lines(vec2 at, float width) {
	vec2 away = abs(fract(at - 0.5) - 0.5) / fwidth(at);
	return 1.0 - clamp(min(away.x, away.y) - width, 0.0, 1.0);
}

void fragment() {
	float far = length(world.xz);
	float fade = 1.0 - smoothstep(4.0, 13.0, far);
	float wave = exp(-pow((far - fract(TIME * 0.7) * 15.0) * 1.1, 2.0));
	ALBEDO = vec3(0.012, 0.03, 0.022);
	ROUGHNESS = 0.35;
	SPECULAR = 0.0;
	EMISSION = vec3(0.05, 0.85, 0.42) * (lines(world.xz, 0.6) * (0.30 + 0.9 * wave) + lines(world.xz * 4.0, 0.0) * 0.05) * fade;
}

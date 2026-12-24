shader_type spatial;
render_mode shadows_disabled, vertex_lighting, specular_disabled;
// One 3D spectator. INSTANCE_CUSTOM: when they bob, whether the arms are up, how lively.
// UV.x is light and shade, plus 1 on skin; UV.y is 1 on the arms. COLOR is what they wear.

uniform float shoulder = 1.38;

varying vec3 tint;

void vertex() {
	float beat = TIME * (2.4 + INSTANCE_CUSTOM.x * 1.6) + INSTANCE_CUSTOM.x * 43.0;
	bool arms_up = INSTANCE_CUSTOM.y > 0.62;
	bool arm = UV.y > 0.5;
	if (arm && !arms_up) {
		VERTEX.y = shoulder - (VERTEX.y - shoulder) * 0.85;       // hanging down instead
		VERTEX.x *= 0.82;
	} else if (arm) {
		VERTEX.y += (VERTEX.y - shoulder) * 0.3 * sin(beat * 1.7);
	}
	VERTEX.y += abs(sin(beat)) * 0.1 * INSTANCE_CUSTOM.z;
	VERTEX.x += sin(beat * 0.5) * 0.05 * VERTEX.y;
	vec3 skin = mix(vec3(0.13, 0.075, 0.06), vec3(0.32, 0.19, 0.15), fract(INSTANCE_CUSTOM.x * 7.0));
	tint = (UV.x >= 1.0 ? skin : COLOR.rgb) * fract(UV.x) / 0.9;
}

void fragment() {
	ALBEDO = tint;
	ROUGHNESS = 1.0;
}

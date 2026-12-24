shader_type spatial;
render_mode shadows_disabled, vertex_lighting, specular_disabled, cull_disabled;
// A spectator far away: a flat picture of one of eight people, with their arms up (the
// upper row) or down. INSTANCE_CUSTOM and COLOR as in crowd.gdshader. In the picture red
// is light and shade, green is 1 on what they wear and 0 on skin and hair.

uniform sampler2D people : filter_linear_mipmap, repeat_disable;

varying flat vec3 skin;
varying flat vec3 worn;

void vertex() {
	float beat = TIME * (2.4 + INSTANCE_CUSTOM.x * 1.6) + INSTANCE_CUSTOM.x * 43.0;
	VERTEX.y += abs(sin(beat)) * 0.1 * INSTANCE_CUSTOM.z;
	VERTEX.x += sin(beat * 0.5) * 0.05 * VERTEX.y;
	skin = mix(vec3(0.13, 0.075, 0.06), vec3(0.32, 0.19, 0.15), fract(INSTANCE_CUSTOM.x * 7.0));
	worn = COLOR.rgb;
	float who = floor(fract(INSTANCE_CUSTOM.x * 31.0) * 8.0);
	UV = (UV + vec2(who, INSTANCE_CUSTOM.y > 0.62 ? 0.0 : 1.0)) / vec2(8.0, 2.0);
}

void fragment() {
	vec4 look = texture(people, UV);
	ALPHA = look.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ALBEDO = mix(skin, worn, look.g) * look.r;
	ROUGHNESS = 1.0;
}

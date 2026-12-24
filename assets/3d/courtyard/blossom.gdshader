shader_type spatial;
render_mode cull_disabled;
// Cherry trees: cut-out twigs of blossom, and bark in the last quarter of the picture.
// The normals are those of a round crown, whichever side of a twig is seen.

uniform sampler2D albedo : source_color, filter_linear_mipmap, repeat_disable;

void vertex() {
	bool bark = UV.x > 0.5 && UV.y > 0.5;
	if (!bark) {
		vec3 at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		VERTEX += vec3(sin(TIME * 1.1 + at.x * 1.3 + at.z), 0.5 * sin(TIME * 1.7 + at.x + at.y * 2.0), cos(TIME * 0.9 + at.z * 1.4)) * 0.022;
	}
}

void fragment() {
	vec4 color = texture(albedo, UV);
	// Small pictures of a cut-out lose their thin parts; make up for it.
	vec2 size = fwidth(UV) * vec2(textureSize(albedo, 0));
	ALPHA = color.a * (1.0 + 0.22 * max(log2(max(size.x, size.y)), 0.0));
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	bool bark = UV.x > 0.5 && UV.y > 0.5;
	ALBEDO = color.rgb * COLOR.rgb * (bark ? 0.7 : 0.82);
	if (!bark) {
		if (!FRONT_FACING) {
			NORMAL = -NORMAL;
		}
		BACKLIGHT = color.rgb * COLOR.rgb * 0.25;
	}
	ROUGHNESS = 0.9;
	SPECULAR = 0.2;
}

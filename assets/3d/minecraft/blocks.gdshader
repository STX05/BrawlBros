shader_type spatial;
// Blocks of the nether: 16 pixels to a side, never smoothed. A low alpha glows,
// the colours of the corners are the shade in nooks.
uniform sampler2D tiles : source_color, filter_nearest, repeat_disable;
uniform float glow = 0.85;
uniform vec3 tint : source_color = vec3(1.0);

void fragment() {
	vec4 texel = texture(tiles, UV);
	ALBEDO = texel.rgb * COLOR.rgb * tint;
	ROUGHNESS = 0.95;
	SPECULAR = 0.1;
	EMISSION = texel.rgb * (1.0 - texel.a) * glow;
}

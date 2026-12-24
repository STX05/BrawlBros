shader_type spatial;
// Flagstones that repeat after 6 m. The same picture, read very large, makes
// lighter and darker patches so that the repetition does not show.

uniform sampler2D albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform vec3 tint = vec3(0.27, 0.255, 0.28);

void fragment() {
	vec3 pack = texture(orm, UV).rgb;
	float patches = texture(albedo, UV.yx * 0.137 + 0.31, 3.0).g;
	ALBEDO = texture(albedo, UV).rgb * tint * (0.40 + 2.6 * patches);
	NORMAL_MAP = texture(normal_map, UV).rgb;
	AO = pack.r;
	AO_LIGHT_AFFECT = 0.5;
	ROUGHNESS = pack.g;
}

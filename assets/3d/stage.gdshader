shader_type spatial;
// All props of a stage share one set of pictures, baked in Blender (tools/stages):
// colour with a glow mask in alpha, normal, and occlusion / roughness / metal.

uniform sampler2D albedo : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D orm : hint_default_white, filter_linear_mipmap, repeat_disable;
uniform float glow = 2.0;
uniform float metal = 0.3;

void fragment() {
	vec4 color = texture(albedo, UV);
	vec3 pack = texture(orm, UV).rgb;
	ALBEDO = color.rgb * COLOR.rgb * (1.0 - color.a);
	EMISSION = color.rgb * color.a * glow;
	NORMAL_MAP = texture(normal_map, UV).rgb;
	AO = pack.r;
	AO_LIGHT_AFFECT = 0.45;
	ROUGHNESS = pack.g;
	METALLIC = pack.b * metal;
}

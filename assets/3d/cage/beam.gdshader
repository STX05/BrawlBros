shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// A cone of light: strongest at the lamp, soft at the edges. UV.y runs down the cone.

uniform vec3 color : source_color = vec3(1.0, 0.2, 0.22);
uniform float strength = 0.3;

void fragment() {
	float edge = abs(dot(normalize(NORMAL), normalize(VIEW)));
	float down = 1.0 - UV.y;
	ALBEDO = color;
	ALPHA = strength * pow(edge, 1.6) * down * down * (0.92 + 0.08 * sin(TIME * 1.3 + UV.x * TAU));
}

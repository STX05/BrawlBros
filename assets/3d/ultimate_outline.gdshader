shader_type spatial;
render_mode unshaded, blend_add, cull_front, depth_draw_never, shadows_disabled;
// The edge of light around a fighter who can use the ultimate.
uniform vec3 colour : source_color = vec3(1.0, 0.36, 0.03);
uniform float strength = 0.0;
uniform float width = 0.022;

void vertex() {
	VERTEX += NORMAL * width * (0.85 + 0.15 * sin(TIME * 4.5));
}

void fragment() {
	ALBEDO = colour * strength * (0.6 + 0.15 * sin(TIME * 4.5));
}

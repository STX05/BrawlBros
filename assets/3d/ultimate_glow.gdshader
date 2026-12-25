shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled;
// An orange gleam over a fighter who can use the ultimate: strong along the
// outline, faint on the rest, and it breathes.
uniform vec3 colour : source_color = vec3(1.0, 0.42, 0.06);
uniform float strength = 0.0;

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	float breath = 0.82 + 0.18 * sin(TIME * 4.5);
	ALBEDO = colour * (rim * 1.3 + 0.08) * strength * breath;
}

shader_type canvas_item;
render_mode blend_add;
// The light that runs over a button while it is chosen.

uniform vec2 size = vec2(200.0, 46.0);
/// How much the upper left and lower right corners are cut off, in pixels.
uniform float corner = 10.0;
/// Seconds since the button was chosen.
uniform float clock = 0.0;
uniform float strength = 1.0;

void fragment() {
	vec2 at = UV * size;
	float inside = step(corner, at.x + at.y) * step(corner, size.x + size.y - at.x - at.y);
	float along = (at.x - at.y * 0.55) / (size.x + size.y);
	float way = fract(clock / 1.9) / 0.5;                      // half the time it rests
	float streak = along - mix(-0.35, 1.15, way);
	float light = exp(-streak * streak * 90.0) * 0.26 + exp(-streak * streak * 900.0) * 0.14;
	COLOR = vec4(vec3(1.0, 0.62, 0.68) * light * inside * strength, 1.0);
}

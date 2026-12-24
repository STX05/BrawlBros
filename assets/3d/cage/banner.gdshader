shader_type spatial;
render_mode cull_disabled;
// Red cloth with a gold edge, a notched foot and the winged emblem.

uniform vec3 cloth : source_color = vec3(0.4, 0.06, 0.07);
uniform vec3 gold : source_color = vec3(0.75, 0.36, 0.12);

bool within(vec2 p, vec2 a, vec2 b, vec2 c) {
	float x = (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x);
	float y = (c.x - b.x) * (p.y - b.y) - (c.y - b.y) * (p.x - b.x);
	float z = (a.x - c.x) * (p.y - c.y) - (a.y - c.y) * (p.x - c.x);
	return (x >= 0.0 && y >= 0.0 && z >= 0.0) || (x <= 0.0 && y <= 0.0 && z <= 0.0);
}

void fragment() {
	vec2 p = vec2(abs(UV.x - 0.5) * 2.0, UV.y);
	float foot = 1.0 - (1.0 - p.x) * 0.16;
	if (p.y > foot) {
		discard;
	}
	float edge = min(min((1.0 - p.x) * 0.5, p.y * 2.2), (foot - p.y) * 2.0);
	vec2 e = vec2(p.x, (p.y - 0.43) * 2.2);
	bool emblem = within(e, vec2(0.0, 0.42), vec2(0.12, -0.06), vec2(0.3, 0.12))
		|| within(e, vec2(0.05, 0.2), vec2(0.62, -0.32), vec2(0.5, 0.05))
		|| within(e, vec2(0.02, 0.0), vec2(0.34, -0.52), vec2(0.3, -0.12))
		|| within(e, vec2(0.0, -0.1), vec2(0.0, -0.36), vec2(0.12, -0.16));
	float folds = 0.85 + 0.2 * sin(UV.x * 17.0 + UV.y * 2.0 + sin(TIME * 0.7) * 0.6);
	ALBEDO = ((edge < 0.055 || emblem) ? gold : cloth) * folds;
	ROUGHNESS = 0.95;
}

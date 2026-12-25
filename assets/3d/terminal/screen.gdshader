shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled;
// A terminal all around the fight. The text appears row by row up to `progress`
// (in rows) and scrolls up once the screen is full; behind it signs run down like rain.
uniform sampler2D text : source_color, filter_linear_mipmap, repeat_disable;
uniform float rows = 18.0;
uniform float progress = 18.0;
uniform float copies = 4.0;
// Rows that fit on the screen, and the part of its height they take.
uniform float window = 11.0;
uniform vec2 span = vec2(0.24, 0.98);

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

// A made-up sign of 5 by 7 dots.
float sign_at(vec2 cell, vec2 inside, float change) {
	vec2 dot_at = floor(inside * vec2(7.0, 9.0)) - 1.0;
	if (dot_at.x < 0.0 || dot_at.x > 4.0 || dot_at.y < 0.0 || dot_at.y > 6.0) {
		return 0.0;
	}
	dot_at.x = min(dot_at.x, 4.0 - dot_at.x) + (hash(cell + 3.0) > 0.5 ? dot_at.x * 0.5 : 0.0);
	return step(0.52, hash(cell * 7.0 + dot_at + floor(change)));
}

void fragment() {
	vec2 uv = vec2(fract((1.0 - UV.x) * copies + 0.5 * mod(copies + 1.0, 2.0)), UV.y * 2.0);      // the side of the cylinder is the upper half of its map
	vec3 colour = vec3(0.004, 0.018, 0.011);

	vec2 grid = vec2(96.0 * copies, 42.0);
	vec2 at = vec2((1.0 - UV.x), uv.y) * grid;
	vec2 cell = floor(at);
	float speed = 5.0 + 9.0 * hash(vec2(cell.x, 1.0));
	float tail = fract((cell.y - TIME * speed) / 34.0 * -1.0 + hash(vec2(cell.x, 2.0)));
	float rain = pow(1.0 - tail, 5.0) * step(0.45, hash(vec2(cell.x, 5.0)));
	colour += vec3(0.02, 0.5, 0.24) * rain * 0.75 * sign_at(cell, fract(at), TIME * 2.0 * hash(cell));

	float place = (uv.y - span.x) / (span.y - span.x) * window;
	float row = place + max(floor(min(progress, rows)) - window + 1.0, 0.0);
	float shown = step(floor(row) + uv.x * 0.9, progress) * step(0.0, place) * step(place, window);
	vec4 letters = textureLod(text, vec2(uv.x, row / rows), 0.0);
	colour = mix(colour, letters.rgb * 1.25, letters.a * shown);
	vec2 cursor = vec2(fract(progress) / 0.9, floor(progress));
	if (progress < rows && floor(row) == cursor.y && uv.x > cursor.x && uv.x < cursor.x + 0.012 && place > 0.0) {
		colour = vec3(0.35, 1.0, 0.6);
	}
	colour *= 0.86 + 0.14 * sin(uv.y * 48.0 * 6.2832);
	ALBEDO = colour;
}

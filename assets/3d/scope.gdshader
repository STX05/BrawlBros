shader_type canvas_item;
// The view through the launcher's sight: green heat, a reticle that closes in
// while it locks on, and a dark rim.
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
uniform float lock = 0.0;

float line(float at, float width) {
	return 1.0 - smoothstep(width * 0.5, width, abs(at));
}

void fragment() {
	vec2 shape = vec2(1.0 / SCREEN_PIXEL_SIZE.x * SCREEN_PIXEL_SIZE.y, 1.0);
	vec2 at = (SCREEN_UV - 0.5) * shape;
	vec3 seen = texture(screen, SCREEN_UV).rgb;
	float light = dot(seen, vec3(0.35, 0.5, 0.15));
	float grain = fract(sin(dot(floor(SCREEN_UV / SCREEN_PIXEL_SIZE / 2.0) + floor(TIME * 24.0), vec2(12.9, 78.2))) * 43758.5);
	vec3 colour = vec3(0.12, 1.0, 0.35) * (pow(light, 0.75) * 1.25 + 0.03 + grain * 0.05);
	colour *= 0.88 + 0.12 * sin(SCREEN_UV.y / SCREEN_PIXEL_SIZE.y * 1.6);
	float far = length(at);
	vec3 ink = mix(vec3(0.5, 1.0, 0.6), vec3(1.0, 0.2, 0.15), step(1.0, lock));
	float blink = lock >= 1.0 ? step(0.35, fract(TIME * 7.0)) : 1.0;
	float marks = line(far - 0.31, 0.0035);
	marks += line(at.x, 0.002) * step(0.06, abs(at.y)) * step(far, 0.31);
	marks += line(at.y, 0.002) * step(0.06, abs(at.x)) * step(far, 0.31);
	// Four corners that close in on the target.
	float box = mix(0.27, 0.1, smoothstep(0.0, 1.0, lock));
	vec2 off = abs(at) - box;
	marks += (line(off.x, 0.006) * step(abs(at.y), box) * step(box * 0.55, abs(at.y)) + line(off.y, 0.006) * step(abs(at.x), box) * step(box * 0.55, abs(at.x))) * blink;
	colour = mix(colour, ink, clamp(marks, 0.0, 1.0) * 0.9);
	colour *= 1.0 - smoothstep(0.36, 0.43, far);
	COLOR = vec4(colour, 1.0);
}

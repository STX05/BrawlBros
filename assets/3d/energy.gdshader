shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
// Moving bands for wind, water and shields.

uniform vec4 color : source_color = vec4(0.6, 0.9, 1.0, 0.6);
uniform float bands = 3.0;
uniform float twist = 4.0;
uniform float speed = 2.0;
uniform float rim = 0.0;

void fragment() {
	float wave = sin((UV.x * bands + UV.y * twist - TIME * speed) * 6.28318);
	float alpha = smoothstep(-0.2, 1.0, wave);
	alpha *= smoothstep(0.0, 0.15, UV.y) * smoothstep(1.0, 0.8, UV.y);
	float facing = 1.0 - abs(dot(NORMAL, VIEW));
	alpha = mix(alpha, 0.12 + pow(facing, 2.0) + alpha * 0.25, rim);
	ALBEDO = color.rgb;
	ALPHA = clamp(alpha, 0.0, 1.0) * color.a;
}
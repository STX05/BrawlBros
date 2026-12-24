shader_type spatial;
render_mode cull_disabled, shadows_disabled;
// Wire mesh of the fence. UV is in metres. Far away it turns into an even haze
// instead of flickering.

uniform float size = 0.13;
uniform vec3 color : source_color = vec3(0.3, 0.28, 0.31);

void fragment() {
	vec2 p = mat2(vec2(0.7071, 0.7071), vec2(-0.7071, 0.7071)) * UV / size;
	vec2 wide = fwidth(p);
	vec2 off = abs(fract(p) - 0.5);
	vec2 wire = smoothstep(vec2(0.41) - wide, vec2(0.45) + wide * 0.5, off);
	float close = clamp(1.3 - max(wide.x, wide.y) * 1.6, 0.0, 1.0);
	ALBEDO = color;
	METALLIC = 0.4;
	ROUGHNESS = 0.5;
	ALPHA = mix(0.16, max(wire.x, wire.y) * 0.85, close);
}

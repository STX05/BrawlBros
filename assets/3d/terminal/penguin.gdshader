shader_type spatial;
// Vertex colours, a soft sheen on the black, and a green rim from the terminal around it.
uniform vec3 rim_colour : source_color = vec3(0.1, 1.0, 0.45);

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.42;
	SPECULAR = 0.5;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = rim_colour * rim * 0.45 + COLOR.rgb * 0.06;
}

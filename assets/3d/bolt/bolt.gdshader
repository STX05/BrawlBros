shader_type spatial;
// Sami's car. The stages reflect nothing by themselves, so the car brings its own
// surroundings: a soft sky above, dark ground below, and a bright band in between.
// Vertex colours are baked shade.

uniform vec3 colour : source_color = vec3(0.7, 0.03, 0.04);
uniform float metal : hint_range(0, 1) = 0.0;
uniform float rough : hint_range(0, 1) = 0.3;
uniform float shine : hint_range(0, 2) = 1.0;      // how much of the surroundings it shows
uniform float straight : hint_range(0, 1) = 0.05;  // ... seen straight on; at the edges it is all
uniform vec3 tint : source_color = vec3(1.0);      // colour of the reflection: that of a metal
uniform vec3 sky : source_color = vec3(0.62, 0.58, 0.74);
uniform vec3 band : source_color = vec3(1.0, 0.86, 0.78);
uniform vec3 ground : source_color = vec3(0.16, 0.10, 0.11);

vec3 surroundings(vec3 way) {
	vec3 seen = mix(ground, sky * 0.75, smoothstep(-0.10, 0.12, way.y));
	seen += band * 0.55 * exp(-pow((way.y - 0.18) * 4.5, 2.0));
	seen += band * 0.60 * smoothstep(0.72, 0.95, way.y);
	return seen;
}

void fragment() {
	ALBEDO = colour * COLOR.r;
	METALLIC = metal;
	ROUGHNESS = rough;
	SPECULAR = 0.5;
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 5.0);
	vec3 way = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz;
	EMISSION = surroundings(way) * mix(tint * straight, vec3(1.0), edge * (1.0 - rough)) * shine * COLOR.r;
}

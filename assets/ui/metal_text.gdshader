shader_type canvas_item;
// Brushed metal for headings: bright at the top, a hard line across the middle.

/// Where the letters begin and end, from the top of the label.
uniform float top = 0.0;
uniform float bottom = 30.0;

varying float at;

void vertex() {
	at = VERTEX.y;
}

void fragment() {
	float t = clamp((at - top) / (bottom - top), 0.0, 1.0);
	float shine = t < 0.52 ? mix(1.0, 0.82, t / 0.52) : mix(0.64, 0.86, (t - 0.52) / 0.48);
	COLOR.rgb *= shine;
}

shader_type canvas_item;
// Lets the red word of the logo, which is part of the menu picture, shine: a
// streak of light wanders over it, and it glows a little brighter and darker.

/// Where the word is in the picture: left, top, right, bottom.
uniform vec4 word = vec4(0.505, 0.155, 0.763, 0.304);
/// Seconds from one streak to the next.
uniform float every = 7.0;
uniform float strength : hint_range(0.0, 1.5) = 0.85;

void fragment() {
	vec4 color = texture(TEXTURE, UV);
	vec2 at = (UV - word.xy) / (word.zw - word.xy);
	if (at.x > 0.0 && at.x < 1.0 && at.y > 0.0 && at.y < 1.0) {
		// The letters are far redder than the light behind them.
		float letter = smoothstep(0.34, 0.5, color.r - max(color.g, color.b));
		float way = fract(TIME / every) / 0.75;                 // then a rest until the next one
		float streak = at.x + at.y * 0.16 - mix(-0.25, 1.4, way);
		float light = exp(-streak * streak * 110.0) * 0.6 + exp(-streak * streak * 1500.0) * 0.55;
		float breath = 0.5 - 0.5 * cos(TIME * TAU / every);
		color.rgb += letter * (vec3(1.0, 0.72, 0.78) * light * strength + color.rgb * breath * 0.16);
	}
	COLOR = color;
}

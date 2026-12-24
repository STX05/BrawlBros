shader_type spatial;
// Wet concrete with the octagon's worn markings, grates and seams, computed
// from world position. The compatibility renderer has no screen reflections, so
// the glow of the corner posts and lamps is painted on, towards the camera.

uniform vec3 concrete : source_color = vec3(0.27, 0.255, 0.265);
uniform vec3 wet : source_color = vec3(0.12, 0.115, 0.135);
uniform vec3 paint : source_color = vec3(0.6, 0.58, 0.57);
uniform vec3 glow : source_color = vec3(1.0, 0.13, 0.17);
/// From the middle to a side of the fence, in metres.
uniform float ring = 9.2;

varying vec3 world;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

float cloudy(vec2 p) {
	return noise(p) * 0.55 + noise(p * 2.3 + 7.0) * 0.28 + noise(p * 5.1 + 3.0) * 0.17;
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float stripe(float at, float width, float soft) {
	return 1.0 - smoothstep(width - soft, width + soft, abs(at));
}

void fragment() {
	vec2 p = world.xz;
	float soft = max(fwidth(p.x), fwidth(p.y)) * 0.7 + 0.004;
	// Which of the eight sides this is: "out" from the middle, "along" the side.
	float side = PI / 4.0;
	float angle = atan(p.x, -p.y);
	float local = mod(angle, side) - side * 0.5;
	float reach = length(p);
	float out_ = reach * cos(local);
	float along = reach * sin(local);
	float corner = out_ * 0.41421 - abs(along);       // to the line through the nearest corner

	float grain = cloudy(p * 1.4);
	float fine = noise(p * 22.0);
	float puddle = smoothstep(0.47, 0.66, cloudy(p * vec2(0.42, 0.6) + 11.0));
	vec3 color = mix(concrete * (0.62 + 0.5 * grain), wet, puddle * 0.75) * (0.88 + 0.24 * fine);

	// Lit from above in the middle.
	color *= 0.86 + 0.4 * exp(-reach * reach / 18.0);

	// Seams between the plates.
	float seam = max(stripe(out_ - 6.35, 0.018, soft), stripe(corner, 0.016, soft) * step(6.35, out_));
	seam = max(seam, stripe(out_ - ring + 0.55, 0.02, soft));
	color *= 1.0 - 0.75 * seam;

	// Two worn octagons, and red slashes at every other corner.
	float worn = smoothstep(0.3, 0.52, cloudy(p * 3.1 + 5.0)) * 0.75;
	float lines = stripe(out_ - 4.7, 0.045, soft);
	lines = max(lines, stripe(out_ - 5.65, 0.07, soft) * step(1.0, corner / 0.35));
	color = mix(color, paint, lines * worn);
	float slash = step(abs(out_ - 6.0), 0.16) * step(0.12, corner) * step(corner, 1.1) * step(0.5, fract((corner + out_) * 5.0));
	color = mix(color, glow * 0.55, slash * worn);

	// Grates in the middle of each side, outside the octagon.
	vec2 grate = vec2(along, out_ - 7.45);
	float inside = step(abs(grate.x), 1.95) * step(abs(grate.y), 0.75);
	float frame = inside * step(min(1.95 - abs(grate.x), 0.75 - abs(grate.y)), 0.07);
	vec2 bar = abs(fract(grate / vec2(0.09, 0.3)) - 0.5);
	float mesh = max(smoothstep(0.24, 0.3, bar.x), smoothstep(0.42, 0.45, bar.y));
	mesh = mix(mesh, 0.45, clamp(soft * 12.0, 0.0, 1.0));
	color = mix(color, mix(vec3(0.012, 0.01, 0.014), vec3(0.17, 0.16, 0.18), mesh), inside);
	color = mix(color, vec3(0.2, 0.19, 0.2), frame);

	// Light that the floor throws back.
	vec3 shine = vec3(0.0);
	float mirror = mix(0.35, 1.0, puddle) * (1.0 - inside * 0.8) * (0.65 + 0.6 * grain);
	vec2 eye = CAMERA_POSITION_WORLD.xz;
	float eye_height = CAMERA_POSITION_WORLD.y;
	vec2 wobble = vec2(noise(p * 5.0) - 0.5, noise(p * 5.0 + 9.0) - 0.5) * 0.14;
	for (int i = 0; i < 8; i++) {
		float turn = float(i) * side;
		vec2 post = vec2(sin(turn), -cos(turn)) * ring * 1.0824 * 0.96;
		vec2 way = post - eye;
		float far = length(way);
		way /= far;
		vec2 here = p + wobble - eye;
		float ahead = dot(here, way);
		float beside = abs(here.x * way.y - here.y * way.x);
		// The height on the post that this spot mirrors.
		float height = eye_height * (far - ahead) / max(ahead, 0.1);
		float seen = smoothstep(0.05, 0.4, height) * (1.0 - smoothstep(1.2, 3.4, height)) * step(ahead, far);
		shine += glow * exp(-beside * beside * 42.0) * seen * 0.8;
		// The white lamps above, further out and wider.
		float lamp = smoothstep(1.6, 4.0, height) * (1.0 - smoothstep(5.0, 13.0, height)) * step(ahead, far);
		shine += vec3(0.5, 0.56, 0.72) * exp(-beside * beside * 2.2) * lamp * 0.2;
	}
	// The strips along the fence.
	shine += glow * exp(-max(ring - out_, 0.0) * 2.4) * 0.5;
	// Outside the fence there is only dark ground.
	float outside = smoothstep(ring + 0.1, ring + 0.6, out_);
	ALBEDO = mix(color, vec3(0.05, 0.04, 0.055), outside);
	EMISSION = shine * mirror * (1.0 - outside);
	ROUGHNESS = mix(0.85, 0.42, puddle);
	SPECULAR = 0.35;
}

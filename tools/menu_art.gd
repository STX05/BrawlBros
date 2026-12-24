extends SceneTree
## Makes the main menu's button pictures in the style of the logo (black steel
## and red, bevelled, scratched, with splinters), and the icon from the logo itself.
## godot --headless --path . --script tools/menu_art.gd

const LOGO: String = "res://assets/Sources/Logo/BrawlBros.png"
const OUT: String = "res://assets/ui/"
## Pixels per unit of the menu, the button's size, and the room around it.
const SCALE: float = 2.0
const SIZE: Vector2 = Vector2(340, 50)
const ROOM: Vector2 = Vector2(40, 22)
const BEVEL: float = 3.0

const BODY: PackedVector2Array = [
	Vector2(-16, -1), Vector2(296, -1), Vector2(356, -17), Vector2(337, 6), Vector2(344, 5), Vector2(332, 27),
	Vector2(336, 28), Vector2(322, 51), Vector2(44, 51), Vector2(-34, 66), Vector2(-1, 43), Vector2(-8, 44),
	Vector2(5, 25), Vector2(1, 23), Vector2(9, 9)]
const SPLINTERS: Array[PackedVector2Array] = [
	[Vector2(-30, 14), Vector2(-15, 9), Vector2(-21, 18)], [Vector2(-22, 32), Vector2(-14, 30), Vector2(-17, 37)],
	[Vector2(-10, 60), Vector2(14, 61), Vector2(-4, 66)], [Vector2(352, 12), Vector2(368, 3), Vector2(359, 15)],
	[Vector2(345, 34), Vector2(355, 30), Vector2(349, 40)], [Vector2(332, 54), Vector2(350, 51), Vector2(338, 60)],
	[Vector2(318, -10), Vector2(330, -17), Vector2(326, -10)], [Vector2(-34, 26), Vector2(-29, 24), Vector2(-31, 29)]]

var _dice: RandomNumberGenerator = RandomNumberGenerator.new()
var _grain: FastNoiseLite = FastNoiseLite.new()


func _initialize() -> void:
	_grain.frequency = 0.05
	_grain.fractal_octaves = 4
	_button("button.png", Color(0.17, 0.17, 0.19), Color(0.045, 0.045, 0.055), Color(0.85, 0.85, 0.9), Color(0.3, 0.3, 0.34), Color(0, 0, 0, 0.6), 7.0)
	_button("button_lit.png", Color(0.95, 0.15, 0.3), Color(0.66, 0.045, 0.16), Color(1.0, 0.66, 0.72), Color(0.4, 0.0, 0.08), Color(1.0, 0.1, 0.22, 0.75), 17.0)
	_icon()
	quit()


func _button(file: String, top: Color, bottom: Color, bright: Color, dim: Color, halo: Color, reach: float) -> void:
	_dice.seed = 3
	var image: Image = Image.create_empty(int((SIZE.x + ROOM.x * 2.0) * SCALE), int((SIZE.y + ROOM.y * 2.0) * SCALE), false, Image.FORMAT_RGBA8)
	for y: int in image.get_height():
		for x: int in image.get_width():
			var at: Vector2 = (Vector2(x, y) + Vector2(0.5, 0.5)) / SCALE - ROOM
			var hit: Vector3 = _depth(BODY, at)
			var shade: Color = halo
			shade.a *= pow(clampf(1.0 + hit.x / reach, 0.0, 1.0), 2.0)
			var worn: float = _grain.get_noise_2d(x * 1.0, y * 1.0)
			hit.x -= maxf(worn - 0.18, 0.0) * 5.0 * smoothstep(6.0, 0.0, absf(hit.x))        # chipped edges
			for splinter: PackedVector2Array in SPLINTERS:
				if absf(splinter[0].x - at.x) < 30.0:
					var other: Vector3 = _depth(splinter, at)
					if other.x > hit.x:
						hit = other
			var light: float = Vector2(hit.y, hit.z).dot(Vector2(-0.45, -0.89)) * 0.5 + 0.5
			var fill: Color = top.lerp(bottom, clampf(at.y / SIZE.y + worn * 0.5, 0.0, 1.0))
			fill = fill.lightened(clampf(_grain.get_noise_2d(x * 7.0 + 900.0, y * 1.6), 0.0, 1.0) * 0.12)
			var rim: Color = dim.lerp(bright, light * light).darkened(clampf(worn * 0.9, 0.0, 0.6))
			var color: Color = rim.lerp(fill, smoothstep(BEVEL - 0.5, BEVEL + 0.4, hit.x))
			color = color.darkened(0.55 * smoothstep(1.1, 0.0, absf(hit.x - BEVEL - 0.7)))       # groove inside the bevel
			var solid: float = clampf(hit.x * SCALE + 0.5, 0.0, 1.0)
			image.set_pixel(x, y, shade.blend(Color(color, solid)))
	for i: int in 46:
		var from: Vector2 = Vector2(_dice.randf_range(5.0, SIZE.x - 10.0), _dice.randf_range(2.0, SIZE.y))
		var near_end: bool = i % 3 != 0
		if near_end:
			from.x = _dice.randf_range(6.0, 70.0) if i % 2 == 0 else _dice.randf_range(265.0, 330.0)
		var way: Vector2 = Vector2.from_angle(_dice.randf_range(-0.75, -0.4)) * _dice.randf_range(6.0, 34.0)
		_scratch(image, from, from + way, _dice.randf_range(0.35, 1.3), bright if i % 4 == 0 else bottom.darkened(0.55), 0.35 if i % 4 == 0 else 0.7)
	image.save_png(OUT + file)


## A thin wedge along a line, only where the button already is.
func _scratch(image: Image, from: Vector2, to: Vector2, width: float, color: Color, strength: float) -> void:
	var box: Rect2 = Rect2(from, Vector2.ZERO).expand(to).grow(2.0)
	for y: int in range(int((box.position.y + ROOM.y) * SCALE), int((box.end.y + ROOM.y) * SCALE)):
		for x: int in range(int((box.position.x + ROOM.x) * SCALE), int((box.end.x + ROOM.x) * SCALE)):
			if x < 0 or y < 0 or x >= image.get_width() or y >= image.get_height():
				continue
			var at: Vector2 = (Vector2(x, y) + Vector2(0.5, 0.5)) / SCALE - ROOM
			if _depth(BODY, at).x < 0.6:
				continue
			var spot: Vector2 = Geometry2D.get_closest_point_to_segment(at, from, to)
			var along: float = from.distance_to(spot) / from.distance_to(to)
			var cover: float = clampf((width * (1.0 - along) - at.distance_to(spot)) * SCALE + 0.5, 0.0, 1.0) * strength
			if cover > 0.0:
				image.set_pixel(x, y, image.get_pixel(x, y).lerp(Color(color, 1.0), cover))


## How deep `at` lies inside the shape (negative outside), and the direction out.
func _depth(shape: PackedVector2Array, at: Vector2) -> Vector3:
	var best: float = INF
	var out: Vector2 = Vector2.ZERO
	for i: int in shape.size():
		var a: Vector2 = shape[i]
		var b: Vector2 = shape[(i + 1) % shape.size()]
		var gap: float = at.distance_squared_to(Geometry2D.get_closest_point_to_segment(at, a, b))
		if gap < best:
			best = gap
			out = (b - a).orthogonal().normalized()
	var inside: bool = Geometry2D.is_point_in_polygon(at, shape)
	return Vector3(sqrt(best) * (1.0 if inside else -1.0), out.x, out.y)


## The two words of the logo above each other on a red plate.
func _icon() -> void:
	var logo: Image = Image.load_from_file(LOGO)
	logo.convert(Image.FORMAT_RGBA8)
	var words: Array[Image] = [logo.get_region(Rect2i(73, 569, 1398, 396)), logo.get_region(Rect2i(1383, 579, 1231, 386))]
	# The two words overlap a little; colour tells which one a point belongs to.
	for word: int in 2:
		for y: int in words[word].get_height():
			for x: int in range(1290 if word == 0 else 0, words[word].get_width() if word == 0 else 100):
				var color: Color = words[word].get_pixel(x, y)
				if (color.r > color.g * 1.7 and color.r > 0.2) != (word == 1):
					words[word].set_pixel(x, y, Color(0, 0, 0, 0))
	var icon: Image = Image.create_empty(512, 512, false, Image.FORMAT_RGBA8)
	for y: int in 512:
		for x: int in 512:
			var at: Vector2 = Vector2(x - 255.5, y - 255.5)
			var corner: float = (at.abs() - Vector2(176, 176)).max(Vector2.ZERO).length()
			var glow: float = clampf(1.0 - (at - Vector2(0, -70)).length() / 330.0, 0.0, 1.0)
			var plate: Color = Color(0.1, 0.03, 0.06).lerp(Color(0.86, 0.72, 0.76), glow * glow)
			if corner > 70.0:
				plate = Color(0.85, 0.13, 0.26)
			plate.a = clampf(78.5 - corner, 0.0, 1.0)
			icon.set_pixel(x, y, plate)
	for word: int in 2:
		var image: Image = words[word]
		image.resize(470, roundi(470.0 * image.get_height() / image.get_width()), Image.INTERPOLATE_LANCZOS)
		icon.blend_rect(image, Rect2i(Vector2i.ZERO, image.get_size()), Vector2i(21, 116 if word == 0 else 256))
	icon.resize(256, 256, Image.INTERPOLATE_LANCZOS)
	icon.save_png(OUT + "icon.png")

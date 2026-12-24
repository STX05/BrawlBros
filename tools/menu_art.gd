extends SceneTree
## Cuts the buttons and panels out of the templates in assets/Sources: takes out
## their sample texts and pictures and saves what the menus draw, plus the icon.
## godot --headless --path . --script tools/menu_art.gd

const SOURCES: String = "res://assets/Sources/"
const LOGO: String = SOURCES + "Logo/BrawlBros.png"
const OUT: String = "res://assets/ui/"
## The selection templates were measured on a slightly smaller copy.
const M: float = 1728.0 / 1659.0
const RED: Color = Color(1.0, 0.1, 0.24)


func _initialize() -> void:
	_main_buttons()
	_general_buttons()
	_fighter_card()
	_stage_panel()
	_fighter_panel()
	_grabber()
	_icon()
	quit()


# --- Templates ---------------------------------------------------------------

## The six buttons of the main menu have four looks: chosen, red, grey and quit.
func _main_buttons() -> void:
	var sheet: Image = _load("Main menu/Buttons.png")
	_smooth(sheet, Rect2i(832, 296, 640, 106), 10)
	_smooth(sheet, Rect2i(900, 506, 500, 106), 10)
	_smooth(sheet, Rect2i(850, 716, 612, 96), 8)
	_smooth(sheet, Rect2i(920, 1334, 460, 96), 10)
	_save(sheet.get_region(Rect2i(526, 246, 1252, 204)), "main_lit")
	_save(sheet.get_region(Rect2i(526, 458, 1252, 198)), "main_red")
	_save(sheet.get_region(Rect2i(526, 664, 1252, 198)), "main_grey")
	_save(sheet.get_region(Rect2i(526, 1283, 1252, 199)), "main_quit")


func _general_buttons() -> void:
	for file: Array in [["General/GB1.png", "button", 0.0], ["General/GB2.png", "button_lit", 0.85]]:
		var image: Image = _load(file[0]).get_region(Rect2i(109, 134, 3262, 819))
		image.resize(1305, 328, Image.INTERPOLATE_LANCZOS)
		image = _with_halo(image, 100, file[2])
		_save(image, file[1])
	# Only the glow, for a button that has the focus but is not chosen.
	var solid: Image = _load("General/GB1.png").get_region(Rect2i(109, 134, 3262, 819))
	solid.resize(1305, 328, Image.INTERPOLATE_LANCZOS)
	var glow: Image = _with_halo(solid, 100, 1.0)
	for y: int in glow.get_height():
		for x: int in glow.get_width():
			var spot: Vector2i = Vector2i(x - 100, y - 100)
			if Rect2i(Vector2i.ZERO, solid.get_size()).has_point(spot):
				var color: Color = glow.get_pixel(x, y)
				color.a *= 1.0 - solid.get_pixelv(spot).a
				glow.set_pixel(x, y, color)
	_save(glow, "button_glow")


## The roster card, the corners that lie over its photo, and a plain panel.
func _fighter_card() -> void:
	var image: Image = _load("Selection/Character_Panel.png")
	_smooth(image, _measured(284, 256, 1092, 156), 4)
	# The shoulders reach the lower edge of the frame, so that half is the upper one again.
	var photo: Rect2i = _measured(222, 488, 1216, 1501)
	for y: int in photo.size.y / 2:
		for x: int in photo.size.x:
			image.set_pixel(photo.position.x + x, photo.end.y - 1 - y, image.get_pixel(photo.position.x + x, photo.position.y + y))
	_fill(image, _measured(288, 556, 1082, 1364), 14)
	var frame: Rect2i = Rect2i(144, 145, 1439, 2013)
	_save(_scaled(_corners(image, photo), frame, 0.5), "card_corners")
	_save(_with_halo(_scaled(image, frame, 0.5), 90, 0.0), "card")
	_save(_with_halo(_scaled(image, frame, 0.5), 90, 1.0), "card_lit")
	# The same frame with nothing inside.
	_smooth(image, _measured(196, 182, 1268, 1850), 10)
	var panel: Image = _scaled(image, frame, 0.5)
	_save(panel, "panel")
	# Its four corners moved together, for small buttons and thin strips.
	var tile: Image = Image.create_empty(168, 168, false, Image.FORMAT_RGBA8)
	for corner: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:
		tile.blit_rect(panel, Rect2i(corner * (panel.get_size() - Vector2i(84, 84)), Vector2i(84, 84)), corner * 84)
	for y: int in range(24, 144):
		for x: int in range(24, 144):
			if x + y > 72 and x + y < 264:                    # clear of the two cut corners
				tile.set_pixel(x, y, Color(0.105, 0.135, 0.16).lerp(Color(0.04, 0.055, 0.07), (y - 24) / 120.0))
	_save(tile, "tile")
	_save(_with_halo(tile, 60, 1.0), "tile_lit")


func _stage_panel() -> void:
	var image: Image = _load("Selection/Stage_Selection.png")
	_smooth(image, _measured(660, 228, 892, 200), 10)          # with its corner marks: names can be longer
	var photo: Rect2i = _measured(222, 478, 1768, 958)
	var frame: Rect2i = Rect2i(144, 145, 2015, 1438)
	_save(_scaled(_corners(image, photo), frame, 0.5), "stage_corners")
	_save(_with_halo(_scaled(image, frame, 0.5), 60, 0.0), "stage")
	_save(_with_halo(_scaled(image, frame, 0.5), 60, 1.0), "stage_lit")


## The big panel with everything about a fighter. Coordinates are twice those of
## a half-size copy, hence the many `* 2`.
func _fighter_panel() -> void:
	var image: Image = _load("Selection/Character_Stats.png")
	for y: int in range(82, 128):                           # the badge leans, and so does its text
		var left: int = roundi(233.0 - (y - 86) * 0.27)
		_smooth(image, Rect2i(left * 2, y * 2, (297 - left) * 2, 2), 4)
	_smooth(image, Rect2i(340 * 2, 82 * 2, 106 * 2, 25 * 2), 6)
	_smooth(image, Rect2i(244 * 2, 154 * 2, 374 * 2, 68 * 2), 8)
	_smooth(image, Rect2i(248 * 2, 750 * 2, 367 * 2, 92 * 2), 6)
	_smooth(image, Rect2i(248 * 2, 884 * 2, 367 * 2, 119 * 2), 6)
	_smooth(image, Rect2i(374 * 2, 1044 * 2, 116 * 2, 32 * 2), 6)
	for y: int in range(584 * 2, 701 * 2):                  # arms at the lower edge of the photo
		for x: int in range(262 * 2, 602 * 2):
			var color: Color = image.get_pixel(x, 974 * 2 - y)
			if color.r - color.g < 0.12:                    # the upper part is lighter
				color = Color(color.darkened(0.42), color.a)
			image.set_pixel(x, y, color)
	_fill(image, Rect2i(270 * 2, 286 * 2, 324 * 2, 402 * 2), 60)
	# A shorter photo leaves room for the names of the moves: 60 rows move down.
	var tall: Image = Image.create_empty(image.get_width(), image.get_height(), false, Image.FORMAT_RGBA8)
	var width: int = image.get_width()
	tall.blit_rect(image, Rect2i(0, 0, width, 430 * 2), Vector2i.ZERO)
	tall.blit_rect(image, Rect2i(0, 490 * 2, width, 455 * 2), Vector2i(0, 430 * 2))
	# The shine on the frame runs across the cut, so blend one into the other.
	for y: int in range(385 * 2, 430 * 2):
		for x: int in width:
			tall.set_pixel(x, y, image.get_pixel(x, y).lerp(image.get_pixel(x, y + 60 * 2), smoothstep(385.0 * 2, 430.0 * 2, y)))
	for part: int in 2:
		tall.blit_rect(image, Rect2i(0, 915 * 2, width, 30 * 2), Vector2i(0, (885 + part * 30) * 2))
	tall.blit_rect(image, Rect2i(0, 945 * 2, width, 207 * 2), Vector2i(0, 945 * 2))
	_save(tall.get_region(Rect2i(156 * 2, 40 * 2, 534 * 2, 1074 * 2)), "fighter_panel")
	var outline: PackedVector2Array = [Vector2(342, 66), Vector2(317, 127), Vector2(298, 142), Vector2(184, 142), Vector2(214, 78), Vector2(229, 66)]
	var badge: Image = tall.get_region(Rect2i(184 * 2, 66 * 2, 158 * 2, 76 * 2))
	for y: int in badge.get_height():
		for x: int in badge.get_width():
			if not Geometry2D.is_point_in_polygon(Vector2(x, y) / 2.0 + Vector2(184, 66), outline):
				badge.set_pixel(x, y, Color(0, 0, 0, 0))
	_save(badge, "badge")
	var plate: Image = tall.get_region(Rect2i(324 * 2, 1032 * 2, 216 * 2, 55 * 2))
	for y: int in plate.get_height():                       # only the plate, not the panel behind its corners
		for x: int in plate.get_width():
			if x + y < 38 or (plate.get_width() - x) + (plate.get_height() - y) < 38:
				plate.set_pixel(x, y, Color(0, 0, 0, 0))
	plate.adjust_bcs(1.25, 1.0, 1.1)
	_save(_with_halo(plate, 40, 1.0), "plate_lit")


## The handle of a slider: a piece of a red button.
func _grabber() -> void:
	var image: Image = Image.create_empty(44, 60, false, Image.FORMAT_RGBA8)
	for y: int in 60:
		for x: int in 44:
			var at: Vector2 = (Vector2(x, y) + Vector2(0.5, 0.5) - Vector2(22, 30)).abs()
			var deep: float = minf(minf(22.0 - at.x, 30.0 - at.y), (22.0 + 30.0 - 12.0 - at.x - at.y) * 0.7071)
			var color: Color = Color(0.62, 0.67, 0.72).lerp(Color(0.3, 0.34, 0.39), y / 60.0)
			if deep > 5.0:
				color = Color(0.09, 0.04, 0.06)
			if deep > 9.0:
				color = Color(0.95, 0.2, 0.32)
			image.set_pixel(x, y, Color(color, clampf(deep, 0.0, 1.0)))
	image.resize(22, 30, Image.INTERPOLATE_LANCZOS)
	_save(image, "grabber")


# --- Retouching --------------------------------------------------------------

func _load(file: String) -> Image:
	var image: Image = Image.load_from_file(SOURCES + file)
	image.convert(Image.FORMAT_RGBA8)
	return image


func _save(image: Image, file: String) -> void:
	image.save_png(OUT + file + ".png")


func _measured(x: int, y: int, width: int, height: int) -> Rect2i:
	return Rect2i(Rect2(x * M, y * M, width * M, height * M))


func _scaled(image: Image, frame: Rect2i, by: float) -> Image:
	var part: Image = image.get_region(frame)
	part.resize(roundi(frame.size.x * by), roundi(frame.size.y * by), Image.INTERPOLATE_LANCZOS)
	return part


## Replaces a part, row by row, by a blend of what is to its left and right.
func _smooth(image: Image, part: Rect2i, sample: int) -> void:
	for y: int in range(part.position.y, part.end.y):
		var left: Color = _average(image, Rect2i(part.position.x - sample, y - 1, sample, 3))
		var right: Color = _average(image, Rect2i(part.end.x, y - 1, sample, 3))
		for x: int in range(part.position.x, part.end.x):
			image.set_pixel(x, y, left.lerp(right, float(x - part.position.x) / part.size.x))


## Fills a part with a soft gradient like the empty photo frames have.
func _fill(image: Image, part: Rect2i, feather: int) -> void:
	for y: int in range(part.position.y, part.end.y):
		for x: int in range(part.position.x, part.end.x):
			var at: Vector2 = Vector2(x - part.position.x, y - part.position.y) / Vector2(part.size)
			var color: Color = Color(0.165, 0.205, 0.235).lerp(Color(0.06, 0.08, 0.1), clampf(at.y * 0.8 + at.x * 0.2, 0.0, 1.0))
			var edge: int = mini(mini(x - part.position.x, part.end.x - 1 - x), mini(y - part.position.y, part.end.y - 1 - y))
			var old: Color = image.get_pixel(x, y)
			image.set_pixel(x, y, old.lerp(color, smoothstep(0.0, 1.0, float(edge) / feather)))


func _average(image: Image, part: Rect2i) -> Color:
	var sum: Color = Color(0, 0, 0, 0)
	for y: int in range(part.position.y, part.end.y):
		for x: int in range(part.position.x, part.end.x):
			sum += image.get_pixel(x, y)
	return sum / float(part.size.x * part.size.y)


## Only the red lines around a photo, to lay over the picture that is put there.
func _corners(image: Image, photo: Rect2i) -> Image:
	var lines: Image = Image.create_empty(image.get_width(), image.get_height(), false, Image.FORMAT_RGBA8)
	for y: int in range(photo.position.y, photo.end.y):
		for x: int in range(photo.position.x, photo.end.x):
			var color: Color = image.get_pixel(x, y)
			var red: float = clampf((color.r - maxf(color.g, color.b) - 0.08) * 2.4, 0.0, 1.0)
			if red > 0.0:
				lines.set_pixel(x, y, Color(color, red))
	return lines


## Adds room around a picture, with a red glow that follows its outline.
func _with_halo(image: Image, room: int, strength: float) -> Image:
	var size: Vector2i = image.get_size() + Vector2i(room, room) * 2
	var result: Image = Image.create_empty(size.x, size.y, false, Image.FORMAT_RGBA8)
	if strength > 0.0:
		var shape: Image = Image.create_empty(size.x, size.y, false, Image.FORMAT_RGBA8)
		shape.fill(Color(RED, 0.0))
		shape.blit_rect(image, Rect2i(Vector2i.ZERO, image.get_size()), Vector2i(room, room))
		shape.resize(maxi(size.x * 3 / room, 4), maxi(size.y * 3 / room, 4), Image.INTERPOLATE_LANCZOS)
		shape.resize(size.x, size.y, Image.INTERPOLATE_CUBIC)
		for y: int in size.y:
			for x: int in size.x:
				# Nothing may be left at the very edge, or the glow ends in a line.
				var edge: float = mini(mini(x, size.x - 1 - x), mini(y, size.y - 1 - y)) / float(room)
				result.set_pixel(x, y, Color(RED, clampf(shape.get_pixel(x, y).a * 1.7, 0.0, 1.0) * strength * smoothstep(0.0, 0.8, edge)))
	result.blend_rect(image, Rect2i(Vector2i.ZERO, image.get_size()), Vector2i(room, room))
	return result


# --- Icon --------------------------------------------------------------------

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

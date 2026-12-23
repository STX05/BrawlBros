class_name Backdrop
extends Node2D
## Code-drawn dusk temple courtyard. y = 0 is the floor line.

enum Layer { SKY, FAR_HILLS, NEAR_HILLS, TEMPLE, FLOOR }

const HALF_WIDTH: float = 2200.0

@export var layer: Layer = Layer.SKY
## 0 = moves with the floor, 1 = stays glued to the camera.
@export_range(0.0, 1.0) var depth: float = 0.0


func _process(_delta: float) -> void:
	var camera: Camera2D = get_viewport().get_camera_2d()
	if camera:
		position.x = camera.get_screen_center_position().x * depth


func _draw() -> void:
	match layer:
		Layer.SKY:
			_draw_sky()
		Layer.FAR_HILLS:
			_draw_hills(-250.0, 120.0, 0.0021, Color("6d3f63"), Color("a35a63"))
		Layer.NEAR_HILLS:
			_draw_hills(-120.0, 85.0, 0.0037, Color("3d2849"), Color("6b3a56"))
		Layer.TEMPLE:
			_draw_temple()
		Layer.FLOOR:
			_draw_floor()


func _gradient(top: float, bottom: float, from: Color, to: Color) -> void:
	draw_polygon(
		PackedVector2Array([
			Vector2(-HALF_WIDTH, top), Vector2(HALF_WIDTH, top),
			Vector2(HALF_WIDTH, bottom), Vector2(-HALF_WIDTH, bottom),
		]),
		PackedColorArray([from, from, to, to]))


func _draw_sky() -> void:
	_gradient(-1300, -520, Color("1b1838"), Color("5a2f5e"))
	_gradient(-520, -190, Color("5a2f5e"), Color("e0785a"))
	_gradient(-190, 40, Color("e0785a"), Color("f7c27a"))
	var sun: Vector2 = Vector2(250, -330)
	for i: int in 6:
		draw_circle(sun, 230.0 - i * 24.0, Color(1.0, 0.75, 0.45, 0.06))
	draw_circle(sun, 98.0, Color("ffe3a8"))
	for band: Array in [[-560.0, -420.0, 380.0], [420.0, -505.0, 460.0], [-120.0, -270.0, 300.0], [760.0, -300.0, 340.0], [-900.0, -330.0, 420.0]]:
		_draw_cloud(Vector2(band[0], band[1]), band[2])


func _draw_cloud(at: Vector2, width: float) -> void:
	for i: int in 3:
		var half: float = width * (0.5 - i * 0.11)
		var y: float = at.y - i * 9.0
		var points: PackedVector2Array = []
		for k: int in 25:
			var angle: float = TAU * k / 24.0
			points.append(Vector2(at.x + i * 24.0 + cos(angle) * half, y + sin(angle) * 9.0))
		draw_colored_polygon(points.slice(0, 24), Color(1.0, 0.68, 0.55, 0.2))


func _draw_hills(base: float, height: float, frequency: float, ridge: Color, foot: Color) -> void:
	var x: float = -HALF_WIDTH
	while x < HALF_WIDTH:
		var a: float = _hill(x, base, height, frequency)
		var b: float = _hill(x + 40.0, base, height, frequency)
		draw_polygon(
			PackedVector2Array([Vector2(x, a), Vector2(x + 40, b), Vector2(x + 40, 20), Vector2(x, 20)]),
			PackedColorArray([ridge, ridge, foot, foot]))
		x += 40.0


func _hill(x: float, base: float, height: float, frequency: float) -> float:
	return base - height * (0.6 * sin(x * frequency) + 0.3 * sin(x * frequency * 2.7 + 1.3) + 0.15 * absf(sin(x * frequency * 6.1)))


func _draw_temple() -> void:
	var dark: Color = Color("22182f")
	_draw_pagoda(-820.0, 1.0, dark)
	_draw_pagoda(900.0, 1.25, dark)
	_draw_gate(0.0, Color("8c2f35"), Color("5d1f2c"))
	# Courtyard wall with lanterns.
	draw_rect(Rect2(-HALF_WIDTH, -72, HALF_WIDTH * 2, 82), Color("3a2b41"))
	draw_rect(Rect2(-HALF_WIDTH, -86, HALF_WIDTH * 2, 18), Color("1f1729"))
	var x: float = -1950.0
	while x <= 1950.0:
		draw_rect(Rect2(x - 13, -104, 26, 114), Color("2b2035"))
		if absf(x) > 260.0:
			for i: int in 4:
				draw_circle(Vector2(x, -124), 52.0 - i * 11.0, Color(1.0, 0.62, 0.25, 0.07))
			draw_rect(Rect2(x - 11, -140, 22, 32), Color("ffc46b"))
			draw_rect(Rect2(x - 16, -146, 32, 7), Color("1f1729"))
			draw_rect(Rect2(x - 14, -110, 28, 6), Color("1f1729"))
		x += 325.0


func _draw_pagoda(x: float, size: float, color: Color) -> void:
	for tier: int in 4:
		var y: float = -60.0 - tier * 92.0 * size
		var half: float = (150.0 - tier * 26.0) * size
		draw_rect(Rect2(x - half * 0.62, y - 70 * size, half * 1.24, 76 * size), color)
		draw_colored_polygon(PackedVector2Array([
			Vector2(x - half * 1.25, y - 58 * size), Vector2(x - half * 0.95, y - 66 * size),
			Vector2(x - half * 0.5, y - 100 * size), Vector2(x + half * 0.5, y - 100 * size),
			Vector2(x + half * 0.95, y - 66 * size), Vector2(x + half * 1.25, y - 58 * size),
			Vector2(x + half * 0.95, y - 52 * size), Vector2(x - half * 0.95, y - 52 * size),
		]), color.lightened(0.05))
		for side: float in [-0.3, 0.0, 0.3]:
			draw_rect(Rect2(x + half * side - 6, y - 42 * size, 12, 22 * size), Color(1.0, 0.7, 0.35, 0.75))
	draw_line(Vector2(x, -60 - 380 * size), Vector2(x, -60 - 440 * size), color, 6.0)


func _draw_gate(x: float, red: Color, shade: Color) -> void:
	for side: float in [-1.0, 1.0]:
		var foot: float = x + side * 190.0
		var head: float = x + side * 168.0
		draw_colored_polygon(PackedVector2Array([
			Vector2(foot - 17, 8), Vector2(head - 14, -330), Vector2(head + 14, -330), Vector2(foot + 17, 8),
		]), red)
		draw_rect(Rect2(foot - 24, -26, 48, 34), Color("1f1729"))
	draw_rect(Rect2(x - 205, -270, 410, 24), red)
	draw_rect(Rect2(x - 16, -322, 32, 56), shade)
	draw_colored_polygon(PackedVector2Array([
		Vector2(x - 262, -366), Vector2(x, -346), Vector2(x + 262, -366),
		Vector2(x + 246, -324), Vector2(x, -316), Vector2(x - 246, -324),
	]), red)
	draw_polyline(PackedVector2Array([Vector2(x - 268, -372), Vector2(x, -350), Vector2(x + 268, -372)]), Color("1f1729"), 14.0)


func _draw_floor() -> void:
	_gradient(-10, 60, Color("80604f"), Color("6d5049"))
	_gradient(60, 420, Color("6d5049"), Color("2e2230"))
	draw_line(Vector2(-HALF_WIDTH, -9), Vector2(HALF_WIDTH, -9), Color("b98a63"), 3.0)
	var line: Color = Color(0.13, 0.09, 0.14, 0.45)
	for y: float in [14.0, 48.0, 98.0, 168.0, 260.0]:
		draw_line(Vector2(-HALF_WIDTH, y), Vector2(HALF_WIDTH, y), line, 2.0)
	var x: float = -HALF_WIDTH
	while x <= HALF_WIDTH:
		draw_line(Vector2(x, -8), Vector2(x * 1.7, 420), line, 2.0)
		x += 110.0
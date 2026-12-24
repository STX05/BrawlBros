class_name StatBar
extends Control
## Slanted health / meter bar. Drains toward the screen edge, with a damage trail.

const STEEL: Color = Color(0.5, 0.55, 0.61)
const GROOVE: Color = Color(0.035, 0.04, 0.055)
const EMPTY: Color = Color(0.12, 0.145, 0.175)
const TRAIL: Color = Color(1.0, 0.82, 0.84)

@export var fill: Color = Color("f2b33d")
@export var full_color: Color = Color("ffffff")
## Player 2 bars are mirrored.
@export var mirrored: bool = false
## Glow with full_color once the bar is full (special meter).
@export var highlight_full: bool = false
@export var slant: float = 14.0

var ratio: float = 1.0
var _trail: float = 1.0
var _trail_wait: float = 0.0
var _clock: float = 0.0


func set_ratio(value: float) -> void:
	if value < ratio:
		_trail_wait = 0.45
	ratio = clampf(value, 0.0, 1.0)
	# Spending meter is not damage, so only health bars leave a trail.
	_trail = ratio if highlight_full else maxf(_trail, ratio)
	queue_redraw()


func _process(delta: float) -> void:
	_clock += delta
	_trail_wait -= delta
	if _trail > ratio and _trail_wait <= 0.0:
		_trail = move_toward(_trail, ratio, delta * 0.7)
		queue_redraw()
	elif highlight_full and ratio >= 1.0:
		queue_redraw()


func _draw() -> void:
	draw_colored_polygon(_slab(1.0, 5.0), STEEL)
	draw_colored_polygon(_slab(1.0, 3.5), GROOVE)
	draw_colored_polygon(_slab(1.0, 0.0), EMPTY)
	if _trail > ratio:
		draw_colored_polygon(_slab(_trail, 0.0), TRAIL)
	if ratio > 0.002:
		var color: Color = fill
		if highlight_full and ratio >= 1.0:
			color = fill.lerp(full_color, 0.5 + 0.5 * sin(_clock * 9.0))
		draw_colored_polygon(_slab(ratio, 0.0), color)
		draw_colored_polygon(_slab(ratio, 0.0, 0.42), color.lightened(0.22))


## The filled part is anchored at the inner (centre-screen) end.
## `down` below 1 leaves only the upper part, for the shine.
func _slab(amount: float, grow: float, down: float = 1.0) -> PackedVector2Array:
	var left: float = size.x * (1.0 - amount)
	var points: PackedVector2Array = [
		Vector2(left - grow, -grow), Vector2(size.x + grow, -grow),
		Vector2(size.x + slant * down + grow, size.y * down + grow), Vector2(left + slant * down - grow, size.y * down + grow),
	]
	if mirrored:
		for i: int in points.size():
			points[i].x = size.x - points[i].x
	return points
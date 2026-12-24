class_name SplitMeter
extends StatBar
## Special meter in two halves: the first one pays for a special, both together
## for the ultimate.

const READY: Color = Color("ffd75e")
const HOT: Color = Color("ff7a3c")
const GAP: float = 12.0


func _process(delta: float) -> void:
	_clock += delta
	if ratio >= 0.5:
		queue_redraw()


func _draw() -> void:
	var pulse: float = 0.5 + 0.5 * sin(_clock * 9.0)
	for half: int in 2:
		draw_colored_polygon(_part(half, 1.0, 4.0), STEEL)
	for half: int in 2:
		draw_colored_polygon(_part(half, 1.0, 2.8), GROOVE)
	for half: int in 2:
		draw_colored_polygon(_part(half, 1.0, 0.0), EMPTY)
		var filled: float = clampf(ratio * 2.0 - half, 0.0, 1.0)
		if filled <= 0.004:
			continue
		var color: Color = fill if half == 0 else HOT.darkened(0.15)
		if ratio >= 1.0:
			color = HOT.lerp(Color.WHITE, 0.55 * pulse)
		elif half == 0 and ratio >= 0.5:
			color = READY.lerp(Color.WHITE, 0.35 * pulse)
		draw_colored_polygon(_part(half, filled, 0.0), color)


## One half (0 = the inner one), filled up to `amount`. Fills outward like the bar.
func _part(half: int, amount: float, grow: float) -> PackedVector2Array:
	var width: float = (size.x - GAP) / 2.0
	var right: float = size.x - half * (width + GAP)
	var left: float = right - width * amount
	var points: PackedVector2Array = [
		Vector2(left - grow, -grow), Vector2(right + grow, -grow),
		Vector2(right + slant + grow, size.y + grow), Vector2(left + slant - grow, size.y + grow),
	]
	if mirrored:
		for i: int in points.size():
			points[i].x = size.x - points[i].x
	return points

class_name RoundPips
extends Control
## Little diamonds that light up for each round won.

@export var mirrored: bool = false

var won: int = 0


func set_won(value: int) -> void:
	won = value
	queue_redraw()


func _draw() -> void:
	for i: int in Game.ROUNDS_TO_WIN:
		var x: float = 14.0 + i * 32.0
		if not mirrored:
			x = size.x - x
		var center: Vector2 = Vector2(x, size.y / 2.0)
		_diamond(center, 12.0, Color(0.06, 0.05, 0.1))
		_diamond(center, 8.0, Color("ffc85c") if i < won else Color(0.3, 0.24, 0.34))


func _diamond(at: Vector2, r: float, color: Color) -> void:
	draw_colored_polygon(PackedVector2Array([
		at + Vector2(0, -r), at + Vector2(r, 0), at + Vector2(0, r), at + Vector2(-r, 0),
	]), color)
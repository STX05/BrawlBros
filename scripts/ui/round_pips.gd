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
		_diamond(center, 13.0, StatBar.STEEL)
		_diamond(center, 11.0, StatBar.GROOVE)
		_diamond(center, 8.0, Color(0.95, 0.2, 0.32) if i < won else StatBar.EMPTY)


func _diamond(at: Vector2, r: float, color: Color) -> void:
	draw_colored_polygon(PackedVector2Array([
		at + Vector2(0, -r), at + Vector2(r, 0), at + Vector2(0, r), at + Vector2(-r, 0),
	]), color)
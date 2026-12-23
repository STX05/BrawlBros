class_name HitSpark
extends Node2D
## Code-drawn impact burst.

const LIFE: float = 0.26

var strength: float = 1.0
var blocked: bool = false

var _age: float = 0.0
var _angles: PackedFloat32Array = []


func _ready() -> void:
	for i: int in 9:
		_angles.append(TAU * i / 9.0 + randf_range(-0.25, 0.25))


func _process(delta: float) -> void:
	_age += delta
	if _age >= LIFE:
		queue_free()
	queue_redraw()


func _draw() -> void:
	var t: float = _age / LIFE
	var size: float = 46.0 + 34.0 * strength
	var color: Color = Color(0.55, 0.85, 1.0) if blocked else Color(1.0, 0.72, 0.2)
	color.a = 1.0 - t
	draw_arc(Vector2.ZERO, size * (0.35 + t * 0.7), 0.0, TAU, 28, color, 5.0 * (1.0 - t) + 1.0, true)
	if not blocked:
		for angle: float in _angles:
			var dir: Vector2 = Vector2.from_angle(angle)
			var side: Vector2 = dir.orthogonal() * 6.0 * (1.0 - t)
			var near: Vector2 = dir * size * t * 0.6
			var far: Vector2 = dir * size * (0.5 + t * 0.8)
			draw_colored_polygon(PackedVector2Array([near + side, far, near - side]), color)
	draw_circle(Vector2.ZERO, size * 0.32 * (1.0 - t), Color(1, 1, 1, 1.0 - t))
class_name Hurtbox
extends Area2D
## The part of a fighter that can be hit.

@export var fighter: Fighter
@export var shape: CollisionShape2D


func set_height(height: float) -> void:
	var rect: RectangleShape2D = shape.shape
	if not is_equal_approx(rect.size.y, height):
		rect.size.y = height
		shape.position.y = -height / 2.0
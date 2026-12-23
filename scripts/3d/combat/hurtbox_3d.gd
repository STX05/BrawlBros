class_name Hurtbox3D
extends Area3D
## The part of a 3D fighter that can be hit.

@export var fighter: Fighter3D
@export var shape: CollisionShape3D


## Height in 2D pixels, like Fighter3D.STAND_HEIGHT.
func set_height(pixels: float) -> void:
	var box: BoxShape3D = shape.shape
	var metres: float = pixels * WorldScale.M
	if not is_equal_approx(box.size.y, metres):
		box.size.y = metres
		shape.position.y = metres / 2.0


func height() -> float:
	return (shape.shape as BoxShape3D).size.y
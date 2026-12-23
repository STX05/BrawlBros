class_name WorldScale
extends RefCounted
## The one place where 2D numbers become 3D ones. Fighter data stays in the
## 2D game's pixels (y down); the 3D world uses metres (y up).

const M: float = 0.0075


## A point relative to a fighter's feet, for someone facing right (1) or left (-1).
static func point(pixels: Vector2, facing: int = 1) -> Vector3:
	return Vector3(pixels.x * facing * M, -pixels.y * M, 0.0)


static func size(pixels: Vector2, depth: float) -> Vector3:
	return Vector3(pixels.x * M, pixels.y * M, depth)
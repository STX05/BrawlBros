class_name Box3D
extends RefCounted
## Whether two boxes touch that only ever turn around the vertical axis. The physics
## engine knows that, too, but only once per frame, and online a tick may have to be
## played again. Boxes are the shapes of hitboxes, hurtboxes and projectiles.

## Upper and lower hits meet in exactly the same height (HitHeight.reach). They touch there,
## whatever the rounding says (metres).
const EDGE: float = 0.001

var _middle: Vector3
var _half: Vector3
## Where the box's own X and Z point, flat on the floor.
var _along: Vector2
var _across: Vector2


## The box of `shape`, whose parent stands at `place` and is turned by `yaw`.
func _init(place: Vector3, yaw: float, shape: CollisionShape3D) -> void:
	_along = Vector2(cos(yaw), -sin(yaw))
	_across = Vector2(sin(yaw), cos(yaw))
	var spot: Vector3 = shape.position
	var flat: Vector2 = _along * spot.x + _across * spot.z
	_middle = place + Vector3(flat.x, spot.y, flat.y)
	_half = (shape.shape as BoxShape3D).size / 2.0


func touches(other: Box3D) -> bool:
	var gap: Vector3 = other._middle - _middle
	if absf(gap.y) > _half.y + other._half.y + EDGE:
		return false
	var flat: Vector2 = Vector2(gap.x, gap.z)
	for side: Vector2 in [_along, _across, other._along, other._across]:
		if absf(flat.dot(side)) > _reach(side) + other._reach(side):
			return false
	return true


## Half of its length, seen along this direction.
func _reach(side: Vector2) -> float:
	return absf(_along.dot(side)) * _half.x + absf(_across.dot(side)) * _half.z

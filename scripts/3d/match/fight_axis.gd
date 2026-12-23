class_name FightAxis
extends RefCounted
## The line between the two fighters, seen from the camera. It turns when they
## step around each other; left and right on the keyboard always follow it.

## Closer than this (metres) the line is too short to tell its direction.
const TOO_CLOSE: float = 0.4

## Screen right, flat on the floor.
var right: Vector3 = Vector3.RIGHT
## Toward the camera.
var depth: Vector3:
	get:
		return right.cross(Vector3.UP)


func reset() -> void:
	right = Vector3.RIGHT


## Keeps its side, so jumping over somebody never flips the camera.
func follow(from: Vector3, to: Vector3) -> void:
	var line: Vector3 = flat(to - from)
	if line.length() < TOO_CLOSE:
		return
	line = line.normalized()
	right = line if line.dot(right) >= 0.0 else -line


static func flat(vector: Vector3) -> Vector3:
	return Vector3(vector.x, 0, vector.z)


## Turn around the vertical axis that points a node's +X along `direction`.
static func yaw_of(direction: Vector3) -> float:
	return atan2(-direction.z, direction.x)

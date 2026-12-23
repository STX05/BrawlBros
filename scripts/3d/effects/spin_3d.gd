class_name Spin3D
extends Node3D
## Turns forever. Used by orbs, tornados and gun barrels.

@export var turns_per_second: Vector3 = Vector3(0, 1, 0)


func _process(delta: float) -> void:
	rotation += turns_per_second * TAU * delta
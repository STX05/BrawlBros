class_name AnimClip
extends Resource
## A short animation: an ordered pick of frames from one sprite sheet row.

@export var row: StringName
@export var frames: PackedInt32Array = PackedInt32Array([0])
@export var fps: float = 10.0
@export var loop: bool = false


func duration() -> float:
	return frames.size() / fps
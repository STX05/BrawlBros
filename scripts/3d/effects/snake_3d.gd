class_name Snake3D
extends Node3D
## A row of balls that follow each other in waves along -X, the way it came.

@export var links: Array[Node3D] = []
@export var gap: float = 0.13
@export var swing: float = 0.16
@export var speed: float = 14.0

var _clock: float = 0.0


func _process(delta: float) -> void:
	_clock += delta
	for i: int in links.size():
		var back: float = i * gap
		links[i].position = Vector3(-back, sin(_clock * speed * 0.5 - i * 0.5) * 0.03, sin(_clock * speed - i * 0.75) * swing)

class_name BombDrop3D
extends Node3D
## Red smoke on the floor, and the bomb that comes down on it at `lands_at`.

@export var bomb: Node3D
@export var lands_at: float = 1.9
@export var fall_time: float = 0.42
@export var fall_height: float = 9.0

var _age: float = 0.0


func _ready() -> void:
	bomb.visible = false


func _process(delta: float) -> void:
	_age += delta
	var left: float = clampf((lands_at - _age) / fall_time, 0.0, 1.0)
	bomb.visible = left < 1.0
	bomb.position.y = left * fall_height

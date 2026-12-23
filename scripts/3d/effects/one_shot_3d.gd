class_name OneShot3D
extends Node3D
## Plays its particles once, fades its light and flash mesh, then frees itself.

@export var life: float = 0.6
@export var flash_time: float = 0.12

var strength: float = 1.0


func _ready() -> void:
	scale = Vector3.ONE * strength
	for child: Node in get_children():
		if child is GPUParticles3D:
			(child as GPUParticles3D).restart()
		elif child is OmniLight3D:
			create_tween().tween_property(child, ^"light_energy", 0.0, flash_time * 1.6)
		elif child is MeshInstance3D:
			create_tween().tween_property(child, ^"scale", Vector3.ONE * 0.01, flash_time)
	get_tree().create_timer(life, false).timeout.connect(queue_free)
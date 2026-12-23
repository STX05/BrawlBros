class_name Arena3D
extends Node3D
## A courtyard with scenery on all four sides, because the camera circles the
## fighters: whatever stands between them and the camera is hidden, and the
## light turns with the view so faces are never in the dark.

## Props nearer to the camera than this share of the way to the fighters vanish.
const CLEAR_SHARE: float = 0.85

@export var lights: Node3D
@export var yard: Node3D


func _process(_delta: float) -> void:
	var camera: Camera3D = get_viewport().get_camera_3d()
	if camera == null:
		return
	var ahead: Vector3 = FightAxis.flat(-camera.global_basis.z).normalized()
	lights.rotation.y = atan2(-ahead.x, -ahead.z)
	var fight: float = _way_to_fight(camera)
	for prop: Node3D in yard.get_children():
		prop.visible = (prop.global_position - camera.global_position).dot(ahead) > fight * CLEAR_SHARE


func _way_to_fight(camera: Camera3D) -> float:
	var fight_camera: FightCamera3D = camera as FightCamera3D
	return fight_camera.distance if fight_camera else 0.0

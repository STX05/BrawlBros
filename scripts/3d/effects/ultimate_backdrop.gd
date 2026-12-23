class_name UltimateBackdrop
extends MeshInstance3D
## Dark wall of speed lines behind the star of an ultimate.


func setup(star: Vector3, eye: Vector3, accent: Color, behind: float) -> void:
	var away: Vector3 = (star - eye) * Vector3(1, 0, 1)
	position = star + away.normalized() * behind + Vector3(0, 1.2, 0)
	rotation.y = atan2(-away.x, -away.z)
	var look: ShaderMaterial = material_override.duplicate()
	look.set_shader_parameter(&"accent", accent)
	material_override = look
	create_tween().tween_method(func(value: float) -> void: look.set_shader_parameter(&"strength", value), 0.0, 1.0, 0.22)

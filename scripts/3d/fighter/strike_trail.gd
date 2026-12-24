class_name StrikeTrail
extends MeshInstance3D
## Ribbon swept by a weapon, fist or foot while an attack is live.

const LIFE: float = 0.13

var rig: Skeleton3D
var bone: int = -1
var from: float = 0.0
var to: float = 0.1
var color: Color = Color.WHITE
var emitting: bool = false

var _mesh: ImmediateMesh = ImmediateMesh.new()
var _points: Array[Array] = []      # [inner, outer, age]


func _ready() -> void:
	mesh = _mesh
	top_level = true
	global_transform = Transform3D.IDENTITY
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.vertex_color_use_as_albedo = true
	material_override = material


func clear() -> void:
	_points.clear()
	_mesh.clear_surfaces()


func update(delta: float) -> void:
	for point: Array in _points:
		point[2] += delta
	while not _points.is_empty() and _points[0][2] > LIFE:
		_points.pop_front()
	if emitting and bone >= 0:
		# Straight from the pose: attachments only follow on the next frame.
		var here: Transform3D = rig.get_global_transform_interpolated() * rig.get_bone_global_pose(bone)
		_points.append([here * Vector3(0, 0, from), here * Vector3(0, 0, to), 0.0])
	_mesh.clear_surfaces()
	if _points.size() < 2:
		return
	_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for point: Array in _points:
		var fade: float = 1.0 - point[2] / LIFE
		_mesh.surface_set_color(Color(color, 0.0))
		_mesh.surface_add_vertex(point[0])
		_mesh.surface_set_color(Color(color, color.a * fade))
		_mesh.surface_add_vertex(point[1])
	_mesh.surface_end()
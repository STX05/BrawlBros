class_name Chain3D
extends MultiMeshInstance3D
## A chain that hangs between two points, both in the parent's space.

const PITCH: float = 0.085
const MOST: int = 40

@export var sag: float = 0.06


func _ready() -> void:
	multimesh = multimesh.duplicate()
	multimesh.instance_count = MOST


func span(from: Vector3, to: Vector3) -> void:
	var way: Vector3 = to - from
	var count: int = clampi(ceili(way.length() / PITCH), 1, MOST)
	multimesh.visible_instance_count = count
	var ahead: Vector3 = way.normalized()
	var side: Vector3 = ahead.cross(Vector3.UP if absf(ahead.y) < 0.95 else Vector3.RIGHT).normalized()
	var turn: Basis = Basis(ahead, side, ahead.cross(side))
	for i: int in count:
		var share: float = (i + 0.5) / count
		var spot: Vector3 = from + way * share - Vector3(0, sag * 4.0 * share * (1.0 - share), 0)
		multimesh.set_instance_transform(i, Transform3D(turn * Basis(Vector3.RIGHT, PI / 2.0 * (i % 2)), spot))

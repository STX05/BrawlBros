class_name Grass3D
extends MultiMeshInstance3D
## Tall grass around an open place, but not on the side that is filmed from.

@export var blades: int = 1500
@export var clearing: float = 5.2
@export var reach: float = 14.0
@export var tall: float = 0.75
@export var front: float = 1.5


func _ready() -> void:
	multimesh = multimesh.duplicate()
	multimesh.instance_count = blades
	var chance: RandomNumberGenerator = RandomNumberGenerator.new()
	chance.seed = 11
	for i: int in blades:
		var way: float = chance.randf() * TAU
		var far: float = lerpf(clearing, reach, sqrt(chance.randf()))
		if sin(way) * far > front:
			way = -way
		var height: float = tall * chance.randf_range(0.5, 1.4)
		var turn: Basis = Basis(Vector3.UP, chance.randf() * TAU) * Basis(Vector3.BACK, chance.randf_range(-0.4, 0.4))
		multimesh.set_instance_transform(i, Transform3D(turn.scaled_local(Vector3(1, height, 1)), Vector3(cos(way) * far, height * 0.45, sin(way) * far)))

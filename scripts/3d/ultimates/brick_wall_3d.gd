class_name BrickWall3D
extends MultiMeshInstance3D
## A wall across the x axis that a car can go through: the bricks around the hole
## fly, the others stay.

const BRICK: Vector3 = Vector3(0.24, 0.2, 0.48)
const ROWS: int = 21
const COLUMNS: int = 24
const HOLE: Vector2 = Vector2(1.75, 2.35)
const GRAVITY: float = 11.0

@export var mortar: Node3D

var _spots: PackedVector3Array = []
var _loose: PackedInt32Array = []
var _speeds: PackedVector3Array = []
var _spins: PackedVector3Array = []
var _age: float = -1.0


func _ready() -> void:
	multimesh = multimesh.duplicate()
	multimesh.instance_count = ROWS * COLUMNS
	var chance: RandomNumberGenerator = RandomNumberGenerator.new()
	chance.seed = 5
	for row: int in ROWS:
		for column: int in COLUMNS:
			var spot: Vector3 = Vector3(0, (row + 0.5) * BRICK.y, (column - COLUMNS / 2.0 + 0.25 + 0.5 * (row % 2)) * BRICK.z)
			var i: int = _spots.size()
			_spots.append(spot)
			multimesh.set_instance_color(i, Color(0.42, 0.17, 0.12).lerp(Color(0.6, 0.3, 0.2), chance.randf()).darkened(chance.randf() * 0.25))
			if Vector2(spot.z / HOLE.x, spot.y / HOLE.y).length() < 1.0 + chance.randf() * 0.18:
				_loose.append(i)
				var out: float = 1.0 - Vector2(spot.z / HOLE.x, (spot.y - 0.9) / HOLE.y).length() * 0.45
				_speeds.append(Vector3(chance.randf_range(5.0, 12.0) * out, chance.randf_range(0.5, 5.5), spot.z * 2.6 + chance.randf_range(-1.2, 1.2)))
				_spins.append(Vector3(chance.randf(), chance.randf(), chance.randf()) * 14.0)
	stand()


## Whole again.
func stand() -> void:
	_age = -1.0
	mortar.visible = true
	for i: int in _spots.size():
		multimesh.set_instance_transform(i, _brick(_spots[i], Basis.IDENTITY))


func smash() -> void:
	_age = 0.0
	mortar.visible = false


func advance(delta: float) -> void:
	if _age < 0.0:
		return
	_age += delta
	for n: int in _loose.size():
		var i: int = _loose[n]
		var spot: Vector3 = _spots[i] + _speeds[n] * _age + Vector3(0, -0.5 * GRAVITY * _age * _age, 0)
		var turn: Vector3 = _spins[n] * _age
		if spot.y < 0.1:
			# Time it took to reach the floor; there it stays.
			var fall: float = (_speeds[n].y + sqrt(_speeds[n].y * _speeds[n].y + 2.0 * GRAVITY * (_spots[i].y - 0.1))) / GRAVITY
			var slide: float = minf(_age - fall, 0.35)
			spot = Vector3(_spots[i].x + _speeds[n].x * (fall + slide * (1.0 - slide)), 0.1, _spots[i].z + _speeds[n].z * (fall + slide * 0.5))
			turn = Vector3(0, _spins[n].y * fall, 0)
		multimesh.set_instance_transform(i, _brick(spot, Basis.from_euler(turn)))


func _brick(spot: Vector3, turn: Basis) -> Transform3D:
	return Transform3D(turn, spot)

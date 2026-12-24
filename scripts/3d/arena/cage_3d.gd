class_name Cage3D
extends Arena3D
## The arena of the main menu's picture: an eight-sided cage at night. It is modelled
## in Blender (tools/stages/arena.py); this only fills the stands. The rows next to the
## fence are 3D people, those behind are flat pictures of them.

const SIDES: int = 8
const HALF_ANGLE: float = PI / SIDES
## From the middle to where a stand has its origin, and to the middle of its way in.
const STAND: float = 14.0
const DOOR: float = 15.2
const CLOTHES: Array[Color] = [
	Color(0.09, 0.07, 0.11), Color(0.16, 0.08, 0.1), Color(0.07, 0.08, 0.14), Color(0.2, 0.13, 0.11),
	Color(0.12, 0.1, 0.12), Color(0.3, 0.06, 0.09), Color(0.24, 0.21, 0.23), Color(0.1, 0.12, 0.13)]

## Holds the 3D spectator, which is only used as a pattern.
@export var library: Node3D
## The flat one.
@export var card: Mesh

## Its own dice, so the crowd looks the same every time.
var _dice: RandomNumberGenerator = RandomNumberGenerator.new()


func _ready() -> void:
	_dice.seed = 8
	var fan: Mesh = (library.get_child(0) as MeshInstance3D).mesh
	library.queue_free()
	var stands: Array[Node] = yard.get_children()
	for prop: GeometryInstance3D in stands:
		var kind: String = String(prop.name).rstrip("0123456789")
		if kind != "Fence" and kind != "Post":
			prop.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if kind == "Stand":
			prop.add_child(_fans(fan, [Vector2(10.5, 0.0), Vector2(11.4, 0.12)], true))
			prop.add_child(_fans(card, _rows(), false))


## Rows of seats as (metres out from the middle, height), as built in arena.py.
static func _rows() -> Array[Vector2]:
	var rows: Array[Vector2] = []
	for i: int in 7:
		rows.append(Vector2(13.2 + i * 0.94, 0.45 + i * 0.27))
	for i: int in 3:
		rows.append(Vector2(21.0 + i * 0.94, 4.6 + i * 0.42))
	return rows


func _fans(mesh: Mesh, rows: Array[Vector2], ringside: bool) -> MultiMeshInstance3D:
	var spots: Array[Vector3] = []
	var spread: float = tan(HALF_ANGLE)
	for row: Vector2 in rows:
		var half: float = row.x * spread - 0.35
		var x: float = -half + _dice.randf() * 0.4
		while x < half:
			var aisle: bool = not ringside and absf(absf(x) - 0.3 * 13.2 * 2.0 * spread) < 0.5
			var door: bool = not ringside and absf(row.x - DOOR) < 1.3 and absf(x) < 1.25
			if not aisle and not door and _dice.randf() < 0.93:
				spots.append(Vector3(x, row.y, STAND - row.x + _dice.randf_range(-0.12, 0.12)))
			x += _dice.randf_range(0.5, 0.68)
	var many: MultiMesh = MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.use_custom_data = true
	many.mesh = mesh
	many.instance_count = spots.size()
	for i: int in spots.size():
		var size: Vector3 = Vector3(1.05, _dice.randf_range(0.88, 1.05), 1.05) if ringside else Vector3(0.9, _dice.randf_range(0.7, 0.84), 0.9)
		many.set_instance_transform(i, Transform3D(Basis(Vector3.UP, _dice.randf_range(-0.4, 0.4)).scaled(size), spots[i]))
		many.set_instance_color(i, CLOTHES[_dice.randi() % CLOTHES.size()] * _dice.randf_range(0.5, 1.0))
		many.set_instance_custom_data(i, Color(_dice.randf(), _dice.randf() + (0.12 if ringside else -0.12), _dice.randf_range(0.2, 1.0), 0))
	var node: MultiMeshInstance3D = MultiMeshInstance3D.new()
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node

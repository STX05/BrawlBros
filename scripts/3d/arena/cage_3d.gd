class_name Cage3D
extends Arena3D
## The arena of the main menu's picture: an eight-sided cage at night, with
## stands, screens and lamps on every side. Everything is put together here from
## a few meshes that the eight sides share. A corner of the cage is straight
## ahead when a match starts, as in the picture.

const SIDES: int = 8
## From the middle to the fence. Fighters stay within 7.3 m of the middle.
const FENCE: float = 9.2
const HALF_ANGLE: float = PI / SIDES
const FENCE_TOP: float = 1.62
const TRUSS_HEIGHT: float = 5.35

const STEEL: Color = Color(0.2, 0.19, 0.21)
const DARK_STEEL: Color = Color(0.09, 0.085, 0.1)
const CONCRETE: Color = Color(0.13, 0.115, 0.14)
const ROPE_RED: Color = Color(0.72, 0.06, 0.09)
const ROPE_PINK: Color = Color(0.85, 0.13, 0.36)
const RED_GLOW: Color = Color(1.0, 0.16, 0.17)
const LAMP_WHITE: Color = Color(0.95, 0.97, 1.0)
const CLOTHES: Array[Color] = [
	Color(0.09, 0.07, 0.11), Color(0.16, 0.08, 0.1), Color(0.07, 0.08, 0.14), Color(0.2, 0.13, 0.11),
	Color(0.12, 0.1, 0.12), Color(0.3, 0.06, 0.09), Color(0.24, 0.21, 0.23), Color(0.1, 0.12, 0.13)]

@export var metal: Material
@export var glow: Material
@export var chain_link: Material
@export var ribbon: Material
@export var screen: Material
@export var red_beam: Material
@export var white_beam: Material
@export var crowd: Material
@export var tower_glass: Material
@export var banner: Material
@export var city: Node3D

## Its own dice, so the crowd and the city look the same every time.
var _dice: RandomNumberGenerator = RandomNumberGenerator.new()


func _ready() -> void:
	_dice.seed = 8
	var fence: Mesh = _fence()
	var post: Mesh = _post()
	var stand: Mesh = _stand()
	var fan: Mesh = _fan()
	var screens: Mesh = _screens()
	var mast: Mesh = _mast()
	var girder: Mesh = _girder()
	for i: int in SIDES:
		var side: float = -(TAU * i / SIDES + HALF_ANGLE)
		_place(fence, side, FENCE, true)
		_place(stand, side, 14.0).add_child(_fans(fan))
		var corner: float = -TAU * i / SIDES
		_place(post, corner, FENCE / cos(HALF_ANGLE), true)
		if i % 2 == 0:
			_place(screens, corner, 19.6)
			_place(girder, corner, 11.4 * cos(PI / 4.0))
		else:
			_place(mast, corner, 11.4)
	_build_city()


## Something `out` metres from the middle, turned to face it.
func _place(mesh: Mesh, turn: float, out: float, casts: bool = false) -> MeshInstance3D:
	var prop: MeshInstance3D = MeshInstance3D.new()
	prop.mesh = mesh
	prop.basis = Basis(Vector3.UP, turn)
	prop.position = prop.basis * Vector3(0, 0, -out)
	prop.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if casts else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	yard.add_child(prop)
	return prop


# --- The ring ----------------------------------------------------------------

func _fence() -> Mesh:
	var width: float = 2.0 * FENCE * tan(HALF_ANGLE)
	var half: float = width / 2.0 - 0.2
	var solid: ShapeBuilder = ShapeBuilder.new()
	solid.box_at(Vector3(0, 0.08, 0), Vector3(width, 0.16, 0.2), DARK_STEEL)
	solid.box_at(Vector3(0, 0.2, -0.06), Vector3(width, 0.07, 0.07), STEEL)
	solid.box_at(Vector3(0, FENCE_TOP - 0.09, -0.08), Vector3(width, 0.05, 0.05), STEEL)
	for rope: int in 4:
		var y: float = 0.45 + rope * 0.375
		var parts: Array[float] = [-half, -half * 0.42, half * 0.35, half]
		for i: int in 3:
			solid.tube(Vector3(parts[i], y, 0.06), Vector3(parts[i + 1], y, 0.06), 0.038, ROPE_PINK if (i + rope) % 2 == 1 else ROPE_RED)
	for x: float in [-half * 0.68, -half * 0.36, half * 0.3, half * 0.68]:
		var thick: bool = absf(x) > half * 0.5
		solid.box_at(Vector3(x, FENCE_TOP / 2.0, -0.02), Vector3(0.13 if thick else 0.09, FENCE_TOP, 0.1), DARK_STEEL if thick else STEEL)
		for rope: int in 4:
			solid.box_at(Vector3(x, 0.45 + rope * 0.375, 0.05), Vector3(0.12, 0.11, 0.12), STEEL)
		if thick:
			solid.chain(Vector3(x, FENCE_TOP, 0.09), Vector3(x, 0.16, 0.09), 0.0, STEEL * 1.5, 0.12)
	solid.chain(Vector3(-half * 0.36, FENCE_TOP - 0.12, 0.13), Vector3(half * 0.3, FENCE_TOP - 0.12, 0.13), 0.55, STEEL * 1.3)
	solid.chain(Vector3(half * 0.68, FENCE_TOP - 0.12, 0.13), Vector3(half, FENCE_TOP - 0.12, 0.13), 0.3, STEEL * 1.3)
	var light: ShapeBuilder = ShapeBuilder.new()
	light.box_at(Vector3(0, 0.025, 0.16), Vector3(width - 0.9, 0.04, 0.045), RED_GLOW)
	var wire: ShapeBuilder = ShapeBuilder.new()
	var size: Vector2 = Vector2(width, FENCE_TOP - 0.3)
	wire.panel(Transform3D(Basis.IDENTITY, Vector3(0, 0.2 + size.y / 2.0, -0.07)), size, size)
	return wire.commit(chain_link, light.commit(glow, solid.commit(metal)))


func _post() -> Mesh:
	var solid: ShapeBuilder = ShapeBuilder.new()
	solid.box_at(Vector3(0, 0.12, 0), Vector3(0.66, 0.24, 0.6), DARK_STEEL)
	solid.box_at(Vector3(0, 1.0, 0), Vector3(0.52, 1.75, 0.46), STEEL * 0.8)
	solid.box_at(Vector3(0, 1.05, 0.2), Vector3(0.34, 1.35, 0.14), DARK_STEEL)
	solid.box_at(Vector3(0, 1.93, 0), Vector3(0.6, 0.13, 0.54), STEEL)
	solid.box_at(Vector3(0, 2.02, 0), Vector3(0.42, 0.07, 0.36), DARK_STEEL)
	solid.box_at(Vector3(0, 0.4, 0.245), Vector3(0.24, 0.13, 0.04), STEEL * 1.2)
	for x: float in [-0.24, 0.24]:
		solid.box_at(Vector3(x, 1.0, 0.22), Vector3(0.06, 1.75, 0.06), STEEL * 1.15)
		for y: float in [0.45, 0.825, 1.2, 1.575]:
			solid.ball(Vector3(x * 1.15, y, 0.12), 0.075, STEEL * 1.3)
	var light: ShapeBuilder = ShapeBuilder.new()
	light.box_at(Vector3(0, 1.15, 0.275), Vector3(0.085, 1.0, 0.03), RED_GLOW)
	return light.commit(glow, solid.commit(metal))


# --- Overhead ----------------------------------------------------------------

func _mast() -> Mesh:
	var solid: ShapeBuilder = ShapeBuilder.new()
	solid.lattice(Vector3.ZERO, Vector3(0, TRUSS_HEIGHT + 0.6, 0), 0.62, STEEL * 0.8)
	return solid.commit(metal)


## From mast to mast above the ring, with red lamps and loose chains.
func _girder() -> Mesh:
	var reach: float = 11.4 * sin(PI / 4.0)
	var solid: ShapeBuilder = ShapeBuilder.new()
	solid.lattice(Vector3(-reach, TRUSS_HEIGHT, 0), Vector3(reach, TRUSS_HEIGHT, 0), 0.46, STEEL * 0.75)
	for x: float in [-5.6, -1.7, 1.1, 4.6]:
		solid.chain(Vector3(x, TRUSS_HEIGHT - 0.2, 0), Vector3(x, TRUSS_HEIGHT - 0.75 - fposmod(x * 1.7, 0.6), 0), 0.0, STEEL)
	var light: ShapeBuilder = ShapeBuilder.new()
	var beams: ShapeBuilder = ShapeBuilder.new()
	for x: float in [-3.6, 3.0]:
		var lamp: Vector3 = Vector3(x, TRUSS_HEIGHT - 0.7, 0.1)
		var aim: Vector3 = Vector3(x * 0.55, 0.0, 2.6)
		var way: Vector3 = (aim - lamp).normalized()
		solid.box_at(lamp + Vector3(0, 0.34, -0.05), Vector3(0.1, 0.34, 0.1), DARK_STEEL)
		solid.tube(lamp - way * 0.24, lamp + way * 0.16, 0.13, DARK_STEEL, 10, 0.2)
		light.tube(lamp + way * 0.1, lamp + way * 0.15, 0.17, Color(1.0, 0.5, 0.45), 10, 0.0)
		beams.tube(lamp + way * 0.16, aim, 0.17, Color.WHITE, 24, 1.25)
	return beams.commit(red_beam, light.commit(glow, solid.commit(metal)))


# --- Around the ring ---------------------------------------------------------

## Rows of seats as (metres out from the middle, height), front to back.
static func _rows() -> Array[Vector2]:
	var rows: Array[Vector2] = []
	for i: int in 7:
		rows.append(Vector2(13.2 + i * 0.94, 0.45 + i * 0.27))
	for i: int in 3:
		rows.append(Vector2(21.0 + i * 0.94, 4.6 + i * 0.42))
	return rows


## One side of the stadium, seen from 14 m out.
func _stand() -> Mesh:
	var solid: ShapeBuilder = ShapeBuilder.new()
	var light: ShapeBuilder = ShapeBuilder.new()
	var band: ShapeBuilder = ShapeBuilder.new()
	var cloth: ShapeBuilder = ShapeBuilder.new()
	var spread: float = 2.0 * tan(HALF_ANGLE)
	for row: Vector2 in _rows():
		var width: float = (row.x + 0.47) * spread
		var lower: bool = row.x < 20.5
		var tall: float = row.y if lower else 0.75
		solid.box_at(Vector3(0, row.y - tall / 2.0, 14.0 - row.x), Vector3(width, tall, 0.96), CONCRETE * (0.8 if lower else 0.65))
		for aisle: float in [-0.3, 0.3]:
			solid.box_at(Vector3(aisle * 13.2 * spread, row.y + 0.01, 14.0 - row.x + 0.2), Vector3(0.62, 0.05, 0.5), CONCRETE * 2.1)
	# The way in, with a little screen above it.
	solid.box_at(Vector3(0, 1.35, 14.0 - 15.2), Vector3(1.9, 1.7, 1.2), CONCRETE * 1.3)
	solid.box_at(Vector3(0, 1.2, 14.0 - 14.58), Vector3(1.1, 1.3, 0.05), Color(0.015, 0.01, 0.02))
	light.box_at(Vector3(0, 1.98, 14.0 - 14.56), Vector3(1.3, 0.2, 0.05), Color(0.85, 0.1, 0.13))
	# Wall, long screen and the edge of the upper stand.
	var wall: float = 20.2 * spread
	solid.box_at(Vector3(0, 2.7, 14.0 - 20.4), Vector3(wall + 0.3, 3.9, 0.3), CONCRETE * 0.55)
	solid.box_at(Vector3(0, 3.36, 14.0 - 20.2), Vector3(wall, 0.12, 0.3), CONCRETE * 1.7)
	solid.box_at(Vector3(0, 4.58, 14.0 - 20.2), Vector3(wall, 0.14, 0.3), CONCRETE * 1.7)
	band.panel(Transform3D(Basis.IDENTITY, Vector3(0, 3.97, 14.0 - 20.12)), Vector2(wall - 0.1, 1.08), Vector2(wall - 0.1, 1.08))
	for i: int in 6:
		light.box_at(Vector3((i - 2.5) * 2.7, 3.26, 14.0 - 20.05), Vector3(0.22, 0.05, 0.1), Color(1.0, 0.72, 0.34))
	# Roof posts, banners and rows of lamps.
	for x: float in [-6.9, 6.9]:
		solid.lattice(Vector3(x, 4.6, 14.0 - 20.6), Vector3(x, 9.6, 14.0 - 20.6), 0.36, DARK_STEEL)
		cloth.panel(Transform3D(Basis.IDENTITY, Vector3(x * 0.86, 5.95, 14.0 - 20.5)), Vector2(0.95, 2.1), Vector2.ONE)
		solid.beam(Vector3(x, 7.05, 14.0 - 20.55), Vector3(x * 0.78, 7.05, 14.0 - 20.55), 0.07, STEEL)
	solid.lattice(Vector3(-9.6, 8.0, 14.0 - 23.6), Vector3(9.6, 8.0, 14.0 - 23.6), 0.6, DARK_STEEL)
	for bank: float in [-4.6, 4.6]:
		solid.box_at(Vector3(bank, 7.4, 14.0 - 23.35), Vector3(3.3, 0.16, 0.12), DARK_STEEL)
		for i: int in 6:
			light.ball(Vector3(bank + (i - 2.5) * 0.52, 7.4, 14.0 - 23.22), 0.17, LAMP_WHITE, Vector2.ZERO, 8)
	return cloth.commit(banner, band.commit(ribbon, light.commit(glow, solid.commit(metal))))


## Three big screens between two masts, above the lower stand.
func _screens() -> Mesh:
	var solid: ShapeBuilder = ShapeBuilder.new()
	var picture: ShapeBuilder = ShapeBuilder.new()
	var light: ShapeBuilder = ShapeBuilder.new()
	var beams: ShapeBuilder = ShapeBuilder.new()
	for side: float in [-1.0, 1.0]:
		solid.lattice(Vector3(side * 6.4, 2.0, 0.9), Vector3(side * 6.4, 8.8, 0.9), 0.62, STEEL * 0.7)
		var wing: Transform3D = Transform3D(Basis(Vector3.UP, -side * 0.35), Vector3(side * 4.35, 5.35, 0.45))
		solid.box(wing * Transform3D(Basis.IDENTITY, Vector3(0, 0, -0.12)), Vector3(3.2, 2.35, 0.2), DARK_STEEL)
		picture.panel(wing, Vector2(3.0, 2.15), Vector2.ONE)
		solid.lattice(Vector3(side * 2.72, 3.6, 0.1), Vector3(side * 2.72, 7.7, 0.1), 0.3, DARK_STEEL)
		# White lamps under the screens, shining over the crowd into the ring.
		var lamp: Vector3 = Vector3(side * 3.3, 4.05, 1.1)
		solid.box_at(lamp, Vector3(1.0, 0.56, 0.12), DARK_STEEL)
		for i: int in 8:
			light.ball(lamp + Vector3((i % 4 - 1.5) * 0.23, 0.12 if i < 4 else -0.12, 0.08), 0.095, LAMP_WHITE, Vector2.ZERO, 8)
		beams.tube(lamp + Vector3(0, 0, 0.12), Vector3(side * 1.7, 0.2, 9.0), 0.3, Color.WHITE, 24, 1.5)
	solid.box_at(Vector3(0, 5.65, -0.1), Vector3(5.1, 3.1, 0.2), DARK_STEEL)
	solid.lattice(Vector3(-2.8, 7.5, 0.1), Vector3(2.8, 7.5, 0.1), 0.34, STEEL * 0.7)
	picture.panel(Transform3D(Basis.IDENTITY, Vector3(0, 5.65, 0.02)), Vector2(4.85, 2.85), Vector2.ONE)
	return beams.commit(white_beam, light.commit(glow, picture.commit(screen, solid.commit(metal))))


# --- Crowd -------------------------------------------------------------------

## Someone in the crowd with their arms up. The shader lowers them for most.
func _fan() -> Mesh:
	var skin: Vector2 = Vector2(2, 0)
	var body: ShapeBuilder = ShapeBuilder.new()
	body.tube(Vector3(0, 0.0, 0), Vector3(0, 0.85, 0), 0.17, Color(0.55, 0.55, 0.6), 5, 0.19)
	body.tube(Vector3(0, 0.85, 0), Vector3(0, 1.42, 0), 0.19, Color.WHITE, 6, 0.24)
	body.tube(Vector3(0, 1.42, 0), Vector3(0, 1.5, 0), 0.24, Color.WHITE, 6, 0.05)
	body.ball(Vector3(0, 1.62, 0), 0.145, Color.WHITE, skin)
	for side: float in [-1.0, 1.0]:
		var elbow: Vector3 = Vector3(side * 0.36, 1.62, 0.08)
		body.box(Transform3D(ShapeBuilder.along(elbow - Vector3(side * 0.24, 1.36, 0)), (elbow + Vector3(side * 0.24, 1.36, 0)) / 2.0), Vector3(0.1, 0.1, 0.32), Color.WHITE, Vector2(0, 1))
		body.box(Transform3D(ShapeBuilder.along(Vector3(-side * 0.04, 0.3, 0)), elbow + Vector3(-side * 0.02, 0.15, 0)), Vector3(0.09, 0.09, 0.34), Color.WHITE, Vector2(2, 1))
	return body.commit(crowd)


func _fans(fan: Mesh) -> MultiMeshInstance3D:
	var spots: Array[Vector3] = []
	var spread: float = tan(HALF_ANGLE)
	var rows: Array[Vector2] = _rows()
	rows.append_array([Vector2(10.5, 0.0), Vector2(11.4, 0.12)])
	for row: Vector2 in rows:
		var half: float = row.x * spread - 0.35
		var x: float = -half + _dice.randf() * 0.4
		while x < half:
			var aisle: bool = row.x > 13.0 and absf(absf(x) - 0.3 * 13.2 * 2.0 * spread) < 0.5
			var door: bool = row.x > 13.0 and row.x < 16.5 and absf(x) < 1.25
			if not aisle and not door and _dice.randf() < 0.93:
				spots.append(Vector3(x, row.y, 14.0 - row.x + _dice.randf_range(-0.12, 0.12)))
			x += _dice.randf_range(0.5, 0.68)
	var many: MultiMesh = MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.use_custom_data = true
	many.mesh = fan
	many.instance_count = spots.size()
	for i: int in spots.size():
		var ringside: bool = spots[i].z > 2.0
		var tall: float = _dice.randf_range(0.88, 1.05) * (1.0 if ringside else 0.76)
		many.set_instance_transform(i, Transform3D(Basis(Vector3.UP, _dice.randf_range(-0.4, 0.4)).scaled(Vector3(1.05, tall, 1.05) if ringside else Vector3(0.88, tall, 0.88)), spots[i]))
		many.set_instance_color(i, CLOTHES[_dice.randi() % CLOTHES.size()] * _dice.randf_range(0.5, 1.0))
		many.set_instance_custom_data(i, Color(_dice.randf(), _dice.randf() + (0.12 if ringside else -0.12), _dice.randf_range(0.2, 1.0), 0))
	var node: MultiMeshInstance3D = MultiMeshInstance3D.new()
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


# --- Behind it all -----------------------------------------------------------

func _build_city() -> void:
	var glass: ShapeBuilder = ShapeBuilder.new()
	for i: int in 14:
		var turn: float = TAU * i / 14.0 + _dice.randf_range(-0.12, 0.12)
		var out: float = _dice.randf_range(62.0, 84.0)
		var size: Vector3 = Vector3(_dice.randf_range(7.0, 12.0), _dice.randf_range(13.0, 26.0), 9.0)
		var at: Transform3D = Transform3D(Basis(Vector3.UP, turn + _dice.randf_range(-0.5, 0.5)), Vector3(-sin(turn) * out, size.y / 2.0, -cos(turn) * out))
		for face: int in 4:
			var deep: float = size.z if face % 2 == 0 else size.x
			var wide: float = size.x if face % 2 == 0 else size.z
			glass.panel(at * Transform3D(Basis(Vector3.UP, PI / 2.0 * face), Vector3.ZERO).translated_local(Vector3(0, 0, deep / 2.0)),
				Vector2(wide, size.y), Vector2(wide, size.y), Color.WHITE, Vector2(i * 31, face * 57))
	var towers: MeshInstance3D = MeshInstance3D.new()
	towers.mesh = glass.commit(tower_glass)
	towers.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	city.add_child(towers)

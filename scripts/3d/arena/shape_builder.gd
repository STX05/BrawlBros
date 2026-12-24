class_name ShapeBuilder
extends RefCounted
## Collects boxes, tubes and flat panels into one mesh, coloured per corner, so
## a detailed prop costs a single draw call.

var _tool: SurfaceTool = SurfaceTool.new()


func _init() -> void:
	_tool.begin(Mesh.PRIMITIVE_TRIANGLES)


## A box in the middle of `at`.
func box(at: Transform3D, size: Vector3, color: Color, uv: Vector2 = Vector2.ZERO) -> void:
	var half: Vector3 = size / 2.0
	for axis: int in 3:
		for side: float in [-1.0, 1.0]:
			var out: Vector3 = Vector3.ZERO
			out[axis] = side
			var across: Vector3 = Vector3.ZERO
			across[(axis + 1) % 3] = 1.0
			var up: Vector3 = out.cross(across)
			var corners: Array[Vector3] = []
			for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
				corners.append(at * ((out + across * corner.x + up * corner.y) * half))
			_face(corners, (at.basis * out).normalized(), color, [uv, uv, uv, uv])


func box_at(center: Vector3, size: Vector3, color: Color) -> void:
	box(Transform3D(Basis.IDENTITY, center), size, color)


## A bar between two points.
func beam(from: Vector3, to: Vector3, thickness: float, color: Color) -> void:
	var way: Vector3 = to - from
	box(Transform3D(along(way), (from + to) / 2.0), Vector3(thickness, thickness, way.length()), color)


func tube(from: Vector3, to: Vector3, radius: float, color: Color, sides: int = 8, end_radius: float = -1.0) -> void:
	var turn: Basis = along(to - from)
	var last: float = radius if end_radius < 0.0 else end_radius
	for i: int in sides:
		var a: Vector3 = turn * Vector3(cos(TAU * i / sides), sin(TAU * i / sides), 0.0)
		var b: Vector3 = turn * Vector3(cos(TAU * (i + 1) / sides), sin(TAU * (i + 1) / sides), 0.0)
		var u: float = float(i) / sides
		var v: float = float(i + 1) / sides
		_corner(from + a * radius, a, color, Vector2(u, 0))
		_corner(to + b * last, b, color, Vector2(v, 1))
		_corner(from + b * radius, b, color, Vector2(v, 0))
		_corner(from + a * radius, a, color, Vector2(u, 0))
		_corner(to + a * last, a, color, Vector2(u, 1))
		_corner(to + b * last, b, color, Vector2(v, 1))


## An upright panel facing +z of `at`; its UV runs over `uv_size` from the top left.
func panel(at: Transform3D, size: Vector2, uv_size: Vector2, color: Color = Color.WHITE, uv_from: Vector2 = Vector2.ZERO) -> void:
	var half: Vector2 = size / 2.0
	var corners: Array[Vector3] = [
		at * Vector3(-half.x, -half.y, 0), at * Vector3(half.x, -half.y, 0),
		at * Vector3(half.x, half.y, 0), at * Vector3(-half.x, half.y, 0)]
	_face(corners, at.basis.z.normalized(), color, [
		uv_from + Vector2(0, uv_size.y), uv_from + uv_size,
		uv_from + Vector2(uv_size.x, 0), uv_from])


## A square lattice mast or girder.
func lattice(from: Vector3, to: Vector3, width: float, color: Color) -> void:
	var turn: Basis = along(to - from)
	var steps: int = maxi(1, roundi((to - from).length() / width))
	var rails: Array[Vector3] = []
	for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		rails.append(turn * Vector3(corner.x, corner.y, 0) * width / 2.0)
	for i: int in 4:
		beam(from + rails[i], to + rails[i], width * 0.13, color)
		for step: int in steps:
			var here: Vector3 = from.lerp(to, float(step) / steps)
			var there: Vector3 = from.lerp(to, float(step + 1) / steps)
			var next: Vector3 = rails[(i + 1) % 4]
			beam(here + rails[i], here + next, width * 0.07, color)
			beam(here + (rails[i] if step % 2 == 0 else next), there + (next if step % 2 == 0 else rails[i]), width * 0.07, color)


## Links hanging between two points; `sag` is how far the middle hangs down.
func chain(from: Vector3, to: Vector3, sag: float, color: Color, link: float = 0.11) -> void:
	var length: float = (to - from).length() + sag
	var count: int = maxi(2, roundi(length / (link * 0.78)))
	var last: Vector3 = from
	for i: int in count:
		var share: float = float(i + 1) / count
		var next: Vector3 = from.lerp(to, share) - Vector3(0, 4.0 * sag * share * (1.0 - share), 0)
		var flat: Vector3 = Vector3(0.055, 0.02, link) if i % 2 == 0 else Vector3(0.02, 0.055, link)
		box(Transform3D(along(next - last), (last + next) / 2.0), flat, color)
		last = next


func ball(center: Vector3, radius: float, color: Color, uv: Vector2 = Vector2.ZERO, sides: int = 6) -> void:
	var rings: int = maxi(2, sides / 2)
	for ring: int in rings:
		for i: int in sides:
			var points: Array[Vector3] = []
			for spot: Vector2i in [Vector2i(i, ring), Vector2i(i + 1, ring), Vector2i(i + 1, ring + 1), Vector2i(i, ring + 1)]:
				var around: float = TAU * spot.x / sides
				var down: float = PI * spot.y / rings
				points.append(Vector3(sin(down) * sin(around), cos(down), sin(down) * cos(around)))
			for index: int in ([0, 1, 2] if ring == 0 else []) + ([0, 2, 3] if ring > 0 else []) + ([0, 1, 2] if ring > 0 and ring < rings - 1 else []) + ([0, 2, 3] if ring == 0 and rings > 1 else []):
				_corner(center + points[index] * radius, points[index], color, uv)


func commit(material: Material, into: ArrayMesh = null) -> ArrayMesh:
	var mesh: ArrayMesh = _tool.commit(into)
	mesh.surface_set_material(mesh.get_surface_count() - 1, material)
	return mesh


func _face(corners: Array[Vector3], normal: Vector3, color: Color, uvs: Array[Vector2]) -> void:
	for index: int in [0, 2, 1, 0, 3, 2]:
		_corner(corners[index], normal, color, uvs[index])


func _corner(at: Vector3, normal: Vector3, color: Color, uv: Vector2) -> void:
	_tool.set_color(color)
	_tool.set_normal(normal)
	_tool.set_uv(uv)
	_tool.add_vertex(at)


## Turns +z to point along `way`.
static func along(way: Vector3) -> Basis:
	var ahead: Vector3 = way.normalized()
	var up: Vector3 = Vector3.UP if absf(ahead.y) < 0.95 else Vector3.RIGHT
	var side: Vector3 = up.cross(ahead).normalized()
	return Basis(side, ahead.cross(side), ahead)

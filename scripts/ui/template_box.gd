@tool
class_name TemplateBox
extends StyleBox
## Draws a button or panel picture at any size without distorting its corners:
## only the parts between the cuts are stretched. Unlike StyleBoxTexture it can
## also scale the picture, so the pictures keep enough detail for big screens.

@export var texture: Texture2D
## The part of the picture that covers the control. What lies outside is glow.
@export var frame: Rect2
## Pairs of where stretching starts and ends, in pixels of the picture.
@export var cuts_x: PackedFloat32Array = PackedFloat32Array()
@export var cuts_y: PackedFloat32Array = PackedFloat32Array()
## Scale the picture so that its height fits. Otherwise `scale` counts.
@export var fit_height: bool = false
@export var scale: float = 1.0
@export var tint: Color = Color.WHITE


func _draw(to_canvas_item: RID, rect: Rect2) -> void:
	if texture == null or not frame.has_area() or not rect.has_area():
		return
	var zoom: float = rect.size.y / frame.size.y if fit_height else scale
	var columns: Array[Vector4] = _lay(texture.get_width(), cuts_x, Vector2(frame.position.x, frame.size.x), Vector2(rect.position.x, rect.size.x), zoom)
	var rows: Array[Vector4] = _lay(texture.get_height(), cuts_y, Vector2(frame.position.y, frame.size.y), Vector2(rect.position.y, rect.size.y), zoom)
	for row: Vector4 in rows:
		for column: Vector4 in columns:
			texture.draw_rect_region(to_canvas_item, Rect2(column.z, row.z, column.w, row.w), Rect2(column.x, row.x, column.y, row.y), tint)


## Splits one direction into parts: (from, length) in the picture, then on screen.
static func _lay(length: float, cuts: PackedFloat32Array, inner: Vector2, target: Vector2, zoom: float) -> Array[Vector4]:
	var stretching: float = 0.0
	for i: int in range(0, cuts.size(), 2):
		stretching += cuts[i + 1] - cuts[i]
	var room: float = target.y - (inner.y - stretching) * zoom
	var stretch: float = room / stretching if stretching > 0.0 else 0.0
	if stretching <= 0.0 or room <= 0.0:          # nothing to stretch, or too small: squeeze it all
		zoom = target.y / inner.y
		stretch = zoom
	var parts: Array[Vector4] = []
	var from: float = 0.0
	var at: float = target.x - inner.x * zoom
	for i: int in cuts.size() + 1:
		var to: float = cuts[i] if i < cuts.size() else length
		var size: float = (to - from) * (stretch if i % 2 == 1 else zoom)
		if to > from:
			parts.append(Vector4(from, to - from, at, size))
		at += size
		from = to
	return parts

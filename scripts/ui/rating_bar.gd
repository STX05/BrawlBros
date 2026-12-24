class_name RatingBar
extends Control
## A named value with a bar of five segments, as on the fighter panel's template.

const SEGMENTS: int = 5
const BAR_HEIGHT: float = 11.0
const LINE: Color = Color(0.42, 0.47, 0.52)
const LIT: Color = Color(0.95, 0.23, 0.35)
const UNLIT: Color = Color(0.13, 0.16, 0.19)

@export var title: String = ""

var _value: int = 0
var _text: String = ""


func show_value(value: int, text: String) -> void:
	_value = value
	_text = text
	queue_redraw()


func _draw() -> void:
	var font: Font = get_theme_font(&"font", &"SmallText")
	draw_string(font, Vector2(0, 13), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(0.9, 0.92, 0.94))
	draw_string(font, Vector2(0, 13), _text, HORIZONTAL_ALIGNMENT_RIGHT, size.x, 12, Color(0.6, 0.65, 0.7))
	var bar: Rect2 = Rect2(0, size.y - BAR_HEIGHT, size.x, BAR_HEIGHT)
	draw_rect(bar, Color(0.04, 0.05, 0.07))
	draw_rect(bar.grow(-0.5), LINE, false, 1.0)
	var inner: Rect2 = bar.grow(-2.5)
	var step: float = (inner.size.x + 2.0) / SEGMENTS
	for i: int in SEGMENTS:
		draw_rect(Rect2(inner.position.x + step * i, inner.position.y, step - 2.0, inner.size.y), LIT if i < _value else UNLIT)

class_name UltimateBanner
extends CanvasLayer
## Cinema bars and the ultimate's title during its cutscene.

@export var top_bar: ColorRect
@export var bottom_bar: ColorRect
@export var name_label: Label
@export var title_label: Label
@export var stripe: ColorRect

var _tween: Tween


func _ready() -> void:
	visible = false


func play(fighter_name: String, title: String, accent: Color, facing: int) -> void:
	var view: Vector2 = get_viewport().get_visible_rect().size
	visible = true
	name_label.text = fighter_name.to_upper()
	title_label.text = title.to_upper()
	name_label.add_theme_color_override(&"font_color", accent.lightened(0.45))
	stripe.color = Color(accent, 0.85)
	# The title comes in from the side the fighter looks away from.
	var side: float = -1.0 if facing > 0 else 1.0
	for part: Control in [name_label, title_label, stripe]:
		part.modulate.a = 0.0
	top_bar.position.y = -top_bar.size.y
	bottom_bar.position.y = view.y
	_restart_tween()
	_tween.tween_property(top_bar, ^"position:y", 0.0, 0.2)
	_tween.tween_property(bottom_bar, ^"position:y", view.y - bottom_bar.size.y, 0.2)
	for part: Control in [stripe, title_label, name_label]:
		var home: float = part.get_meta(&"home", part.position.x)
		part.set_meta(&"home", home)
		part.position.x = home + side * 420.0
		_tween.tween_property(part, ^"position:x", home, 0.35).set_delay(0.3).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUART)
		_tween.tween_property(part, ^"modulate:a", 1.0, 0.2).set_delay(0.3)


func finish() -> void:
	_restart_tween()
	_tween.tween_property(top_bar, ^"position:y", -top_bar.size.y, 0.18)
	_tween.tween_property(bottom_bar, ^"position:y", get_viewport().get_visible_rect().size.y, 0.18)
	for part: Control in [name_label, title_label, stripe]:
		_tween.tween_property(part, ^"modulate:a", 0.0, 0.12)
	_tween.chain().tween_callback(hide)


func _restart_tween() -> void:
	if _tween:
		_tween.kill()
	_tween = create_tween().set_parallel()

class_name FighterPanel
extends Control
## One side of the select screen: animated fighter, ratings and move names.

const RATING_NAMES: Array[String] = ["Power", "Speed", "Range"]

@export var mirrored: bool = false
@export var sprite: FighterSprite
@export var title: Label
@export var style_label: Label
@export var ratings: Label
@export var moves: Label
@export var pick_button: Button


func _ready() -> void:
	sprite.flip_h = mirrored


func _process(delta: float) -> void:
	if sprite.clip:
		sprite.advance(delta)


func show_fighter(data: FighterData) -> void:
	sprite.sprite_frames = data.sprite_frames
	sprite.offset.y = data.sprite_offset_y
	sprite.play_clip(data.idle)
	title.text = data.display_name.to_upper()
	title.add_theme_color_override(&"font_color", data.accent.lightened(0.35))
	style_label.text = data.style
	var lines: PackedStringArray = []
	for i: int in 3:
		lines.append("%s  %s" % [RATING_NAMES[i], "●".repeat(data.ratings[i]) + "○".repeat(5 - data.ratings[i])])
	ratings.text = "\n".join(lines)
	moves.text = "\n".join(PackedStringArray([
		"Skill 1:  %s" % _pair(data.skill1, data.skill1_low),
		"Skill 2:  %s" % _pair(data.skill2, data.skill2_low),
		"Special:  %s" % data.special.display_name,
		"Ultimate:  %s" % FighterLook3D.for_fighter(data).ultimate.display_name,
	]))


func _pair(standing: MoveData, low: MoveData) -> String:
	return standing.display_name + (" / " + low.display_name if low else "")
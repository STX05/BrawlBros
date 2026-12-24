class_name FighterPanel
extends Control
## One side of the select screen: animated fighter, ratings and move names. The
## plate at the bottom is a button that makes this the side to choose for.

@export var mirrored: bool = false
@export var sprite: FighterSprite
@export var badge: Label
@export var tab: Label
@export var title: Label
@export var style_label: Label
## Power, speed, range and health.
@export var ratings: Array[RatingBar] = []
@export var moves: VBoxContainer
@export var pick_button: Button

var _choosing: bool = false
var _clock: float = 0.0


func _ready() -> void:
	sprite.flip_h = mirrored


func _process(delta: float) -> void:
	if sprite.clip:
		sprite.advance(delta)
	_clock += delta
	pick_button.self_modulate.a = 0.72 + 0.28 * cos(_clock * 5.0) if _choosing else 1.0


## `tag` is the short name on the badge, `player` the one next to it.
func show_player(tag: String, player: String, choosing: bool) -> void:
	badge.text = tag
	tab.text = player
	if choosing != _choosing:
		_clock = 0.0
	_choosing = choosing
	pick_button.text = "CHOOSING" if choosing else "CHANGE"


func show_fighter(data: FighterData) -> void:
	sprite.sprite_frames = data.sprite_frames
	sprite.offset.y = data.sprite_offset_y
	sprite.play_clip(data.idle)
	write_fitting(title, data.display_name.to_upper(), 29, title.size.x)
	style_label.text = "[ %s ]" % data.style.to_upper()
	for i: int in 3:
		ratings[i].show_value(data.ratings[i], "%d / %d" % [data.ratings[i], RatingBar.SEGMENTS])
	# Everyone has the same health in 3D, whatever the data says.
	ratings[3].show_value(RatingBar.SEGMENTS, "%d" % roundi(Fighter3D.MAX_HEALTH))
	var names: Array[String] = [
		_pair(data.skill1, data.skill1_low),
		_pair(data.skill2, data.skill2_low),
		data.special.display_name,
		FighterLook3D.for_fighter(data).ultimate.display_name,
	]
	for i: int in names.size():
		write_fitting(moves.get_child(i) as Label, names[i], 15, moves.size.x)


## In the biggest letters that fit into `width`, up to `biggest`.
static func write_fitting(label: Label, text: String, biggest: int, width: float) -> void:
	label.text = text
	var font: Font = label.get_theme_font(&"font")
	var size_now: int = biggest
	while size_now > 9 and font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_now).x > width - 2.0:
		size_now -= 1
	label.add_theme_font_size_override(&"font_size", size_now)


func _pair(standing: MoveData, low: MoveData) -> String:
	return standing.display_name + (" / " + low.display_name if low else "")

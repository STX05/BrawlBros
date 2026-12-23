class_name FighterCard
extends Button
## Roster button: portrait, name and markers for who picked it.

const CROP: Vector2 = Vector2(126, 104)

@export var portrait: TextureRect
@export var name_label: Label
@export var marks: Label


func show_fighter(data: FighterData) -> void:
	name_label.text = data.display_name
	if data.portrait:
		portrait.texture = data.portrait
		return
	var frame: Texture2D = data.sprite_frames.get_frame_texture(data.idle.row, data.idle.frames[0])
	var foot: float = frame.get_height() / 2.0 - data.sprite_offset_y
	var atlas: AtlasTexture = AtlasTexture.new()
	atlas.atlas = frame
	atlas.region = Rect2(Vector2(frame.get_width() / 2.0 - CROP.x / 2.0, foot - 196.0), CROP)
	portrait.texture = atlas


func show_marks(text: String) -> void:
	marks.text = text
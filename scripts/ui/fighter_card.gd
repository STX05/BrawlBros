class_name FighterCard
extends Button
## Roster button: portrait, name and markers for who picked it.

## Part of the idle sprite, in the shape of the photo frame.
const CROP: Vector2 = Vector2(100, 124)

@export var portrait: TextureRect
@export var name_label: Label
@export var marks: Label


func show_fighter(data: FighterData) -> void:
	FighterPanel.write_fitting(name_label, data.display_name.to_upper(), 16, name_label.size.x)
	if data.portrait:
		portrait.texture = data.portrait
		return
	var frame: Texture2D = data.sprite_frames.get_frame_texture(data.idle.row, data.idle.frames[0])
	var foot: float = frame.get_height() / 2.0 - data.sprite_offset_y
	var atlas: AtlasTexture = AtlasTexture.new()
	atlas.atlas = frame
	atlas.region = Rect2(Vector2(frame.get_width() / 2.0 - CROP.x / 2.0, foot - 200.0), CROP)
	portrait.texture = atlas


func show_marks(text: String) -> void:
	marks.text = text
	marks.visible = text != ""
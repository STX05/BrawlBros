class_name FighterSprite
extends AnimatedSprite2D
## Plays AnimClips on the character select screen. FighterPanel advances it.

var clip: AnimClip
var step: int = 0
var finished: bool = false

var _time: float = 0.0


func play_clip(new_clip: AnimClip, restart: bool = true) -> void:
	if not restart and clip == new_clip:
		return
	clip = new_clip
	finished = false
	_time = 0.0
	animation = clip.row
	show_step(0)


func show_step(index: int) -> void:
	step = clampi(index, 0, clip.frames.size() - 1)
	frame = clip.frames[step]


func advance(delta: float) -> void:
	if finished:
		return
	_time += delta
	if _time < 1.0 / clip.fps:
		return
	_time -= 1.0 / clip.fps
	if step + 1 < clip.frames.size():
		show_step(step + 1)
	elif clip.loop:
		show_step(0)
	else:
		finished = true
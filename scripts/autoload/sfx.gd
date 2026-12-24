extends Node
## Menu sounds, and the volume of all sound effects. The fight has its own
## sounds in FightSounds.

const BUS: StringName = &"SFX"
## Loaded at the start and not with the script: this one runs before a fresh
## checkout has imported them.
const SOUNDS: Dictionary[StringName, String] = {
	&"move": "res://assets/audio/common/menu_move.ogg",
	&"press": "res://assets/audio/common/menu_press.ogg",
	&"pick": "res://assets/audio/common/pick.ogg",
}
## Buttons often pass the focus on when pressed. That should not be heard too.
const QUIET_AFTER_PRESS: int = 100

## 0 to 1, as shown on the slider.
var volume: float = 1.0

var _player: AudioStreamPlayer
var _streams: Dictionary[StringName, AudioStream] = {}
var _pressed_at: int = -QUIET_AFTER_PRESS
var _focused: Control


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS          # the pause menu clicks, too
	_player = AudioStreamPlayer.new()
	_player.bus = BUS
	_player.stream = AudioStreamPolyphonic.new()
	add_child(_player)
	_player.play()
	for sound: StringName in SOUNDS:
		if ResourceLoader.exists(SOUNDS[sound]):
			_streams[sound] = load(SOUNDS[sound])
	get_tree().node_added.connect(_on_node_added)
	volume = clampf(Game.setting("audio", "volume", 1.0), 0.0, 1.0)
	_apply_volume()


## Remembered for the next start.
func set_volume(new_volume: float) -> void:
	volume = clampf(new_volume, 0.0, 1.0)
	_apply_volume()
	Game.save_setting("audio", "volume", volume)


func play(sound: StringName) -> void:
	if _streams.has(sound):
		(_player.get_stream_playback() as AudioStreamPlaybackPolyphonic).play_stream(_streams[sound])


## Squared, so that the whole length of the slider makes a difference.
func _apply_volume() -> void:
	var bus: int = AudioServer.get_bus_index(BUS)
	AudioServer.set_bus_mute(bus, volume <= 0.0)
	if volume > 0.0:
		AudioServer.set_bus_volume_linear(bus, volume * volume)


func _on_node_added(node: Node) -> void:
	if node is BaseButton:
		(node as BaseButton).pressed.connect(_on_pressed.bind(node is FighterCard))
		(node as BaseButton).focus_entered.connect(_on_focused.bind(node))


func _on_pressed(is_fighter: bool) -> void:
	_pressed_at = Time.get_ticks_msec()
	play(&"pick" if is_fighter else &"press")


## Only when the focus moves within a menu, not when one opens.
func _on_focused(button: BaseButton) -> void:
	var moved: bool = is_instance_valid(_focused) and _focused != button and _focused.is_visible_in_tree()
	_focused = button
	if moved and Time.get_ticks_msec() - _pressed_at > QUIET_AFTER_PRESS:
		play(&"move")

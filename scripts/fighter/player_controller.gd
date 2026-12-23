class_name PlayerController
extends FighterController
## Reads one local player's keys. Attacks come through _unhandled_input, so a
## key used by a menu, or pressed while paused, never becomes an attack.

const ACTIONS: Array[StringName] = [&"light", &"heavy", &"skill1", &"skill2", &"special"]
const DOUBLE_TAP_TIME: float = 0.26
const JUMP_BUFFER: float = 0.1
const DASH_BUFFER: float = 0.12

## "p1" or "p2".
var prefix: String = "p1"

var _clock: float = 0.0
var _last_tap_dir: float = 0.0
var _last_tap_time: float = -1.0
var _run_dir: float = 0.0
var _jump_time: float = -1.0


func _unhandled_input(event: InputEvent) -> void:
	if not enabled or event.is_echo():
		return
	for action: StringName in ACTIONS:
		if event.is_action_pressed("%s_%s" % [prefix, action]):
			press(action, Input.is_action_pressed(prefix + "_down"))
			return
	if event.is_action_pressed(prefix + "_up"):
		_jump_time = _clock
	elif event.is_action_pressed(prefix + "_left"):
		_tap(-1.0)
	elif event.is_action_pressed(prefix + "_right"):
		_tap(1.0)


func clear() -> void:
	super()
	_run_dir = 0.0
	_jump_time = -1.0


func _think(_fighter: Fighter3D, delta: float) -> void:
	_clock += delta
	move = signf(Input.get_axis(prefix + "_left", prefix + "_right"))
	down = Input.is_action_pressed(prefix + "_down")
	jump = _jump_time >= 0.0 and _clock - _jump_time < JUMP_BUFFER
	if move != _run_dir:
		_run_dir = 0.0
	run = _run_dir != 0.0
	if _clock - _last_tap_time > DASH_BUFFER:
		dash = 0.0


func _tap(dir: float) -> void:
	if dir == _last_tap_dir and _clock - _last_tap_time < DOUBLE_TAP_TIME:
		_run_dir = dir
		move = dir
		dash = dir
	_last_tap_dir = dir
	_last_tap_time = _clock
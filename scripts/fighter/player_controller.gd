class_name PlayerController
extends FighterController
## Reads one local player's keys. Attacks come through _unhandled_input, so a
## key used by a menu, or pressed while paused, never becomes an attack.

## Two keys at most this far apart count as pressed together.
const PAIR_TIME: float = 0.07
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
## The last attack key, and when it was pressed.
var _key: StringName = &""
var _key_time: float = 0.0


func _unhandled_input(event: InputEvent) -> void:
	if not enabled or event.is_echo():
		return
	for key: StringName in FighterData.KEYS:
		if event.is_action_pressed("%s_%s" % [prefix, key]):
			_press_key(key)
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
	_key = &""


## The first key counts at once. A second one right after it makes them a pair.
func _press_key(key: StringName) -> void:
	if _key != &"" and _key != key and _clock - _key_time <= PAIR_TIME:
		press(FighterData.pair_of(_key, key))
		_key = &""
		return
	press(key)
	_key = key
	_key_time = _clock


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
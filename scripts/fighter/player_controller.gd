class_name PlayerController
extends FighterController
## Reads one local player's keys. Attacks come through _unhandled_input, so a
## key used by a menu, or pressed while paused, never becomes an attack.
## NetController3D feeds the same functions with keys from an online fight.

## Two keys at most this far apart count as pressed together.
const PAIR_TIME: float = 0.07
const DOUBLE_TAP_TIME: float = 0.26
const JUMP_BUFFER: float = 0.1
const DASH_BUFFER: float = 0.12
const PLAYER_STATE: Array[StringName] = [&"_clock", &"_last_tap_dir", &"_last_tap_time", &"_run_dir", &"_jump_time", &"_key", &"_key_time"]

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
	if not enabled or event is InputEventMouse or event.is_echo():
		return
	for key: StringName in NetController3D.KEYS:
		if event.is_action_pressed("%s_%s" % [prefix, key]):
			key_down(key)
		elif event.is_action_released("%s_%s" % [prefix, key]):
			key_up(key)


func key_down(key: StringName) -> void:
	match key:
		&"up":
			_jump_time = _clock
		&"left":
			_tap(-1.0)
		&"right":
			_tap(1.0)
		_:
			if key in FighterData.KEYS:
				_press_key(key)


func key_up(_released: StringName) -> void:
	pass


func is_held(key: StringName) -> bool:
	return Input.is_action_pressed("%s_%s" % [prefix, key])


## Fingers do not slow down with the fight.
func _seconds(delta: float) -> float:
	return delta / Engine.time_scale


func saved_names() -> Array[StringName]:
	return STATE + PLAYER_STATE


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
	_clock += _seconds(delta)
	move = float(is_held(&"right")) - float(is_held(&"left"))
	down = is_held(&"down")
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
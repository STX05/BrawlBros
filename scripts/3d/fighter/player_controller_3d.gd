class_name PlayerController3D
extends PlayerController
## Adds what the basic keys do not cover: the height of a hit (up or down held with
## the attack), sidesteps (a tap on up or down; holding it jumps or ducks) and
## the ultimate.

## Up or down let go before this is a tap.
const HOLD_TIME: float = 0.14
const STEP_BUFFER: float = 0.15
## A key pressed this long before it is possible to get up still counts, and
## longer if it is held.
const RISE_BUFFER: float = 0.3
const RISE_KEYS: Dictionary[String, Rise] = { "_up": Rise.STAND, "_left": Rise.LEFT, "_right": Rise.RIGHT }

## Height of the last attack that was pressed.
var aim: HitHeight.Kind = HitHeight.Kind.MIDDLE
## Wanted sidestep: -1 away from the camera, 1 toward it.
var step: int = 0

## Pressed, and not yet known to be a tap or a hold.
var _up_open: bool = false
var _down_open: bool = false
var _up_since: float = 0.0
var _down_since: float = 0.0
var _step_since: float = 0.0
var _rise_key: String = ""
var _rise_since: float = 0.0


func _unhandled_input(event: InputEvent) -> void:
	if not enabled or event.is_echo():
		return
	for key: String in RISE_KEYS:
		if event.is_action_pressed(prefix + key):
			rise = RISE_KEYS[key]
			_rise_key = key
			_rise_since = _clock
	if event.is_action_pressed(prefix + "_ultimate"):
		press(Fighter3D.ULTIMATE)
	elif event.is_action_pressed(prefix + "_up"):
		_up_open = true
		_up_since = _clock
	elif event.is_action_pressed(prefix + "_down"):
		_down_open = true
		_down_since = _clock
	elif event.is_action_released(prefix + "_up"):
		if _up_open and _clock - _up_since < HOLD_TIME:
			_wish_step(-1)
		_up_open = false
	elif event.is_action_released(prefix + "_down"):
		if _down_open and _clock - _down_since < HOLD_TIME:
			_wish_step(1)
		_down_open = false
	else:
		super(event)


func press(action: StringName, low: bool = false) -> void:
	super(action, low)
	aim = held_aim()
	# The direction belongs to this attack, so it neither steps nor jumps.
	_up_open = false
	_down_open = false


func held_aim() -> HitHeight.Kind:
	if Input.is_action_pressed(prefix + "_down"):
		return HitHeight.Kind.LOWER
	if Input.is_action_pressed(prefix + "_up"):
		return HitHeight.Kind.UPPER
	return HitHeight.Kind.MIDDLE


func clear() -> void:
	super()
	step = 0
	_up_open = false
	_down_open = false


## Keys pressed to get up neither jump nor step afterwards.
func forget_rise() -> void:
	super()
	_up_open = false
	step = 0


func _think(fighter: Fighter3D, delta: float) -> void:
	super(fighter, delta)
	if rise != Rise.NONE and _clock - _rise_since > RISE_BUFFER and not Input.is_action_pressed(prefix + _rise_key):
		rise = Rise.NONE
	if _clock - _step_since > STEP_BUFFER:
		step = 0
	if _up_open and _clock - _up_since >= HOLD_TIME:
		_up_open = false
		_jump_time = _clock
		jump = true
	if _down_open:
		if _clock - _down_since >= HOLD_TIME:
			_down_open = false
		else:
			down = false


func _wish_step(way: int) -> void:
	step = way
	_step_since = _clock

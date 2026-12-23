class_name FighterController
extends Node
## Turns some source of decisions (keyboard or AI) into fighter intents.

const BUFFER_TIME: float = 0.16

## When false the fighter stands still (round intro, round end).
var enabled: bool = false
var move: float = 0.0
var run: bool = false
var down: bool = false
var jump: bool = false
## Direction of a fresh double-tap, 0 otherwise. Away from the opponent it asks for a backdash.
var dash: float = 0.0

var _action: StringName = &""
var _action_low: bool = false
var _action_age: float = 0.0


func tick(fighter: Fighter3D, delta: float) -> void:
	_action_age += delta
	if _action_age > BUFFER_TIME:
		_action = &""
	if enabled:
		_think(fighter, delta)
	else:
		clear()


func press(action: StringName, low: bool = false) -> void:
	if enabled:
		_action = action
		_action_low = low
		_action_age = 0.0


func wanted_action() -> StringName:
	return _action


func wants_low() -> bool:
	return _action_low


func consume_action() -> void:
	_action = &""


func clear() -> void:
	move = 0.0
	run = false
	down = false
	jump = false
	dash = 0.0
	_action = &""


func _think(_fighter: Fighter3D, _delta: float) -> void:
	pass
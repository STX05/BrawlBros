class_name FighterController
extends Node
## Turns some source of decisions (keyboard or AI) into fighter intents.

## What a fighter on the floor wants to do, besides attacking.
enum Rise { NONE, STAND, LEFT, RIGHT }

const BUFFER_TIME: float = 0.16
## The training dummy lies this long before it gets up.
const DUMMY_REST: float = 1.0
## What decides a fight (Snapshot).
const STATE: Array[StringName] = [&"enabled", &"move", &"run", &"down", &"jump", &"dash", &"rise", &"_action", &"_action_age"]

## When false the fighter stands still (round intro, round end).
var enabled: bool = false
var move: float = 0.0
var run: bool = false
var down: bool = false
var jump: bool = false
## Direction of a fresh double-tap, 0 otherwise. Away from the opponent it asks for a backdash.
var dash: float = 0.0
## Only read while the fighter lies on the floor. LEFT and RIGHT roll that way on the screen.
var rise: Rise = Rise.NONE

var _action: StringName = &""
var _action_age: float = 0.0


func tick(fighter: Fighter3D, delta: float) -> void:
	_action_age += delta
	if _action_age > BUFFER_TIME:
		_action = &""
	if enabled:
		_think(fighter, delta)
	else:
		clear()


## The names of all variables that decide a fight.
func saved_names() -> Array[StringName]:
	return STATE


func press(action: StringName) -> void:
	if enabled:
		_action = action
		_action_age = 0.0


## The last press does not run out yet.
func keep_action() -> void:
	_action_age = 0.0


func wanted_action() -> StringName:
	return _action


func consume_action() -> void:
	_action = &""


func clear() -> void:
	move = 0.0
	run = false
	down = false
	jump = false
	dash = 0.0
	rise = Rise.NONE
	_action = &""


## Called when the fighter falls, and once the wish has been granted.
func forget_rise() -> void:
	rise = Rise.NONE


## The training dummy: stands still, and gets up again.
func _think(fighter: Fighter3D, _delta: float) -> void:
	rise = Rise.STAND if fighter.lying_time() >= DUMMY_REST else Rise.NONE
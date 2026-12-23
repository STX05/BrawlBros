class_name AIController
extends FighterController
## Distance-based opponent: walks in, sometimes blocks, mixes every attack.

@export var block_chance: float = 0.5
@export var chain_chance: float = 0.65
@export var close_range: float = 165.0

var _next_choice: float = 0.4
var _guard_time: float = 0.0
var _was_threatened: bool = false
var _was_connected: bool = false


func clear() -> void:
	super()
	_guard_time = 0.0
	_was_threatened = false


func _think(fighter: Fighter, delta: float) -> void:
	jump = false
	_react_to_threat(fighter)
	if _guard_time > 0.0:
		_guard_time -= delta
		run = false
		down = false
		move = -fighter.facing
		return
	_follow_up(fighter)
	_next_choice -= delta
	if _next_choice <= 0.0:
		_choose(fighter)


## Rolls once per incoming attack: block it, hop over it, or miss the cue.
func _react_to_threat(fighter: Fighter) -> void:
	var threatened: bool = fighter.is_threatened()
	if threatened and not _was_threatened:
		var roll: float = randf()
		if roll < block_chance:
			_guard_time = randf_range(0.35, 0.65)
		elif roll < block_chance + 0.12:
			jump = true
			move = fighter.facing
	_was_threatened = threatened


## Extends an attack that just connected.
func _follow_up(fighter: Fighter) -> void:
	var connected: bool = fighter.is_attacking() and fighter.has_connected()
	if connected and not _was_connected and randf() < chain_chance:
		var options: Array[StringName] = [&"light", &"light", &"heavy", &"skill1", &"special"]
		press(options.pick_random())
	_was_connected = connected


func _choose(fighter: Fighter) -> void:
	var distance: float = fighter.distance_to_opponent()
	_next_choice = randf_range(0.16, 0.42)
	move = 0.0
	run = false
	down = false
	if fighter.opponent.is_down():
		move = float(-fighter.facing) if distance < close_range else 0.0
		return
	if randf() < 0.6 and _press_ranged(fighter, distance):
		return
	if distance > close_range:
		move = fighter.facing
		run = distance > 420.0 and randf() < 0.55
		jump = distance < 420.0 and randf() < 0.08
		return
	var roll: float = randf()
	if roll < 0.48:
		press(&"light")
	elif roll < 0.72:
		press(&"heavy")
	elif roll < 0.86:
		move = -fighter.facing
	elif roll < 0.92:
		down = true


## Special first, then any skill whose range fits the current gap.
func _press_ranged(fighter: Fighter, distance: float) -> bool:
	var data: FighterData = fighter.data
	if _fits(fighter, data.special, distance) and randf() < 0.6:
		press(&"special")
		return true
	var choices: Array[Array] = []
	for option: Array in [
		[data.skill1, &"skill1", false], [data.skill1_low, &"skill1", true],
		[data.skill2, &"skill2", false], [data.skill2_low, &"skill2", true],
	]:
		if _fits(fighter, option[0], distance):
			choices.append(option)
	if choices.is_empty() or randf() < 0.45:
		return false
	var pick: Array = choices.pick_random()
	press(pick[1], pick[2])
	return true


func _fits(fighter: Fighter, candidate: MoveData, distance: float) -> bool:
	return fighter.can_use(candidate) and distance >= candidate.ai_range.x and distance <= candidate.ai_range.y
class_name AIController3D
extends FighterController
## Distance-based opponent that also uses hit heights: it mixes upper,
## middle and lower attacks and picks a guard for the height it sees coming.
## Distances arrive in 2D pixels, like the ranges in the data.

@export var block_chance: float = 0.5
@export var chain_chance: float = 0.65
@export var close_range: float = 165.0
## How often it guards at the right height, and corrects itself during a string.
@export var read_chance: float = 0.75
@export var switch_chance: float = 0.45
## How often it jumps an ultimate in time.
@export var ultimate_dodge: float = 0.4
## How often it answers an attack with a sidestep.
@export var step_chance: float = 0.13
## How often a run ends in its attack.
@export var rush_chance: float = 0.6
## How often it goes after someone who lies on the floor, and the longest it
## stays down itself.
@export var stomp_chance: float = 0.55
## How often it breaks free of a grab in time.
@export var escape_chance: float = 0.35
@export var longest_rest: float = 0.7

var body: Fighter3D
## Height of the next attack.
var aim: HitHeight.Kind = HitHeight.Kind.MIDDLE
## Wanted sidestep: -1 away from the camera, 1 toward it.
var step: int = 0

var _next_choice: float = 0.4
var _guard_time: float = 0.0
var _was_threatened: bool = false
var _was_flinching: bool = false
var _was_connected: bool = false
var _guard_low: bool = false
var _guarded: HitHeight.Kind = HitHeight.Kind.MIDDLE
var _saw_ultimate: bool = false
var _hop_in: float = INF
## This run ends in an attack, this backdash turns into one.
var _rushing: bool = false
var _countering: bool = false
## Decided anew for every fall: attack the one on the floor, and time left until getting up.
var _stomping: bool = false
var _opponent_was_lying: bool = false
var _rest_left: float = INF
## Caught by a grab, and the time left until it answers.
var _is_held: bool = false
var _escape_in: float = INF


func clear() -> void:
	super()
	_guard_time = 0.0
	step = 0
	_was_threatened = false
	_rushing = false
	_countering = false
	_stomping = false
	_opponent_was_lying = false
	_rest_left = INF
	_is_held = false


func _think(_fighter: Fighter3D, delta: float) -> void:
	var fighter: Fighter3D = body
	jump = false
	step = 0
	dash = 0.0
	if fighter.holder:
		_struggle(delta)
		return
	_is_held = false
	if fighter.is_down():
		_get_up(fighter, delta)
		return
	_rest_left = INF
	if _react_to_ultimate(fighter, delta):
		return
	if _countering and fighter.state == Fighter3D.State.BACKDASH:
		_countering = false
		_attack(_any_punch())
		return
	if fighter.in_stance():
		if wanted_action() == &"" and fighter.distance_to_opponent() < close_range:
			_attack(FighterData.KEYS.pick_random())
		return
	_react_to_threat(fighter)
	if _guard_time > 0.0:
		_guard_time -= delta
		run = false
		down = _guard_low
		move = 0.0 if _guard_low else float(-fighter.facing)
		return
	_follow_up(fighter)
	if _rushing and fighter.state == Fighter3D.State.RUN and fighter.distance_to_opponent() <= fighter.look.dash_forward.ai_range.y:
		_rushing = false
		_attack(_any_punch())
		_next_choice = 0.3
		return
	_watch_floor(fighter)
	_next_choice -= delta
	if _next_choice <= 0.0:
		_choose(fighter)


## Decides once per grab. Too slow for the escape is the same as not trying.
func _struggle(delta: float) -> void:
	if not _is_held:
		_is_held = true
		_guard_time = 0.0
		_escape_in = randf_range(0.1, 0.2) if randf() < escape_chance else INF
	_escape_in -= delta
	if _escape_in <= 0.0:
		_escape_in = INF
		press(_any_punch())


## Stands, rolls or kicks after a moment on the floor, sooner when hit there.
func _get_up(fighter: Fighter3D, delta: float) -> void:
	move = 0.0
	run = false
	down = false
	_guard_time = 0.0
	if not fighter.is_lying():
		return
	if _rest_left == INF:
		_rest_left = randf_range(0.0, longest_rest)
	var near: bool = fighter.distance_to_opponent() < close_range
	if near and fighter.opponent.is_attacking():
		_rest_left = minf(_rest_left, 0.15)
	_rest_left -= delta
	if _rest_left > 0.0 or rise != Rise.NONE:
		return
	var roll: float = randf()
	if near and roll < 0.35:
		press(&"u")
	elif roll < 0.7:
		rise = [Rise.LEFT, Rise.RIGHT].pick_random()
	else:
		rise = Rise.STAND


func _watch_floor(fighter: Fighter3D) -> void:
	var lying: bool = fighter.opponent.is_lying()
	if lying and not _opponent_was_lying:
		_stomping = randf() < stomp_chance
		_next_choice = randf_range(0.05, 0.25)
	_opponent_was_lying = lying


## An ultimate cannot be blocked: jump it, step aside, or be too late. Once it
## has gone past, hit back.
func _react_to_ultimate(fighter: Fighter3D, delta: float) -> bool:
	if not fighter.opponent.is_ultimate:
		_saw_ultimate = false
		return false
	if fighter.opponent.is_ultimate_open() and fighter.is_on_floor():
		if _hop_in != -INF:
			_hop_in = -INF
			_next_choice = 0.0
		return false
	if not _saw_ultimate:
		_saw_ultimate = true
		_hop_in = randf_range(0.0, 0.2) if randf() < ultimate_dodge else INF
	_hop_in -= delta
	jump = _hop_in <= 0.0
	if jump:
		_hop_in = INF
		if randf() < 0.5:
			jump = false
			step = [-1, 1].pick_random()
	move = 0.0
	run = false
	down = false
	return true


## Rolls once per incoming attack: block it, hop over it, step aside, or miss the cue.
func _react_to_threat(fighter: Fighter3D) -> void:
	var threatened: bool = fighter.is_threatened()
	# Hit, so there may be more to come: decide again.
	var flinching: bool = fighter.state == Fighter3D.State.FLINCH
	if flinching and not _was_flinching:
		_was_threatened = false
	_was_flinching = flinching
	if threatened and not _was_threatened:
		var roll: float = randf()
		if roll < block_chance:
			_guard_time = randf_range(0.35, 0.65)
			_choose_guard(fighter.threat_height(), read_chance)
		elif roll < block_chance + 0.12:
			jump = true
			move = fighter.facing
		elif roll < block_chance + 0.12 + step_chance:
			step = [-1, 1].pick_random()
			_next_choice = 0.0         # strike back right away
	elif threatened and _guard_time > 0.0 and fighter.threat_height() != _guarded:
		_choose_guard(fighter.threat_height(), switch_chance)
	_was_threatened = threatened


## Stand against upper and middle hits, duck against lower ones (and under some
## upper ones). A wrong read does the opposite.
func _choose_guard(height: HitHeight.Kind, chance: float) -> void:
	_guarded = height
	var right: bool = height == HitHeight.Kind.LOWER or (height == HitHeight.Kind.UPPER and randf() < 0.35)
	_guard_low = right if randf() < chance else height != HitHeight.Kind.LOWER


func _attack(keys: StringName, low: bool = false) -> void:
	var heights: Array[HitHeight.Kind] = [HitHeight.Kind.MIDDLE, HitHeight.Kind.MIDDLE, HitHeight.Kind.UPPER, HitHeight.Kind.LOWER]
	aim = HitHeight.Kind.LOWER if low else heights.pick_random()
	press(keys)


func _any_punch() -> StringName:
	return FighterData.PUNCH_KEYS.pick_random()


func _any_light() -> StringName:
	return [&"u", &"i", &"j", &"k"].pick_random()


func _any_heavy() -> StringName:
	return FighterData.HEAVY_KEYS.pick_random()


## Extends an attack that just connected.
func _follow_up(fighter: Fighter3D) -> void:
	var connected: bool = fighter.is_attacking() and fighter.has_connected()
	if connected and not _was_connected and randf() < chain_chance:
		var options: Array[StringName] = [_any_light(), _any_light(), _any_heavy()]
		var pairs: Array[StringName] = _pairs_for(fighter, fighter.distance_to_opponent())
		if not pairs.is_empty():
			options.append(pairs.pick_random())
		options.append(FighterData.SPECIAL)
		_attack(options.pick_random())
	_was_connected = connected


func _choose(fighter: Fighter3D) -> void:
	var distance: float = fighter.distance_to_opponent()
	_next_choice = randf_range(0.16, 0.42)
	move = 0.0
	run = false
	down = false
	_rushing = false
	_countering = false
	if _stomping and fighter.opponent.is_lying():
		_next_choice = 0.08
		if distance > 115.0:
			move = fighter.facing
		else:
			_attack(&"il" if fighter.can_use(fighter.data.get_move(&"il")) else _any_heavy(), true)
			_next_choice = 0.3
		return
	if fighter.opponent.is_down():
		move = float(-fighter.facing) if distance < close_range else 0.0
		return
	if fighter.can_ultimate() and fighter.opponent.is_on_floor() and randf() < 0.5 \
			and distance <= fighter.ultimate.ai_range.y:
		press(Fighter3D.ULTIMATE)
		return
	if randf() < 0.6 and _press_ranged(fighter, distance):
		return
	if distance > close_range:
		move = fighter.facing
		run = distance > 420.0 and randf() < 0.55
		_rushing = run and randf() < rush_chance
		if not run and _in_reach(fighter.look.forward, distance) and randf() < 0.35:
			_attack(_any_punch())           # walking in, so this is the forward move
			return
		jump = distance < 420.0 and randf() < 0.08
		return
	var roll: float = randf()
	if roll < 0.34:
		_attack(_any_light())
	elif roll < 0.54:
		_attack(_any_heavy())
	elif roll < 0.64:
		move = fighter.facing
		_attack(_any_punch())
	elif roll < 0.74:
		move = -fighter.facing
		_attack(_any_punch())
	elif roll < 0.80:
		dash = -fighter.facing
		_countering = true
	elif roll < 0.89:
		move = -fighter.facing
	elif roll < 0.94:
		down = true


## Special first, then any pair whose range fits the current gap.
func _press_ranged(fighter: Fighter3D, distance: float) -> bool:
	var data: FighterData = fighter.data
	if _fits(fighter, data.special, distance) and randf() < 0.6:
		_attack(FighterData.SPECIAL)
		return true
	var choices: Array[StringName] = _pairs_for(fighter, distance)
	if choices.is_empty() or randf() < 0.45:
		return false
	_attack(choices.pick_random())
	return true


## Every pair but the special that is ready and reaches this far.
func _pairs_for(fighter: Fighter3D, distance: float) -> Array[StringName]:
	return FighterData.PAIRS.filter(func(keys: StringName) -> bool:
		return keys != FighterData.SPECIAL and _fits(fighter, fighter.data.get_move(keys), distance))


func _in_reach(candidate: MoveData, distance: float) -> bool:
	return distance >= candidate.ai_range.x and distance <= candidate.ai_range.y


func _fits(fighter: Fighter3D, candidate: MoveData, distance: float) -> bool:
	return fighter.can_use(candidate) and distance >= candidate.ai_range.x and distance <= candidate.ai_range.y
class_name Fighter3D
extends Node3D
## State machine, movement and damage. Moves come from FighterData, the 3D side
## from FighterLook3D, decisions from a FighterController. Positions are metres
## (y up); data and most constants are in 2D pixels. Fighters move along their
## heading and may sidestep off the line, which the camera then follows. Match3D
## calls tick(); online it may restore an earlier state and call it again, so all
## variables that decide a fight are in STATE, and nothing may depend on the
## physics engine, on timers or on chance.

signal health_changed(current: float, maximum: float)
signal meter_changed(current: float)
## Hits this fighter has taken in a row.
signal combo_taken(count: int)
signal projectile_fired(data: ProjectileData, origin: Vector3, shooter: Fighter3D)
## The same, only for eyes and ears. This one and the next ones do not come again when
## a moment is played again (_tell).
signal shot_heard(data: ProjectileData, origin: Vector3)
signal effect_requested(texture: Texture2D, at: Vector3)
signal impact(at: Vector3, strength: float, blocked: bool)
## For the ears: the swing or cast of a move begins, this fighter is hit or
## blocks, or makes a noise of their own (a name in assets/audio/common).
signal move_heard(move: MoveData)
signal struck(hit: HitData, blocked: bool)
signal stirred(sound: StringName)
## Something this fighter did well, for the screen: "COUNTER" or "ESCAPED".
signal noticed(word: StringName)
signal knocked_out
## An ultimate begins; it lands on the opponent, who will take this much in the
## scene that follows (UltimateScene).
signal ultimate_started(fighter: Fighter3D)
signal ultimate_landed(fighter: Fighter3D, damage: float)

enum State {
	IDLE, WALK, RUN, CROUCH, JUMP, LIGHT, HEAVY, PAIR, SPECIAL,
	BLOCK, HITSTUN, KNOCKDOWN, KO, VICTORY, BACKDASH, ROLL, FLINCH,
}
enum HitResult { MISS, BLOCKED, HIT }

const M: float = WorldScale.M
const STATE: Array[StringName] = [
	&"position", &"velocity", &"state", &"heading", &"health", &"meter", &"move", &"hit_height", &"is_ultimate", &"in_scene", &"holder",
	&"_on_floor", &"_desperate", &"_ultimate_used", &"_stun", &"_lie", &"_combo", &"_bound_hits", &"_bound_by", &"_jumping",
	&"_low_blocked", &"_catching", &"_caught_for", &"_set_hits", &"_set_attack", &"_set_left", &"_flinch_left", &"_guard_shut",
	&"_spared", &"_attack_number", &"_shove", &"_roll_left", &"_roll_way", &"_chain", &"_connected", &"_grab_gap", &"_grip_left",
	&"_escape_left", &"_escape_tried", &"_countered_by", &"_seen_step", &"_windup_steps", &"_windup_pace", &"_unheard", &"_key",
	&"_slow_left", &"_armour_left", &"_haste_left", &"_attack_age", &"_step_left", &"_step_way", &"_step_delay", &"_since_step",
	&"_turn_delay", &"_off_line", &"_ducked", &"_attack_delay", &"_dash_left", &"_dash_delay", &"_cooldowns",
]
const NOT_STATE: Array[StringName] = [
	&"model", &"hurtbox", &"hitbox", &"data", &"controller", &"opponent", &"facing", &"axis", &"look", &"ultimate", &"scene",
	&"homing", &"journal", &"_shown_health", &"_shown_meter", &"_shown_combo",
]
## In the order in which they cancel each other.
const ATTACK_STATES: Array[State] = [State.LIGHT, State.HEAVY, State.PAIR, State.SPECIAL]
const NEUTRAL_STATES: Array[State] = [State.IDLE, State.WALK, State.RUN, State.CROUCH, State.BLOCK]
## The meter is only for the special, which costs all of it.
const MAX_METER: float = 50.0
const GRAVITY: float = 2500.0
const FRICTION: float = 2400.0
## Someone on the floor stays there over so small a height (metres).
const SNAP: float = 0.1
const CHIP_RATIO: float = 0.15
## A jump sets off this much faster than the data says and falls this much harder: about
## 35 frames instead of 50, and a little lower. Launches and leaps in attacks do not change.
const JUMP_SPEED: float = 1.2
const JUMP_GRAVITY: float = 1.73
## Damage of the first, second ... attack in a row that could not be guarded.
const COMBO_SHARES: Array[float] = [1.0, 0.7, 0.5, 0.4, 0.3]
const STAND_HEIGHT: float = 235.0
const LOW_HEIGHT: float = 150.0
## A fallen fighter can get up after this long, and stays down until they do.
const LIE_TIME: float = 0.3
## A juggle or stagger ends in a knockdown after this many hits.
const MAX_COMBO: int = 9
## Light and heavy attacks only stun as the last of this many clean hits in a
## row, each at most SET_TIME after the one before. The others push a little.
const SET_SIZE: int = 3
const SET_TIME: float = 1.0
const FLINCH_PUSH: float = 0.7
## The hits before that make the victim flinch: they cannot act until the attacker has
## been ready again for this long (seconds), but can guard after GUARD_SHUT.
const AHEAD: Dictionary[State, float] = {State.LIGHT: 0.1, State.HEAVY: 0.085}
const GUARD_SHUT: float = 0.13
## After a lower hit the attacker is hardly ready before them.
const LOW_AHEAD: float = 0.017
## Whoever blocks can act this long before the attacker (seconds). A lower hit is as fast
## as any other (the user wants it so), and pays only here: the blocker has much more
## time, and the attacker cannot cancel it into anything.
const BEHIND: Dictionary[State, float] = {State.LIGHT: 0.05, State.HEAVY: 0.15}
const LOW_BEHIND: float = 0.33
const SHORTEST_BLOCK: float = 0.07
## A blocked upper hit holds the blocker up this much longer: what it gets for being ducked.
const UPPER_EDGE: float = 0.067
## Share of the damage of a blow that was aimed low. Moves that are always low have their own.
const LOWER_SHARE: float = 0.7
## A lower attack goes under upper hits from this long after it began.
const UNDER_FROM: float = 0.05
## A heavy attack or pair that hits into an attack stuns for this long after the attacker is ready again.
const COUNTER_AHEAD: float = 0.2
const COUNTER_STATES: Array[State] = [State.HEAVY, State.PAIR]
## Someone caught by a grab breaks free with a punch in this time (seconds). Grabs that
## throw at once hold on for GRIP_TIME first, their clip at GRIP_PACE.
const ESCAPE_TIME: float = 0.25
const GRIP_TIME: float = 0.27
const GRIP_PACE: float = 0.1
## After that both are pushed apart (2D pixels a second), and wait at least so long.
const ESCAPE_PUSH: float = 480.0
const ESCAPE_REST: float = 0.3
const ESCAPE_GAP: float = 90.0
## A light or heavy attack that is a shot makes them flinch for this long.
const SHOT_FLINCH: float = 0.25
## Share of the damage that reaches someone lying on the floor.
const FLOOR_SHARE: float = 0.5
## A roll away from where one fell: seconds and metres.
const ROLL_TIME: float = 0.5
const ROLL_DISTANCE: float = 1.9
## Any attack key on the floor. The same for everyone.
const RISING_KICK: MoveData = preload("res://assets/fighters/shared/rising_kick.tres")
const GUARD_DISTANCE: float = 330.0
## So many light attacks may follow each other.
const LIGHT_CHAIN: int = 3
## A second key this soon after an attack began still turns it into the pair.
const PAIR_LATE: float = 0.09
## Share of the usual pace while slowed.
const SLOWED: float = 0.5
const HASTE: float = 1.5
## A throw that answers an attack reaches this far (2D pixels).
const COUNTER_REACH: float = 230.0
## A stance can be left again after this many steps.
const STANCE_LOCK: int = 3
## Pause after an attack ends before the next one may start. Hits that link
## into a combo are not affected.
const ATTACK_DELAY: float = 0.2
## Attacks strike in this frame (60 a second), as the quicker ones in Tekken: whatever is
## faster in the data winds up more slowly, evenly from the first frame on, and whatever is
## slower more quickly, but by no more than QUICKEST.
const STRIKE_FRAME: Dictionary[State, int] = {State.LIGHT: 10, State.HEAVY: 12, State.PAIR: 12}
const QUICKEST: float = 1.3
## The same for shots that are not light: they reach further, so they take longer.
const SHOT_FRAME: int = 15
## How fast a single-key attack is taken back once it has struck. Slower than it came, so
## that the eye sees where it landed. The next hit of a combo does not wait for it.
const TAKE_BACK: Dictionary[State, float] = {State.LIGHT: 0.42, State.HEAVY: 0.46}
## The pause after those: most of it has already gone into the way back.
const TAKE_BACK_DELAY: float = 0.08
const BACKDASH_SPEED: float = 920.0
const BACKDASH_TIME: float = 0.28
## Pause before the next backdash.
const BACKDASH_DELAY: float = 0.3
## Meter gained per point of damage dealt, dealt to a blocker and taken, and for blocking.
const METER_HIT: float = 0.75
const METER_BLOCKED: float = 0.3
const METER_HURT: float = 0.4
const METER_GUARD: float = 2.0
## The same for everyone; FighterData.max_health is not used.
const MAX_HEALTH: float = 150.0
## A sidestep: metres, seconds, how soon it can turn into an attack, and the
## pause before the next one.
const STEP_DISTANCE: float = 1.0
const STEP_TIME: float = 0.22
const STEP_CANCEL: float = 0.11
const STEP_DELAY: float = 0.2
## Someone who was stepped around keeps looking the old way for this long, and at
## least this long after an attack that missed because of it.
const TURN_DELAY: float = 0.32
const TURN_AFTER_ATTACK: float = 0.1
## A backdash can turn into its attack after this many seconds.
const BACKDASH_CANCEL: float = 0.08
## A homing skill closes in this fast (2D pixels a second) on someone who
## stepped at most HOMING_MEMORY seconds ago, until it is HOMING_GAP away.
const HOMING_PACE: float = 520.0
const HOMING_MEMORY: float = 0.3
const HOMING_GAP: float = 90.0
## Homing skills and shots only follow someone at most this far away (2D pixels).
const HOMING_SIGHT: float = 320.0
## A special or ultimate that begins while the opponent is stunned catches them:
## the stun lasts until it has struck, but no longer than this without a hit.
const CATCH_TIME: float = 1.6
## Direction moves step in no closer than this (2D pixels), so bodies do not overlap.
const LUNGE_GAP: float = 105.0
## Two steps this close together count as made at the same time.
const STEP_TOGETHER: float = 0.1
## Attacks run along a lane this wide to each side of their line (metres).
const LANE: float = 0.55
## Fighters stay inside a circle of this radius (metres).
const RING: float = 7.3
## A direction pressed this soon after the attack still sets its height.
const LATE_AIM: float = 0.05
## The ultimate can be used once per round, from the moment one's own health has
## come down to this.
const ULTIMATE_HEALTH: float = 50.0
const ULTIMATE: StringName = &"ultimate"
## An ultimate takes this share of the victim's current health, or a fixed
## amount once they are below ULTIMATE_LOW health points. The latter can finish them.
const ULTIMATE_SHARE: float = 0.6
const ULTIMATE_LOW: float = 50.0
const ULTIMATE_LOW_DAMAGE: float = 30.0
## Share of the damage dealt that every clean hit gives back as health.
const LIFE_STEAL: float = 0.15

@export var model: FighterModel3D
@export var hurtbox: Hurtbox3D
@export var hitbox: Hitbox3D

var velocity: Vector3 = Vector3.ZERO
var data: FighterData
var controller: FighterController
var opponent: Fighter3D
var state: State = State.IDLE
## Where this fighter looks, flat on the floor. Attacks and walking follow it.
var heading: Vector3 = Vector3.RIGHT
## 1 when that is toward the right of the screen, -1 toward the left.
var facing: int:
	get:
		return 1 if heading.dot(axis.right) >= 0.0 else -1
## Shared with the opponent and the camera.
var axis: FightAxis = FightAxis.new()
var health: float = MAX_HEALTH
var meter: float = 0.0
var move: MoveData
var hit_height: HitHeight.Kind = HitHeight.Kind.MIDDLE
var look: FighterLook3D
var ultimate: MoveData
## What follows when it lands. Match3D builds it.
var scene: UltimateScene
## The one move that follows a sidestep.
var homing: MoveData
## Their health has come down to ULTIMATE_HEALTH in this round; getting some back
## does not change that. And whether they have used the ultimate since.
var _desperate: bool = false
var _ultimate_used: bool = false
## True from the key until the strike or its scene is over.
var is_ultimate: bool = false
## In an ultimate's scene, which moves both fighters.
var in_scene: bool = false
## What has been shown of the fight. Match3D sets it.
var journal: Journal = Journal.new()
## The opponent who carries this fighter through a throw.
var holder: Fighter3D

var _on_floor: bool = false
var _stun: float = 0.0
var _lie: float = 0.0
var _combo: int = 0
## Attacks taken in a row without a chance to guard, and the last of them: the number of
## the attack, or what was shot. Several hits of one attack count once.
var _bound_hits: int = 0
var _bound_by: Variant = null
## In a jump of their own, which has its own gravity.
var _jumping: bool = false
## The current attack was a lower hit and has been blocked.
var _low_blocked: bool = false
## This fighter's special or ultimate began while the opponent was stunned.
var _catching: bool = false
## How long the current stun has been drawn out by such an attack.
var _caught_for: float = 0.0
## Clean light and heavy attacks taken in a row, the number of the last one,
## and the time left until the row is forgotten.
var _set_hits: int = 0
var _set_attack: int = 0
var _set_left: float = 0.0
## Time left of a flinch, and until this fighter can guard again in it. Runs on while they are stunned.
var _flinch_left: float = 0.0
var _guard_shut: float = 0.0
## The grab or ultimate they are caught in went through a block: it cannot kill.
var _spared: bool = false
## Counts this fighter's attacks, so that one with several hits is known as one.
var _attack_number: int = 0
## Push of a hit that did not stun. Fades on its own, whatever the state.
var _shove: Vector3 = Vector3.ZERO
var _roll_left: float = 0.0
var _roll_way: Vector3 = Vector3.ZERO
var _chain: int = 0
var _connected: bool = false
## How far away the opponent was when the throw began.
var _grab_gap: float = 0.0
## Time left of the hold before a grab without a follow-up throws.
var _grip_left: float = 0.0
## Time left to break free of a grab, and whether the only try has been used.
var _escape_left: float = 0.0
var _escape_tried: bool = false
## Number of the opponent's attack that was a counter hit on this fighter.
var _countered_by: int = 0
var _seen_step: int = -1
## The steps before the strike of the current attack, and how fast they run.
var _windup_steps: int = 0
var _windup_pace: float = 1.0
## The swing has not been heard yet.
var _unheard: bool = false
## The key that began the current attack. Empty for a pair.
var _key: StringName = &""
var _slow_left: float = 0.0
var _armour_left: float = 0.0
var _haste_left: float = 0.0
var _attack_age: float = 0.0
var _step_left: float = 0.0
var _step_way: Vector3 = Vector3.ZERO
var _step_delay: float = 0.0
var _since_step: float = INF
## Time left until this fighter turns to an opponent who stepped aside.
var _turn_delay: float = 0.0
## The current attack goes down the old line.
var _off_line: bool = false
## Whether the current block is a ducking one.
var _ducked: bool = false
var _attack_delay: float = 0.0
var _dash_left: float = 0.0
var _dash_delay: float = 0.0
var _cooldowns: Dictionary[MoveData, float] = {}
## What the screen says right now.
var _shown_health: float = -1.0
var _shown_meter: float = -1.0
var _shown_combo: int = 0


func setup(new_data: FighterData, new_controller: FighterController, tint: Color) -> void:
	data = new_data
	controller = new_controller
	if controller is AIController3D:
		(controller as AIController3D).body = self
	add_child(controller)
	look = FighterLook3D.for_fighter(data)
	ultimate = look.ultimate
	homing = data.get_move(FighterData.HOMING)
	model.journal = journal
	model.setup(look, tint)


## Puts the fighter back on their feet for a new round. Meter carries over.
func reset(start_x: float, new_facing: int) -> void:
	position = Vector3(start_x * M, 0, 0)
	velocity = Vector3.ZERO
	_on_floor = true
	axis.reset()
	heading = Vector3(new_facing, 0, 0)
	health = MAX_HEALTH
	_desperate = false
	_ultimate_used = false
	_stun = 0.0
	_catching = false
	_combo = 0
	_set_hits = 0
	_set_left = 0.0
	_spared = false
	_countered_by = 0
	_shove = Vector3.ZERO
	_attack_delay = 0.0
	_dash_delay = 0.0
	_step_left = 0.0
	_step_delay = 0.0
	_since_step = INF
	_turn_delay = 0.0
	_off_line = false
	in_scene = false
	model.transform = Transform3D.IDENTITY
	holder = null
	_end_effects()
	_cooldowns.clear()
	controller.clear()
	_enter(State.IDLE, data.idle, &"idle")
	_update_look(0.0)
	reset_physics_interpolation()
	_show_numbers()


## Called by Match3D, 60 times a second.
func tick(delta: float) -> void:
	if data == null or in_scene:
		return
	if _can_catch():
		controller.keep_action()          # pressed in time, even if the hit is still landing
	controller.tick(self, delta)
	_attack_delay -= delta
	_dash_delay -= delta
	_step_delay -= delta
	_since_step += delta
	_turn_delay -= delta
	for key: MoveData in _cooldowns:
		_cooldowns[key] -= delta
	_tick_set(delta)
	_tick_effects(delta)
	if holder:
		_tick_held(delta)
		return

	match state:
		State.IDLE, State.WALK, State.RUN, State.CROUCH, State.BLOCK:
			_tick_neutral(delta)
		State.JUMP:
			_tick_jump()
		State.LIGHT, State.HEAVY, State.PAIR, State.SPECIAL:
			_tick_attack(delta)
		State.BACKDASH:
			if _step_left > 0.0:
				_tick_step(delta)
			else:
				_tick_backdash(delta)
		State.HITSTUN:
			_tick_hitstun(delta)
		State.FLINCH:
			_tick_flinch(delta)
		State.KNOCKDOWN, State.KO:
			_tick_knockdown(delta)
		State.ROLL:
			_tick_roll(delta)
		State.VICTORY:
			_move_along(0.0)

	if not is_on_floor():
		velocity.y -= GRAVITY * (JUMP_GRAVITY if _jumping else 1.0) * M * delta
	position += _shove * delta
	_shove = _shove.move_toward(Vector3.ZERO, FRICTION * 0.5 * M * delta)
	_slide(delta)
	_stay_in_ring()
	model.advance(delta * _clip_pace())
	_update_look(delta)


## The floor is flat, at height 0, and there are no walls.
func _slide(delta: float) -> void:
	var stays: bool = _on_floor and velocity.y <= 0.0
	position += velocity * delta
	_on_floor = velocity.y <= 0.0 and position.y <= (SNAP if stays else 0.0)
	if _on_floor:
		position.y = 0.0
		velocity.y = 0.0


# --- Going back ----------------------------------------------------------------

func save() -> Array:
	return [Snapshot.read(self, STATE), Snapshot.read(hitbox, Hitbox3D.STATE), _shape_of(hitbox.shape), hurtbox.height() / M,
		Snapshot.read(model, FighterModel3D.STATE), Snapshot.read(controller, controller.saved_names())]


func restore(saved: Array) -> void:
	Snapshot.write(self, STATE, saved[0])
	Snapshot.write(hitbox, Hitbox3D.STATE, saved[1])
	var box: Array = saved[2]
	(hitbox.shape.shape as BoxShape3D).size = box[0]
	hitbox.shape.position = box[1]
	hitbox.shape.disabled = box[2]
	hurtbox.set_height(saved[3])
	Snapshot.write(model, FighterModel3D.STATE, saved[4])
	Snapshot.write(controller, controller.saved_names(), saved[5])


func _shape_of(shape: CollisionShape3D) -> Array:
	return [(shape.shape as BoxShape3D).size, shape.position, shape.disabled]


## Once the past has been played again: the screen shows how it is now.
func catch_up() -> void:
	model.catch_up()
	model.set_guard(state == State.BLOCK)
	_show_numbers()


## For eyes and ears only: nothing that has been shown comes again.
func _tell(what: Signal, args: Array) -> void:
	var title: String = "%s %s" % [name, what.get_name()]
	for arg: Variant in args:
		if arg is Resource or arg is StringName or arg is bool:
			title += " %s" % arg
	if journal.is_news(title):
		what.emit.callv(args)


func _jolt(height: HitHeight.Kind = HitHeight.Kind.MIDDLE, strength: float = 1.0) -> void:
	if journal.is_news("%s jolt" % name):
		model.flinch(height, strength)


func _show_numbers() -> void:
	if journal.is_replaying:
		return
	if health != _shown_health:
		_shown_health = health
		health_changed.emit(health, MAX_HEALTH)
	if meter != _shown_meter:
		_shown_meter = meter
		meter_changed.emit(meter)
	if _combo != _shown_combo:
		_shown_combo = _combo
		combo_taken.emit(_combo)


# --- Queries -----------------------------------------------------------------

func is_on_floor() -> bool:
	return _on_floor


func is_attacking() -> bool:
	return state in ATTACK_STATES


func is_down() -> bool:
	return state == State.KNOCKDOWN or state == State.KO or state == State.ROLL


## Flat on the floor and not getting up yet: lower attacks reach them.
func is_lying() -> bool:
	return state == State.KNOCKDOWN and model.clip == data.lying and is_on_floor()


## Seconds since this fighter could have got up.
func lying_time() -> float:
	return -_lie if is_lying() else 0.0


## The number of the running light or heavy attack, 0 during anything else.
func basic_attack() -> int:
	return _attack_number if state == State.LIGHT or state == State.HEAVY else 0


func is_stunned() -> bool:
	return state == State.HITSTUN and holder == null


## The special or ultimate that caught a stunned opponent has not finished striking.
func is_catching() -> bool:
	if not _catching:
		return false
	if (state == State.SPECIAL and model.step <= _final_live_step()):
		return true
	for node: Node in get_tree().get_nodes_in_group(&"projectiles_3d"):
		if (node as Projectile3D).is_catch_of(self):
			return true
	return false


## A special or ultimate was pressed, can be paid for, and the opponent is stunned.
func _can_catch() -> bool:
	if opponent == null or not opponent.is_stunned():
		return false
	match controller.wanted_action():
		FighterData.SPECIAL:
			return can_use(data.special) and state != State.SPECIAL
		ULTIMATE:
			return can_ultimate()
	return false


func is_resting() -> bool:
	return is_down() and is_on_floor() and velocity.y <= 0.0


func has_connected() -> bool:
	return _connected


## In 2D pixels, so AI ranges and guard distances keep their values.
func distance_to_opponent() -> float:
	return FightAxis.flat(opponent.position - position).length() / M


func can_use(wanted: MoveData) -> bool:
	return wanted != null and meter >= cost_of(wanted) and _cooldowns.get(wanted, 0.0) <= 0.0


func cost_of(wanted: MoveData) -> float:
	return MAX_METER if wanted.meter_cost > 0.0 else 0.0


func can_ultimate() -> bool:
	return has_ultimate() and is_on_floor()


## Low on health and not used yet in this round. Shown by an orange glow.
func has_ultimate() -> bool:
	return ultimate != null and _desperate and not _ultimate_used and health > 0.0


func is_stepping() -> bool:
	return state == State.BACKDASH and _step_left > 0.0


## Still looking at the place the opponent stepped away from.
func is_turned_away() -> bool:
	return _off_line or _turn_delay > 0.0


## In the middle of a throw, with or without the opponent still in hand.
func is_throwing() -> bool:
	return is_attacking() and (not move.carry.is_empty() or _grip_left > 0.0)


## A homing skill that has not finished striking yet: it keeps following.
func is_tracking() -> bool:
	return is_attacking() and move == homing and model.step <= _last_live_step()


## Whether an attack along `line` from `origin` goes past this fighter's side.
func sidesteps(origin: Vector3, line: Vector3, attacker: Fighter3D) -> bool:
	if absf((position - origin).dot(line.cross(Vector3.UP))) > LANE:
		return true
	return is_stepping() and attacker.is_turned_away()


func is_threatened() -> bool:
	return threat() != null


## The attacking opponent or the projectile that is about to arrive, if any.
func threat() -> Node3D:
	if opponent.is_attacking() and distance_to_opponent() < GUARD_DISTANCE:
		return opponent
	for node: Node in get_tree().get_nodes_in_group(&"projectiles_3d"):
		if (node as Projectile3D).is_threat_to(self):
			return node
	return null


func threat_height() -> HitHeight.Kind:
	var source: Node3D = threat()
	if source is Projectile3D:
		return (source as Projectile3D).height
	return opponent.hit_height


## Down low and waiting for a key (MoveData.stance).
func in_stance() -> bool:
	return is_attacking() and move.is_stance(model.step)


## In the middle of a blow at the legs: upper hits go over it.
func is_swinging_low() -> bool:
	return is_attacking() and is_on_floor() and hit_height == HitHeight.Kind.LOWER and move.active_steps.x >= 0 \
			and _attack_age >= UNDER_FROM and not is_throwing()


func is_ducking() -> bool:
	if not is_on_floor():
		return false
	return state == State.CROUCH or (state == State.BLOCK and _stun > 0.0 and _ducked) or (_can_guard_flinching() and controller.down)


# --- States ------------------------------------------------------------------

func _tick_neutral(delta: float) -> void:
	if state == State.BLOCK and _stun > 0.0:
		_stun -= delta
		_slow_down(delta)
		_switch_guard()
		return
	if not is_on_floor():
		_enter(State.JUMP, data.jump, &"jump_rise")
		return
	face_opponent()
	if _try_attack():
		return
	var way: int = _wanted_step()
	if way != 0 and _step_delay <= 0.0:
		_start_step(way)
		return
	if controller.jump:
		_jump()
		return
	if controller.dash == -facing and _dash_delay <= 0.0:
		controller.dash = 0.0
		_dash_left = BACKDASH_TIME
		_move_along(-BACKDASH_SPEED * _pace() * M)
		_enter(State.BACKDASH, data.jump, &"backdash")
		_tell(stirred, [&"step"])
	elif controller.down:
		_move_along(0.0)
		_enter(State.CROUCH, data.crouch, &"block_low" if is_threatened() else &"crouch", false)
	elif controller.move != 0.0 and controller.run and not _holds_back():
		_move_along(controller.move * facing * data.run_speed * _pace() * M)
		_enter(State.RUN, data.run, &"run", false)
	elif controller.move != 0.0:
		_move_along(controller.move * facing * data.walk_speed * _pace() * M * (0.8 if _holds_back() else 1.0))
		_enter(State.WALK, data.walk, &"walk_back" if _holds_back() else &"walk", false)
	else:
		_slow_down(delta)
		_enter(State.IDLE, data.idle, &"idle", false)


func _jump() -> void:
	_move_along(controller.move * facing * maxf(data.walk_speed * 1.35 * M, FightAxis.flat(velocity).length()))
	velocity.y = data.jump_velocity * JUMP_SPEED * M
	_jumping = true
	_enter(State.JUMP, data.jump, &"jump_rise")
	_tell(stirred, [&"jump"])


# --- Sidestep ----------------------------------------------------------------

## -1 steps away from the camera, 1 toward it.
func _start_step(way: int) -> void:
	_clear_step_wish()
	_turn_delay = 0.0
	_off_line = false
	_attack_delay = 0.0          # a hit may follow at once
	face_opponent()
	_step_way = axis.depth * way
	_step_left = STEP_TIME
	opponent.on_opponent_step()
	var to_the_right: bool = _step_way.dot(heading.cross(Vector3.UP)) > 0.0
	_enter(State.BACKDASH, data.jump, &"step_right" if to_the_right else &"step_left")
	_tell(stirred, [&"step"])


## Quick at first, slower toward the end. Always looks at the opponent.
func _tick_step(delta: float) -> void:
	face_opponent()
	_step_left -= delta
	var pace: float = 2.0 * STEP_DISTANCE / STEP_TIME * maxf(_step_left / STEP_TIME, 0.0)
	velocity = _step_way * pace + Vector3(0, velocity.y, 0)
	# Not in its last tick: that would count as a backdash, which has an attack of its own.
	if _step_left > 0.0 and _step_left <= STEP_TIME - STEP_CANCEL:
		_since_step = 0.0
		if _try_attack():
			velocity = _step_way * pace * 0.35
			_step_delay = STEP_DELAY
			return
	if _step_left <= 0.0:
		_since_step = 0.0
		_step_delay = STEP_DELAY
		_move_along(0.0)
		_enter(State.IDLE, data.idle, &"idle")


## The other one stepped aside. Unless this fighter stepped too, they keep
## looking the old way for a moment, and a running attack misses.
func on_opponent_step() -> void:
	if is_tracking() or is_stepping() or _since_step < STEP_TOGETHER:
		return
	_turn_delay = TURN_DELAY
	_off_line = is_attacking()


func _wanted_step() -> int:
	if controller is PlayerController3D:
		return (controller as PlayerController3D).step
	if controller is AIController3D:
		return (controller as AIController3D).step
	return 0


func _clear_step_wish() -> void:
	if controller is PlayerController3D:
		(controller as PlayerController3D).step = 0
	elif controller is AIController3D:
		(controller as AIController3D).step = 0


## A blocker may change between standing and ducking from one hit to the next.
func _switch_guard() -> void:
	var ducks: bool = controller.down
	if ducks == _ducked or not (ducks or _holds_back()):
		return
	_ducked = ducks
	_enter(State.BLOCK, data.block, &"block_low" if _ducked else &"block")


func _tick_jump() -> void:
	if is_on_floor() and velocity.y <= 0.0:
		# Fighters touch down unheard when a round puts them on the floor.
		if model.step == 2:
			_tell(stirred, [&"land"])
		_enter(State.IDLE, data.idle, &"idle")
		return
	var pose: int = 0 if velocity.y > 420.0 * M else (1 if velocity.y > -420.0 * M else 2)
	model.show_step(pose)
	if controller.wanted_action() in FighterData.KEYS:
		_try_attack()


func _tick_attack(delta: float) -> void:
	_attack_age += delta
	if _grip_left > 0.0:
		_tick_grip(delta)
		return
	if _attack_age <= LATE_AIM and not is_ultimate and not is_throwing() and hit_height == HitHeight.Kind.MIDDLE:
		_apply_late_aim()
	var step: int = model.step
	if move.is_stance(step - STANCE_LOCK) and (_holds_back() or controller.jump):
		_enter(State.IDLE, data.idle, &"idle")          # up again, to block or jump
		return
	# Follows an opponent who moves during the windup, unless they stepped away.
	var follows: bool = step < _first_live_step() or is_tracking() or _catching
	if not _off_line and (is_on_floor() or is_tracking()) and opponent.is_on_floor() and follows and not is_throwing():
		face_opponent()
	hitbox.aim(heading)
	if _unheard and _until_strike() <= 1.0 / move.clip.fps:
		_unheard = false
		_tell(move_heard, [move])
	if step != _seen_step:
		_seen_step = step
		_on_attack_step(step)
	if move.lunge != Vector2.ZERO and step >= move.lunge_steps.x and step <= move.lunge_steps.y:
		_move_along(_lunge_speed() * M * (1.0 if _is_chasing() else _clip_pace()))
	elif _is_chasing():
		_move_along(_chase_speed() * M)
	elif is_on_floor():
		_slow_down(delta)
	if opponent.holder == self:
		_carry()
	if hitbox.tick(step, delta):
		_connected = true
		if opponent.holder == self:
			if move.follow_up:
				_start_throw()
			else:
				_grip_left = GRIP_TIME
				hitbox.disarm()          # it hurts when the hold ends
			return
	if ((_connected and not _low_blocked and not move.is_active(step)) or _can_catch() or _can_pair_up() or in_stance()) and _try_attack():
		return
	var whiffed: bool = move.whiff_step >= 0 and step >= move.whiff_step and not _connected
	if model.finished or whiffed:
		hitbox.disarm()
		_attack_delay = TAKE_BACK_DELAY if state in TAKE_BACK else ATTACK_DELAY
		if _off_line:
			_off_line = false
			_turn_delay = maxf(_turn_delay, TURN_AFTER_ATTACK)
		if is_on_floor():
			_enter(State.IDLE, data.idle, &"idle")
		else:
			_enter(State.JUMP, data.jump, &"jump_fall")


func _first_live_step() -> int:
	if move.active_steps.x >= 0:
		return move.active_steps.x
	return move.spawn_steps[0] if not move.spawn_steps.is_empty() else 0


func _last_live_step() -> int:
	return move.active_steps.y if move.active_steps.x >= 0 else _first_live_step()


## The last step at which the move strikes or fires.
func _final_live_step() -> int:
	return move.active_steps.y if move.active_steps.x >= 0 or move.spawn_steps.is_empty() else move.spawn_steps[-1]


## Works out how fast the steps before the strike have to run, so that it comes in this
## frame. Only what happens on the ground can change: a leap falls at its own speed.
func _plan_windup(frame: int) -> void:
	_windup_steps = 0
	var steps: int = _first_live_step()
	var waits: int = mini(steps, move.lunge_steps.x) if move.lunge.y != 0.0 else steps
	if frame <= 0 or waits <= 0 or move.invulnerable or is_throwing():
		return
	var longer: float = ((frame - 1) / 60.0 * move.clip.fps - (steps - waits)) / waits
	_windup_steps = waits
	_windup_pace = 1.0 / maxf(longer, 1.0 / QUICKEST)


## Seconds until the attack can hit, or 0 for a cast.
func _until_strike() -> float:
	if move.active_steps.x < 0:
		return 0.0
	var at: float = model.progress()
	var time: float = maxf(move.active_steps.x - maxf(at, _windup_steps), 0.0)
	if at < _windup_steps:
		time += (_windup_steps - at) / _windup_pace
	return time / move.clip.fps


## Seconds until this fighter could begin another attack.
func _busy_time() -> float:
	var at: float = model.progress()
	var struck_by: float = maxf(_final_live_step() + 1.0, at)
	var back: float = maxf(move.clip.frames.size() - struck_by, 0.0) / TAKE_BACK.get(state, 1.0)
	return (struck_by - at + back) / move.clip.fps + (TAKE_BACK_DELAY if state in TAKE_BACK else ATTACK_DELAY)


## Before the strike as planned, slower after it.
func _clip_pace() -> float:
	if _grip_left > 0.0:
		return GRIP_PACE
	if is_attacking() and model.step < _windup_steps and is_on_floor():
		return _windup_pace
	if not state in TAKE_BACK or not is_on_floor() or is_throwing() or model.step <= _final_live_step():
		return 1.0
	return TAKE_BACK[state]


func _lunge_speed() -> float:
	if _is_chasing():
		return maxf(move.lunge.x, _chase_speed())
	if move.lunge.x > 0.0 and distance_to_opponent() <= LUNGE_GAP and move in look.direction_moves():
		return 0.0
	return move.lunge.x


## A homing strike makes up for the distance a sidestep has opened.
func _is_chasing() -> bool:
	if _catching and move.active_steps.x >= 0:
		return model.step <= move.active_steps.y and distance_to_opponent() > HOMING_GAP
	if move.active_steps.x < 0 or not is_tracking() or distance_to_opponent() <= HOMING_GAP or distance_to_opponent() > HOMING_SIGHT:
		return false
	return opponent.is_stepping() or opponent._since_step < HOMING_MEMORY


## To someone who is caught it goes as fast as it has to, to strike in time.
func _chase_speed() -> float:
	if not _catching:
		return HOMING_PACE
	var middle: float = (move.active_steps.x + move.active_steps.y + 1) / 2.0
	var time_left: float = maxf((middle - model.progress()) / move.clip.fps, 0.1)
	return maxf((distance_to_opponent() - HOMING_GAP) / time_left, HOMING_PACE)


# --- Throws ------------------------------------------------------------------

func _start_throw() -> void:
	_grab_gap = distance_to_opponent()
	_start_move(move.follow_up, state)
	hitbox.disarm()          # the throw hits by letting go


## Holds on until it is too late to escape, and then throws.
func _tick_grip(delta: float) -> void:
	velocity = Vector3(0, velocity.y, 0)
	_grip_left -= delta
	if _grip_left <= 0.0:
		opponent.holder = null
		opponent._take_clean_hit(move, heading, self, true, opponent._contact(heading, hit_height), 0, hit_height)


## Moves the opponent along the throw's path, and drops them at its end.
func _carry() -> void:
	var at: float = minf(model.progress(), move.carry.size() - 1)
	var from: int = mini(int(at), move.carry.size() - 2)
	var start: Vector2 = move.carry[from] if from > 0 else Vector2(_grab_gap, 0.0)
	var spot: Vector2 = start.lerp(move.carry[from + 1], at - from)
	opponent.position = Vector3(position.x, 0.0, position.z) + heading * spot.x * M + Vector3(0, spot.y * M, 0)
	opponent._stay_in_ring()
	if model.step >= move.active_steps.x:
		opponent.be_thrown(move, heading, self)
	elif from == move.carry.size() - 2:
		opponent.model.play_clip(opponent.data.lying, &"lying", false)
	elif spot.y > 0.0:
		opponent.model.play_clip(opponent.data.launched, &"launched", false)


## Helpless until the throw lets go. The holder does the moving.
func _tick_held(delta: float) -> void:
	if not holder.is_throwing():
		holder = null
		_end_combo()
		_enter(State.IDLE, data.idle, &"idle")
	else:
		_try_escape(delta)
	model.advance(delta)
	_update_look(delta)


## The first attack key decides: a punch in time breaks free.
func _try_escape(delta: float) -> void:
	_escape_left -= delta
	var key: StringName = controller.wanted_action()
	if key == &"":
		return
	controller.consume_action()
	if _escape_tried or _escape_left <= 0.0 or not _has_punch(key):
		_escape_tried = true
		return
	var by: Fighter3D = holder
	holder = null
	_end_combo()
	_tell(noticed, [&"ESCAPED"])
	_tell(stirred, [&"guard_break"])
	_tell(impact, [_contact(by.heading, HitHeight.Kind.MIDDLE), 0.8, true])
	# Whoever was lifted or half over a shoulder comes down in front.
	var close: float = ESCAPE_GAP - FightAxis.flat(position - by.position).dot(by.heading) / M
	if close > 0.0:
		position += by.heading * close * 0.5 * M
		by.position -= by.heading * close * 0.5 * M
	var rest: float = maxf(ESCAPE_REST, sqrt(2.0 * maxf(position.y, 0.0) / (GRAVITY * M)))
	_break_away(by.heading, rest)
	by._break_away(-by.heading, rest)


func _has_punch(keys: StringName) -> bool:
	return FighterData.PUNCH_KEYS.any(func(key: StringName) -> bool: return key == keys or (FighterData.is_pair(keys) and String(keys).contains(key)))


## Out of a grab that failed. `rest` is the same for both, so neither acts first.
func _break_away(way: Vector3, rest: float) -> void:
	hitbox.disarm()
	_off_line = false
	_turn_delay = 0.0
	velocity = Vector3.ZERO
	_shove = way * ESCAPE_PUSH * M
	_attack_delay = rest
	if rest > ESCAPE_REST and position.y > 0.15:          # a long way down: lands on their feet
		_enter(State.JUMP, data.jump, &"jump_fall")
		return
	_flinch_left = rest
	_guard_shut = 0.0
	_enter(State.FLINCH, data.hitstun, &"hitstun")


## Slammed flat on the floor, without the flight of a normal knockdown.
func be_thrown(hit: MoveData, line: Vector3, attacker: Fighter3D) -> void:
	holder = null
	_take_clean_hit(hit, line, attacker, true, position + axis.depth * 0.25 + Vector3(0, 0.15, 0))
	velocity = line * hit.knockback.x * M
	_land()


## A quick step away that cannot block. A single key turns it into its own attack.
func _tick_backdash(delta: float) -> void:
	_slow_down(delta)
	_dash_left -= delta
	if _dash_left <= BACKDASH_TIME - BACKDASH_CANCEL and controller.wanted_action() not in [&"", ULTIMATE]:
		if _try_attack():
			_dash_delay = BACKDASH_DELAY
			return
	if _dash_left <= 0.0:
		_dash_delay = BACKDASH_DELAY
		_enter(State.IDLE, data.idle, &"idle")


func _tick_hitstun(delta: float) -> void:
	_slow_down(delta * 0.5)
	if _caught_for < CATCH_TIME and opponent.is_catching():
		_caught_for += delta
		return
	_stun -= delta
	_flinch_left -= delta
	if _stun <= 0.0 and _flinch_left > 0.0:
		_enter(State.FLINCH, data.hitstun, &"hitstun")
	elif _stun <= 0.0:
		_end_combo()
		_enter(State.IDLE, data.idle, &"idle")


## Knocked off balance by one of the first hits of a set.
func _tick_flinch(delta: float) -> void:
	_slow_down(delta)
	_flinch_left -= delta
	_guard_shut -= delta
	face_opponent()
	if _flinch_left <= 0.0:
		_enter(State.IDLE, data.idle, &"idle")


func _can_guard_flinching() -> bool:
	return state == State.FLINCH and _guard_shut <= 0.0


func _tick_knockdown(delta: float) -> void:
	if not is_on_floor() or velocity.y > 0.0:
		return
	_slow_down(delta)
	if model.clip == data.launched:
		_land()
	_lie -= delta
	if state == State.KO or _lie > 0.0:
		return
	if model.clip == data.lying:
		_leave_floor()
	elif model.finished:
		_enter(State.IDLE, data.idle, &"idle")


# --- On the floor ------------------------------------------------------------

func _land() -> void:
	_tell(stirred, [&"fall"])
	model.play_clip(data.lying, &"lying")
	_lie = LIE_TIME
	_set_left = SET_TIME          # hits on the floor may still add to the combo


## Nobody gets up unasked, except after the round.
func _leave_floor() -> void:
	var wish: FighterController.Rise = controller.rise
	if controller.wanted_action() not in [&"", ULTIMATE]:
		_end_combo()
		_start_rising_kick()
	elif wish == FighterController.Rise.LEFT or wish == FighterController.Rise.RIGHT:
		_end_combo()
		_start_roll(facing if wish == FighterController.Rise.RIGHT else -facing)
	elif wish == FighterController.Rise.STAND or not controller.enabled:
		_end_combo()
		model.play_clip(data.get_up, &"get_up")
	else:
		return
	controller.forget_rise()


func _start_rising_kick() -> void:
	controller.consume_action()
	_turn_delay = 0.0
	_key = &""
	_chain = LIGHT_CHAIN          # no light attack follows
	hit_height = HitHeight.Kind.MIDDLE
	_start_move(RISING_KICK, State.LIGHT)


## 1 rolls the way this fighter looks, -1 the other way.
func _start_roll(way: int) -> void:
	_roll_left = ROLL_TIME
	_roll_way = heading * way
	_enter(State.ROLL, data.get_up, &"roll_forward" if way > 0 else &"roll_back")
	_tell(stirred, [&"roll"])


func _tick_roll(delta: float) -> void:
	_roll_left -= delta
	var pace: float = 1.5 * ROLL_DISTANCE / ROLL_TIME * (1.0 - pow(1.0 - clampf(_roll_left / ROLL_TIME, 0.0, 1.0), 2.0))
	velocity = _roll_way * pace + Vector3(0, velocity.y, 0)
	if _roll_left <= 0.0:
		_move_along(0.0)
		_turn_delay = 0.0
		_enter(State.IDLE, data.idle, &"idle")


# --- Attacking ---------------------------------------------------------------

func _try_attack() -> bool:
	var action: StringName = controller.wanted_action()
	if action == &"" or (_attack_delay > 0.0 and not is_attacking() and not _can_catch()):
		return false
	if action == ULTIMATE:
		return _start_ultimate()
	if in_stance() and action != FighterData.SPECIAL:
		return _leave_stance(StringName(String(action).left(1)))
	var pairs_up: bool = _can_pair_up()
	if FighterData.is_pair(action) and not can_use(data.get_move(action)):
		if is_attacking() and _key != &"" and String(action).contains(_key) and _attack_age <= PAIR_LATE:
			return false          # its first key has already done what there is to do
		action = StringName(String(action).left(1))
	var next_chain: int = 0
	var directed: MoveData = _direction_move(action)
	var next: State = State.HEAVY if directed else _rank_of(action)
	if is_attacking() and not pairs_up:
		# Cancels only go upward (light > heavy > pair > special) or along the light chain.
		if next == State.LIGHT and state == State.LIGHT:
			next_chain = _chain + 1
			if next_chain >= LIGHT_CHAIN:
				return false
		elif next <= state:
			return false
	var wanted: MoveData = directed if directed else data.get_move(action)
	if not can_use(wanted):
		return false
	controller.consume_action()
	_chain = next_chain
	_key = &"" if FighterData.is_pair(action) else action
	hit_height = wanted.height_for(_wanted_height())
	_add_meter(-cost_of(wanted))
	_start_move(wanted, next)
	return true


func _leave_stance(key: StringName) -> bool:
	var wanted: MoveData = move.stance.get(key)
	if wanted == null:
		return false
	controller.consume_action()
	_key = &""
	hit_height = wanted.height_for(HitHeight.Kind.MIDDLE)
	_start_move(wanted, State.PAIR, STRIKE_FRAME.get(_rank_of(key), 0))
	return true


func _rank_of(keys: StringName) -> State:
	if keys == FighterData.SPECIAL:
		return State.SPECIAL
	if FighterData.is_pair(keys):
		return State.PAIR
	return State.HEAVY if keys in FighterData.HEAVY_KEYS else State.LIGHT


## The second key of a pair came a moment after the first one, whose attack has
## not touched anything yet.
func _can_pair_up() -> bool:
	if not is_attacking() or _connected or _key == &"" or _attack_age > PAIR_LATE or not is_on_floor():
		return false
	var wanted: StringName = controller.wanted_action()
	return FighterData.is_pair(wanted) and String(wanted).contains(_key) and can_use(data.get_move(wanted))


## The attack that belongs to the direction held with a punch, or to the dash
## that any key comes out of. Never in the middle of a combo or in the air.
func _direction_move(action: StringName) -> MoveData:
	if action not in FighterData.KEYS or is_attacking() or not is_on_floor():
		return null
	if state == State.BACKDASH and not is_stepping():
		return look.dash_back
	if controller.move == 0.0:
		return null
	if controller.run and not _holds_back():
		return look.dash_forward
	if action not in FighterData.PUNCH_KEYS:
		return null
	return look.back if _holds_back() else look.forward


func _start_ultimate() -> bool:
	if not can_ultimate():
		return false
	controller.consume_action()
	_ultimate_used = true
	_begin_catch()
	face_opponent()
	hitbox.disarm()
	velocity = Vector3.ZERO
	move = ultimate
	hit_height = HitHeight.Kind.MIDDLE
	_connected = false
	_attack_number += 1
	_attack_age = 0.0
	_key = &""
	_off_line = is_turned_away()
	_seen_step = -1
	_enter(State.SPECIAL, ultimate.clip, ULTIMATE)
	is_ultimate = true
	hitbox.arm(ultimate, hit_height)
	_windup_steps = 0
	_unheard = true
	_tell(ultimate_started, [self])
	return true


# --- An ultimate's scene ---------------------------------------------------------

func enter_scene() -> void:
	in_scene = true
	hitbox.disarm()
	velocity = Vector3.ZERO
	_shove = Vector3.ZERO
	_end_effects()
	controller.clear()
	model.set_guard(false)
	model.set_glow(false)
	model.set_striking(false, HitHeight.Kind.MIDDLE)
	model.visible = true


## A part of the ultimate's damage. A K.O. waits for the end of the scene.
func suffer(new_health: float) -> void:
	var amount: float = health - new_health
	if amount <= 0.0:
		return
	opponent.heal(amount * LIFE_STEAL)
	_set_health(new_health)
	_jolt(HitHeight.Kind.UPPER, clampf(amount / 10.0, 0.3, 0.9))
	_add_meter(amount * METER_HURT)


## Back in the fight: the star stands, the victim drops to the floor in front of them.
func leave_scene(spot: Vector3, struck_down: bool) -> void:
	in_scene = false
	position = spot
	model.transform = Transform3D.IDENTITY
	_turn_delay = 0.0
	_off_line = false
	_attack_delay = ATTACK_DELAY
	_stay_in_ring()
	face_opponent()
	if not struck_down:
		_enter(State.IDLE, data.idle, &"idle")
	else:
		_combo = 1
		_fall(State.KO if health <= 0.0 else State.KNOCKDOWN, Vector2(160.0, -420.0), -heading)
	_update_look(0.0)
	reset_physics_interpolation()
	if struck_down and health <= 0.0:
		knocked_out.emit()


func _wanted_height() -> HitHeight.Kind:
	if controller is PlayerController3D:
		return (controller as PlayerController3D).aim
	if controller is AIController3D:
		return (controller as AIController3D).aim
	return HitHeight.Kind.MIDDLE


## Attack and direction are rarely pressed in the very same frame. The attack goes on from
## where it is, only at another height.
func _apply_late_aim() -> void:
	if not controller is PlayerController3D or move == RISING_KICK:
		return
	var aim: HitHeight.Kind = move.height_for((controller as PlayerController3D).held_aim())
	if aim != HitHeight.Kind.MIDDLE:
		hit_height = aim
		hitbox.arm(move, hit_height)
		model.change_version(_clip_for(move))


## Someone who is stunned cannot have stepped aside, so it goes straight for them.
func _begin_catch() -> void:
	_catching = opponent.is_stunned()
	if _catching:
		_turn_delay = 0.0


## `frame` is the earliest one in which it strikes; without it that depends on the state.
func _start_move(new_move: MoveData, new_state: State, frame: int = -1) -> void:
	move = new_move
	_attack_number += 1
	_catching = false
	if move == data.special:
		_begin_catch()
	if move == homing:
		_turn_delay = 0.0          # finds someone who has just stepped, too
		_off_line = false
	if is_on_floor():
		face_opponent()
	_connected = false
	is_ultimate = false
	_seen_step = -1
	_attack_age = 0.0
	_off_line = is_turned_away()
	_cooldowns[move] = move.cooldown
	if move.effect and move.warp_steps.x < 0 and move.active_steps.x < 0:
		_tell(effect_requested, [move.effect, position + Vector3(0, 110.0 * M, 0)])
	if move.escape_distance > 0.0:
		position -= heading * move.escape_distance * M
		reset_physics_interpolation()          # gone at once, not a blur across the ring
	_enter(new_state, move.clip, _clip_for(move))
	hitbox.arm(move, hit_height)
	_low_blocked = false
	_grip_left = 0.0
	if frame < 0:
		frame = STRIKE_FRAME.get(new_state, 0)
	if frame > STRIKE_FRAME[State.LIGHT] and move.active_steps.x < 0:
		frame = SHOT_FRAME
	_plan_windup(frame)
	_unheard = true          # until shortly before it can hit; a cast is heard from the start


func _on_attack_step(step: int) -> void:
	if move.effect and step == (move.warp_steps.x if move.warp_steps.x >= 0 else move.active_steps.x):
		_tell(effect_requested, [move.effect, position + Vector3(0, 110.0 * M, 0)])
	if step == move.lunge_steps.x and move.lunge.y != 0.0:
		velocity.y = -move.lunge.y * M
	if step == move.warp_steps.y + 1 and move.warp_steps.x >= 0:
		_warp()
	if step == (move.trick_step if move.trick_step >= 0 else move.clip.frames.size() / 2) and (move.trick_effect or move.swap_reach > 0.0):
		_do_trick()
	if move.projectile and step in move.spawn_steps:
		var shot: int = move.spawn_steps.find(step)
		var fired: ProjectileData = move.projectile
		if move.last_projectile and shot == move.spawn_steps.size() - 1:
			fired = move.last_projectile
		var offset: Vector2 = fired.spawn_offset
		offset.y += fired.spread * (shot % 3 - 1)
		offset.x += fired.scatter * shot
		var target: float = FightAxis.flat(opponent.position - position).dot(heading) / M
		if target > 0.0 and target <= fired.seeks:
			offset.x = target
		if _catching:            # not past someone who stands very close
			offset.x -= maxf(offset.x - fired.box.x / 2.0 - distance_to_opponent(), 0.0)
		var origin: Vector3 = position + heading * offset.x * M + Vector3(0, -offset.y * M, 0)
		projectile_fired.emit(fired, origin, self)
		_tell(shot_heard, [fired, origin])


func _do_trick() -> void:
	if move.armour_time > 0.0:
		_armour_left = move.armour_time
	if move.haste_time > 0.0:
		_haste_left = move.haste_time
	if move.trick_effect:
		model.set_mark(move.trick_effect)
	if move.swap_reach > 0.0 and distance_to_opponent() <= move.swap_reach and not opponent.is_down() and opponent.holder == null:
		var here: Vector3 = position
		position = Vector3(opponent.position.x, 0.0, opponent.position.z)
		opponent.position = Vector3(here.x, opponent.position.y, here.z)
		reset_physics_interpolation()
		opponent.reset_physics_interpolation()
		for who: Fighter3D in [self, opponent]:
			_tell(effect_requested, [move.effect, who.position + Vector3(0, 110.0 * M, 0)])
		# The other one is ready first: whoever swaps right in front of them gets hit.
		opponent._turn_delay = 0.0
		opponent._off_line = false
		_turn_delay = 0.0
		face_opponent()
		opponent.face_opponent()


## Something touched this fighter while they were waiting for it.
func _answers(hit: HitData, attacker: Fighter3D) -> bool:
	if not is_attacking() or move.counter == null or model.step < move.counter_steps.x or model.step > move.counter_steps.y:
		return false
	var throws: bool = not move.counter.carry.is_empty()
	if throws and (not hit is MoveData or distance_to_opponent() > COUNTER_REACH or not attacker.is_on_floor()):
		return false
	_turn_delay = 0.0
	_off_line = false
	face_opponent()
	if throws:
		attacker._be_held(self)
		_grab_gap = distance_to_opponent()
	_start_move(move.counter, state, 0)          # the answer comes at once
	if throws:
		hitbox.disarm()          # the throw hits by letting go
	_tell(stirred, [&"guard_break"])
	return true


## Comes back right in front of the opponent, or as far down the line as it goes.
func _warp() -> void:
	var ahead: float = FightAxis.flat(opponent.position - position).dot(heading) / M - move.warp_spot.x
	position += heading * clampf(ahead, 0.0, move.warp_reach) * M
	position.y = move.warp_spot.y * M
	velocity = Vector3(0, velocity.y if move.lunge.y != 0.0 else 0.0, 0)
	_stay_in_ring()
	reset_physics_interpolation()
	if move.effect:
		_tell(effect_requested, [move.effect, position + Vector3(0, 110.0 * M, 0)])


# --- Taking damage -----------------------------------------------------------

## `line` is the flat direction the attack travels in. `basic` is the number of
## the light or heavy attack this belongs to (basic_attack), 0 for all others.
func receive_hit(hit: HitData, line: Vector3, attacker: Fighter3D, last_hit: bool = true,
		height: HitHeight.Kind = HitHeight.Kind.MIDDLE, ultimate_hit: bool = false, basic: int = 0) -> HitResult:
	if is_lying():
		if hit.is_grab or ultimate_hit or not (height == HitHeight.Kind.LOWER or hit.hits_floor):
			return HitResult.MISS
		_take_floor_hit(hit, attacker)
		return HitResult.HIT
	if is_down() or holder or state == State.VICTORY or _is_untouchable():
		return HitResult.MISS
	if hit.is_grab and not is_on_floor():
		return HitResult.MISS
	if not ultimate_hit and _answers(hit, attacker):
		return HitResult.MISS
	# Grabs cannot be blocked, so the height does not matter for them. Ultimates
	# are middle hits that go through a block, and so does the last hit of a
	# guard breaker. None of them can kill a blocker.
	var result: HitResult = _defend(height)
	var breaks: bool = hit.breaks_guard and last_hit and result == HitResult.BLOCKED
	if breaks:
		_tell(stirred, [&"guard_break"])
	if hit.is_grab or breaks or (ultimate_hit and result == HitResult.BLOCKED):
		if result == HitResult.BLOCKED or _combo == 0:
			_spared = result == HitResult.BLOCKED
		result = HitResult.HIT
	elif (ultimate_hit or hit.breaks_guard) and _combo == 0:
		_spared = false
	var contact: Vector3 = _contact(line, height)
	if result == HitResult.BLOCKED:
		_take_blocked_hit(hit, line, attacker, contact, height, last_hit)
	elif result == HitResult.HIT and ultimate_hit:
		_be_caught(hit, line, attacker, contact)
	elif result == HitResult.HIT and hit.is_grab and attacker.is_attacking() and attacker.move == hit and attacker.move.follow_up == null:
		_tell(impact, [contact, 0.6, false])
		_be_held(attacker, true)
	elif result == HitResult.HIT:
		_take_clean_hit(hit, line, attacker, last_hit, contact, basic, height)
	return result


## Where the spark of a hit from this side appears.
func _contact(line: Vector3, height: HitHeight.Kind) -> Vector3:
	return position - line * 25.0 * M + axis.depth * 0.25 + Vector3(0, hurtbox.height() * HitHeight.CONTACT[height], 0)


## An ultimate has landed. It hurts in its scene, which begins in a moment.
func _be_caught(hit: HitData, line: Vector3, attacker: Fighter3D, contact: Vector3) -> void:
	var damage: float = health * ULTIMATE_SHARE if health >= ULTIMATE_LOW else ULTIMATE_LOW_DAMAGE
	if _spared:
		damage = maxf(minf(damage, health - 1.0), 0.0)
	hitbox.disarm()
	_off_line = false
	_shove = Vector3.ZERO
	velocity = line * 1.2
	_stun = 1.0
	_caught_for = CATCH_TIME
	_enter(State.HITSTUN, data.hitstun, &"hitstun")
	_tell(impact, [contact, 2.4, false])
	_tell(struck, [hit, false])
	attacker._connected = true
	attacker.ultimate_landed.emit(attacker, minf(damage, health))


## The rising kick and ultimates are only safe until they have struck, and an
## ultimate no longer once the opponent has stepped around it.
func _is_untouchable() -> bool:
	if is_attacking() and move.is_gone(model.step):
		return true
	if not is_attacking() or not move.invulnerable:
		return false
	if move == RISING_KICK or is_ultimate:
		return (model.step <= _last_live_step() and not (is_ultimate and _off_line)) or (is_ultimate and _connected)
	return true


## An ultimate that has missed or gone past: hits land again.
func is_ultimate_open() -> bool:
	return is_ultimate and not _is_untouchable()


## What the current stance does against a hit of this height (see HitHeight).
func _defend(height: HitHeight.Kind) -> HitResult:
	var airborne: bool = not is_on_floor()
	match height:
		HitHeight.Kind.UPPER:
			if is_ducking() or in_stance() or is_swinging_low():
				return HitResult.MISS
		HitHeight.Kind.MIDDLE:
			if airborne and position.y >= HitHeight.HIGH_JUMP * M:
				return HitResult.MISS
		HitHeight.Kind.LOWER:
			if airborne:
				return HitResult.MISS
			return HitResult.BLOCKED if is_ducking() else HitResult.HIT
	return HitResult.BLOCKED if _is_guarding() else HitResult.HIT


func _take_blocked_hit(hit: HitData, line: Vector3, attacker: Fighter3D, contact: Vector3, height: HitHeight.Kind, last_hit: bool) -> void:
	# Chip damage wears a blocker down but never finishes them.
	_set_health(maxf(health - hit.damage * CHIP_RATIO, minf(health, 1.0)))
	_add_meter(METER_GUARD)
	attacker._add_meter(hit.damage * METER_BLOCKED)
	_set_left = 0.0
	_forget_set()
	_stun = attacker._block_time(hit, height, last_hit)
	_ducked = state == State.CROUCH or (state == State.BLOCK and _ducked)
	velocity = line * absf(hit.knockback.x) * 0.7 * M
	_enter(State.BLOCK, data.block_hit, &"block_low_hit" if _ducked else &"block_hit")
	_tell(impact, [contact, 0.6, true])
	_tell(struck, [hit, true])


func _take_clean_hit(hit: HitData, line: Vector3, attacker: Fighter3D, last_hit: bool, contact: Vector3, basic: int = 0,
		height: HitHeight.Kind = HitHeight.Kind.MIDDLE) -> void:
	var countered: bool = _is_countered(hit, attacker)
	_combo += 1
	_show_numbers()
	var damage: float = hit.damage * _combo_share(hit, attacker) * _height_share(hit, height)
	attacker._add_meter(hit.damage * METER_HIT)
	var thrown: bool = hit is MoveData and not (hit as MoveData).carry.is_empty()
	if _spared and (hit.is_grab or hit.breaks_guard or thrown):
		damage = minf(damage, maxf(health - 1.0, 0.0))
	attacker.heal(minf(damage, health) * LIFE_STEAL)
	_set_health(health - damage)
	_add_meter(damage * METER_HURT)
	if hit.slow_time > 0.0:
		_slow_left = hit.slow_time
		model.set_mark(hit.slow_effect)
	_tell(impact, [contact, clampf(hit.damage / 8.0, 0.6, 2.2) * (1.4 if countered else 1.0), false])
	_tell(struck, [hit, false])
	var harmless: bool = hit.soft or (is_armoured() and not (hit.is_grab or thrown))
	var brief: float = attacker._flinch_time(hit, basic, height)
	var stuns: bool = _completes_set(basic)
	if countered and not harmless:
		stuns = true
		if basic != 0:
			_set_hits = SET_SIZE
			_set_attack = basic
			_set_left = SET_TIME
		if _countered_by != attacker._attack_number:
			_countered_by = attacker._attack_number
			attacker._tell(attacker.noticed, [&"COUNTER"])
	if (harmless or not stuns) and health > 0.0:
		_set_left = SET_TIME
		_shove = line * hit.knockback.x * FLINCH_PUSH * M
		_jolt(height)
		if not harmless and is_on_floor():
			_flinch(brief, height)
		return          # in the air, or if it was harmless, whatever they are doing goes on
	hitbox.disarm()
	_off_line = false
	_shove = Vector3.ZERO

	if hit is MoveData and (hit as MoveData).follow_up:
		_be_held(attacker, hit.is_grab)
		return
	var push: Vector2 = hit.knockback * Vector2(-1.0 if hit.throws_behind else 1.0, 1.0)
	var falls: bool = (hit.launches and last_hit) or not is_on_floor() or _combo >= MAX_COMBO
	if health <= 0.0:
		_fall(State.KO, push, line)
		knocked_out.emit()
	elif falls:
		_fall(State.KNOCKDOWN, push, line)
	else:
		velocity = line * push.x * M * (1.0 if last_hit else 0.3) + Vector3(0, velocity.y, 0)
		_stun = maxf(hit.hitstun, brief)
		if countered:
			_stun = maxf(_stun, attacker._busy_time() + COUNTER_AHEAD)
		_caught_for = 0.0
		_enter(State.HITSTUN, data.hitstun, StringName("hitstun" + HitHeight.SUFFIX[height]))
		_jolt(height, 0.5)          # no two hits in a row look the same


## Hit by a blow of a heavy attack or pair before one's own attack has finished striking,
## or by a further hit of an attack that already did that.
func _is_countered(hit: HitData, attacker: Fighter3D) -> bool:
	if not hit is MoveData or hit.is_grab or not (hit as MoveData).carry.is_empty() or attacker.state not in COUNTER_STATES or attacker.move != hit:
		return false
	return _countered_by == attacker._attack_number or (is_attacking() and model.step <= _final_live_step())


func _height_share(hit: HitData, height: HitHeight.Kind) -> float:
	if height != HitHeight.Kind.LOWER or not hit is MoveData or hit.is_grab or (hit as MoveData).lower_only:
		return 1.0
	return LOWER_SHARE


## How long this fighter's hit holds up the victim: always until this fighter is ready
## again, and a little longer. 0 for whatever is neither light nor heavy.
func _flinch_time(hit: HitData, basic: int, height: HitHeight.Kind) -> float:
	if basic == 0:
		return 0.0
	if not hit is MoveData or basic_attack() != basic:
		return SHOT_FLINCH
	return _busy_time() + (LOW_AHEAD if height == HitHeight.Kind.LOWER else AHEAD[state])


## How long a blocker is held up by this fighter's attack. Shots, and pairs that are not
## low, have it in their data, and so has every hit before the last of several.
func _block_time(hit: HitData, height: HitHeight.Kind, last_hit: bool) -> float:
	if not hit is MoveData or hit != move or not is_attacking() or not last_hit:
		return hit.blockstun
	if height == HitHeight.Kind.LOWER:
		_low_blocked = true
		return maxf(minf(hit.blockstun, _busy_time() - LOW_BEHIND), SHORTEST_BLOCK)
	var held: float = maxf(_busy_time() - BEHIND[state], SHORTEST_BLOCK) if state in BEHIND else hit.blockstun
	return held + (UPPER_EDGE if height == HitHeight.Kind.UPPER else 0.0)


## Stops whatever this fighter is doing. Someone who is stunned stays so first.
func _flinch(time: float, height: HitHeight.Kind) -> void:
	_flinch_left = maxf(_flinch_left, time)
	_guard_shut = GUARD_SHUT
	if state == State.HITSTUN:
		return
	hitbox.disarm()
	_off_line = false
	velocity = Vector3(0, velocity.y, 0)
	_enter(State.FLINCH, data.hitstun, StringName("hitstun" + HitHeight.SUFFIX[height]))


## Counts this attack and returns the share of its damage that is left.
func _combo_share(hit: HitData, attacker: Fighter3D) -> float:
	var bound: bool = state == State.HITSTUN or is_down() or (state == State.FLINCH and _guard_shut > 0.0)
	if not bound:
		_bound_hits = 0
		_bound_by = null
	var source: Variant = attacker._attack_number if hit is MoveData else hit
	if hit.damage > 0.0 and (typeof(source) != typeof(_bound_by) or source != _bound_by):
		_bound_hits += 1
		_bound_by = source
	return COMBO_SHARES[clampi(_bound_hits - 1, 0, COMBO_SHARES.size() - 1)]


func _be_held(by: Fighter3D, can_escape: bool = false) -> void:
	hitbox.disarm()
	controller.consume_action()
	_escape_left = ESCAPE_TIME if can_escape else 0.0
	_escape_tried = false
	holder = by
	velocity = Vector3.ZERO
	_enter(State.HITSTUN, data.hitstun, &"hitstun")


## Counts light and heavy attacks. True if this hit stuns: the last of a set, or
## anything that is neither light nor heavy.
func _completes_set(basic: int) -> bool:
	if basic == 0:
		_set_hits = 0
		return true
	if basic != _set_attack or _set_hits == 0:
		_set_hits = _set_hits % SET_SIZE + 1
		_set_attack = basic
	_set_left = SET_TIME
	return _set_hits == SET_SIZE


func _tick_set(delta: float) -> void:
	if _set_left > 0.0:
		_set_left -= delta
		if _set_left <= 0.0:
			_forget_set()


## Stuns and falls end their combo themselves.
func _forget_set() -> void:
	_set_hits = 0
	if _combo > 0 and state != State.HITSTUN and (not is_down() or is_lying()):
		_end_combo()


## Someone lying down takes less, and neither bounces nor stays down longer.
func _take_floor_hit(hit: HitData, attacker: Fighter3D) -> void:
	_combo += 1
	_show_numbers()
	_set_left = SET_TIME
	var damage: float = hit.damage * FLOOR_SHARE * _combo_share(hit, attacker)
	attacker._add_meter(damage * METER_HIT)
	attacker.heal(minf(damage, health) * LIFE_STEAL)
	_set_health(health - damage)
	_add_meter(damage * METER_HURT)
	_tell(impact, [position + axis.depth * 0.25 + Vector3(0, 0.2, 0), clampf(damage / 8.0, 0.4, 1.5), false])
	_tell(struck, [hit, false])
	model.play_clip(data.lying, &"lying")
	if health <= 0.0:
		state = State.KO
		knocked_out.emit()


func _fall(new_state: State, push: Vector2, line: Vector3) -> void:
	controller.forget_rise()
	# Data uses negative y for up; 3D flips it.
	velocity = (line * push.x + Vector3(0, -minf(push.y, -420.0), 0)) * M
	_enter(new_state, data.launched, &"launched")


func _end_combo() -> void:
	_combo = 0
	_show_numbers()


# --- Helpers -----------------------------------------------------------------

func heal(amount: float) -> void:
	if health > 0.0:
		_set_health(health + amount)


func is_slowed() -> bool:
	return _slow_left > 0.0


func is_armoured() -> bool:
	return _armour_left > 0.0


func is_hasty() -> bool:
	return _haste_left > 0.0


## Slowness, armour and haste. Only the newest one is shown.
func _tick_effects(delta: float) -> void:
	if _slow_left <= 0.0 and _armour_left <= 0.0 and _haste_left <= 0.0:
		return
	_slow_left -= delta
	_armour_left -= delta
	_haste_left -= delta
	if _slow_left <= 0.0 and _armour_left <= 0.0 and _haste_left <= 0.0:
		_end_effects()


func _end_effects() -> void:
	_slow_left = 0.0
	_armour_left = 0.0
	_haste_left = 0.0
	model.set_mark(null)


func _pace() -> float:
	return (SLOWED if is_slowed() else 1.0) * (HASTE if is_hasty() else 1.0)


## Training: full health, and for the one who practises also the special and the ultimate.
func refill(practises: bool) -> void:
	_set_health(MAX_HEALTH)
	if practises:
		_add_meter(MAX_METER)
		grant_ultimate()


## Theirs to use now, whatever their health.
func grant_ultimate() -> void:
	_desperate = true
	_ultimate_used = false


func celebrate() -> void:
	hitbox.disarm()
	holder = null
	face_opponent()
	_enter(State.VICTORY, data.victory, &"victory")


func face_opponent() -> void:
	if opponent == null or _turn_delay > 0.0:
		return
	var line: Vector3 = FightAxis.flat(opponent.position - position)
	if line.length() > 4.0 * M:
		heading = line.normalized()


## Flat speed along the heading; jumping and falling are left alone.
func _move_along(speed: float) -> void:
	velocity = heading * speed + Vector3(0, velocity.y, 0)


func _stay_in_ring() -> void:
	var spot: Vector3 = FightAxis.flat(position)
	if spot.length() > RING:
		spot = spot.normalized() * RING
		position = Vector3(spot.x, position.y, spot.z)


func _holds_back() -> bool:
	return controller.move != 0.0 and signf(controller.move) == -facing


## Holding back never stops anyone from moving: it is walking, until a hit lands and is
## blocked out of the walk.
func _is_guarding() -> bool:
	if _can_guard_flinching() and is_on_floor():
		return _holds_back() and not controller.down
	if not is_on_floor() or state not in NEUTRAL_STATES or state == State.RUN:
		return false
	if state == State.BLOCK and _stun > 0.0:
		return not _ducked
	return _holds_back() and not controller.down


## The version of the move's clip for the height it hits at.
func _clip_for(wanted: MoveData) -> StringName:
	var clip: StringName = clip_name_of(wanted) + HitHeight.SUFFIX[hit_height]
	return clip if model.has_clip(clip) else clip_name_of(wanted)


## clip carries the shared step timing, clip_name the skeletal animation.
func _enter(new_state: State, clip: AnimClip, clip_name: StringName, restart: bool = true) -> void:
	state = new_state
	model.play_clip(clip, clip_name, restart)
	model.set_guard(state == State.BLOCK)
	if state != State.SPECIAL:
		is_ultimate = false
	if state != State.JUMP and not is_attacking():
		_jumping = false
	if state != State.BACKDASH:
		_step_left = 0.0
	if not is_attacking():
		_grip_left = 0.0
	if state != State.FLINCH and state != State.HITSTUN:
		_flinch_left = 0.0
	if state != State.BLOCK:
		_ducked = false
	var low: bool = state == State.CROUCH or _ducked or is_down() or (is_attacking() and not move.stance.is_empty())
	hurtbox.set_height(LOW_HEIGHT if low else STAND_HEIGHT)


func _slow_down(delta: float) -> void:
	var slide: Vector3 = FightAxis.flat(velocity).move_toward(Vector3.ZERO, FRICTION * M * delta)
	velocity = Vector3(slide.x, velocity.y, slide.z)


func _set_health(value: float) -> void:
	health = clampf(value, 0.0, MAX_HEALTH)
	_desperate = _desperate or health <= ULTIMATE_HEALTH
	_show_numbers()


func _add_meter(amount: float) -> void:
	meter = clampf(meter + amount, 0.0, MAX_METER)
	_show_numbers()


## "Tide & Ember Kick" -> tide_ember_kick
static func clip_name_of(wanted: MoveData) -> StringName:
	return StringName(wanted.display_name.to_lower().replace("& ", "").replace(" ", "_"))


func _update_look(delta: float) -> void:
	model.face(heading, facing, delta)
	if journal.is_replaying:
		return
	model.set_glow(has_ultimate())
	model.set_striking(is_attacking() and move.is_active(model.step), hit_height)
	# Vanish in the smoke.
	var hidden: bool = is_attacking() and (move.is_gone(model.step) or (move.escape_distance > 0.0 and model.step == 0))
	model.visible = not hidden

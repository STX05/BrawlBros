class_name Fighter
extends CharacterBody2D
## Shared fighter: state machine, movement and damage. Looks and moves come
## from FighterData, decisions come from a FighterController.

signal health_changed(current: float, maximum: float)
signal meter_changed(current: float)
## Hits this fighter has taken in a row.
signal combo_taken(count: int)
signal projectile_fired(data: ProjectileData, origin: Vector2, shooter: Fighter)
signal effect_requested(texture: Texture2D, at: Vector2)
signal impact(at: Vector2, strength: float, blocked: bool)
signal knocked_out

enum State {
	IDLE, WALK, RUN, CROUCH, JUMP, LIGHT, HEAVY, SKILL1, SKILL2, SPECIAL,
	BLOCK, HITSTUN, KNOCKDOWN, KO, VICTORY, BACKDASH,
}
enum HitResult { MISS, BLOCKED, HIT }

const ATTACK_STATES: Dictionary[StringName, State] = {
	&"light": State.LIGHT, &"heavy": State.HEAVY, &"skill1": State.SKILL1,
	&"skill2": State.SKILL2, &"special": State.SPECIAL,
}
const NEUTRAL_STATES: Array[State] = [State.IDLE, State.WALK, State.RUN, State.CROUCH, State.BLOCK]
const MAX_METER: float = 100.0
const GRAVITY: float = 2500.0
const FRICTION: float = 2400.0
const CHIP_RATIO: float = 0.15
const STAND_HEIGHT: float = 235.0
const LOW_HEIGHT: float = 150.0
const LIE_TIME: float = 0.55
const WAKE_GRACE: float = 0.35
## A juggle or stagger ends in a knockdown after this many hits.
const MAX_COMBO: int = 9
const GUARD_DISTANCE: float = 330.0
## Pause after an attack ends before the next one may start. Hits that link
## into a combo are not affected.
const ATTACK_DELAY: float = 0.2
const BACKDASH_SPEED: float = 920.0
const BACKDASH_TIME: float = 0.28
## Pause before the next backdash.
const BACKDASH_DELAY: float = 0.3
## Meter gained per point of damage dealt, dealt to a blocker and taken, and for blocking.
const METER_HIT: float = 0.75
const METER_BLOCKED: float = 0.3
const METER_HURT: float = 0.4
const METER_GUARD: float = 2.0

@export var sprite: FighterSprite
@export var hurtbox: Hurtbox
@export var hitbox: Hitbox

var data: FighterData
var controller: FighterController
var opponent: Fighter
var state: State = State.IDLE
var facing: int = 1
var health: float = 100.0
var meter: float = 0.0
var move: MoveData

var _tint: Color = Color.WHITE
var _hitstop: float = 0.0
var _stun: float = 0.0
var _grace: float = 0.0
var _lie: float = 0.0
var _combo: int = 0
var _chain: int = 0
var _connected: bool = false
var _seen_step: int = -1
var _attack_delay: float = 0.0
var _dash_left: float = 0.0
var _dash_delay: float = 0.0
var _cooldowns: Dictionary[MoveData, float] = {}


func setup(new_data: FighterData, new_controller: FighterController, tint: Color) -> void:
	data = new_data
	controller = new_controller
	add_child(controller)
	_tint = tint
	sprite.sprite_frames = data.sprite_frames
	sprite.offset.y = data.sprite_offset_y


## Puts the fighter back on their feet for a new round. Meter carries over.
func reset(start_x: float, new_facing: int) -> void:
	position = Vector2(start_x, 0)
	velocity = Vector2.ZERO
	facing = new_facing
	health = data.max_health
	_hitstop = 0.0
	_stun = 0.0
	_grace = 0.0
	_combo = 0
	_attack_delay = 0.0
	_dash_delay = 0.0
	_cooldowns.clear()
	controller.clear()
	_enter(State.IDLE, data.idle)
	_update_look()
	health_changed.emit(health, data.max_health)
	meter_changed.emit(meter)


func _physics_process(delta: float) -> void:
	if data == null:
		return
	controller.tick(self, delta)
	if _hitstop > 0.0:
		_hitstop -= delta
		return
	_grace = maxf(_grace - delta, 0.0)
	_attack_delay -= delta
	_dash_delay -= delta
	for key: MoveData in _cooldowns:
		_cooldowns[key] -= delta

	match state:
		State.IDLE, State.WALK, State.RUN, State.CROUCH, State.BLOCK:
			_tick_neutral(delta)
		State.JUMP:
			_tick_jump()
		State.LIGHT, State.HEAVY, State.SKILL1, State.SKILL2, State.SPECIAL:
			_tick_attack(delta)
		State.BACKDASH:
			_tick_backdash(delta)
		State.HITSTUN:
			_tick_hitstun(delta)
		State.KNOCKDOWN, State.KO:
			_tick_knockdown(delta)
		State.VICTORY:
			velocity.x = 0.0

	if not is_on_floor():
		velocity.y += GRAVITY * delta
	move_and_slide()
	sprite.advance(delta)
	_update_look()


# --- Queries -----------------------------------------------------------------

func is_attacking() -> bool:
	return state in ATTACK_STATES.values()


func is_down() -> bool:
	return state == State.KNOCKDOWN or state == State.KO


func is_resting() -> bool:
	return is_down() and is_on_floor() and velocity.y >= 0.0


func has_connected() -> bool:
	return _connected


func distance_to_opponent() -> float:
	return absf(opponent.position.x - position.x)


func can_use(wanted: MoveData) -> bool:
	return wanted != null and meter >= wanted.meter_cost and _cooldowns.get(wanted, 0.0) <= 0.0


func is_threatened() -> bool:
	if opponent.is_attacking() and distance_to_opponent() < GUARD_DISTANCE:
		return true
	for node: Node in get_tree().get_nodes_in_group(&"projectiles"):
		if (node as Projectile).is_threat_to(self):
			return true
	return false


# --- States ------------------------------------------------------------------

func _tick_neutral(delta: float) -> void:
	if state == State.BLOCK and _stun > 0.0:
		_stun -= delta
		_slow_down(delta)
		return
	if not is_on_floor():
		_enter(State.JUMP, data.jump)
		return
	face_opponent()
	if _try_attack():
		return
	if controller.jump:
		velocity = Vector2(controller.move * maxf(data.walk_speed * 1.35, absf(velocity.x)), -data.jump_velocity)
		_enter(State.JUMP, data.jump)
		return
	if controller.dash == -facing and _dash_delay <= 0.0:
		controller.dash = 0.0
		_dash_left = BACKDASH_TIME
		velocity.x = -facing * BACKDASH_SPEED
		_enter(State.BACKDASH, data.jump)
	elif _holds_back() and is_threatened():
		velocity.x = 0.0
		_enter(State.BLOCK, data.block, false)
	elif controller.down:
		velocity.x = 0.0
		_enter(State.CROUCH, data.crouch, false)
	elif controller.move != 0.0 and controller.run and not _holds_back():
		velocity.x = controller.move * data.run_speed
		_enter(State.RUN, data.run, false)
	elif controller.move != 0.0:
		velocity.x = controller.move * data.walk_speed * (0.8 if _holds_back() else 1.0)
		_enter(State.WALK, data.walk, false)
	else:
		_slow_down(delta)
		_enter(State.IDLE, data.idle, false)


func _tick_jump() -> void:
	if is_on_floor() and velocity.y >= 0.0:
		_enter(State.IDLE, data.idle)
		return
	var pose: int = 0 if velocity.y < -350.0 else (1 if velocity.y < 350.0 else 2)
	sprite.show_step(pose)
	if controller.wanted_action() in [&"light", &"heavy"]:
		_try_attack()


func _tick_attack(delta: float) -> void:
	var step: int = sprite.step
	if step != _seen_step:
		_seen_step = step
		_on_attack_step(step)
	if move.lunge != Vector2.ZERO and step >= move.lunge_steps.x and step <= move.lunge_steps.y:
		velocity.x = move.lunge.x * facing
	elif is_on_floor():
		_slow_down(delta)
	if hitbox.tick(step, delta):
		_connected = true
	if _connected and not move.is_active(step) and _try_attack():
		return
	var whiffed: bool = move.whiff_step >= 0 and step >= move.whiff_step and not _connected
	if sprite.finished or whiffed:
		hitbox.disarm()
		_attack_delay = ATTACK_DELAY
		_enter(State.IDLE if is_on_floor() else State.JUMP, data.idle if is_on_floor() else data.jump)


## A quick step away that can neither attack nor block until it ends.
func _tick_backdash(delta: float) -> void:
	_slow_down(delta)
	_dash_left -= delta
	if _dash_left <= 0.0:
		_dash_delay = BACKDASH_DELAY
		_enter(State.IDLE, data.idle)


func _tick_hitstun(delta: float) -> void:
	_slow_down(delta * 0.5)
	_stun -= delta
	if _stun <= 0.0:
		_end_combo()
		_enter(State.IDLE, data.idle)


func _tick_knockdown(delta: float) -> void:
	if not is_on_floor() or velocity.y < 0.0:
		return
	_slow_down(delta)
	if sprite.clip == data.launched:
		sprite.play_clip(data.lying)
		_lie = LIE_TIME
	_lie -= delta
	if state == State.KO or _lie > 0.0:
		return
	if sprite.clip == data.lying:
		_end_combo()
		sprite.play_clip(data.get_up)
	elif sprite.finished:
		_grace = WAKE_GRACE
		_enter(State.IDLE, data.idle)


# --- Attacking ---------------------------------------------------------------

func _try_attack() -> bool:
	var action: StringName = controller.wanted_action()
	if action == &"" or (_attack_delay > 0.0 and not is_attacking()):
		return false
	var next_chain: int = 0
	if is_attacking():
		# Cancels only go upward (light > heavy > skills > special) or along the light chain.
		var next: State = ATTACK_STATES[action]
		if next == State.LIGHT and state == State.LIGHT:
			next_chain = _chain + 1
			if next_chain >= data.lights.size():
				return false
		elif next <= state or (state == State.SKILL1 and next == State.SKILL2):
			return false
	var wanted: MoveData = data.get_move(action, controller.wants_low(), next_chain)
	if not can_use(wanted):
		return false
	controller.consume_action()
	_chain = next_chain
	_start_move(wanted, ATTACK_STATES[action])
	return true


func _start_move(new_move: MoveData, new_state: State) -> void:
	move = new_move
	if is_on_floor():
		face_opponent()
	_connected = false
	_seen_step = -1
	_cooldowns[move] = move.cooldown
	if move.meter_cost > 0.0:
		_add_meter(-move.meter_cost)
	if move.effect:
		effect_requested.emit(move.effect, position + Vector2(0, -110))
	if move.escape_distance > 0.0:
		move_and_collide(Vector2(-facing * move.escape_distance, 0))
	_enter(new_state, move.clip)
	hitbox.arm(move)


func _on_attack_step(step: int) -> void:
	if step == move.lunge_steps.x and move.lunge.y != 0.0:
		velocity.y = move.lunge.y
	if move.projectile and step in move.spawn_steps:
		var shot: int = move.spawn_steps.find(step)
		var offset: Vector2 = move.projectile.spawn_offset
		offset.y += move.projectile.spread * (shot % 3 - 1)
		offset.x += move.projectile.scatter * shot
		projectile_fired.emit(move.projectile, position + offset * Vector2(facing, 1), self)


# --- Taking damage -----------------------------------------------------------

func receive_hit(hit: HitData, direction: int, attacker: Fighter, last_hit: bool = true) -> HitResult:
	if is_down() or state == State.VICTORY or _grace > 0.0 or (is_attacking() and move.invulnerable):
		return HitResult.MISS
	if hit.is_grab and not is_on_floor():
		return HitResult.MISS
	var contact: Vector2 = position + Vector2(-direction * 25.0, -hurtbox.shape.shape.size.y * 0.62)
	if _is_guarding() and not hit.is_grab:
		_take_blocked_hit(hit, direction, attacker, contact)
		return HitResult.BLOCKED
	_take_clean_hit(hit, direction, attacker, last_hit, contact)
	return HitResult.HIT


func _take_blocked_hit(hit: HitData, direction: int, attacker: Fighter, contact: Vector2) -> void:
	# Chip damage wears a blocker down but never finishes them.
	_set_health(maxf(health - hit.damage * CHIP_RATIO, minf(health, 1.0)))
	_add_meter(METER_GUARD)
	attacker._add_meter(hit.damage * METER_BLOCKED)
	_stun = hit.blockstun
	velocity.x = direction * absf(hit.knockback.x) * 0.7
	_enter(State.BLOCK, data.block_hit)
	_freeze(hit, attacker, 0.7)
	impact.emit(contact, 0.6, true)


func _take_clean_hit(hit: HitData, direction: int, attacker: Fighter, last_hit: bool, contact: Vector2) -> void:
	_combo += 1
	combo_taken.emit(_combo)
	var damage: float = hit.damage * maxf(1.0 - 0.08 * (_combo - 1), 0.4)
	_set_health(health - damage)
	_add_meter(damage * METER_HURT)
	attacker._add_meter(hit.damage * METER_HIT)
	hitbox.disarm()
	_freeze(hit, attacker, 1.0)
	impact.emit(contact, clampf(hit.damage / 8.0, 0.6, 2.2), false)

	var push: Vector2 = hit.knockback * Vector2(direction, 1)
	if hit.throws_behind:
		push.x *= -1.0
	var falls: bool = (hit.launches and last_hit) or not is_on_floor() or _combo >= MAX_COMBO
	if health <= 0.0:
		_fall(State.KO, push)
		knocked_out.emit()
	elif falls:
		_fall(State.KNOCKDOWN, push)
	else:
		velocity.x = push.x if last_hit else push.x * 0.3
		_stun = hit.hitstun
		_enter(State.HITSTUN, data.hitstun)


func _fall(new_state: State, push: Vector2) -> void:
	velocity = Vector2(push.x, minf(push.y, -420.0))
	_enter(new_state, data.launched)


## Hitstop. A projectile's shooter is far away and keeps moving.
func _freeze(hit: HitData, attacker: Fighter, ratio: float) -> void:
	_hitstop = hit.hitstop * ratio
	if hit is MoveData:
		attacker._hitstop = _hitstop


func _end_combo() -> void:
	_combo = 0
	combo_taken.emit(0)


# --- Helpers -----------------------------------------------------------------

func celebrate() -> void:
	hitbox.disarm()
	face_opponent()
	_enter(State.VICTORY, data.victory)


func face_opponent() -> void:
	if opponent and absf(opponent.position.x - position.x) > 4.0:
		facing = 1 if opponent.position.x > position.x else -1


func _holds_back() -> bool:
	return controller.move != 0.0 and signf(controller.move) == -facing


func _is_guarding() -> bool:
	if not is_on_floor() or state not in NEUTRAL_STATES or state == State.RUN:
		return false
	return _holds_back() or (state == State.BLOCK and _stun > 0.0)


func _enter(new_state: State, clip: AnimClip, restart: bool = true) -> void:
	state = new_state
	sprite.play_clip(clip, restart)
	var low: bool = state == State.CROUCH or is_down()
	hurtbox.set_height(LOW_HEIGHT if low else STAND_HEIGHT)


func _slow_down(delta: float) -> void:
	velocity.x = move_toward(velocity.x, 0.0, FRICTION * delta)


func _set_health(value: float) -> void:
	health = clampf(value, 0.0, data.max_health)
	health_changed.emit(health, data.max_health)


func _add_meter(amount: float) -> void:
	meter = clampf(meter + amount, 0.0, MAX_METER)
	meter_changed.emit(meter)


func _update_look() -> void:
	sprite.flip_h = facing < 0
	z_index = 1 if is_attacking() else 0
	var ghostly: bool = _grace > 0.0 or (is_attacking() and move.escape_distance > 0.0)
	sprite.modulate = _tint * Color(1, 1, 1, 0.6 if ghostly else 1.0)
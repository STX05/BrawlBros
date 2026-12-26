class_name Hitbox3D
extends Area3D
## The part of a 3D attack that hurts. Sizes come from the shared MoveData, and
## Match3D says before every tick whom it touches.

const DEPTH: float = 1.2
## A single blow can touch for this long (seconds); the pose is only held for show after
## that. Charges and leaps can as long as they last. A charge moves at least CHARGE pixels meanwhile.
const LIVE_TIME: float = 0.066
const CHARGE: float = 80.0
const STATE: Array[StringName] = [&"rotation", &"_move", &"_hits_left", &"_wait", &"_live_left"]
const NOT_STATE: Array[StringName] = [&"fighter", &"shape", &"touches_opponent"]

@export var fighter: Fighter3D
@export var shape: CollisionShape3D

## At the end of the last tick.
var touches_opponent: bool = false

var _move: MoveData
var _hits_left: int = 0
var _wait: float = 0.0
var _live_left: float = 0.0


func find_contact() -> void:
	touches_opponent = not shape.disabled and Box3D.new(fighter.position, rotation.y, shape).touches(fighter.opponent.hurtbox.box())


func arm(move: MoveData, height: HitHeight.Kind = HitHeight.Kind.MIDDLE) -> void:
	_move = move
	_hits_left = move.hits
	_wait = 0.0
	_live_left = _live_time(move)
	var rect: Rect2 = move.hit_rect
	var span: Vector2 = HitHeight.reach(height, -rect.end.y, -rect.position.y)
	(shape.shape as BoxShape3D).size = WorldScale.size(Vector2(rect.size.x, span.y - span.x), DEPTH)
	shape.position = WorldScale.point(Vector2(rect.get_center().x, -(span.x + span.y) / 2.0))
	aim(fighter.heading)


func _live_time(move: MoveData) -> float:
	var steps: int = mini(move.active_steps.y, move.lunge_steps.y) - maxi(move.active_steps.x, move.lunge_steps.x) + 1
	var charges: bool = absf(move.lunge.x) * maxi(steps, 0) / move.clip.fps >= CHARGE
	return INF if move.hits > 1 or charges or move.lunge.y != 0.0 or move == fighter.ultimate else LIVE_TIME


func aim(line: Vector3) -> void:
	rotation.y = FightAxis.yaw_of(line)


func disarm() -> void:
	_move = null
	shape.disabled = true


## Call every physics tick of an attack. Returns true if something was touched.
func tick(step: int, delta: float) -> bool:
	if _move == null:
		return false
	_wait -= delta
	shape.disabled = not _move.is_active(step) or _hits_left <= 0 or _live_left <= 0.0
	if not shape.disabled:
		_live_left -= delta
	if shape.disabled or _wait > 0.0 or not touches_opponent:
		return false
	var target: Fighter3D = fighter.opponent
	if target.sidesteps(fighter.position, fighter.heading, fighter):
		return false
	if target.receive_hit(_move, fighter.heading, fighter, _hits_left == 1, fighter.hit_height, fighter.is_ultimate,
			fighter.basic_attack()) == Fighter3D.HitResult.MISS:
		return false
	_hits_left -= 1
	_wait = _move.active_time() / maxf(_move.hits, 1) * 0.8
	return true
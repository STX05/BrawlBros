class_name Hitbox3D
extends Area3D
## The part of a 3D attack that hurts. Sizes come from the shared MoveData.

const DEPTH: float = 1.2

@export var fighter: Fighter3D
@export var shape: CollisionShape3D

var _move: MoveData
var _hits_left: int = 0
var _wait: float = 0.0


func arm(move: MoveData, height: HitHeight.Kind = HitHeight.Kind.MIDDLE) -> void:
	_move = move
	_hits_left = move.hits
	_wait = 0.0
	var rect: Rect2 = move.hit_rect
	var span: Vector2 = HitHeight.reach(height, -rect.end.y, -rect.position.y)
	(shape.shape as BoxShape3D).size = WorldScale.size(Vector2(rect.size.x, span.y - span.x), DEPTH)
	shape.position = WorldScale.point(Vector2(rect.get_center().x, -(span.x + span.y) / 2.0))
	aim(fighter.heading)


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
	shape.disabled = not _move.is_active(step) or _hits_left <= 0
	if shape.disabled or _wait > 0.0:
		return false
	for area: Area3D in get_overlapping_areas():
		var hurtbox: Hurtbox3D = area as Hurtbox3D
		if hurtbox == null or hurtbox.fighter == fighter:
			continue
		if hurtbox.fighter.sidesteps(fighter.position, fighter.heading, fighter):
			continue
		var last_hit: bool = _hits_left == 1
		if hurtbox.fighter.receive_hit(_move, fighter.heading, fighter, last_hit, fighter.hit_height, fighter.is_ultimate,
				fighter.basic_attack()) != Fighter3D.HitResult.MISS:
			_hits_left -= 1
			_wait = _move.active_time() / maxf(_move.hits, 1) * 0.8
			return true
	return false
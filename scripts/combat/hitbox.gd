class_name Hitbox
extends Area2D
## The part of an attack that hurts. Only live during a move's active steps.

@export var fighter: Fighter
@export var shape: CollisionShape2D

var _move: MoveData
var _hits_left: int = 0
var _wait: float = 0.0


func arm(move: MoveData) -> void:
	_move = move
	_hits_left = move.hits
	_wait = 0.0
	var rect: RectangleShape2D = shape.shape
	rect.size = move.hit_rect.size
	shape.position = move.hit_rect.get_center() * Vector2(fighter.facing, 1)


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
	for area: Area2D in get_overlapping_areas():
		var hurtbox: Hurtbox = area as Hurtbox
		if hurtbox == null or hurtbox.fighter == fighter:
			continue
		var last_hit: bool = _hits_left == 1
		if hurtbox.fighter.receive_hit(_move, fighter.facing, fighter, last_hit) != Fighter.HitResult.MISS:
			_hits_left -= 1
			_wait = _move.active_time() / maxf(_move.hits, 1) * 0.8
			return true
	return false
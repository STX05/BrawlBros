class_name FightCamera
extends Camera2D
## Keeps both fighters in frame by sliding and zooming, plus impact shake.

const HALF_STAGE: float = 1040.0
const MARGIN: float = 210.0
const MAX_ZOOM: float = 1.12
const MIN_ZOOM: float = 0.76
## Where the floor line sits on screen (0 = top, 1 = bottom).
const FLOOR_AT: float = 0.84

var targets: Array[Fighter] = []

var _shake: float = 0.0


func shake(amount: float) -> void:
	_shake = maxf(_shake, amount)


func snap() -> void:
	_follow(1.0)


func _physics_process(delta: float) -> void:
	_follow(1.0 - exp(-7.0 * delta))
	_shake = move_toward(_shake, 0.0, 45.0 * delta)
	offset = Vector2(randf_range(-_shake, _shake), randf_range(-_shake, _shake))


func _follow(weight: float) -> void:
	if targets.size() < 2:
		return
	var view: Vector2 = get_viewport_rect().size
	var gap: float = absf(targets[0].position.x - targets[1].position.x)
	var wanted: float = clampf(view.x / (gap + MARGIN * 2.0), MIN_ZOOM, MAX_ZOOM)
	zoom = Vector2.ONE * lerpf(zoom.x, wanted, weight)
	var half_view: float = view.x / zoom.x / 2.0
	var middle: float = (targets[0].position.x + targets[1].position.x) / 2.0
	var limit: float = maxf(HALF_STAGE - half_view, 0.0)
	position.x = clampf(lerpf(position.x, middle, weight), -limit, limit)
	# Rise a little with whoever is highest so jumps stay below the health bars.
	var highest: float = minf(targets[0].position.y, targets[1].position.y)
	position.y = -(FLOOR_AT - 0.5) * view.y / zoom.y + highest * 0.45
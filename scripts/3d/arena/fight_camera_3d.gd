class_name FightCamera3D
extends Camera3D
## Frames both fighters by sliding and moving in and out, and
## swings around them when they step off the line, so they stay side by side.

const TILT: float = deg_to_rad(5.0)
## Room beside the fighters, in 2D pixels, and the zoom limits.
const MARGIN: float = 210.0
const MAX_ZOOM: float = 1.12
const MIN_ZOOM: float = 0.76
## Where the floor line sits on screen (0 = top, 1 = bottom).
const FLOOR_AT: float = 0.84

## How quickly it swings to the new line, and follows the fighters' middle.
const SWING: float = 7.0

var targets: Array[Fighter3D] = []
var axis: FightAxis
## From the camera to the middle of the fight, in metres.
var distance: float = 10.0

var _shake: float = 0.0
var _zoom: float = 1.0
var _center: Vector3 = Vector3.ZERO
var _yaw: float = 0.0
## An ultimate's scene says where to film from.
var _filming: bool = false
var _usual_fov: float


func _ready() -> void:
	_usual_fov = fov


func shake(pixels: float) -> void:
	_shake = maxf(_shake, pixels)


## Every tick of an ultimate's scene, until snap().
func film(eye: Vector3, look: Vector3, angle: float, roll: float, cut: bool) -> void:
	_filming = true
	fov = angle
	transform = Transform3D(Basis.IDENTITY, eye).looking_at(look, Vector3.UP if absf((look - eye).normalized().y) < 0.99 else Vector3.RIGHT)
	rotate_object_local(Vector3.BACK, roll)
	distance = eye.distance_to(look)
	if cut:
		reset_physics_interpolation()


func snap() -> void:
	_filming = false
	fov = _usual_fov
	_yaw = FightAxis.yaw_of(axis.right)
	_follow(1.0)
	reset_physics_interpolation()


func _physics_process(delta: float) -> void:
	if not _filming:
		_follow(1.0 - exp(-SWING * delta))
	_shake = move_toward(_shake, 0.0, 45.0 * delta)
	h_offset = randf_range(-_shake, _shake) * WorldScale.M
	v_offset = randf_range(-_shake, _shake) * WorldScale.M


func _follow(weight: float) -> void:
	if targets.size() < 2:
		return
	const M: float = WorldScale.M
	var view: Vector2 = get_viewport().get_visible_rect().size
	var gap: float = FightAxis.flat(targets[0].position - targets[1].position).length() / M
	var wanted: float = clampf(view.x / (gap + MARGIN * 2.0), MIN_ZOOM, MAX_ZOOM)
	_zoom = lerpf(_zoom, wanted, weight)
	var frame: Vector2 = view / _zoom * M        # metres visible at the fighters
	var middle: Vector3 = FightAxis.flat(targets[0].position + targets[1].position) / 2.0
	_center = _center.lerp(Vector3(middle.x, _center.y, middle.z), weight)
	_yaw = lerp_angle(_yaw, FightAxis.yaw_of(axis.right), weight)
	var back: Vector3 = Vector3(sin(_yaw), 0, cos(_yaw))
	# Rise a little with whoever is highest so jumps stay below the health bars.
	var highest: float = maxf(targets[0].position.y, targets[1].position.y)
	_center.y = (FLOOR_AT - 0.5) * frame.y + highest * 0.45
	distance = frame.y / 2.0 / tan(deg_to_rad(fov) / 2.0)
	position = _center + Vector3(0, sin(TILT) * distance, 0) + back * cos(TILT) * distance
	rotation = Vector3(-TILT, _yaw, 0)
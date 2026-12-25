class_name Penguin3D
extends Node3D
## One penguin of Kernel Panic. It waddles off, dives and slides on its belly
## toward +X. `thrown` is what is left after it has hit: it bounces off, turning
## over, and is gone.

const DIVE_AT: float = 0.16
const DIVE_TIME: float = 0.14
## How far to the side of the line it starts, and seconds until it is on it.
const SPREAD: float = 1.1
const JOIN_TIME: float = 0.5
const GRAVITY: float = 13.0

@export var size: float = 1.0
@export var thrown: bool = false
## The shot's middle is this far above the floor.
@export var drop: float = 0.39
@export var body: Node3D
@export var flippers: Array[Node3D] = []
@export var feet: Array[Node3D] = []

var _age: float = 0.0
var _side: float = 0.0
var _speed: Vector3
var _spin: float = 0.0


func _ready() -> void:
	body.scale = Vector3.ONE * size
	_side = randf_range(-SPREAD, SPREAD) / size
	if thrown:
		_speed = Vector3(randf_range(-2.4, -0.8), randf_range(3.6, 5.0), randf_range(-1.6, 1.6)) / sqrt(size)
		_spin = randf_range(7.0, 11.0) / size
		get_tree().create_timer(1.0, false).timeout.connect(queue_free)
	_pose()


func _process(delta: float) -> void:
	_age += delta
	if thrown:
		_speed.y -= GRAVITY * delta
		body.position += _speed * delta
		body.rotation.z += _spin * delta
		body.scale = Vector3.ONE * size * clampf((0.85 - _age) / 0.2, 0.01, 1.0)
		_flap(24.0, 0.9)
		return
	_pose()


func _pose() -> void:
	if thrown:
		return
	var dive: float = smoothstep(DIVE_AT, DIVE_AT + DIVE_TIME, _age)
	var step: float = sin(_age * 34.0)
	body.position = Vector3(0, 0, _side * (1.0 - smoothstep(0.0, JOIN_TIME, _age)))
	body.position.y = (sin(PI * dive) * 0.35 + dive * 0.24 + absf(step) * 0.05 * (1.0 - dive)) * size - drop
	body.rotation = Vector3(step * 0.22 * (1.0 - dive) + sin(_age * 19.0) * 0.12 * dive, 0, -1.38 * dive)
	for i: int in feet.size():
		var way: float = 1.0 if i == 0 else -1.0
		feet[i].rotation.z = lerpf(step * way * 0.7, -1.1, dive)
	_flap(30.0, lerpf(0.35, 0.9, dive))


func _flap(pace: float, spread: float) -> void:
	for i: int in flippers.size():
		var way: float = 1.0 if i == 0 else -1.0
		flippers[i].rotation.x = -way * (spread + sin(_age * pace) * 0.28)

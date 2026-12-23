class_name Dragon3D
extends Node3D
## A summoned dragon next to its fighter: hovers, flaps, breathes fire when a
## shot leaves, and flies off when it is no longer needed.

## Where it hovers relative to the fighter (z is forward), before and after it is roused.
@export var low: Vector3 = Vector3(0, 1.1, 0.5)
@export var high: Vector3 = Vector3(0, 1.1, 0.5)
@export var flap_speed: float = 3.0
@export var breath_time: float = 0.2
## How far it bends down to breathe, in degrees.
@export var breath_pitch: float = 10.0
@export var model: Node3D
@export var jaw: Node3D
@export var wings: Array[Node3D] = []
@export var flame: GPUParticles3D
@export var glow: OmniLight3D

var _clock: float = 0.0
var _breath: float = 0.0
var _goal: Vector3
var _size: Vector3


func _ready() -> void:
	_goal = low
	_size = model.scale
	model.scale = _size * 0.05
	position = low - Vector3(0, 0.3, 0)
	create_tween().tween_property(model, ^"scale", _size, 0.24).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)


func _process(delta: float) -> void:
	_clock += delta
	_breath -= delta
	var beat: float = sin(_clock * flap_speed * TAU)
	for i: int in wings.size():
		var side: float = -1.0 if i == 0 else 1.0
		wings[i].rotation.z = side * deg_to_rad(42.0 + 30.0 * beat)
	model.position.y = -0.04 * beat * _size.y
	var weight: float = 1.0 - exp(-9.0 * delta)
	position = position.lerp(_goal, weight)
	var breathing: bool = _breath > 0.0
	model.rotation.x = lerpf(model.rotation.x, deg_to_rad(breath_pitch if _goal == high and (breathing or high != low) else 0.0), weight)
	jaw.rotation.x = lerpf(jaw.rotation.x, deg_to_rad(38.0 if breathing else 4.0), 1.0 - exp(-24.0 * delta))
	flame.emitting = breathing
	glow.light_energy = lerpf(glow.light_energy, 3.5 if breathing else 0.0, weight)


## Moves to its attacking position.
func rouse() -> void:
	_goal = high


func breathe() -> void:
	_breath = breath_time


## Stays behind when the fighter moves on, climbs away and dissolves.
func leave() -> void:
	var spot: Transform3D = global_transform
	top_level = true
	global_transform = spot
	_goal = position + Vector3(0, 1.1, 0)
	var tween: Tween = create_tween().set_parallel()
	tween.tween_property(model, ^"scale", _size * 0.05, 0.4).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_BACK)
	tween.chain().tween_callback(queue_free)

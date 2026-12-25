extends UltimateScene
## Siege Rocket: locked on, chased by a rocket, buried under the salvo. The
## soldier does not look back.

const ROCKET: PackedScene = preload("res://scenes/3d/effects/rocket.tscn")
const MISSILE: PackedScene = preload("res://scenes/3d/effects/missile.tscn")
const BLAST: PackedScene = preload("res://scenes/3d/effects/blast.tscn")
const MUZZLE: PackedScene = preload("res://scenes/3d/effects/muzzle_flash.tscn")
const SMOKE: PackedScene = preload("res://scenes/3d/effects/smoke.tscn")
const LOCKED: float = 2.1
const FIRED: float = 2.85
const CAUGHT: float = 4.75
const SALVO: float = 5.15
const LAST: float = 6.35
const THERE: Vector3 = Vector3(3.2, 0, 0)

@export var scope: CanvasItem

var _scope_look: ShaderMaterial
var _heading: float = 0.0


func _ready() -> void:
	super()
	_scope_look = scope.material
	scope.visible = false


func end() -> void:
	super()
	scope.visible = false


func _act(_delta: float) -> void:
	scope.visible = time >= 1.15 and time < 2.5
	_scope_look.set_shader_parameter(&"lock", clampf((time - 1.35) / (LOCKED - 1.35), 0.0, 1.0))


func _compose() -> void:
	length = 8.3
	title()
	_aim()
	_chase()
	_salvo()
	_leave()


func _aim() -> void:
	put(star, 1.15, Vector3(-4.6, 0, 0), 0.0)
	put(victim, 1.15, THERE, 200.0)
	act(victim, 1.15, &"v_scared", 1.1)
	shot(1.15, Vector3(-4.2, 1.35, 0.5), THERE + Vector3(-0.3, 1.0, 0.1), Vector3(-4.2, 1.35, 0.5), THERE + Vector3(0, 1.1, 0), 17.0)
	sound(1.2, "scope_on")
	for i: int in 4:
		sound(1.35 + 0.2 * i, "scope_beep")
	sound(LOCKED, "scope_lock")
	act(star, 2.5, &"soldier_fire")
	shot(2.5, Vector3(-3.0, 0.9, 3.4), Vector3(-4.2, 0.95, 0), Vector3(-2.7, 0.9, 3.2), Vector3(-3.9, 0.95, 0), 40.0)
	spawn(FIRED, MUZZLE, Vector3(-3.6, 1.2, 0), 1.5, 0.0, 0.3)
	spawn(FIRED, SMOKE, Vector3(-5.4, 0.6, 0), 0.7)
	sound(FIRED, "rocket_launcher_shot", Vector3(-4, 1, 0))
	shake(FIRED, 16.0)


func _chase() -> void:
	# The way both take: the rocket is always a little closer.
	var way: Array[Vector3] = [THERE, Vector3(4.6, 0, -1.6), Vector3(3.4, 0, -3.6), Vector3(0.6, 0, -3.4), Vector3(-1.2, 0, -1.2), Vector3(0.4, 0, 0.4), Vector3(2.2, 0, 0.7)]
	var from: float = 3.0
	var step: float = (CAUGHT - from) / (way.size() - 1)
	act(victim, from, &"run", 1.5)
	for i: int in way.size():
		var ahead: Vector3 = (way[mini(i + 1, way.size() - 1)] - way[maxi(i - 1, 0)])
		_heading = _turned(_heading if i > 0 else 0.0, rad_to_deg(atan2(ahead.z, ahead.x)))
		at(victim, from + step * i, way[i], _heading, 0.0, 0.0, i == 0)
	cue(FIRED, func() -> void:
		var rocket: Node3D = add(ROCKET, Vector3(-3.4, 1.2, 0), 1.3)
		var last: float = 0.0
		put(rocket, FIRED, Vector3(-3.4, 1.2, 0))
		at(rocket, FIRED + 0.32, Vector3(1.4, 1.25, 0), 0.0)
		for i: int in way.size():
			var when: float = lerpf(FIRED + 0.5, CAUGHT, i / (way.size() - 1.0))
			var ahead: Vector3 = (way[mini(i + 1, way.size() - 1)] - way[maxi(i - 1, 0)])
			last = _turned(last, rad_to_deg(atan2(ahead.z, ahead.x)))
			at(rocket, when, way[i] + Vector3(0, 1.15, 0) - ahead.normalized() * (0.95 if i == way.size() - 1 else 0.4), last)
		cue_now(CAUGHT, func() -> void: drop(rocket)))
	shot(3.0, Vector3(4.4, 1.9, 4.6), Vector3(3.0, 0.8, -1.6), Vector3(0.4, 1.7, 4.4), Vector3(0.2, 0.9, -1.8), 46.0)
	sound(3.05, "rocket_chase", Vector3(2, 1, -1))
	# Face to face with it.
	follow(CAUGHT - 0.42, victim, Vector3(1.7, 1.3, 1.9), Vector3(-0.3, 1.2, 0), Vector3(1.5, 1.35, 1.7), Vector3(-0.35, 1.2, 0), 44.0, 6.0)
	slow(CAUGHT - 0.2, 0.22)
	slow(CAUGHT - 0.02, 1.0)
	hurt(CAUGHT, 0.32, 5.0, Vector3(2.0, 1.1, 0.7))
	sound(CAUGHT, "rocket_launcher_hit", Vector3(2, 1, 0))
	shake(CAUGHT, 45.0)
	flash(CAUGHT, Color(1, 0.9, 0.7), 0.25)


## The same direction as `wanted`, without a turn the long way round.
func _turned(from: float, wanted: float) -> float:
	return from + rad_to_deg(angle_difference(deg_to_rad(from), deg_to_rad(wanted)))


func _salvo() -> void:
	act(victim, CAUGHT, &"v_flail", 1.3)
	put(victim, CAUGHT, Vector3(2.2, 0, 0.7), 20.0)
	at(victim, CAUGHT + 0.3, Vector3(2.9, 1.7, 0.4), 20.0, -90.0)
	at(victim, SALVO + 0.4, Vector3(3.0, 1.2, 0.2), 20.0, -200.0)
	at(victim, LAST, Vector3(2.8, 0.7, 0.2), 20.0, -330.0)
	shot(CAUGHT + 0.03, Vector3(0.4, 0.9, 8.6), Vector3(2.4, 1.6, 0), Vector3(1.2, 0.9, 7.8), Vector3(2.7, 1.5, 0), 48.0)
	sound(SALVO - 0.15, "missile_rain", Vector3(0, 4, 0))
	for i: int in 8:
		var lands: float = SALVO + 0.13 * i
		var goal: Vector3 = Vector3(2.9 + [-0.9, 0.7, 0.0, -1.7, 1.5, 0.3, -0.5, 0.9][i], [0.2, 0.9, 1.5, 0.2, 0.2, 1.0, 1.4, 0.4][i], [0.7, -0.5, 0.2, -0.6, 0.5, 0.3, -0.2, 0.6][i])
		var start: Vector3 = goal + Vector3(-5.5 + 0.5 * i, 7.5, -1.5)
		cue(lands - 0.4, func() -> void:
			var shell: Node3D = add(MISSILE, start, 1.2, 0.0, 0.42)
			put(shell, lands - 0.4, start, 0.0, rad_to_deg(atan2(goal.y - start.y, goal.x - start.x)))
			at(shell, lands, goal, 0.0, rad_to_deg(atan2(goal.y - start.y, goal.x - start.x))))
		spawn(lands, BLAST, goal, 0.75)
		hurt(lands, 0.045, 1.0)
		sound(lands, "missile_barrage_hit", goal)
		shake(lands, 24.0)
	hurt(LAST, 0.32, 6.0, Vector3(2.8, 1.0, 0.2))
	sound(LAST, "siege_blast", Vector3(2.8, 1, 0))
	flash(LAST, Color(1, 0.95, 0.85), 0.45)
	shake(LAST, 60.0)


func _leave() -> void:
	put(victim, LAST + 0.05, Vector3(1.6, -0.78, -3.4), 0.0, 90.0)
	act(victim, LAST + 0.05, &"v_limp", 0.3)
	put(star, LAST + 0.05, Vector3(-0.5, 0, -0.6), 82.0)
	at(star, length, Vector3(-0.2, 0, 2.6), 82.0)
	act(star, LAST + 0.05, &"walk", 0.75)
	shot(LAST + 0.05, Vector3(0.1, 0.55, 7.2), Vector3(-0.1, 1.35, 0), Vector3(0.1, 0.6, 7.0), Vector3(-0.1, 1.35, 0), 40.0)
	for i: int in 6:
		spawn(LAST + 0.05 + 0.2 * i, BLAST, Vector3([1.4, -1.8, 0.4, 2.4, -2.8, 1.6][i], 0.9, -4.2 - 0.3 * (i % 3)), 1.3)
		sound(LAST + 0.2 + 0.33 * i, "missile_barrage_hit", Vector3([1.4, -1.8, 0.4, 2.4, -2.8, 1.6][i], 1, -4))
		shake(LAST + 0.2 * i, 8.0)

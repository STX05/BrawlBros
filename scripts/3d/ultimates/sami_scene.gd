extends UltimateScene
## Full Throttle: the opponent is chained to a wall, and Sami drives the Bolt
## through both.

const SMOKE: PackedScene = preload("res://scenes/3d/effects/smoke.tscn")
const BLAST: PackedScene = preload("res://scenes/3d/effects/blast.tscn")
const PUFF: PackedScene = preload("res://scenes/3d/effects/smoke_aura.tscn")
const WALL: float = 2.3
const START: Vector3 = Vector3(-9.0, 0.675, 0)
const CRASH: float = 6.45

@export var car: Node3D
@export var beams: Node3D
@export var wall: BrickWall3D
@export var chains: Array[Chain3D] = []
@export var rings: Node3D

var _tied: bool = false


func _compose() -> void:
	length = 9.4
	title()
	go_away(1.15)
	wall.stand()
	_tied = true
	beams.visible = false
	put(car, 0.0, START)
	cue(1.15, func() -> void: car.process_mode = Node.PROCESS_MODE_DISABLED)
	_chained()
	_warm_up_the_car()
	_drive()
	_after()


func _act(delta: float) -> void:
	wall.advance(delta)
	rings.visible = _tied
	for i: int in chains.size():
		chains[i].visible = _tied
	if not _tied or not away:
		return
	var spot: Vector3 = to_local(victim.global_position)
	rings.position = spot + Vector3(0, 0, 0)
	for i: int in 2:
		var side: float = -1.0 if i == 0 else 1.0
		var hand: Vector3 = to_local(victim.model.bone_position(&"LeftHand" if i == 0 else &"RightHand"))
		chains[i].span(Vector3(WALL - 0.12, 2.35, 1.35 * signf(hand.z + 0.001)), hand)
		var foot: Vector3 = to_local(victim.model.bone_position(&"LeftFoot" if i == 0 else &"RightFoot"))
		chains[i + 2].span(Vector3(WALL - 0.12, 0.25, 0.9 * side * signf(foot.z * side + 0.001)), foot)


func _chained() -> void:
	put(victim, 1.15, Vector3(WALL - 0.42, 0, 0), 180.0)
	act(victim, 1.15, &"v_tied")
	put(star, 1.15, START + Vector3(1.0, -0.675, 1.25), 20.0)
	act(star, 1.15, &"sami_point")
	shot(1.15, Vector3(-1.6, 1.0, 2.6), Vector3(1.7, 1.2, 0), Vector3(-0.3, 1.35, 1.7), Vector3(1.85, 1.35, 0), 42.0)
	sound(1.2, "chain_rattle", Vector3(2, 1, 0))
	sound(2.0, "chain_rattle", Vector3(2, 1, 0))


func _warm_up_the_car() -> void:
	act(star, 2.55, &"sami_point")
	shot(2.55, Vector3(-4.3, 0.75, 3.6), Vector3(-8.3, 1.0, 0.4), Vector3(-4.6, 0.8, 3.3), Vector3(-8.4, 1.0, 0.4), 36.0)
	sound(3.35, "bolt_start", START)
	show_at(3.5, beams)
	flash(3.5, Color(0.9, 0.95, 1, 0.35), 0.2)
	# He is in the car now.
	cue(3.95, func() -> void:
		star.model.visible = false
		car.process_mode = Node.PROCESS_MODE_INHERIT)
	shot(3.95, Vector3(-6.3, 0.35, 2.7), Vector3(-7.9, 0.5, 0.7), Vector3(-6.6, 0.32, 2.5), Vector3(-8.0, 0.5, 0.7), 36.0, 4.0)
	sound(3.95, "bolt_rev", START)
	for i: int in 5:
		spawn(4.0 + 0.16 * i, SMOKE, START + Vector3(-1.2 - 0.25 * i, -0.65, 0.9 - 1.8 * (i % 2)), 0.55)
	for i: int in 9:
		at(car, 3.95 + 0.1 * i, START + Vector3(0.02 * (i % 2), 0.012 * (i % 2), 0))
	# The headlights come closer.
	follow(4.85, victim, Vector3(-1.5, 1.35, 0.75), Vector3(0, 1.3, 0), Vector3(-1.2, 1.4, 0.6), Vector3(0, 1.36, 0), 36.0)
	act(victim, 4.85, &"v_tied", 1.8)


func _drive() -> void:
	at(car, 4.85, START)
	at(car, 5.45, START + Vector3(1.6, 0, 0))
	at(car, CRASH, Vector3(WALL - 0.42 - 2.0, 0.675, 0))
	follow(5.45, car, Vector3(1.8, 0.1, 5.0), Vector3(0.6, 0.15, 0), Vector3(3.6, 0.0, 4.4), Vector3(0.9, 0.1, 0), 40.0, -4.0)
	sound(5.35, "bolt_drive", START)
	shot(CRASH - 0.18, Vector3(-0.4, 0.9, 6.6), Vector3(1.0, 1.1, 0), Vector3(0.4, 1.0, 6.0), Vector3(1.6, 1.1, 0), 40.0)
	slow(CRASH - 0.03, 0.3)
	slow(CRASH + 0.12, 1.0)
	hurt(CRASH, 0.72, 5.0, Vector3(WALL - 0.6, 1.0, 0.2))
	cue(CRASH, func() -> void:
		_tied = false
		wall.smash())
	sound(CRASH, "bolt_crash", Vector3(WALL, 1, 0))
	shake(CRASH, 60.0)
	flash(CRASH, Color(1, 0.97, 0.9), 0.16)
	act(victim, CRASH, &"v_flail", 1.2)
	# Through to the other side, with someone on the bonnet.
	at(car, CRASH + 0.2, Vector3(1.2, 0.675, 0))
	at(car, CRASH + 0.75, Vector3(5.2, 0.675, 0))
	at(car, CRASH + 1.15, Vector3(6.4, 0.675, 0), -5.0)
	at(car, CRASH + 1.3, Vector3(6.5, 0.675, 0), -6.0)
	at(car, length, Vector3(6.5, 0.675, 0), -6.0)
	at(victim, CRASH, Vector3(WALL - 0.42, 0, 0), 180.0)
	at(victim, CRASH + 0.2, Vector3(2.4, 0.35, 0), 180.0, -40.0)
	at(victim, CRASH + 0.75, Vector3(6.3, 0.42, 0), 180.0, -62.0)
	at(victim, CRASH + 1.0, Vector3(8.3, 0.8, 0.1), 180.0, -190.0)
	at(victim, CRASH + 1.3, Vector3(9.8, -0.74, 0.3), 180.0, -450.0)
	at(victim, CRASH + 1.6, Vector3(10.7, -0.79, 0.4), 180.0, -450.0)
	act(victim, CRASH + 1.3, &"v_limp", 0.4)
	shot(CRASH + 0.17, Vector3(11.6, 0.8, 3.6), Vector3(4.0, 1.2, 0), Vector3(12.4, 0.9, 3.8), Vector3(6.6, 0.9, 0), 40.0, 3.0)
	spawn(CRASH + 0.05, BLAST, Vector3(WALL, 1.0, 0), 1.0)
	for i: int in 4:
		spawn(CRASH + 0.05 + 0.05 * i, SMOKE, Vector3(WALL + 0.6 * i, 0.1, 1.2 - 0.8 * i), 0.8)
	sound(CRASH + 0.75, "bolt_brake", Vector3(6, 0, 0))
	hurt(CRASH + 1.3, 0.28, 1.8, Vector3(9.8, 0.2, 0.4))
	sound(CRASH + 1.3, "tire_drop_hit", Vector3(9.8, 0, 0))
	shake(CRASH + 1.3, 18.0)


func _after() -> void:
	cue(8.0, func() -> void: star.model.visible = true)
	put(star, 8.0, Vector3(8.0, 0, 1.6), 30.0)
	act(star, 8.0, &"victory", 0.9)
	shot(8.0, Vector3(11.4, 0.6, 4.6), Vector3(8.6, 0.95, 0.6), Vector3(11.0, 0.7, 4.3), Vector3(8.6, 0.95, 0.6), 42.0)
	spawn(8.0, PUFF, Vector3(8.0, 1.0, 0), 1.6, 0.0, 1.4)

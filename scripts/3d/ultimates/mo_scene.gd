extends UltimateScene
## World Breaker: one grab after another, in a single shot. Two suplexes, a giant swing
## that ends on the floor, and a powerbomb that breaks the ground.

const QUAKE: PackedScene = preload("res://scenes/3d/effects/earthquake.tscn")
const SHOCK: PackedScene = preload("res://scenes/3d/effects/shockwave.tscn")
const DUST: PackedScene = preload("res://scenes/3d/effects/smoke.tscn")


## When each grab begins. Nobody lets go for longer than it takes to grab again, and the
## camera never cuts.
const FIRST: float = 1.15
const SECOND: float = FIRST + 1.95
const LEGS: float = SECOND + 1.32
const SWING: float = LEGS + 1.35
const HAMMER: float = SWING + 1.7
const BOMB: float = HAMMER + 0.9


func _compose() -> void:
	length = BOMB + 2.55
	title()
	_film()
	put(star, FIRST, Vector3.ZERO)
	_suplex(FIRST)
	_suplex(SECOND)
	_take_legs(LEGS)
	_swing(SWING)
	_hammer(HAMMER)
	_powerbomb(BOMB)


## One long shot around the two of them.
func _film() -> void:
	shot(FIRST, Vector3(0.8, 1.0, 6.0), Vector3(0.1, 1.05, 0), Vector3.INF, Vector3.INF, 34.0)
	pan(FIRST + 0.95, Vector3(-0.5, 0.75, 5.2), Vector3(-0.55, 0.75, 0), 34.0)
	pan(SECOND, Vector3(-1.7, 0.95, 5.4), Vector3(-0.15, 1.0, 0), 34.0)
	pan(SECOND + 0.95, Vector3(-2.6, 0.6, 4.6), Vector3(-0.7, 0.7, 0), 34.0, -3.0)
	pan(LEGS + 1.0, Vector3(-1.0, 0.8, 6.0), Vector3(-0.6, 0.7, 0), 34.0)
	pan(SWING + 0.7, Vector3(0.2, 0.8, 7.6), Vector3(0, 0.9, 0), 37.0, 2.0)
	pan(HAMMER + 0.36, Vector3(1.2, 0.8, 8.4), Vector3(0.4, 1.75, 0), 42.0)
	pan(HAMMER + 0.66, Vector3(1.5, 0.8, 6.6), Vector3(0.7, 0.8, 0), 38.0)
	pan(BOMB + 0.5, Vector3(0.0, 0.45, 6.6), Vector3(0.3, 1.5, 0), 38.0)
	pan(BOMB + 1.1, Vector3(0.7, 0.35, 7.6), Vector3(0.6, 2.5, 0), 42.0)
	pan(BOMB + 1.3, Vector3(1.2, 0.45, 7.6), Vector3(0.8, 2.5, 0), 42.0)
	pan(BOMB + 1.55, Vector3(2.2, 0.8, 6.4), Vector3(1.2, 0.9, 0), 36.0, 2.0)
	pan(length, Vector3(2.3, 1.2, 5.2), Vector3(1.3, 0.6, 0), 34.0, 3.0)


## Lands 0.95 seconds in, and has them back on their feet at the end.
func _suplex(from: float) -> void:
	const BACK: Vector3 = Vector3(0.38, 0.0, 0)
	act(star, from, &"mo_suplex")
	act(victim, from, &"v_struggle")
	tie(victim, from, from + 0.32, &"UpperChest", Vector3(0.36, -0.3, 0), Vector3.ZERO, Vector3(0.36, -0.12, 0))
	tie(victim, from + 0.32, from + 0.95, &"UpperChest", Vector3(0.36, -0.12, 0), Vector3.ZERO, BACK, Vector3(0, 8, 0))
	tie(victim, from + 0.95, from + 1.32, &"UpperChest", BACK, Vector3(0, 8, 0), Vector3(0.36, -0.04, 0), Vector3(0, 20, 0))
	if from == FIRST:
		act(victim, from + 1.4, &"v_struggle", 0.7)
		tie(victim, from + 1.32, from + 1.95, &"UpperChest", Vector3(0.36, -0.04, 0), Vector3(0, 20, 0), Vector3(0.36, -0.3, 0), Vector3.ZERO)
	act(victim, from + 0.93, &"v_limp")
	sound(from + 0.05, "takedown_slam")
	hurt(from + 0.95, 0.16, 2.0, Vector3(-1.3, 0.15, 0))
	sound(from + 0.95, "takedown_slam_hit")
	spawn(from + 0.95, DUST, Vector3(-1.3, 0.0, -0.3), 0.45)
	shake(from + 0.95, 22.0)


## They topple over with the feet toward him. He turns round and picks those up.
func _take_legs(from: float) -> void:
	act(star, from, &"mo_take_legs")
	tie(victim, from, from + 0.1, &"UpperChest", Vector3(0.36, -0.04, 0), Vector3(0, 20, 0))
	settle(victim, from + 0.1, 0.55, Vector3(-1.3, -0.79, 0), 0.0, 90.0)
	at(star, from + 0.35, Vector3.ZERO)
	at(star, from + 0.85, Vector3.ZERO, 180.0)
	sound(from + 0.6, "takedown_slam_hit")
	act(victim, from + 0.9, &"v_swung", 0.4)
	hold_ankles(victim, from + 1.02, from + 1.35, Vector3(180, -92, 0), Vector3(180, -116, 0), 0.12)


func _swing(from: float) -> void:
	const TURNS: float = 2.5
	const TIME: float = HAMMER - SWING
	act(star, from + 0.2, &"mo_swing_round", 0.7)
	cue(from + 0.7, func() -> void: _speeds[star] = 1.3)
	act(victim, from, &"v_swung")
	for i: int in 9:
		var share: float = i / 8.0
		at(star, from + TIME * share, Vector3.ZERO, 180.0, 0.0, 360.0 * TURNS * pow(share, 1.5))
	hold_ankles(victim, from, from + 0.6, Vector3(180, -116, 0), Vector3(180, -90, 0))
	hold_ankles(victim, from + 0.6, from + TIME, Vector3(180, -90, 0), Vector3(180, -80, 0))
	for i: int in 4:
		sound(from + [0.25, 0.8, 1.2, 1.5][i], "spinning_hammerfist")


## The swing ends over his head, and on the floor in front of him.
func _hammer(from: float) -> void:
	put(star, from, Vector3.ZERO)
	at(star, BOMB, Vector3.ZERO)
	act(star, from, &"mo_hammer")
	hold_ankles(victim, from, from + 0.4, Vector3(180, -80, 0), Vector3(180, -22, 0))
	hold_ankles(victim, from + 0.4, from + 0.66, Vector3(180, -22, 0), Vector3(180, -92, 0))
	hold_ankles(victim, from + 0.66, BOMB, Vector3(180, -92, 0))
	act(victim, from + 0.7, &"v_swung", 0.3)
	sound(from + 0.4, "blitz_hook")
	hurt(from + 0.66, 0.2, 2.2, Vector3(1.6, 0.15, 0))
	sound(from + 0.66, "spinning_back_kick_hit")
	sound(from + 0.66, "ground_and_pound_hit")
	spawn(from + 0.66, DUST, Vector3(1.6, 0.1, 0), 0.8)
	shake(from + 0.66, 30.0)


func _powerbomb(from: float) -> void:
	act(star, from, &"mo_powerbomb")
	act(victim, from, &"v_limp")
	tie(victim, from, from + 0.5, &"UpperChest", Vector3(0.62, -0.1, 0), Vector3(180, -110, 0), Vector3(0.06, 0.74, 0), Vector3(180, -88, 0), 0.3)
	tie(victim, from + 0.5, from + 1.24, &"UpperChest", Vector3(0.06, 0.74, 0), Vector3(180, -88, 0), Vector3(0.0, 0.78, 0), Vector3(180, -74, 0))
	tie(victim, from + 1.24, from + 1.53, &"UpperChest", Vector3(0.0, 0.78, 0), Vector3(180, -74, 0), Vector3(0.45, 0.5, 0), Vector3(180, -8, 0))
	at(star, from + 0.68, Vector3.ZERO)
	at(star, from + 1.1, Vector3(0.45, 2.1, 0))
	at(star, from + 1.26, Vector3(0.6, 2.2, 0))
	at(star, from + 1.52, Vector3(0.9, 0, 0))
	at(star, from + 2.6, Vector3(0.9, 0, 0))
	put(victim, from + 1.53, Vector3(1.75, -0.79, 0), 180.0, -90.0)
	act(victim, from + 1.53, &"v_limp", 0.2)
	sound(from + 0.7, "flying_switch_knee")
	slow(from + 1.08, 0.45)
	slow(from + 1.26, 1.0)
	hurt(from + 1.52, 0.48, 4.5, Vector3(1.6, 0.2, 0))
	sound(from + 1.52, "ultimate_quake")
	flash(from + 1.52, Color(1, 0.95, 0.85), 0.22)
	shake(from + 1.52, 46.0)
	shake(from + 1.75, 30.0)
	spawn(from + 1.52, SHOCK, Vector3(1.4, 0.05, 0), 1.6, 0.0, 0.7)
	for i: int in 7:
		var way: float = TAU * i / 7.0 + 0.3
		spawn(from + 1.53 + 0.02 * i, QUAKE, Vector3(1.4 + cos(way) * 1.5, 0, sin(way) * 1.3 - 0.4), 1.25, rad_to_deg(way), 1.1)
	spawn(from + 1.55, DUST, Vector3(1.4, 0.0, -0.8), 0.8)

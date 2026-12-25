extends UltimateScene
## World Breaker: one grab after another. Two suplexes, a giant swing, and a
## powerbomb that breaks the ground.

const QUAKE: PackedScene = preload("res://scenes/3d/effects/earthquake.tscn")
const SHOCK: PackedScene = preload("res://scenes/3d/effects/shockwave.tscn")
const DUST: PackedScene = preload("res://scenes/3d/effects/smoke.tscn")


func _compose() -> void:
	length = 9.1
	title()
	_suplex(1.15, false)
	_suplex(2.5, true)
	_swing(3.85)
	_powerbomb(6.45)


## Lands 0.95 seconds in.
func _suplex(from: float, again: bool) -> void:
	put(star, from, Vector3(0.4, 0, 0))
	act(star, from, &"mo_suplex")
	act(victim, from, &"v_struggle")
	tie(victim, from, from + 0.32, &"UpperChest", Vector3(0.36, -0.3, 0), Vector3.ZERO, Vector3(0.36, -0.12, 0))
	tie(victim, from + 0.32, from + 0.95, &"UpperChest", Vector3(0.36, -0.12, 0), Vector3.ZERO, Vector3(0.38, 0.0, 0), Vector3(0, 6, 0))
	tie(victim, from + 0.95, from + 1.35, &"UpperChest", Vector3(0.38, 0.0, 0), Vector3(0, 6, 0), Vector3(0.36, -0.06, 0), Vector3(0, 24, 0))
	act(victim, from + 0.93, &"v_limp", 2.0)
	if again:
		shot(from, Vector3(-3.6, 0.5, 2.9), Vector3(0.1, 1.0, 0), Vector3(-3.9, 0.7, 2.2), Vector3(-0.35, 0.75, 0), 34.0, -5.0)
	else:
		shot(from, Vector3(0.4, 1.0, 6.0), Vector3(0.2, 1.05, 0), Vector3(-0.7, 0.75, 4.9), Vector3(-0.4, 0.85, 0), 34.0)
	sound(from + 0.05, "takedown_slam")
	hurt(from + 0.95, 0.16, 2.0, Vector3(-0.2, 0.15, 0))
	sound(from + 0.95, "takedown_slam_hit")
	spawn(from + 0.95, DUST, Vector3(-0.2, 0.0, -0.3), 0.45)
	shake(from + 0.95, 22.0)
	flash(from + 1.28, Color.WHITE, 0.14)


func _swing(from: float) -> void:
	const TURNS: float = 3.5
	const LET_GO: float = 1.75
	put(star, from, Vector3.ZERO)
	act(star, from, &"mo_swing_round", 0.7)
	cue(from + 0.6, func() -> void: _speeds[star] = 1.3)
	act(victim, from, &"v_limp", 1.0)
	for i: int in 9:
		var share: float = i / 8.0
		at(star, from + LET_GO * share, Vector3.ZERO, 0.0, 0.0, 360.0 * TURNS * pow(share, 1.5) - 180.0)
	at(star, from + LET_GO + 0.5, Vector3.ZERO, 0.0, 0.0, 360.0 * TURNS - 150.0)
	tie(victim, from, from + LET_GO, &"Hips", Vector3(1.62, -0.42, 0), Vector3(180, -90, 0), Vector3(1.68, 0.12, 0), Vector3(180, -82, 0))
	act(star, from + LET_GO, &"mo_let_go")
	shot(from, Vector3(0.0, 0.55, 7.2), Vector3(0, 0.9, 0), Vector3(1.6, 1.5, 6.6), Vector3(0, 0.95, 0), 38.0, 4.0)
	for i: int in 4:
		sound(from + [0.25, 0.8, 1.2, 1.5][i], "spinning_hammerfist")
	# Flies off, and hits the floor far away.
	var gone: float = from + LET_GO
	put(victim, gone, Vector3(1.7, 0.2, 0), 180.0, -80.0)
	at(victim, gone + 0.3, Vector3(3.6, 1.0, 0), 180.0, -200.0)
	at(victim, gone + 0.55, Vector3(5.0, -0.72, 0), 180.0, -450.0)
	at(victim, gone + 0.85, Vector3(6.0, -0.78, 0), 180.0, -450.0)
	act(victim, gone, &"v_flail", 1.3)
	act(victim, gone + 0.55, &"v_limp")
	shot(gone, Vector3(1.2, 1.1, 8.2), Vector3(1.6, 1.1, 0), Vector3(3.8, 0.8, 7.0), Vector3(4.6, 0.7, 0), 34.0)
	sound(gone, "blitz_hook")
	hurt(gone + 0.55, 0.2, 2.2, Vector3(5.0, 0.15, 0))
	sound(gone + 0.55, "spinning_back_kick_hit")
	sound(gone + 0.55, "ground_and_pound_hit")
	spawn(gone + 0.55, DUST, Vector3(5.0, 0.1, 0), 0.8)
	shake(gone + 0.55, 26.0)


func _powerbomb(from: float) -> void:
	put(star, from, Vector3.ZERO)
	act(star, from, &"mo_powerbomb")
	act(victim, from, &"v_limp")
	tie(victim, from, from + 0.5, &"UpperChest", Vector3(0.62, -0.1, 0), Vector3(180, -110, 0), Vector3(0.06, 0.74, 0), Vector3(180, -88, 0))
	tie(victim, from + 0.5, from + 1.24, &"UpperChest", Vector3(0.06, 0.74, 0), Vector3(180, -88, 0), Vector3(0.0, 0.78, 0), Vector3(180, -74, 0))
	tie(victim, from + 1.24, from + 1.53, &"UpperChest", Vector3(0.0, 0.78, 0), Vector3(180, -74, 0), Vector3(0.45, 0.5, 0), Vector3(180, -8, 0))
	at(star, from + 0.68, Vector3.ZERO)
	at(star, from + 1.1, Vector3(0.45, 2.1, 0))
	at(star, from + 1.26, Vector3(0.6, 2.2, 0))
	at(star, from + 1.52, Vector3(0.9, 0, 0))
	at(star, from + 2.6, Vector3(0.9, 0, 0))
	put(victim, from + 1.53, Vector3(1.75, -0.79, 0), 180.0, -90.0)
	act(victim, from + 1.53, &"v_limp", 0.2)
	shot(from, Vector3(-1.2, 0.5, 6.0), Vector3(0.2, 1.2, 0), Vector3(-0.8, 0.4, 6.4), Vector3(0.3, 1.6, 0), 36.0)
	shot(from + 0.72, Vector3(0.6, 0.35, 7.6), Vector3(0.5, 1.6, 0), Vector3(0.9, 0.3, 7.2), Vector3(0.7, 2.5, 0), 42.0)
	shot(from + 1.36, Vector3(2.6, 0.8, 6.8), Vector3(1.2, 1.2, 0), Vector3(2.3, 1.2, 5.2), Vector3(1.3, 0.6, 0), 34.0, 3.0)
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

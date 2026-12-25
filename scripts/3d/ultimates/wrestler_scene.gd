extends UltimateScene
## Titan Crusher: lifted overhead, carried up above the clouds, and back down
## head first like a meteor.

const QUAKE: PackedScene = preload("res://scenes/3d/effects/earthquake.tscn")
const SHOCK: PackedScene = preload("res://scenes/3d/effects/shockwave.tscn")
const BLAST: PackedScene = preload("res://scenes/3d/effects/blast.tscn")
const FIRE: PackedScene = preload("res://scenes/3d/effects/body_fire.tscn")
const SMOKE: PackedScene = preload("res://scenes/3d/effects/smoke.tscn")
const LEAP: float = 2.85
const SKY: float = 3.45
const DIVE: float = 4.9
const FALL: float = 5.75
const LANDS: float = 6.15

@export var streaks: GPUParticles3D

var _flames: Node3D


func _compose() -> void:
	length = 8.7
	title()
	streaks.emitting = false
	_lift(1.15)
	_rise()
	_crash()


func _lift(from: float) -> void:
	put(star, from, Vector3.ZERO)
	act(star, from, &"wrestler_press")
	act(victim, from, &"v_struggle")
	tie(victim, from, from + 0.65, &"UpperChest", Vector3(0.66, -0.2, 0), Vector3(180, -20, 0), Vector3(0.04, 0.78, 0), Vector3(180, -90, 0))
	tie(victim, from + 0.65, SKY, &"UpperChest", Vector3(0.04, 0.78, 0), Vector3(180, -90, 0))
	at(star, from + 0.65, Vector3.ZERO)
	at(star, from + 1.05, Vector3.ZERO, 0.0, 0.0, 200.0)
	at(star, from + 1.45, Vector3.ZERO, 0.0, 0.0, 372.0)
	at(star, LEAP, Vector3.ZERO, 0.0, 0.0, 375.0)
	at(star, LEAP + 0.25, Vector3(0.1, 2.6, 0), 0.0, 0.0, 375.0)
	at(star, SKY, Vector3(0.3, 11.0, 0), 0.0, 0.0, 375.0)
	shot(from, Vector3(-0.8, 0.45, 6.2), Vector3(0.1, 1.35, 0), Vector3(0.7, 0.35, 5.8), Vector3(0.0, 1.75, 0), 38.0)
	sound(from + 0.05, "powerbomb")
	hurt(from + 0.1, 0.1, 1.0)
	sound(from + 0.1, "powerbomb_hit")
	sound(from + 0.65, "iron_body")
	shot(LEAP - 0.12, Vector3(1.0, 0.3, 6.6), Vector3(0.1, 1.6, 0), Vector3(0.8, 0.3, 5.2), Vector3(0.2, 9.5, 0), 48.0)
	sound(LEAP, "titan_leap")
	shake(LEAP, 20.0)
	spawn(LEAP, SHOCK, Vector3(0, 0.05, 0), 1.0, 0.0, 0.6)
	spawn(LEAP, SMOKE, Vector3(0, 0.0, 0), 0.8)
	flash(SKY - 0.03, Color.WHITE, 0.3)


func _rise() -> void:
	go_away(SKY)
	put(star, SKY, Vector3(0, -3.2, 0), 15.0)
	at(star, SKY + 0.45, Vector3(0, -0.4, 0), 15.0)
	at(star, SKY + 1.1, Vector3(0, 0.25, 0), 15.0)
	at(star, DIVE, Vector3(0, 0.0, 0), 15.0)
	act(star, SKY, &"wrestler_hold")
	act(victim, SKY, &"v_struggle")
	# Turned over in the air, head down against his chest.
	tie(victim, SKY, SKY + 0.5, &"UpperChest", Vector3(0.04, 0.78, 0), Vector3(180, -90, 0))
	tie(victim, SKY + 0.5, SKY + 1.15, &"UpperChest", Vector3(0.04, 0.78, 0), Vector3(180, -90, 0), Vector3(0.36, 0.0, 0), Vector3(180, -180, 0))
	tie(victim, SKY + 1.15, LANDS, &"UpperChest", Vector3(0.36, 0.0, 0), Vector3(180, -180, 0))
	shot(SKY, Vector3(-0.8, 0.2, 7.4), Vector3(0, 1.4, 0), Vector3(1.0, 1.4, 6.2), Vector3(0.1, 1.3, 0), 38.0)
	sound(SKY, "sky_wind")
	put(star, DIVE, Vector3(0, 6.0, 0), 15.0)
	at(star, DIVE + 0.35, Vector3(0, 3.0, 0), 15.0)
	at(star, FALL, Vector3(0, -6.0, 0), 15.0)
	act(star, DIVE, &"wrestler_dive")
	cue(DIVE, func() -> void:
		streaks.emitting = true
		var fire: Node3D = add(FIRE, Vector3.ZERO, 2.0, 0.0, FALL - DIVE)
		_flames = fire)
	follow(DIVE, star, Vector3(1.6, -1.5, 4.4), Vector3(0.1, 0.9, 0), Vector3(0.9, 2.8, 4.6), Vector3(0.1, 0.6, 0), 46.0, 10.0)
	sound(DIVE, "titan_fall")
	flash(FALL - 0.02, Color(1, 0.8, 0.5), 0.2)


func _act(_delta: float) -> void:
	if is_instance_valid(_flames):
		_flames.position = to_local(star.global_position) + Vector3(0.15, 0.7, 0.2)


func _crash() -> void:
	go_away(FALL, false)
	put(star, FALL, Vector3(0, 13.0, 0))
	at(star, LANDS, Vector3(0, 0, 0))
	at(star, 7.05, Vector3(0, 0, 0))
	cue(FALL, func() -> void: _flames = add(FIRE, Vector3(0, 12, 0), 2.6, 0.0, LANDS - FALL))
	shot(FALL, Vector3(-2.6, 0.5, 8.8), Vector3(0, 4.2, 0), Vector3(-2.2, 0.8, 8.0), Vector3(0, 1.3, 0), 46.0)
	act(star, LANDS - 0.03, &"wrestler_land")
	hurt(LANDS, 0.9, 5.5, Vector3(0.4, 0.3, 0.2))
	sound(LANDS, "titan_crash")
	shake(LANDS, 65.0)
	shake(LANDS + 0.25, 35.0)
	flash(LANDS, Color(1, 0.93, 0.8), 0.25)
	spawn(LANDS, SHOCK, Vector3(0.3, 0.05, 0), 2.2, 0.0, 0.7)
	for i: int in 9:
		var way: float = TAU * i / 9.0 + 0.2
		spawn(LANDS + 0.015 * i, QUAKE, Vector3(0.3 + cos(way) * 1.9, 0, sin(way) * 1.7 - 0.2), 1.5, rad_to_deg(way), 2.5)
	spawn(LANDS + 0.1, BLAST, Vector3(1.3, 0.5, -0.8), 0.8)
	spawn(LANDS + 0.16, BLAST, Vector3(-1.0, 0.5, -0.8), 0.8)
	# Stuck in the ground up to the waist, and then over.
	put(victim, LANDS + 0.01, Vector3(0.85, -0.55, 0.1), 180.0, -180.0)
	act(victim, LANDS + 0.01, &"v_limp", 0.7)
	at(victim, 7.55, Vector3(0.85, -0.55, 0.1), 180.0, -180.0)
	at(victim, 7.95, Vector3(1.25, -0.78, 0.1), 180.0, -266.0)
	sound(7.93, "powerbomb_hit")
	put(star, 7.05, Vector3(-0.55, 0, 0.1), 40.0)
	act(star, 7.05, &"wrestler_roar")
	sound(7.1, "titan_roar")
	shot(7.05, Vector3(-1.9, 0.5, 5.0), Vector3(0.2, 1.05, 0), Vector3(-1.5, 0.55, 4.4), Vector3(0.2, 1.05, 0), 42.0)

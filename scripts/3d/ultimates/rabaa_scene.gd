extends UltimateScene
## Dragon's Wrath: a dark place with dragons on all sides. Whichever way the
## opponent runs, fire is already there.

const FIRE: PackedScene = preload("res://scenes/3d/effects/body_fire.tscn")
const BLAST: PackedScene = preload("res://scenes/3d/effects/blast.tscn")
const RUNE: PackedScene = preload("res://scenes/3d/effects/rune_eruption.tscn")
const RING: float = 6.4
const ALL: float = 6.3
const END: float = 8.25

@export var dragons: Array[Node3D] = []
@export var lights: Array[DirectionalLight3D] = []
@export var spot: SpotLight3D
@export var glow: OmniLight3D

## How well the dragons can be seen, and what the fire adds.
var _light: float = 0.0
var _heat: float = 0.0


func _compose() -> void:
	length = 9.5
	title()
	go_away(1.15)
	_light = 0.0
	_heat = 0.0
	for i: int in dragons.size():
		var way: float = TAU * i / dragons.size() + deg_to_rad(126.0)
		var place: Vector3 = Vector3(cos(way), 0, sin(way)) * RING + Vector3(0, 0.25 + 0.7 * (i % 2), 0)
		dragons[i].position = place
		dragons[i].rotation.y = atan2(-place.x, -place.z)          # they look along +Z
	_alone()
	_surrounded()
	_nowhere_to_run()
	_burnt()


func _act(delta: float) -> void:
	_light = move_toward(_light, 1.0 if time > 3.35 else 0.0, delta * 4.0)
	_heat = move_toward(_heat, 0.0, delta * 2.2)
	environment.ambient_light_energy = 0.012 + 0.36 * _light + 0.5 * _heat
	lights[0].light_energy = 0.03 + 0.85 * _light
	lights[1].light_energy = 0.9 * _light
	spot.position = to_local(victim.global_position) + Vector3(0, 6.0, 0)
	glow.light_energy = 0.45 * _light + 6.0 * _heat


func breathe(moment: float, which: int, seconds: float) -> void:
	cue(moment, func() -> void:
		var dragon: Dragon3D = dragons[which].get_child(0)
		dragon.breath_time = seconds
		dragon.breathe()
		_heat = 1.0)


func _alone() -> void:
	put(star, 1.15, Vector3(0, 0, -40))
	put(victim, 1.15, Vector3.ZERO, 120.0)
	act(victim, 1.15, &"v_scared")
	shot(1.15, Vector3(2.2, 2.6, 6.8), Vector3(0, 1.0, 0), Vector3(1.0, 1.9, 5.6), Vector3(0, 1.05, 0), 40.0)
	sound(1.2, "dark_wind")
	sound(2.1, "dragon_growl", Vector3(-4, 1, 0))
	sound(2.7, "dragon_growl", Vector3(4, 1, 0))
	# Eyes in the dark.
	follow(2.3, victim, Vector3(-0.8, 1.75, 2.6), Vector3(1.2, 1.7, -2.0), Vector3(0.5, 1.75, 2.6), Vector3(-1.2, 1.8, -2.0), 52.0)


func _surrounded() -> void:
	sound(3.35, "dragon_roar", Vector3(0, 2, -4))
	shake(3.4, 16.0)
	put(star, 3.35, Vector3(0, 2.7, -7.4), 90.0)
	act(star, 3.35, &"rabaa_command_round")
	act(victim, 3.35, &"v_scared", 1.6)
	shot(3.35, Vector3(0.6, 0.5, 6.0), Vector3(0, 2.2, -2.0), Vector3(0.0, 0.7, 5.2), Vector3(0, 2.7, -3.0), 56.0)


func _nowhere_to_run() -> void:
	# To the right ...
	put(victim, 4.4, Vector3(-0.8, 0, 0), 0.0)
	act(victim, 4.4, &"run")
	at(victim, 4.85, Vector3(1.7, 0, 0), 0.0)
	shot(4.4, Vector3(-0.4, 1.3, 5.4), Vector3(0.6, 1.2, 0), Vector3(0.6, 1.2, 5.0), Vector3(1.3, 1.1, 0), 58.0)
	breathe(4.62, 3, 0.75)
	breathe(4.66, 4, 0.7)
	sound(4.6, "dragon_breath", Vector3(4, 1, 0))
	spawn(4.78, FIRE, Vector3(2.7, 0.5, 0), 1.7, 0.0, 0.8)
	act(victim, 4.88, &"hitstun", 1.2)
	hurt(4.88, 0.1, 1.2)
	at(victim, 4.88, Vector3(1.75, 0, 0), 0.0)
	at(victim, 5.2, Vector3(0.9, 0, 0), 0.0)
	# ... and to the left.
	put(victim, 5.3, Vector3(0.9, 0, 0), 180.0)
	act(victim, 5.3, &"run")
	at(victim, 5.75, Vector3(-1.7, 0, 0), 180.0)
	shot(5.3, Vector3(0.4, 1.3, 5.4), Vector3(-0.6, 1.2, 0), Vector3(-0.6, 1.2, 5.0), Vector3(-1.3, 1.1, 0), 58.0)
	breathe(5.52, 1, 0.75)
	breathe(5.56, 0, 0.7)
	sound(5.5, "dragon_breath", Vector3(-4, 1, 0))
	spawn(5.68, FIRE, Vector3(-2.7, 0.5, 0), 1.7, 0.0, 0.8)
	act(victim, 5.78, &"hitstun", 1.2)
	hurt(5.78, 0.1, 1.2)
	at(victim, 5.78, Vector3(-1.75, 0, 0), 180.0)
	at(victim, 6.15, Vector3(-0.8, 0, 0), 180.0)


func _burnt() -> void:
	put(victim, ALL, Vector3.ZERO, 110.0)
	act(victim, ALL, &"v_cower")
	shot(ALL, Vector3(0.2, 9.6, 5.6), Vector3(0, 0.4, -0.3), Vector3(-0.8, 8.0, 5.0), Vector3(0, 0.5, -0.2), 50.0)
	for i: int in dragons.size():
		breathe(ALL + 0.25 + 0.09 * i, i, END - ALL - 0.35)
	sound(ALL + 0.25, "dragon_breath_long", Vector3(0, 1, 0))
	spawn(ALL + 0.3, FIRE, Vector3(0, 0.6, 0), 1.5, 0.0, END - ALL - 0.2)
	for i: int in 6:
		hurt(ALL + 0.4 + 0.22 * i, 0.055, 0.8, Vector3(0.15 * (i % 3 - 1), 0.7, 0.2))
		cue(ALL + 0.4 + 0.22 * i, func() -> void: _heat = 1.0)
	# Rabaa closes the hands, and that is that.
	put(star, 7.45, Vector3(0, 2.6, -3.6), 90.0)
	act(star, 7.45, &"rabaa_crush")
	shot(7.45, Vector3(0.0, 1.6, 3.8), Vector3(0, 2.6, -3.0), Vector3(0.0, 1.8, 3.0), Vector3(0, 2.9, -3.2), 48.0)
	shot(END - 0.2, Vector3(0.5, 1.4, 5.8), Vector3(0, 1.5, 0), Vector3(0.3, 1.5, 5.3), Vector3(0.1, 1.2, 0), 60.0)
	hurt(END, 0.47, 5.5, Vector3(0, 0.9, 0.3))
	spawn(END, RUNE, Vector3(0, 0, 0), 1.4, 0.0, 0.8)
	for i: int in 4:
		var way: float = TAU * i / 4.0 + 0.5
		spawn(END + 0.06 + 0.07 * i, BLAST, Vector3(cos(way) * 1.3, 0.7, sin(way) * 1.1), 0.8)
	cue(END, func() -> void: _heat = 2.0)
	sound(END, "dragon_blast")
	shake(END, 55.0)
	flash(END, Color(1, 0.85, 0.6), 0.35)
	act(victim, END, &"v_flail", 0.8)
	put(victim, END, Vector3(0, 0.1, 0.2), 90.0)
	at(victim, END + 0.3, Vector3(0.4, 1.5, 0.3), 90.0, -120.0)
	at(victim, END + 0.75, Vector3(0.9, -0.78, 0.6), 90.0, -270.0)
	at(victim, length, Vector3(0.95, -0.78, 0.62), 90.0, -270.0)
	act(victim, END + 0.75, &"v_limp", 0.3)

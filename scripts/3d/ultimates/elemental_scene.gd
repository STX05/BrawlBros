extends UltimateScene
## Cataclysm: earth, water, wind and fire take turns, and then come together.

const ROCK: PackedScene = preload("res://scenes/3d/effects/rock_pillar.tscn")
const GEYSER: PackedScene = preload("res://scenes/3d/effects/geyser.tscn")
const WAVE: PackedScene = preload("res://scenes/3d/effects/wave.tscn")
const TORNADO: PackedScene = preload("res://scenes/3d/effects/tornado.tscn")
const METEOR: PackedScene = preload("res://scenes/3d/effects/fireball.tscn")
const BLAST: PackedScene = preload("res://scenes/3d/effects/blast.tscn")
const ORB: PackedScene = preload("res://scenes/3d/effects/elemental_orb.tscn")
const SHOCK: PackedScene = preload("res://scenes/3d/effects/shockwave.tscn")
## When each element begins, and the colour of its sky.
const EARTH: float = 1.15
const WATER: float = 2.35
const WIND: float = 3.55
const FIRE: float = 4.75
const ALL: float = 6.0
const LANDS: float = 7.15
const SKIES: Array[Color] = [Color(0.2, 0.11, 0.06), Color(0.02, 0.1, 0.26), Color(0.06, 0.24, 0.2), Color(0.3, 0.05, 0.02), Color(0.13, 0.08, 0.24)]
const AIRS: Array[Color] = [Color(1, 0.8, 0.6), Color(0.55, 0.8, 1), Color(0.7, 1, 0.9), Color(1, 0.6, 0.42), Color(0.95, 0.9, 1)]

@export var ground: Node3D

var _orb: Node3D


func _compose() -> void:
	length = 8.7
	title()
	go_away(EARTH)
	_earth()
	_water()
	_wind()
	_fire()
	_together()


func _act(delta: float) -> void:
	var now: int = 0
	for begin_at: float in [WATER, WIND, FIRE, ALL]:
		now += int(time >= begin_at)
	var weight: float = 1.0 - exp(-9.0 * delta)
	environment.background_color = environment.background_color.lerp(SKIES[now], weight)
	environment.fog_light_color = environment.background_color
	environment.ambient_light_color = environment.ambient_light_color.lerp(AIRS[now], weight)
	ground.rotation.y += delta * 0.25
	if is_instance_valid(_orb):
		_sizes[_orb] = Vector3.ONE * (1.0 + 1.3 * clampf((time - ALL) / 0.8, 0.0, 1.0))


func _earth() -> void:
	put(star, EARTH, Vector3(-2.5, 1.5, -3.4), 70.0)
	act(star, EARTH, &"element_command_round")
	put(victim, EARTH, Vector3.ZERO, 120.0)
	act(victim, EARTH, &"v_scared", 1.4)
	shot(EARTH, Vector3(-1.8, 0.8, 6.8), Vector3(0, 1.5, 0), Vector3(-1.0, 0.7, 5.8), Vector3(0, 1.5, 0), 48.0)
	var places: Array[Vector3] = [Vector3(-1.0, 0, 0.2), Vector3(1.0, 0, 0.1), Vector3(0.1, 0, -0.9), Vector3(0, 0, 0.0)]
	for i: int in 4:
		var moment: float = EARTH + 0.3 + 0.13 * i
		spawn(moment, ROCK, places[i], 0.9 if i < 3 else 1.0, 90.0 * i, WATER - moment)
		sound(moment, "rock_wall_shot" if i % 2 == 0 else "stone_fist_hit", places[i])
		shake(moment, 14.0)
	hurt(EARTH + 0.69, 0.11, 1.6, Vector3(0, 1.0, 0.4))
	act(victim, EARTH + 0.69, &"v_flail")
	at(victim, EARTH + 0.69, Vector3.ZERO, 120.0)
	at(victim, EARTH + 0.95, Vector3(0.2, 1.8, 0.1), 120.0, -40.0)
	at(victim, WATER, Vector3(0.3, 1.5, 0.1), 120.0, -110.0)


func _water() -> void:
	put(victim, WATER, Vector3(0.6, 0.4, 0), 180.0, -30.0)
	shot(WATER, Vector3(1.2, 1.1, 6.8), Vector3(-0.6, 1.2, 0), Vector3(1.6, 1.3, 6.2), Vector3(0.5, 1.4, 0), 48.0)
	cue(WATER, func() -> void:
		var wave: Node3D = add(WAVE, Vector3(-6.5, 0.9, 0), 1.5, 0.0, 1.15)
		put(wave, WATER, Vector3(-6.5, 0.9, 0))
		at(wave, WATER + 1.1, Vector3(7.5, 0.9, 0)))
	sound(WATER, "tidal_wave_shot", Vector3(-4, 0, 0))
	hurt(WATER + 0.5, 0.11, 1.4, Vector3(0.4, 1.0, 0.4))
	sound(WATER + 0.5, "tidal_wave_hit")
	act(victim, WATER + 0.5, &"v_flail", 1.3)
	at(victim, WATER + 0.5, Vector3(0.6, 0.4, 0), 180.0, -40.0)
	spawn(WATER + 0.52, GEYSER, Vector3(1.0, 1.0, 0), 1.5, 0.0, 0.65)
	sound(WATER + 0.55, "geyser_shot")
	at(victim, WATER + 0.85, Vector3(1.0, 2.1, 0), 180.0, -130.0)
	at(victim, WIND, Vector3(1.0, 1.9, 0), 180.0, -200.0)


func _wind() -> void:
	put(victim, WIND, Vector3(0.5, 1.1, 0), 180.0, -100.0)
	for i: int in 9:
		var share: float = i / 8.0
		at(victim, WIND + 1.15 * share, Vector3(cos(share * TAU * 3.0) * 0.55, 1.1 + 0.9 * share, sin(share * TAU * 3.0) * 0.45), 180.0, -100.0 - 40.0 * share, 1080.0 * share)
	act(victim, WIND, &"v_flail", 1.6)
	spawn(WIND, TORNADO, Vector3.ZERO, 1.9, 0.0, 1.2)
	shot(WIND, Vector3(-1.8, 0.5, 6.4), Vector3(0, 1.8, 0), Vector3(0.6, 0.6, 6.4), Vector3(0, 2.0, 0), 50.0, -6.0)
	sound(WIND, "cyclone_shot")
	sound(WIND + 0.4, "gale_kick_hit")
	for i: int in 3:
		hurt(WIND + 0.3 + 0.32 * i, 0.04, 0.8)


func _fire() -> void:
	put(victim, FIRE, Vector3(0.1, 1.6, 0), 180.0, -90.0)
	at(victim, FIRE + 0.35, Vector3(0.1, -0.74, 0), 180.0, -90.0)
	at(victim, ALL, Vector3(0.1, -0.76, 0), 180.0, -90.0)
	act(victim, FIRE + 0.35, &"v_limp", 1.4)
	shot(FIRE, Vector3(1.6, 2.6, 7.8), Vector3(0, 1.4, 0), Vector3(0.8, 2.2, 7.0), Vector3(0, 1.0, 0), 48.0)
	var spots: Array[Vector3] = [Vector3(-1.7, 0.2, -0.6), Vector3(1.6, 0.2, 0.7), Vector3(0.1, 0.2, 0), Vector3(-0.9, 0.2, 0.9), Vector3(0.4, 0.2, -0.2)]
	for i: int in spots.size():
		var lands: float = FIRE + 0.4 + 0.15 * i
		cue(lands - 0.34, func() -> void:
			var stone: Node3D = add(METEOR, spots[i] + Vector3(-3.0, 7.0, -1.0), 2.2, 0.0, 0.36)
			put(stone, lands - 0.34, spots[i] + Vector3(-3.0, 7.0, -1.0), 0.0, -67.0)
			at(stone, lands, spots[i], 0.0, -67.0))
		spawn(lands, BLAST, spots[i], 0.75)
		sound(lands, "fireball_hit", spots[i])
		shake(lands, 22.0)
		hurt(lands, 0.035, 0.8, Vector3(0.1, 0.25, 0.4))


func _together() -> void:
	put(victim, ALL, Vector3(1.4, 0.2, 0), 180.0, -40.0)
	at(victim, ALL + 0.6, Vector3(1.7, 1.0, 0), 180.0, -20.0)
	at(victim, LANDS, Vector3(1.8, 1.05, 0), 180.0, -12.0)
	act(victim, ALL, &"v_struggle", 0.6)
	put(star, ALL, Vector3(-3.2, 0.7, 0), 0.0)
	act(star, ALL, &"element_unite")
	shot(ALL, Vector3(-1.4, 1.2, 7.6), Vector3(-0.8, 1.6, 0), Vector3(-0.6, 1.2, 7.0), Vector3(-0.4, 1.7, 0), 48.0)
	cue(ALL, func() -> void:
		var orb: Node3D = add(ORB, Vector3(-3.2, 3.6, 0), 1.0, 0.0, LANDS - ALL)
		put(orb, ALL, Vector3(-3.2, 3.5, 0))
		at(orb, ALL + 0.72, Vector3(-3.1, 3.7, 0))
		at(orb, LANDS, Vector3(1.6, 1.9, 0))
		_orb = orb)
	sound(ALL + 0.05, "four_element_orb")
	sound(ALL + 0.7, "four_element_orb_shot")
	hurt(LANDS, 0.485, 5.5, Vector3(1.8, 1.8, 0.2))
	sound(LANDS, "cataclysm", Vector3(1.8, 1, 0))
	flash(LANDS, Color.WHITE, 0.4)
	shake(LANDS, 60.0)
	spawn(LANDS, SHOCK, Vector3(1.8, 0.05, 0), 2.0, 0.0, 0.7)
	for i: int in 5:
		var way: float = TAU * i / 5.0
		spawn(LANDS + 0.05 * i, [BLAST, GEYSER, ROCK, BLAST, TORNADO][i], Vector3(1.8 + cos(way) * 1.6, [0.8, 1.0, 0.0, 0.8, 0.0][i], sin(way) * 1.3 - 0.5), 1.0, 0.0, 0.8)
	shot(LANDS - 0.12, Vector3(0.6, 1.4, 8.4), Vector3(1.4, 1.6, 0), Vector3(0.8, 1.3, 7.6), Vector3(1.7, 1.1, 0), 48.0)
	act(victim, LANDS, &"v_flail", 1.2)
	at(victim, LANDS + 0.35, Vector3(2.6, 2.3, 0.2), 180.0, -180.0)
	at(victim, LANDS + 0.8, Vector3(3.3, -0.78, 0.3), 180.0, -450.0)
	at(victim, length, Vector3(3.5, -0.78, 0.3), 180.0, -450.0)
	act(victim, LANDS + 0.8, &"v_limp", 0.3)
	sound(LANDS + 0.8, "undertow_flip_hit", Vector3(3.3, 0, 0))


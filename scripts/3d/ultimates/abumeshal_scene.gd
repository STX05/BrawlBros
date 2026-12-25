extends UltimateScene
## Nether Portal: a throw through the portal, a long fall, and a bath in lava.

const SPLASH: PackedScene = preload("res://scenes/3d/effects/lava_splash.tscn")
const PUFF: PackedScene = preload("res://scenes/3d/effects/ender_puff.tscn")
const FIRE: PackedScene = preload("res://scenes/3d/effects/body_fire.tscn")
const SMOKE: PackedScene = preload("res://scenes/3d/effects/smoke_aura.tscn")
## Where the portal stands on the stage, and in the nether.
const GATE: Vector3 = Vector3(3.1, 0, -0.9)
const CLIFF: Vector3 = Vector3(-3.6, 11, -1)
const PURPLE: Color = Color(0.72, 0.4, 1.0)

@export var swirl: MeshInstance3D

var _opens_at: float = 0.0


func _compose() -> void:
	length = 9.2
	title()
	props.get_child(0).position = GATE
	(props.get_child(0) as Node3D).rotation.y = deg_to_rad(-128.0)
	props.get_child(0).visible = false
	show_at(1.13, props.get_child(0))
	_throw(1.15)
	_fall(3.2)
	_burn(5.45)
	_come_back(7.75)


func _act(_delta: float) -> void:
	(swirl.material_override as ShaderMaterial).set_shader_parameter(&"open", clampf((time - _opens_at) / 0.3, 0.0, 1.0))
	swirl.visible = time > _opens_at


func _throw(from: float) -> void:
	_opens_at = from + 0.3
	put(star, from, Vector3.ZERO, 10.0)
	act(star, from, &"abu_hold")
	act(victim, from, &"v_struggle")
	at(star, from + 0.85, Vector3.ZERO, 10.0)
	at(star, from + 1.2, Vector3.ZERO, 10.0, 0.0, 170.0)
	at(star, from + 1.55, Vector3.ZERO, 10.0, 0.0, 350.0)
	at(star, from + 2.0, Vector3.ZERO, 10.0, 0.0, 345.0)
	tie(victim, from, from + 1.5, &"UpperChest", Vector3(0.66, -0.12, 0), Vector3(180, 0, 0), Vector3(0.82, -0.1, 0), Vector3(180, -30, 0))
	act(star, from + 1.45, &"abu_throw")
	shot(from, Vector3(-1.4, 0.9, 6.4), Vector3(1.5, 1.35, 0), Vector3(-0.6, 1.0, 5.9), Vector3(1.5, 1.3, 0), 36.0)
	sound(from + 0.28, "portal_open", GATE)
	flash(from + 0.3, Color(PURPLE, 0.45), 0.25)
	put(victim, from + 1.5, Vector3(0.95, 0.25, -0.1), 180.0, -30.0)
	at(victim, from + 1.62, Vector3(1.9, 0.75, -0.45), 180.0, -110.0)
	at(victim, from + 1.78, GATE + Vector3(-0.1, 0.55, 0.1), 180.0, -190.0)
	act(victim, from + 1.5, &"v_flail", 1.4)
	sound(from + 1.45, "nether_throw")
	sound(from + 1.78, "portal_in", GATE)
	cue(from + 1.78, func() -> void: victim.model.visible = false)
	spawn(from + 1.76, PUFF, GATE + Vector3(0, 1.4, 0), 1.2)
	hurt(from + 1.78, 0.1, 0.4, GATE + Vector3(-0.1, 1.5, 0.2))
	flash(from + 1.9, PURPLE, 0.35)


func _fall(from: float) -> void:
	go_away(from)
	cue(from + 0.35, func() -> void: victim.model.visible = true)
	put(star, from, Vector3(0, 0, -60))
	put(victim, from, CLIFF + Vector3(0.1, 0.5, 0), 0.0, -60.0)
	at(victim, from + 0.35, CLIFF + Vector3(0.1, 0.5, 0), 0.0, -60.0)
	at(victim, from + 0.7, CLIFF + Vector3(2.0, 1.0, 0.1), 0.0, 40.0)
	at(victim, from + 1.1, Vector3(-0.3, 10.2, -0.6), 0.0, 95.0)
	put(victim, from + 1.12, Vector3(0, 10.0, -0.5), 0.0, 90.0)
	at(victim, from + 1.75, Vector3(0.5, 5.4, -0.3), 0.0, 80.0, 60.0)
	at(victim, from + 2.25, Vector3(1.0, -0.5, 0), 0.0, 100.0, 90.0)
	act(victim, from + 0.35, &"v_flail", 1.5)
	shot(from, Vector3(4.6, 10.6, 8.0), Vector3(-1.5, 11.4, -1.5), Vector3(3.6, 11.0, 7.0), Vector3(-1.4, 11.3, -1.5), 44.0)
	spawn(from + 0.33, PUFF, CLIFF + Vector3(0.2, 1.4, 0), 1.4)
	sound(from + 0.35, "portal_in", CLIFF)
	sound(from + 0.4, "nether_fling", CLIFF)
	follow(from + 1.12, victim, Vector3(-0.9, 5.4, 1.6), Vector3(0.1, 0.2, 0), Vector3(-0.6, 4.4, 1.9), Vector3(0.1, 0, 0), 48.0)
	sound(from + 1.0, "lava_fall", Vector3(0, 6, 0))


func _burn(from: float) -> void:
	shot(from - 0.12, Vector3(2.8, 1.0, 6.4), Vector3(0.9, 1.2, 0), Vector3(1.9, 0.9, 4.2), Vector3(0.98, 0.45, 0), 38.0)
	hurt(from, 0.34, 1.6, Vector3(1.0, 0.4, 0.4))
	spawn(from, SPLASH, Vector3(1.0, -0.1, 0), 1.0)
	spawn(from + 0.05, SPLASH, Vector3(1.2, -0.1, 0.3), 0.7)
	sound(from, "lava_splash", Vector3(1, 0, 0))
	sound(from + 0.3, "lava_boil", Vector3(1, 0, 0))
	shake(from, 40.0)
	flash(from, Color(1, 0.6, 0.2), 0.25)
	put(victim, from + 0.02, Vector3(1.0, -2.4, 0), 70.0)
	act(victim, from + 0.02, &"v_sink", 1.3)
	at(victim, from + 0.45, Vector3(1.0, -0.72, 0), 70.0)
	for i: int in 4:
		var when: float = from + 0.62 + 0.36 * i
		at(victim, when, Vector3(1.0, -0.8 - 0.22 * i, 0), 70.0 + 14.0 * (i % 2), 5.0 * (1 - 2 * (i % 2)))
		hurt(when, 0.06, 0.5, Vector3(1.0, 0.8 - 0.1 * i, 0.25))
		sound(when, "lava_burn_2" if i % 2 else "lava_burn", Vector3(1, 0, 0))
		flash(when, Color(1, 0.12, 0.05, 0.3), 0.2)
	at(victim, from + 2.25, Vector3(1.0, -2.05, 0), 80.0)
	cue(from + 0.3, func() -> void:
		var fire: Node3D = add(FIRE, Vector3(1.0, 0.3, -0.45), 0.8, 0.0, 1.9)
		at(fire, from + 0.3, Vector3(1.0, 0.3, -0.45))
		at(fire, from + 1.8, Vector3(1.0, -0.3, -0.45)))
	flash(from + 2.2, PURPLE, 0.3)


func _come_back(from: float) -> void:
	go_away(from, false)
	put(star, from, Vector3(0.9, 0, 0.3), 20.0)
	act(star, from, &"abu_dust")
	victim_waits(from, from + 0.4)
	put(victim, from + 0.4, GATE + Vector3(-0.1, 0.35, 0.1), 180.0, 60.0)
	at(victim, from + 0.6, Vector3(2.5, 0.55, 0.2), 180.0, 20.0)
	at(victim, from + 0.85, Vector3(2.15, -0.79, 0.9), 180.0, -90.0)
	at(victim, from + 1.5, Vector3(2.0, -0.79, 0.95), 180.0, -90.0)
	act(victim, from + 0.4, &"v_limp", 0.4)
	shot(from, Vector3(0.2, 1.0, 6.6), Vector3(1.9, 1.1, 0), Vector3(0.6, 0.8, 5.9), Vector3(1.9, 0.95, 0), 36.0)
	sound(from + 0.38, "portal_out", GATE)
	spawn(from + 0.38, PUFF, GATE + Vector3(0, 1.4, 0), 1.2)
	hurt(from + 0.85, 0.32, 1.2, Vector3(2.15, 0.2, 0.9))
	sound(from + 0.85, "gravity_boots_hit")
	shake(from + 0.85, 14.0)
	spawn(from + 0.45, SMOKE, Vector3(2.2, 0.3, 0.9), 1.6, 0.0, 1.2)


func victim_waits(from: float, until: float) -> void:
	cue(from, func() -> void: victim.model.visible = false)
	cue(until, func() -> void: victim.model.visible = true)
	put(victim, from, GATE)

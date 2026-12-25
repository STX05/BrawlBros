extends UltimateScene
## Kernel Panic: the fight goes on inside a terminal, where penguins come from
## both sides, and at last a giant one from above.

const PENGUIN: PackedScene = preload("res://scenes/3d/effects/penguin.tscn")
const BIG: PackedScene = preload("res://scenes/3d/effects/big_penguin.tscn")
const BOUNCE: PackedScene = preload("res://scenes/3d/terminal/penguin_bounce.tscn")
const SHOCK: PackedScene = preload("res://scenes/3d/effects/shockwave.tscn")
## The middle of a sliding penguin is this far above the floor.
const LOW: float = 0.39
const FIRST: float = 3.15
const SLIDE: float = 0.62
## When each penguin arrives after the first, from which side, and its angle.
const WAVE: Array[Vector3] = [Vector3(0, -1, 0), Vector3(0.36, 1, 14), Vector3(0.68, -1, -12), Vector3(0.96, 1, -20), Vector3(1.2, -1, 18),
	Vector3(1.42, 1, 6), Vector3(1.62, -1, -26), Vector3(1.8, 1, 24)]
const LANDS: float = 6.35
## Seconds, and how many rows of the text can be read then.
const TYPED: Array[Vector2] = [Vector2(1.15, 0), Vector2(2.5, 9), Vector2(5.3, 12), Vector2(6.3, 13), Vector2(6.8, 16), Vector2(20, 16)]

@export var terminal: TerminalWorld


func _ready() -> void:
	super()
	environment = terminal.environment


## Prepared behind the curtain it does no damage, and leaves nothing behind.
func end() -> void:
	super()
	if _damage <= 0.0:
		terminal.calm()


func _act(_delta: float) -> void:
	for i: int in TYPED.size() - 1:
		if time >= TYPED[i].x:
			terminal.rows = lerpf(TYPED[i].y, TYPED[i + 1].y, clampf((time - TYPED[i].x) / (TYPED[i + 1].x - TYPED[i].x), 0.0, 1.0))


func _compose() -> void:
	length = 8.6
	title(1.15, 1.0, 1.5)
	terminal.rows = 0.0
	go_away(1.15)
	cue(1.15, terminal.tear)
	sound(1.12, "panic_glitch")
	# He types, the other one does not know where they are.
	put(star, 1.15, Vector3(-3.4, 0, 0.5), 25.0)
	act(star, 1.15, &"belal_type_round")
	put(victim, 1.15, Vector3(0.6, 0, 0), 150.0)
	act(victim, 1.15, &"v_scared")
	shot(1.15, Vector3(-5.6, 1.7, 3.4), Vector3(-0.8, 1.5, -0.6), Vector3(-5.2, 1.6, 3.0), Vector3(-0.6, 1.5, -0.6), 44.0)
	sound(1.25, "panic_type")
	act(star, 2.0, &"belal_enter")
	shot(2.15, Vector3(-1.9, 1.35, 2.5), Vector3(-3.4, 1.3, 0.4), Vector3(-2.1, 1.35, 2.2), Vector3(-3.4, 1.3, 0.4), 34.0)
	sound(2.6, "panic_enter")
	shake(2.62, 10.0)
	put(star, 2.95, Vector3(-6.5, 0, -3.0), 20.0)
	shot(2.95, Vector3(0.4, 1.0, 7.4), Vector3(0.6, 0.95, 0), Vector3(0.7, 1.1, 5.7), Vector3(0.6, 0.9, 0), 42.0)
	for i: int in WAVE.size():
		_penguin(FIRST + WAVE[i].x, WAVE[i].y, WAVE[i].z, i)
	_giant()


## Slides in from one side and bounces off. `lands` is when it hits.
func _penguin(lands: float, side: float, angle: float, i: int) -> void:
	var goal: Vector3 = Vector3(0.6 + 0.35 * side, LOW, 0.1)
	var from: Vector3 = goal + Vector3(side, 0, 0).rotated(Vector3.UP, deg_to_rad(angle)) * 7.0
	var turn: float = -angle + (180.0 if side > 0.0 else 0.0)
	cue(lands - SLIDE, func() -> void:
		var bird: Node3D = add(PENGUIN, from, 1.0, turn)
		put(bird, lands - SLIDE, from, turn)
		at(bird, lands, goal, turn)
		cue_now(lands, func() -> void:
			drop(bird)
			add(BOUNCE, goal + Vector3(0, 0.3, 0), 1.0, turn, 1.0)))
	hurt(lands, 0.055, 1.0, Vector3(0.6 + 0.2 * side, 0.75 + 0.12 * (i % 3), 0.3))
	sound(lands - SLIDE * 0.8, "panic_slide", from)
	sound(lands, "panic_bump", goal)
	act(victim, lands, &"hitstun", 1.5)
	at(victim, lands, Vector3(0.6, 0, 0), 90.0 - 70.0 * side)
	at(victim, lands + 0.12, Vector3(0.6 - 0.22 * side, 0, 0), 90.0 - 70.0 * side)
	put(victim, lands + 0.2, Vector3(0.6 - 0.12 * side, 0, 0), 90.0 - 70.0 * side)


func _giant() -> void:
	act(victim, 5.25, &"v_dazed")
	put(victim, 5.25, Vector3(0.6, 0, 0), 120.0)
	# Something large throws its shadow.
	follow(5.3, victim, Vector3(1.3, 0.3, 3.0), Vector3(-0.1, 1.7, 0), Vector3(1.2, 0.25, 3.0), Vector3(-0.1, 2.3, 0), 62.0)
	sound(5.3, "panic_fall", Vector3(0.6, 5, 0))
	cue(5.35, func() -> void:
		var bird: Node3D = add(BIG, Vector3(0.5, 12.0, 0), 1.7)
		put(bird, 5.35, Vector3(0.5, 9.0, -0.6), 20.0)
		at(bird, 5.9, Vector3(0.5, 4.6, -0.6), 20.0)
		put(bird, 5.92, Vector3(0.5, 7.0, 0), 20.0)
		at(bird, LANDS, Vector3(0.5, 1.2, 0), 20.0)
		put(bird, LANDS + 0.02, Vector3(0.5, 0.9, 0), 20.0)
		at(bird, LANDS + 0.14, Vector3(0.5, 1.45, 0), 20.0)
		at(bird, LANDS + 0.3, Vector3(0.5, 1.12, 0), 20.0))
	shot(5.95, Vector3(-3.4, 1.0, 8.6), Vector3(0.4, 2.3, 0), Vector3(-3.0, 1.2, 7.6), Vector3(0.5, 1.5, 0), 42.0)
	act(victim, LANDS, &"v_flail", 0.6)
	put(victim, LANDS, Vector3(0.2, -0.78, 0.95), 180.0, -90.0, 38.0)
	hurt(LANDS, 0.56, 4.5, Vector3(0.6, 0.4, 0.8))
	spawn(LANDS, SHOCK, Vector3(0.5, 0.05, 0), 1.8, 0.0, 0.7)
	sound(LANDS, "panic_crash", Vector3(0.6, 0, 0))
	shake(LANDS, 50.0)
	flash(LANDS, Color(0.6, 1, 0.8), 0.2)
	for i: int in 6:
		var way: float = TAU * i / 6.0
		spawn(LANDS + 0.03 * i, BOUNCE, Vector3(0.5 + cos(way) * 2.0, 0.6, sin(way) * 1.8), 1.0, rad_to_deg(way), 1.0)
	put(star, 7.0, Vector3(-2.6, 0, 1.0), 40.0)
	act(star, 7.0, &"victory", 0.8)
	shot(7.0, Vector3(-4.6, 1.2, 4.6), Vector3(-1.1, 1.35, 0.2), Vector3(-4.4, 1.25, 4.2), Vector3(-1.2, 1.4, 0.2), 44.0)
	cue(8.45, terminal.tear)
	sound(8.42, "panic_glitch")

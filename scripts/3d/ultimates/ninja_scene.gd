extends UltimateScene
## Thousand Cuts: under a red moon the ninja cuts from everywhere at once. The
## wounds only open when the sword is back in its sheath.

const SLASH: PackedScene = preload("res://scenes/3d/effects/slash_line.tscn")
const PETALS: PackedScene = preload("res://scenes/3d/effects/petal_burst.tscn")
const FIRST: float = 2.1
const EVERY: float = 0.19
const CUTS: int = 11
const CLICK: float = 5.95
const HERE: Vector3 = Vector3(0.7, 0, 0)
## Angle of each cut on the screen, and where the ninja stands for it.
const LINES: Array[float] = [6.0, -38.0, 44.0, 82.0, -12.0, 28.0, -62.0, 14.0, -28.0, 58.0, -4.0]


func _compose() -> void:
	length = 7.9
	title()
	go_away(1.15)
	put(star, 1.15, Vector3(-2.7, 0, 0))
	act(star, 1.15, &"ninja_wait")
	put(victim, 1.15, HERE, 180.0)
	act(victim, 1.15, &"v_dazed", 0.8)
	shot(1.15, Vector3(-1.0, 0.7, 8.4), Vector3(-1.0, 1.9, 0), Vector3(-1.0, 0.7, 7.2), Vector3(-0.9, 1.8, 0), 40.0)
	sound(1.2, "night_wind")
	for i: int in CUTS:
		_cut(FIRST + EVERY * i, i)
	_silence()
	_open()


func _cut(moment: float, i: int) -> void:
	var from_left: bool = i % 2 == 0
	var side: float = 1.0 if from_left else -1.0
	var depth: float = [0.35, -0.5, 0.6, -0.3][i % 4]
	put(star, moment - 0.05, HERE + Vector3(-1.9 * side, 0, depth), 0.0 if from_left else 180.0)
	at(star, moment + 0.12, HERE + Vector3(1.5 * side, 0, depth), 0.0 if from_left else 180.0)
	act(star, moment - 0.05, &"ninja_cut", 1.5)
	cue(moment - 0.05, func() -> void: star.model.visible = true)
	cue(moment + 0.12, func() -> void: star.model.visible = false)
	slash(moment, HERE + Vector3(0, 1.05 + 0.12 * (i % 3 - 1), 0.3), LINES[i], 1.0)
	hurt(moment, 0.03, 0.5, HERE + Vector3(0.1 * side, 1.0 + 0.15 * (i % 3 - 1), 0.3))
	sound(moment - 0.03, "cut_%d" % (i % 3 + 1), HERE)
	act(victim, moment, &"hitstun", 1.6)
	put(victim, moment, HERE + Vector3(0.05 * side, 0, 0), 180.0 if from_left else 0.0)
	if i % 3 == 0:
		var eyes: Array[Vector3] = [Vector3(0.7, 1.1, 5.2), Vector3(-1.9, 0.5, 4.2), Vector3(3.0, 1.9, 4.0), Vector3(0.9, 0.35, 4.4)]
		shot(moment - 0.05, eyes[i / 3], HERE + Vector3(0, 1.05, 0), eyes[i / 3] * 0.94, HERE + Vector3(0, 1.05, 0), 38.0, [0.0, -8.0, 7.0, -4.0][i / 3])


func slash(moment: float, place: Vector3, tilt: float, size: float) -> void:
	cue(moment, func() -> void:
		var line: Node3D = add(SLASH, place, size)
		line.rotation = Vector3(0, deg_to_rad(tilt * 0.4), deg_to_rad(tilt)))


## Nothing seems to have happened.
func _silence() -> void:
	var from: float = FIRST + EVERY * CUTS + 0.1
	cue(from, func() -> void: star.model.visible = true)
	put(star, from, Vector3(3.3, 0, 0.7), 8.0)
	act(star, from, &"ninja_sheathe")
	put(victim, from, HERE, 180.0)
	act(victim, from, &"v_dazed", 0.12)
	shot(from, Vector3(5.6, 0.85, 3.6), Vector3(2.2, 1.05, 0), Vector3(5.2, 0.95, 3.2), Vector3(2.3, 1.05, 0), 40.0)
	sound(from + 0.3, "sheathe", Vector3(3.3, 1, 0.7))
	sound(CLICK - 0.02, "sheathe_click", Vector3(3.3, 1, 0.7))


func _open() -> void:
	shot(CLICK + 0.06, Vector3(0.7, 0.9, 5.4), HERE + Vector3(0, 1.1, 0), Vector3(0.7, 0.8, 6.2), HERE + Vector3(0, 1.0, 0), 40.0)
	put(star, CLICK + 0.06, Vector3(2.6, 0, -1.6), 20.0)
	for i: int in 14:
		slash(CLICK + 0.1 + 0.022 * i, HERE + Vector3(0.1 * (i % 3 - 1), 0.75 + 0.05 * i, 0.3), -80.0 + 47.0 * i, 1.25)
	slow(CLICK + 0.1, 0.55)
	slow(CLICK + 0.36, 1.0)
	hurt(CLICK + 0.3, 0.67, 3.0, HERE + Vector3(0, 1.0, 0.3))
	spawn(CLICK + 0.3, PETALS, HERE + Vector3(0, 1.0, 0.1), 1.0)
	sound(CLICK + 0.1, "thousand_cuts", HERE)
	flash(CLICK + 0.3, Color(1, 0.2, 0.2), 0.3)
	shake(CLICK + 0.3, 45.0)
	act(victim, CLICK + 0.3, &"v_flail", 0.8)
	put(victim, CLICK + 0.3, HERE, 180.0)
	at(victim, CLICK + 0.55, HERE + Vector3(0.25, 0.75, 0), 180.0, -50.0)
	at(victim, CLICK + 0.95, HERE + Vector3(0.75, -0.78, 0), 180.0, -90.0)
	at(victim, length, HERE + Vector3(0.8, -0.78, 0), 180.0, -90.0)
	act(victim, CLICK + 0.95, &"v_limp", 0.3)
	sound(CLICK + 0.95, "shadow_drop_hit", HERE)
	shake(CLICK + 0.95, 12.0)

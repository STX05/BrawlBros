class_name Match3D
extends Node3D
## Runs a best-of-3: spawns the fighters, keeps score and time, shows menus and
## results, and runs the scenes of ultimates. Distances are in 2D pixels.

const M: float = WorldScale.M
const START_X: float = 260.0
const ROUND_TIME: float = 99.0
const BODY_WIDTH: float = 84.0
const MAX_GAP: float = 1260.0
const MIRROR_TINT: Color = Color(0.68, 0.82, 1.0)
## Seconds without a hit before training restores health and meter.
const TRAINING_REST: float = 0.8
## From the moment an ultimate lands to its scene, and the flash that hides the cut.
const CUT_IN: float = 0.2
const CUT_FLASH: float = 0.07
## How far apart both are when the fight goes on.
const AFTER_GAP: float = 1.7

@export var fighter_scene: PackedScene
@export var projectile_scene: PackedScene
@export var hit_effect: PackedScene
@export var block_effect: PackedScene
@export var blast_effect: PackedScene
@export var burst_effect: PackedScene
@export var fighter_root: Node3D
@export var effect_root: Node3D
@export var camera: FightCamera3D
@export var hud: Hud3D
@export var sounds: FightSounds
@export var pause_menu: OverlayMenu
@export var result_screen: OverlayMenu
@export var move_list: MoveList

var fighters: Array[Fighter3D] = []
var axis: FightAxis = FightAxis.new()
var wins: Array[int] = [0, 0]
var round_number: int = 1
var time_left: float = ROUND_TIME
var fighting: bool = false
var finished: bool = false
## The curtain stays closed until then.
var is_prepared: bool = false

var _rest: float = 0.0
## Whose ultimate has landed, the time left until its scene, and where they stood.
var _star: Fighter3D
var _star_damage: float = 0.0
var _cut_in: float = 0.0
var _spot: Vector3
## The scenes are only being prepared: nothing is heard or felt.
var _rehearsal: bool = false
## The scene that plays right now.
var _scene: UltimateScene
var _stage: Node3D


func _ready() -> void:
	pause_menu.chosen.connect(_on_menu_choice)
	result_screen.chosen.connect(_on_menu_choice)
	move_list.closed.connect(pause_menu.open)
	_stage = (load(Game.STAGES[Game.stage]["scene"]) as PackedScene).instantiate()
	add_child(_stage)
	for player: int in 2:
		_spawn_fighter(player)
	fighters[0].opponent = fighters[1]
	fighters[1].opponent = fighters[0]
	camera.targets = fighters
	camera.axis = axis
	fighters[0].reset(-START_X, 1)
	fighters[1].reset(START_X, -1)
	if DisplayServer.get_name() != "headless":
		await _warm_up()
	is_prepared = true
	_start_round()


func _exit_tree() -> void:
	Engine.time_scale = 1.0


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"pause") and is_prepared and not finished:
		get_viewport().set_input_as_handled()
		get_tree().paused = true
		pause_menu.open()


func _physics_process(delta: float) -> void:
	if not is_prepared:
		return
	if _scene:
		if _scene.tick(delta):
			_scene.film(camera)
		else:
			_end_scene()
		return
	if _star:
		_cut_in -= delta
		if _cut_in <= 0.0:
			_begin_scene()
			return
	_separate_fighters()
	axis.follow(fighters[0].position, fighters[1].position)
	if not fighting or _star:
		return
	if Game.training:
		_tick_training(delta)
		return
	time_left -= delta
	hud.set_time(time_left)
	if time_left <= 0.0:
		sounds.announce("common/time_up")
		_end_round("TIME UP")


# --- Setup -------------------------------------------------------------------

func _spawn_fighter(player: int) -> void:
	var fighter: Fighter3D = fighter_scene.instantiate()
	fighter.name = "Fighter%d" % (player + 1)
	fighter.axis = axis
	fighter_root.add_child(fighter)
	var mirror: bool = player == 1 and Game.fighter(0) == Game.fighter(1)
	fighter.setup(Game.fighter(player), _make_controller(player), MIRROR_TINT if mirror else Color.WHITE)
	fighter.projectile_fired.connect(_on_projectile_fired)
	fighter.effect_requested.connect(_on_effect_requested)
	fighter.impact.connect(_on_impact)
	fighter.knocked_out.connect(_on_knocked_out)
	fighter.ultimate_started.connect(_on_ultimate_started)
	fighter.ultimate_landed.connect(_on_ultimate_landed)
	fighter.scene = fighter.look.ultimate_scene.instantiate()
	add_child(fighter.scene)
	fighter.scene.struck.connect(_on_scene_struck.bind(fighter))
	fighter.scene.shaken.connect(func(pixels: float) -> void: if not _rehearsal: camera.shake(pixels))
	fighter.scene.flashed.connect(func(colour: Color, seconds: float) -> void: if not _rehearsal: hud.banner.flash(colour, seconds))
	fighter.scene.heard.connect(func(sound: String, at: Vector3) -> void: if not _rehearsal: sounds.play(sound, at))
	fighter.scene.moved.connect(_on_scene_moved.bind(fighter))
	sounds.bind(fighter)
	fighters.append(fighter)
	hud.bind_3d(player, fighter, "P1" if player == 0 else ("DUMMY" if Game.training else ("CPU" if Game.vs_ai else "P2")))


func _make_controller(player: int) -> FighterController:
	if player == 1 and Game.training:
		return FighterController.new()          # stands still and takes it
	if player == 1 and Game.vs_ai:
		return AIController3D.new()
	var controller: PlayerController3D = PlayerController3D.new()
	controller.prefix = "p%d" % (player + 1)
	return controller


# --- Rounds ------------------------------------------------------------------

func _start_round() -> void:
	for child: Node in effect_root.get_children():
		child.queue_free()
	fighters[0].reset(-START_X, 1)
	fighters[1].reset(START_X, -1)
	camera.snap()
	time_left = ROUND_TIME
	hud.set_time(time_left)
	if Game.training:
		hud.timer_label.text = "∞"
		hud.announce("TRAINING")
		_set_controls(true)
		fighting = true
		await _wait(0.9)
		hud.announce("")
		return
	sounds.announce("common/round")
	hud.announce("FINAL ROUND" if wins[0] + wins[1] == 2 else "ROUND %d" % round_number)
	await _wait(1.2)
	sounds.announce("common/fight")
	hud.announce("FIGHT!")
	_set_controls(true)
	fighting = true
	await _wait(0.7)
	if fighting:
		hud.announce("")


## Training never ends: everything refills once the last combo is over.
func _tick_training(delta: float) -> void:
	var busy: bool = false
	for fighter: Fighter3D in fighters:
		busy = busy or _star or fighter.is_attacking() or fighter.is_down() or fighter.state == Fighter3D.State.HITSTUN
	_rest = 0.0 if busy else _rest + delta
	if _rest >= TRAINING_REST:
		fighters[0].refill(true)
		fighters[1].refill(false)


func _on_knocked_out() -> void:
	if Game.training:
		fighting = false
		await _wait(1.4)
		_start_round()
	elif fighting:
		_end_round("K.O.")


func _end_round(reason: String) -> void:
	fighting = false
	_set_controls(false)
	camera.shake(16.0)
	hud.announce(reason)
	Engine.time_scale = 0.35
	await get_tree().create_timer(0.8, false, false, true).timeout
	Engine.time_scale = 1.0
	await _wait(0.7)

	var winner: int = _round_winner()
	if winner < 0:
		hud.announce("DRAW", "The round will be replayed")
		await _wait(1.8)
		_start_round()
		return
	wins[winner] += 1
	round_number += 1
	hud.set_rounds(winner, wins[winner])
	fighters[winner].celebrate()
	sounds.announce("common/win")
	var side: String = _player_name(winner)
	hud.announce("%s WINS" % side, "Perfect!" if fighters[winner].health >= Fighter3D.MAX_HEALTH else "")
	await _wait(2.0)
	if wins[winner] < Game.ROUNDS_TO_WIN:
		_start_round()
		return
	finished = true
	hud.announce("")
	var title: String = "DEFEAT" if Game.vs_ai and winner == 1 else "VICTORY"
	result_screen.open(title, "%s (%s) wins %d - %d" % [
		fighters[winner].data.display_name, side, wins[winner], wins[1 - winner]])


## -1 for a draw. Compared by remaining share of health.
func _round_winner() -> int:
	var a: float = fighters[0].health / Fighter3D.MAX_HEALTH
	var b: float = fighters[1].health / Fighter3D.MAX_HEALTH
	if is_equal_approx(a, b):
		return -1
	return 0 if a > b else 1


func _player_name(player: int) -> String:
	if player == 0:
		return "PLAYER 1"
	return "CPU" if Game.vs_ai else "PLAYER 2"


func _set_controls(on: bool) -> void:
	for fighter: Fighter3D in fighters:
		fighter.controller.enabled = on


func _wait(seconds: float) -> Signal:
	return get_tree().create_timer(seconds, false).timeout


# --- Fighter events -------------------------------------------------------------

## Fighters cannot stand inside each other or walk out of the camera's reach.
func _separate_fighters() -> void:
	var a: Fighter3D = fighters[0]
	var b: Fighter3D = fighters[1]
	var line: Vector3 = FightAxis.flat(b.position - a.position)
	var gap: float = line.length()
	line = line / gap if gap > 0.001 else axis.right
	if gap > MAX_GAP * M:
		var excess: Vector3 = line * (gap - MAX_GAP * M)
		if a.velocity.dot(line) < 0.0:
			a.position += excess
		else:
			b.position -= excess
	if a.is_down() or b.is_down() or a.holder or b.holder or absf(a.position.y - b.position.y) > 150.0 * M:
		return
	var overlap: float = BODY_WIDTH * M - gap
	if overlap > 0.0:
		a.move_and_collide(-line * overlap / 2.0)
		b.move_and_collide(line * overlap / 2.0)


func _on_ultimate_started(star: Fighter3D) -> void:
	var burst: Node3D = burst_effect.instantiate()
	burst.position = star.position + Vector3(0, 0.05, 0)
	effect_root.add_child(burst)
	hud.banner.flash(Color(star.data.accent.lightened(0.5), 0.3), 0.2)


# --- Ultimates that land -----------------------------------------------------------

## The graphics card meets everything in the scenes while the curtain is still
## closed: they are shown once, a few moments of every shot. Otherwise the first
## showing would stutter.
func _warm_up() -> void:
	hud.visible = false
	for fighter: Fighter3D in fighters:
		for other: Fighter3D in fighters:
			other.enter_scene()
			other.model.set_glow(true)
		_rehearsal = true
		fighter.scene.begin(fighter, 0.0)
		for moment: float in fighter.scene.moments():
			fighter.scene.skip_to(moment)
			fighter.scene.film(camera)
			await get_tree().process_frame
		fighter.scene.end()
		_rehearsal = false
		for other: Fighter3D in fighters:
			other.model.set_glow(false)
	hud.visible = true
	_on_scene_moved(false, fighters[0])


func _on_ultimate_landed(star: Fighter3D, damage: float) -> void:
	_star = star
	_cut_in = CUT_IN
	_star_damage = damage
	camera.shake(12.0)
	get_tree().create_timer(CUT_IN - CUT_FLASH, false, true).timeout.connect(hud.banner.flash.bind(Color.WHITE, 0.3))


func _begin_scene() -> void:
	_scene = _star.scene
	_spot = _star.position
	for node: Node in effect_root.get_children():
		if node is Projectile3D and (node as Projectile3D).is_ultimate:
			node.queue_free()
	_hold_effects(true)
	for fighter: Fighter3D in fighters:
		fighter.enter_scene()
	_scene.begin(_star, _star_damage)
	_scene.film(camera)
	hud.show_ultimate(_star)


func _end_scene() -> void:
	var victim: Fighter3D = _star.opponent
	_scene.end()
	_scene = null
	_hold_effects(false)
	# Not over the edge of the ring.
	var place: Vector3 = FightAxis.flat(_spot).limit_length(Fighter3D.RING - AFTER_GAP)
	victim.position = place + _star.heading * AFTER_GAP
	_star.leave_scene(place, false)
	_star = null
	hud.hide_ultimate()
	hud.banner.flash(Color.WHITE, 0.25)
	victim.leave_scene(victim.position, true)
	axis.follow(fighters[0].position, fighters[1].position)
	camera.snap()


func _hold_effects(on: bool) -> void:
	for node: Node in effect_root.get_children():
		node.process_mode = Node.PROCESS_MODE_DISABLED if on else Node.PROCESS_MODE_INHERIT
		(node as Node3D).visible = not on


## Some scenes leave the stage for a place of their own.
func _on_scene_moved(away: bool, star: Fighter3D) -> void:
	_stage.visible = not away
	camera.environment = star.scene.environment if away else null


func _on_scene_struck(at: Vector3, strength: float, star: Fighter3D) -> void:
	_show_impact(at, strength, false, star.scene.stage())


func _on_projectile_fired(data: ProjectileData, origin: Vector3, shooter: Fighter3D) -> void:
	_launch(data, origin, shooter)
	var flash: Node3D = shooter.model.release_shot()
	if flash:
		flash.rotation.y = FightAxis.yaw_of(shooter.heading)
		effect_root.add_child(flash)


func _launch(data: ProjectileData, origin: Vector3, shooter: Fighter3D) -> Projectile3D:
	var projectile: Projectile3D = projectile_scene.instantiate()
	projectile.position = origin
	projectile.impact.connect(_on_impact)
	projectile.exploded.connect(sounds.burst)
	projectile.broke.connect(_on_projectile_broke)
	projectile.fired.connect(_on_turret_fired.bind(shooter))
	projectile.setup(data, shooter)
	effect_root.add_child(projectile)
	return projectile


func _on_turret_fired(data: ProjectileData, origin: Vector3, way: Vector3, shooter: Fighter3D) -> void:
	_launch(data, origin, shooter).turn_to(way)
	sounds.shoot(data, origin)


func _on_projectile_broke(debris: PackedScene, at: Vector3, way: Vector3) -> void:
	var rest: Node3D = debris.instantiate()
	rest.position = at
	rest.rotation.y = FightAxis.yaw_of(way)
	effect_root.add_child(rest)
	camera.shake(8.0)


func _on_impact(at: Vector3, strength: float, blocked: bool) -> void:
	_show_impact(at, strength, blocked, effect_root)


func _show_impact(at: Vector3, strength: float, blocked: bool, where: Node3D) -> void:
	var scene: PackedScene = block_effect if blocked else (blast_effect if strength >= 3.0 else hit_effect)
	var effect: OneShot3D = scene.instantiate()
	effect.strength = strength / 3.0 if strength >= 3.0 else 0.6 + strength * 0.4
	effect.position = where.to_local(at)
	where.add_child(effect)
	camera.shake(minf(strength, 4.0) * (2.0 if blocked else 5.0))


## Shares its name with the 2D picture, like projectiles do.
func _on_effect_requested(texture: Texture2D, at: Vector3) -> void:
	var file: String = texture.resource_path.get_file().get_basename()
	var puff: Node3D = (load(Projectile3D.EFFECTS % file) as PackedScene).instantiate()
	puff.position = at
	effect_root.add_child(puff)


func _on_menu_choice(action: StringName) -> void:
	match action:
		&"resume":
			get_tree().paused = false
		&"moves":
			move_list.open(fighters)
		&"rematch":
			Game.go_to(Game.MATCH_3D)
		&"select":
			Game.go_to(Game.CHARACTER_SELECT)
		&"menu":
			Game.go_to(Game.MAIN_MENU)
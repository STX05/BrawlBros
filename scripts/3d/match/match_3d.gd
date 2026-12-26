class_name Match3D
extends Node3D
## Runs a best-of-3: spawns the fighters, keeps score and time, shows menus and
## results, and runs the scenes of ultimates. Distances are in 2D pixels.
## tick() is a whole moment of the fight. Online, Rollback calls it, and may restore()
## an earlier one and play it again: so it must not ask timers, dice or the physics engine.

## INTRO "ROUND 1", FIGHT, OVER slowly after the K.O., REST until the winner is named, CHEER
## for them, DRAW, RESTART after a K.O. in training, DONE the result.
enum Phase { INTRO, FIGHT, OVER, REST, CHEER, DRAW, RESTART, DONE }

const M: float = WorldScale.M
const STATE: Array[StringName] = [
	&"wins", &"round_number", &"time_left", &"fighting", &"finished", &"phase", &"_phase_left", &"_rest", &"_star", &"_star_damage",
	&"_cut_in", &"_spot", &"_fired",
]
const NOT_STATE: Array[StringName] = [
	&"fighter_scene", &"projectile_scene", &"hit_effect", &"block_effect", &"blast_effect", &"burst_effect", &"fighter_root",
	&"effect_root", &"camera", &"hud", &"sounds", &"pause_menu", &"result_screen", &"move_list", &"fighters", &"shots", &"axis",
	&"journal", &"online", &"_sampler", &"_said", &"_is_waiting", &"_is_abandoned", &"is_prepared", &"_pace", &"_rehearsal", &"_scene", &"_stage", &"_graves",
]
## How fast the fight runs: 1 would be exactly as fast as the data says. Everything in it
## slows down together, so that combos, ranges and balance stay as they are. The scenes of
## ultimates and the menus keep their own speed.
const PACE: float = 1.0
const KO_PACE: float = 0.35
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
const AFTER_GAP: float = 1.5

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
## In the order in which they were fired.
var shots: Array[Projectile3D] = []
var axis: FightAxis = FightAxis.new()
var journal: Journal = Journal.new()
## Runs the fight if the other player sits at another computer.
var online: Rollback
var wins: Array[int] = [0, 0]
var round_number: int = 1
var time_left: float = ROUND_TIME
var fighting: bool = false
var phase: Phase = Phase.INTRO
var finished: bool = false
## The curtain stays closed until then.
var is_prepared: bool = false

## The speed of the clock while the pause menu is closed.
var _pace: float = 1.0:
	set(value):
		_pace = value
		if not get_tree().paused:
			Engine.time_scale = value
var _sampler: KeySampler
## The big words right now, and whether "WAITING" has taken their place.
var _said: Array[String] = ["", ""]
var _is_waiting: bool = false
## The friend is gone.
var _is_abandoned: bool = false
var _rest: float = 0.0
## Ticks until the phase is over, 0 if it lasts.
var _phase_left: int = 0
## Number of shots so far.
var _fired: int = 0
## Shots that are over, and since which tick. They are kept while the fight may still go
## back to when they were not.
var _graves: Array[Array] = []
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
	if Game.online:
		_sampler = KeySampler.new()
		add_child(_sampler)
		online = Rollback.new(self, Game.side, Game.link, _sample_keys)
		online.game = Game.game_number
		_set_up_menus_online()
	fighters[0].reset(-START_X, 1)
	fighters[1].reset(START_X, -1)
	if DisplayServer.get_name() != "headless":
		await _warm_up()
	for fighter: Fighter3D in fighters:
		fighter.model.forget_plays()
	is_prepared = true
	_pace = PACE
	_start_round()


func _exit_tree() -> void:
	Engine.time_scale = 1.0


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.is_pressed() and not event.is_echo() and (event as InputEventKey).physical_keycode == KEY_F8 and is_prepared:
		FighterModel3D.shows_old = not FighterModel3D.shows_old          # TEMPORARY, see there
		for fighter: Fighter3D in fighters:
			fighter.model.replay()
		hud.announce("OLD MOVES" if FighterModel3D.shows_old else "NEW MOVES")
		get_tree().create_timer(0.8, true, false, true).timeout.connect(hud.announce.bind(""))
	if event.is_action_pressed(&"pause") and is_prepared and not finished:
		get_viewport().set_input_as_handled()
		if Game.online:
			pause_menu.open()          # the other one fights on
			return
		get_tree().paused = true
		Engine.time_scale = 1.0
		pause_menu.open()


func _physics_process(delta: float) -> void:
	if not is_prepared:
		return
	if _is_abandoned:
		return
	if online:
		online.advance()
		_show_waiting()
	else:
		tick(delta)


func tick(delta: float) -> void:
	_forget_lost_shots()
	var flying: Array[Projectile3D] = shots.duplicate()          # a new one waits for the next tick
	if _scene:
		if _scene.tick(delta):
			_scene.film(camera)
			return
		_end_scene()
	elif _star and _tick_cut_in(delta):
		return
	else:
		_find_contacts()
		_separate_fighters()
		axis.follow(fighters[0].position, fighters[1].position)
		_tick_phase()
		_tick_clock(delta)
	for fighter: Fighter3D in fighters:
		fighter.tick(delta)
	for shot: Projectile3D in flying:
		if not shot.dead:
			shot.tick(delta)


## Who touches whom, before anybody moves: so it does not matter who comes first.
func _find_contacts() -> void:
	for fighter: Fighter3D in fighters:
		fighter.hitbox.find_contact()
	for shot: Projectile3D in shots:
		shot.find_box()
	for i: int in shots.size():
		for k: int in range(i + 1, shots.size()):
			if shots[i].box and shots[k].box and shots[i].shooter != shots[k].shooter and shots[i].box.touches(shots[k].box):
				shots[i].crossing.append(shots[k])
				shots[k].crossing.append(shots[i])


## Tests clear the stage without asking.
func _forget_lost_shots() -> void:
	shots = shots.filter(func(shot: Variant) -> bool: return is_instance_valid(shot) and not (shot as Node).is_queued_for_deletion())


## True once the scene has begun.
func _tick_cut_in(delta: float) -> bool:
	var before: float = _cut_in
	_cut_in -= delta
	if before > CUT_FLASH and _cut_in <= CUT_FLASH and journal.is_news("cut"):
		hud.banner.flash(Color.WHITE, 0.3)
	if _cut_in > 0.0:
		return false
	_begin_scene()
	return true


func _tick_clock(delta: float) -> void:
	if not fighting or _star:
		return
	if Game.training:
		_tick_training(delta)
		return
	time_left -= delta
	hud.set_time(time_left)
	if time_left <= 0.0:
		journal.when_sure(sounds.announce.bind("common/time_up"))
		_end_round("TIME UP")


func _sample_keys() -> int:
	return _sampler.take(not pause_menu.visible and not move_list.visible)


# --- Setup -------------------------------------------------------------------

func _spawn_fighter(player: int) -> void:
	var fighter: Fighter3D = fighter_scene.instantiate()
	fighter.name = "Fighter%d" % (player + 1)
	fighter.axis = axis
	fighter.journal = journal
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
	hud.bind_3d(player, fighter, _player_name(player) if Game.online else "P1" if player == 0 else ("DUMMY" if Game.training else ("CPU" if Game.vs_ai else "P2")))


func _make_controller(player: int) -> FighterController:
	if Game.online:
		return NetController3D.new()
	if player == 1 and Game.training:
		return FighterController.new()          # stands still and takes it
	if player == 1 and Game.vs_ai:
		return AIController3D.new()
	var controller: PlayerController3D = PlayerController3D.new()
	controller.prefix = "p%d" % (player + 1)
	return controller


# --- Rounds ------------------------------------------------------------------

func _begin_phase(next: Phase, seconds: float) -> void:
	phase = next
	_phase_left = roundi(seconds * Engine.physics_ticks_per_second)


## What comes when the time of a phase is up. Counted in ticks, because online both
## computers have to go on in the very same one.
func _tick_phase() -> void:
	if _phase_left <= 0:
		return
	_phase_left -= 1
	if _phase_left > 0:
		return
	match phase:
		Phase.INTRO:
			_begin_fight()
		Phase.FIGHT:
			_say("")
		Phase.OVER:
			_begin_phase(Phase.REST, 0.7)
			_pace = PACE
		Phase.REST:
			_award()
		Phase.DRAW, Phase.RESTART:
			_start_round()
		Phase.CHEER:
			if wins.max() < Game.ROUNDS_TO_WIN:
				_start_round()
			else:
				_finish()


func _start_round() -> void:
	for child: Node in effect_root.get_children():
		if not child is Projectile3D:
			child.queue_free()
	for shot: Projectile3D in shots.duplicate():
		shot.leave()
	fighters[0].reset(-START_X, 1)
	fighters[1].reset(START_X, -1)
	if not journal.is_replaying:
		camera.snap()
	time_left = ROUND_TIME
	hud.set_time(time_left)
	if Game.training:
		hud.timer_label.text = "∞"
		_say("TRAINING")
		_set_controls(true)
		fighting = true
		_begin_phase(Phase.FIGHT, 0.9)
		return
	journal.when_sure(sounds.announce.bind("common/round"))
	_say("FINAL ROUND" if wins[0] + wins[1] == 2 else "ROUND %d" % round_number)
	_begin_phase(Phase.INTRO, 1.2)


func _begin_fight() -> void:
	journal.when_sure(sounds.announce.bind("common/fight"))
	_say("FIGHT!")
	_set_controls(true)
	fighting = true
	_begin_phase(Phase.FIGHT, 0.7)


## Training never ends: everything refills once the last combo is over.
func _tick_training(delta: float) -> void:
	var busy: bool = false
	for fighter: Fighter3D in fighters:
		busy = busy or _star or fighter.is_attacking() or fighter.is_down() or fighter.state in [Fighter3D.State.HITSTUN, Fighter3D.State.FLINCH]
	_rest = 0.0 if busy else _rest + delta
	if _rest >= TRAINING_REST:
		fighters[0].refill(true)
		fighters[1].refill(false)


func _on_knocked_out() -> void:
	journal.when_sure(sounds.knock_out)
	if Game.training:
		fighting = false
		_begin_phase(Phase.RESTART, 1.4)
	elif fighting:
		_end_round("K.O.")


func _end_round(reason: String) -> void:
	fighting = false
	_set_controls(false)
	journal.when_sure(camera.shake.bind(16.0))
	_say(reason)
	_pace = KO_PACE
	_begin_phase(Phase.OVER, 0.8)


func _award() -> void:
	var winner: int = _round_winner()
	if winner < 0:
		_say("DRAW", "The round will be replayed")
		_begin_phase(Phase.DRAW, 1.8)
		return
	wins[winner] += 1
	round_number += 1
	journal.when_sure(hud.set_rounds.bind(winner, wins[winner]))
	fighters[winner].celebrate()
	journal.when_sure(sounds.announce.bind("common/win"))
	_say("YOU WIN" if Game.online and winner == Game.side else "%s WINS" % _player_name(winner), "Perfect!" if fighters[winner].health >= Fighter3D.MAX_HEALTH else "")
	_begin_phase(Phase.CHEER, 2.0)


func _finish() -> void:
	finished = true
	phase = Phase.DONE
	_pace = 1.0
	_say("")
	journal.when_sure(_show_result)


func _show_result() -> void:
	var winner: int = 0 if wins[0] > wins[1] else 1
	var title: String = "DEFEAT" if (Game.vs_ai and winner == 1) or (Game.online and winner != Game.side) else "VICTORY"
	pause_menu.hide()
	result_screen.open(title, "%s (%s) wins %d - %d" % [
		fighters[winner].data.display_name, _player_name(winner), wins[winner], wins[1 - winner]])


## The big words in the middle.
func _say(text: String, detail: String = "") -> void:
	journal.when_sure(func() -> void:
		_said = [text, detail]
		hud.announce(text, detail))


## -1 for a draw. Compared by remaining share of health.
func _round_winner() -> int:
	var a: float = fighters[0].health / Fighter3D.MAX_HEALTH
	var b: float = fighters[1].health / Fighter3D.MAX_HEALTH
	if is_equal_approx(a, b):
		return -1
	return 0 if a > b else 1


func _player_name(player: int) -> String:
	if Game.online:
		return "YOU" if player == Game.side else "FRIEND"
	if player == 0:
		return "PLAYER 1"
	return "CPU" if Game.vs_ai else "PLAYER 2"


func _set_controls(on: bool) -> void:
	for fighter: Fighter3D in fighters:
		fighter.controller.enabled = on


# --- Going back ------------------------------------------------------------------

## Everything that decides how the fight goes on. Not during an ultimate's scene.
func save() -> Array:
	return [Snapshot.read(self, STATE), axis.right, fighters[0].save(), fighters[1].save(),
		shots.map(func(shot: Projectile3D) -> Array: return [shot.serial, shot.data, shot.shooter, shot.save()])]


func restore(saved: Array) -> void:
	Snapshot.write(self, STATE, saved[0])
	axis.right = saved[1]
	fighters[0].restore(saved[2])
	fighters[1].restore(saved[3])
	var known: Array[Projectile3D] = shots.duplicate()
	for grave: Array in _graves:
		known.append(grave[1])
	_graves.clear()
	shots.clear()
	for entry: Array in saved[4]:
		var at: int = known.find_custom(func(shot: Projectile3D) -> bool: return shot.serial == entry[0] and shot.data == entry[1] and shot.shooter == entry[2])
		var shot: Projectile3D = known.pop_at(at) if at >= 0 else _make_shot(entry[1], entry[2], entry[0])
		shot.restore(entry[3])
		shots.append(shot)
	# Fired after that moment. Most of them are about to be fired again.
	for shot: Projectile3D in known:
		shot.dead = true
		shot.visible = false
		_graves.append([journal.tick, shot])


## How much time passes in the coming tick. Godot takes Engine.time_scale into account
## itself, but not when a tick is played again.
func moment() -> float:
	return (KO_PACE if phase == Phase.OVER and _scene == null else PACE) / Engine.physics_ticks_per_second


## The past has been played again: now the screen shows how it is.
func catch_up() -> void:
	_pace = KO_PACE if phase == Phase.OVER else PACE
	for fighter: Fighter3D in fighters:
		fighter.catch_up()
	hud.set_time(time_left)


## Shots that ended before this tick will not come back.
func forget(before: int) -> void:
	while not _graves.is_empty() and (_graves[0][0] as int) < before:
		var shot: Projectile3D = (_graves.pop_front() as Array)[1]
		if is_instance_valid(shot):
			shot.queue_free()


## An ultimate's scene begins or ends in the coming tick. Nobody can go back over that.
func needs_certainty(delta: float) -> bool:
	if _scene:
		return _scene.time + delta * _scene.pace >= _scene.length
	return _star != null and _cut_in - delta <= 0.0


func in_scene() -> bool:
	return _scene != null


# --- With a friend at another computer ----------------------------------------------

func _set_up_menus_online() -> void:
	pause_menu.title.text = "THE FIGHT GOES ON"
	pause_menu.button(&"select").hide()
	pause_menu.button(&"menu").text = "LEAVE"
	result_screen.button(&"menu").text = "LEAVE"
	Online.changed.connect(_refresh_result)
	Online.ended.connect(_on_friend_gone)
	if not Online.is_together() and Game.link is OnlineLink:          # and not a test
		_on_friend_gone.call_deferred(Online.last_words, true)          # while this was loading


## Nothing has come from the other computer for a while.
func _show_waiting() -> void:
	var waits: bool = online.waited > 45 or (_is_waiting and online.waited > 0)
	if waits != _is_waiting:
		_is_waiting = waits
		hud.announce("WAITING" if waits else _said[0], "for your friend" if waits else _said[1])


## Whether each of them wants to fight again.
func _refresh_result() -> void:
	if not result_screen.visible or not Online.is_together():
		return
	var again: Button = result_screen.button(&"rematch")
	again.disabled = Online.am_ready()
	again.text = "WAITING..." if Online.am_ready() else "REMATCH"
	result_screen.button(&"select").disabled = Online.am_ready()
	if Online.is_friend_ready() and not Online.am_ready():
		result_screen.detail.text = "Your friend wants a rematch!"


## The one who stays has won, unless it is this computer that lost the connection.
func _on_friend_gone(reason: String, by_them: bool) -> void:
	if _is_abandoned:
		return
	_is_abandoned = true
	_pace = 1.0
	pause_menu.hide()
	move_list.hide()
	hud.announce("")
	for action: StringName in [&"rematch", &"select"]:
		result_screen.button(action).hide()
	if finished:
		result_screen.open("", reason)
	else:
		finished = true
		result_screen.open("VICTORY" if by_them else "CONNECTION LOST", reason)


func _choose_online(action: StringName) -> void:
	match action:
		&"moves":
			move_list.open(fighters)
		&"rematch":
			result_screen.open()
			Online.be_ready()
			result_screen.button(&"menu").grab_focus()
		&"select":
			Online.change_fighters()
		&"menu":
			Online.leave()
			Game.go_to(Game.MAIN_MENU)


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
		a.position -= line * overlap / 2.0
		b.position += line * overlap / 2.0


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
	if journal.is_news("landed"):
		camera.shake(12.0)


func _begin_scene() -> void:
	_pace = 1.0
	_scene = _star.scene
	_spot = _star.position
	for shot: Projectile3D in shots.duplicate():
		if shot.is_ultimate:
			shot.leave()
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
	_pace = PACE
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
	if not journal.is_news("%s flash" % shooter.name):
		return
	var flash: Node3D = shooter.model.release_shot()
	if flash:
		flash.rotation.y = FightAxis.yaw_of(shooter.heading)
		effect_root.add_child(flash)


func _launch(data: ProjectileData, origin: Vector3, shooter: Fighter3D) -> Projectile3D:
	_fired += 1
	var old: int = _graves.find_custom(func(grave: Array) -> bool:
		var shot: Projectile3D = grave[1]
		return shot.serial == _fired and shot.data == data and shot.shooter == shooter)
	var projectile: Projectile3D = (_graves.pop_at(old) as Array)[1] if old >= 0 else _make_shot(data, shooter, _fired)
	projectile.position = origin
	projectile.setup(data, shooter)
	shots.append(projectile)
	return projectile


func _make_shot(data: ProjectileData, shooter: Fighter3D, serial: int) -> Projectile3D:
	var projectile: Projectile3D = projectile_scene.instantiate()
	projectile.serial = serial
	projectile.journal = journal
	projectile.impact.connect(_on_impact)
	projectile.exploded.connect(sounds.burst)
	projectile.broke.connect(_on_projectile_broke)
	projectile.fired.connect(_on_turret_fired.bind(shooter))
	projectile.gone.connect(_on_shot_gone)
	projectile.setup(data, shooter)
	effect_root.add_child(projectile)
	return projectile


func _on_shot_gone(shot: Projectile3D, fades: bool) -> void:
	shots.erase(shot)
	if not journal.is_certain:
		shot.visible = fades
		_graves.append([journal.tick, shot])
	elif not fades:
		shot.queue_free()


func _on_turret_fired(data: ProjectileData, origin: Vector3, way: Vector3, shooter: Fighter3D) -> void:
	_launch(data, origin, shooter).turn_to(way)
	if journal.is_news("%s turret" % shooter.name):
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
	if online:
		_choose_online(action)
		return
	match action:
		&"resume":
			get_tree().paused = false
			Engine.time_scale = _pace
		&"moves":
			move_list.open(fighters)
		&"rematch":
			Game.go_to(Game.MATCH_3D)
		&"select":
			Game.go_to(Game.CHARACTER_SELECT)
		&"menu":
			Game.go_to(Game.MAIN_MENU)
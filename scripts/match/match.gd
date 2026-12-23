class_name Match
extends Node2D
## Runs a best-of-3: spawns the fighters, keeps score and time, shows results.

const START_X: float = 260.0
const ROUND_TIME: float = 99.0
const BODY_WIDTH: float = 84.0
const MAX_GAP: float = 1260.0
const MIRROR_TINT: Color = Color(0.68, 0.82, 1.0)

@export var fighter_scene: PackedScene
@export var projectile_scene: PackedScene
@export var spark_scene: PackedScene
@export var fighter_root: Node2D
@export var effect_root: Node2D
@export var camera: FightCamera
@export var hud: Hud
@export var pause_menu: OverlayMenu
@export var result_screen: OverlayMenu

var fighters: Array[Fighter] = []
var wins: Array[int] = [0, 0]
var round_number: int = 1
var time_left: float = ROUND_TIME
var fighting: bool = false
var finished: bool = false


func _ready() -> void:
	pause_menu.chosen.connect(_on_menu_choice)
	result_screen.chosen.connect(_on_menu_choice)
	for player: int in 2:
		_spawn_fighter(player)
	fighters[0].opponent = fighters[1]
	fighters[1].opponent = fighters[0]
	camera.targets = fighters
	_start_round()


func _exit_tree() -> void:
	Engine.time_scale = 1.0


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"pause") and not finished:
		get_viewport().set_input_as_handled()
		get_tree().paused = true
		pause_menu.open()


func _physics_process(delta: float) -> void:
	_separate_fighters()
	if not fighting:
		return
	time_left -= delta
	hud.set_time(time_left)
	if time_left <= 0.0:
		_end_round("TIME UP")


# --- Setup -------------------------------------------------------------------

func _spawn_fighter(player: int) -> void:
	var fighter: Fighter = fighter_scene.instantiate()
	fighter.name = "Fighter%d" % (player + 1)
	fighter_root.add_child(fighter)
	var mirror: bool = player == 1 and Game.fighter(0) == Game.fighter(1)
	fighter.setup(Game.fighter(player), _make_controller(player), MIRROR_TINT if mirror else Color.WHITE)
	fighter.projectile_fired.connect(_on_projectile_fired)
	fighter.effect_requested.connect(_on_effect_requested)
	fighter.impact.connect(_on_impact)
	fighter.knocked_out.connect(_on_knocked_out)
	fighters.append(fighter)
	hud.bind(player, fighter, "P1" if player == 0 else ("CPU" if Game.vs_ai else "P2"))


func _make_controller(player: int) -> FighterController:
	if player == 1 and Game.vs_ai:
		return AIController.new()
	var controller: PlayerController = PlayerController.new()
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
	hud.announce("FINAL ROUND" if wins[0] + wins[1] == 2 else "ROUND %d" % round_number)
	await _wait(1.2)
	hud.announce("FIGHT!")
	_set_controls(true)
	fighting = true
	await _wait(0.7)
	if fighting:
		hud.announce("")


func _on_knocked_out() -> void:
	if fighting:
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
	var side: String = _player_name(winner)
	hud.announce("%s WINS" % side, "Perfect!" if fighters[winner].health >= fighters[winner].data.max_health else "")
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
	var a: float = fighters[0].health / fighters[0].data.max_health
	var b: float = fighters[1].health / fighters[1].data.max_health
	if is_equal_approx(a, b):
		return -1
	return 0 if a > b else 1


func _player_name(player: int) -> String:
	if player == 0:
		return "PLAYER 1"
	return "CPU" if Game.vs_ai else "PLAYER 2"


func _set_controls(on: bool) -> void:
	for fighter: Fighter in fighters:
		fighter.controller.enabled = on


func _wait(seconds: float) -> Signal:
	return get_tree().create_timer(seconds, false).timeout


# --- Fighter events ----------------------------------------------------------

## Fighters cannot stand inside each other or walk out of the camera's reach.
func _separate_fighters() -> void:
	var a: Fighter = fighters[0]
	var b: Fighter = fighters[1]
	var gap: float = b.position.x - a.position.x
	if absf(gap) > MAX_GAP:
		var excess: float = (absf(gap) - MAX_GAP) * signf(gap)
		if signf(a.velocity.x) == -signf(gap):
			a.position.x += excess
		else:
			b.position.x -= excess
	if a.is_down() or b.is_down() or absf(a.position.y - b.position.y) > 150.0:
		return
	var overlap: float = BODY_WIDTH - absf(gap)
	if overlap > 0.0:
		var side: float = signf(gap) if gap != 0.0 else 1.0
		a.move_and_collide(Vector2(-side * overlap / 2.0, 0))
		b.move_and_collide(Vector2(side * overlap / 2.0, 0))


func _on_projectile_fired(data: ProjectileData, origin: Vector2, shooter: Fighter) -> void:
	var projectile: Projectile = projectile_scene.instantiate()
	projectile.position = origin
	projectile.impact.connect(_on_impact)
	projectile.setup(data, shooter, shooter.facing)
	effect_root.add_child(projectile)


func _on_impact(at: Vector2, strength: float, blocked: bool) -> void:
	var spark: HitSpark = spark_scene.instantiate()
	spark.position = at
	spark.strength = strength
	spark.blocked = blocked
	effect_root.add_child(spark)
	camera.shake(strength * (2.0 if blocked else 5.0))


func _on_effect_requested(texture: Texture2D, at: Vector2) -> void:
	var puff: Sprite2D = Sprite2D.new()
	puff.texture = texture
	puff.position = at
	puff.scale = Vector2.ONE * 1.1
	effect_root.add_child(puff)
	var tween: Tween = puff.create_tween().set_parallel()
	tween.tween_property(puff, ^"scale", Vector2.ONE * 1.8, 0.45)
	tween.tween_property(puff, ^"modulate:a", 0.0, 0.45)
	tween.chain().tween_callback(puff.queue_free)


func _on_menu_choice(action: StringName) -> void:
	match action:
		&"resume":
			get_tree().paused = false
		&"rematch":
			Game.go_to(Game.MATCH_2D)
		&"select":
			Game.go_to(Game.CHARACTER_SELECT)
		&"menu":
			Game.go_to(Game.MAIN_MENU)
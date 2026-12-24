extends Node
## Automated check of the whole game, driven by real key and mouse events.
## godot --headless --path . --fixed-fps 60 res://tests/smoke_test_3d.tscn [-- only=<part> ids=0,4 seed=7]
## ids limits the models, moves, sounds and ai parts to some roster entries (as player 1).
## Exit code = number of failed checks.

const PARTS: Array[String] = ["models", "controls", "steps", "moves", "directions", "heights", "ultimate", "combat", "floor", "rounds", "stages", "sounds", "ai", "menus"]
const MATCH: String = "res://scenes/3d/match_3d.tscn"
const M: float = WorldScale.M
## The four direction moves (FighterLook3D properties) and a distance each should hit from.
const WAYS: Dictionary[StringName, float] = { &"forward": 150.0, &"back": 120.0, &"dash_forward": 300.0, &"dash_back": 130.0 }

var _failed: int = 0
var _passed: int = 0
var _match: Match3D
var _a: Fighter3D
var _b: Fighter3D
## What was heard since _hush, and in which physics frame: ["ninja/slash", 120].
var _heard: Array[Array] = []


func _ready() -> void:
	var only: String = ""
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("only="):
			only = arg.trim_prefix("only=")
	for part: String in PARTS:
		if only == "" or only == part:
			await call("_test_" + part)
	print("RESULT passed=%d failed=%d" % [_passed, _failed])
	get_tree().quit(_failed)


# --- Parts -------------------------------------------------------------------

## Every state and move needs a real skeletal clip of the right length, and
## feet that rest on the floor.
func _test_models() -> void:
	var clips: Array[StringName] = [&"idle", &"walk", &"walk_back", &"run", &"crouch", &"jump_rise", &"jump_apex",
		&"jump_fall", &"block", &"block_hit", &"hitstun", &"launched", &"lying", &"get_up", &"victory", &"backdash", &"block_low", &"block_low_hit",
		&"ultimate_pose", &"ultimate", &"step_left", &"step_right", &"roll_back", &"roll_forward", &"rising_kick", &"land"]
	for id: int in _wanted_fighters():
		await _begin(id, id, false)
		var data: FighterData = _a.data
		_check("%s: the select screen has the ultimate's name" % data.display_name, data.ultimate_name == _a.ultimate.display_name)
		var missing: Array[StringName] = []
		for clip: StringName in clips:
			if not _a.model.has_clip(clip):
				missing.append(clip)
		var moves: Array[MoveData] = data.lights.duplicate()
		moves.append_array([data.heavy, data.skill1, data.skill1_low, data.skill2, data.skill2_low, data.special])
		moves.append_array(_a.look.direction_moves())
		for move: MoveData in moves.duplicate():
			if move and move.follow_up:
				moves.append(move.follow_up)
		var worst: float = 0.0
		for move: MoveData in moves:
			if move == null:
				continue
			var clip: StringName = Fighter3D.clip_name_of(move)
			if not _a.model.has_clip(clip):
				missing.append(clip)
				continue
			for ending: String in ["_upper", "_lower"]:
				if not _a.model.has_clip(clip + ending):
					missing.append(clip + ending)
			var wanted: float = move.clip.frames.size() / move.clip.fps
			worst = maxf(worst, absf(_a.model.player.get_animation(clip).length - wanted))
		_check("%s has every clip, missing: %s" % [data.display_name, missing], missing.is_empty())
		_check("%s clip lengths match move timing (off by %.3fs)" % [data.display_name, worst], worst < 0.05)
		await _frames(20)
		var foot: float = minf(_a.model.bone_position(&"LeftFoot").y, _a.model.bone_position(&"RightFoot").y)
		_check("%s stands on the floor (ankle %.3f m)" % [data.display_name, foot], foot > 0.04 and foot < 0.2 and absf(_a.position.y) < 0.02)
		_check("%s stays on the fight plane" % data.display_name, _a.position.z == 0.0)
		var ahead: Vector3 = _a.model.global_basis.z
		_check("%s faces the opponent" % data.display_name, ahead.x > 0.8 and _b.model.global_basis.z.x < -0.8)
		var jump: float = await _worst_jump([&"run", &"lying", &"crouch", clips_of(moves)[0], &"jump_apex", clips_of(moves)[1], &"idle"])
		_check("%s never jumps from one clip to the next (%.3f m)" % [data.display_name, jump], jump < 0.02)
		await _end()

func clips_of(moves: Array[MoveData]) -> Array[StringName]:
	var names: Array[StringName] = []
	for move: MoveData in moves:
		if move:
			names.append(Fighter3D.clip_name_of(move))
	return names


## Swaps clips every few frames, also in the middle of a blend. How far a hand,
## foot or the head moves at the worst swap.
func _worst_jump(names: Array[StringName]) -> float:
	var worst: float = 0.0
	var bones: Array[StringName] = [&"LeftHand", &"RightHand", &"LeftFoot", &"RightFoot", &"Head"]
	for wanted: StringName in names:
		var before: Array[Vector3] = []
		for bone: StringName in bones:
			before.append(_a.model.bone_position(bone))
		_a.model._show(wanted)
		for i: int in bones.size():
			worst = maxf(worst, before[i].distance_to(_a.model.bone_position(bones[i])))
		await _frames(3)
	return worst


func _test_controls() -> void:
	await _begin(0, 0, false)
	for p: int in 2:
		var me: Fighter3D = _match.fighters[p]
		var tag: String = "p%d" % (p + 1)
		var toward: String = tag + ("_right" if p == 0 else "_left")
		var away: String = tag + ("_left" if p == 0 else "_right")
		await _place(600)
		var x: float = me.position.x
		await _hold(toward, 12)
		_check(tag + " walk", me.state == Fighter3D.State.WALK and (me.position.x - x) * me.facing > 20 * M)
		_key(toward, false)
		await _frames(20)
		await _tap(toward)
		await _hold(toward, 8)
		_check(tag + " double-tap run", me.state == Fighter3D.State.RUN and absf(me.velocity.x) > 400 * M)
		_key(toward, false)
		await _place(600)
		x = me.position.x
		await _tap(away)
		await _hold(away, 4)
		_check(tag + " double-tap back is a backdash", me.state == Fighter3D.State.BACKDASH and me.velocity.x * me.facing < 0.0)
		var ran: bool = false
		for i: int in 40:
			await _frames(1)
			ran = ran or me.state == Fighter3D.State.RUN
		_check(tag + " cannot run backwards", not ran and me.state == Fighter3D.State.WALK)
		_key(away, false)
		await _place(600)
		x = me.position.x
		await _tap(away)
		await _tap(away)
		await _frames(30)
		_check("%s backdash covers %.2f" % [tag, absf(me.position.x - x)], absf(me.position.x - x) > 110 * M and absf(me.position.x - x) < 260 * M)
		await _place(600)
		await _hold(tag + "_down", 12)
		_check(tag + " crouch", me.state == Fighter3D.State.CROUCH)
		_key(tag + "_down", false)
		await _frames(4)
		await _hold(tag + "_up", 12)
		_key(tag + "_up", false)
		await _frames(8)
		_check(tag + " jump", me.state == Fighter3D.State.JUMP and me.position.y > 60 * M)
		await _frames(60)
		_check(tag + " lands", me.state == Fighter3D.State.IDLE and absf(me.position.y) < 2 * M)
		for action: StringName in Fighter3D.ATTACK_STATES:
			await _place(600)
			me.meter = 0.0
			await _tap("%s_%s" % [tag, action])
			await _frames(2)
			var started: bool = me.state == Fighter3D.ATTACK_STATES[action]
			if action == &"special":
				_check(tag + " special refused without meter", not started)
				me.meter = 100.0
				await _tap("%s_%s" % [tag, action])
				await _frames(2)
				_check(tag + " special spends half the meter", me.state == Fighter3D.State.SPECIAL and me.meter == 50.0)
			else:
				_check("%s %s" % [tag, action], started)
		await _place(600)
		await _hold(away, 6)
		_check(tag + " back walks when safe", me.state == Fighter3D.State.WALK)
		_key(away, false)
	# Pause: Esc stops play, and clicks made while paused never attack.
	await _place(600)
	await _tap("pause")
	_check("esc pauses", get_tree().paused and _match.pause_menu.visible)
	await _tap("p1_light")
	await _tap("pause")
	await _frames(3)
	_check("esc resumes", not get_tree().paused)
	_check("paused click ignored", _a.state == Fighter3D.State.IDLE)
	await _end()


## Sidesteps: a tap on up or down. Who faces whom, and what hits whom.
func _test_steps() -> void:
	if 0 in _wanted_fighters():
		await _begin(0, 0, false)
		for p: int in 2:
			var me: Fighter3D = _match.fighters[p]
			var tag: String = "p%d" % (p + 1)
			for way: int in [-1, 1]:
				var key: String = tag + ("_up" if way < 0 else "_down")
				await _place(200)
				await _tap(key)
				await _frames(2)
				_check("%s tap steps" % key, me.is_stepping() and me.is_on_floor())
				await _frames(20)
				_check("%s moves %.2f m to its side" % [key, me.position.z], me.state == Fighter3D.State.IDLE and me.position.z * way > 0.85 and me.position.z * way < 1.1)
				_check("%s keeps facing the opponent" % key, _faces(me))
				await _place(200)
				await _hold(key, 12)
				_check("%s held does not step" % key, not me.is_stepping() and me.position.z == 0.0 and me.state == (Fighter3D.State.JUMP if way < 0 else Fighter3D.State.CROUCH))
				_key(key, false)
				await _frames(60)

		# The hit may follow almost at once, and lands.
		await _place(110)
		_key("p1_up", true)
		await _frames(2)
		_key("p1_up", false)
		_key("p1_light", true)
		var wait: int = 0
		while _a.state != Fighter3D.State.LIGHT and wait < 40:
			await _frames(1)
			wait += 1
		_key("p1_light", false)
		_check("step to hit takes %d frames" % wait, wait <= 10)
		await _frames(20)
		_check("the hit after a step lands", _b.health < Fighter3D.MAX_HEALTH)

		# The opponent keeps looking the old way for a moment, and misses.
		await _place(110)
		await _tap("p1_down")
		await _frames(2)
		_check("the opponent is late to turn", _b.is_turned_away() and not _faces(_b))
		await _tap("p2_light")
		await _frames(25)
		_check("their hit misses", _a.health == Fighter3D.MAX_HEALTH)
		await _frames(30)
		_check("then they turn by themselves", _faces(_b) and _faces(_a))
		await _place(110)
		await _tap("p2_heavy")
		await _tap("p1_up")
		await _frames(50)
		_check("a hit already on its way misses too", _a.health == Fighter3D.MAX_HEALTH)
		await _place(110)
		await _tap("p1_up")
		await _frames(45)
		await _tap("p2_heavy")
		await _frames(40)
		_check("once they have turned they hit again", _a.health < Fighter3D.MAX_HEALTH)

		# Both step: they keep facing each other and every hit lands.
		for other: String in ["p2_down", "p2_up"]:
			var how: String = "opposite ways" if other == "p2_down" else "the same way"
			for p: int in 2:
				var me: Fighter3D = _match.fighters[p]
				await _place(110)
				_key("p1_up", true)
				_key(other, true)
				await _frames(2)
				_key("p1_up", false)
				_key(other, false)
				await _frames(4)
				_check("stepping %s: nobody loses sight" % how, me.is_stepping() and me.opponent.is_stepping() and not me.is_turned_away())
				await _tap("p%d_skill1" % (p + 1))
				await _frames(25)
				_check("stepping %s: still face to face" % how, _faces(_a) and _faces(_b))
				await _frames(40)
				_check("stepping %s: p%d's hit lands" % [how, p + 1], me.opponent.health < Fighter3D.MAX_HEALTH)

		# The camera swings along and keeps both of them centred.
		await _place(200)
		for i: int in 4:
			await _tap("p1_up")
			await _frames(30)
		await _frames(60)
		var camera: FightCamera3D = _match.camera
		var middle: Vector2 = camera.unproject_position((_a.position + _b.position) / 2.0)
		var tilt: float = absf(_a.heading.dot(FightAxis.flat(camera.global_basis.z).normalized()))
		var turned: float = rad_to_deg(Vector3.RIGHT.angle_to(_match.axis.right))
		_check("after circling %.0f degrees the fight is centred (%.0f of 640)" % [turned, middle.x], turned > 60.0 and absf(middle.x - 640.0) < 12.0)
		_check("and seen from the side", tilt < 0.03 and camera.unproject_position(_a.position).x < camera.unproject_position(_b.position).x)
		var gap: float = _a.distance_to_opponent()
		await _hold("p1_right", 15)
		_key("p1_right", false)
		_check("right still means toward the opponent", _a.distance_to_opponent() < gap - 20.0)
		await _end()

	for id: int in _wanted_fighters():
		await _begin(id, 1, false)
		var wrong: PackedStringArray = []
		var tried: int = 0
		for action: StringName in [&"light", &"heavy", &"skill1", &"skill2", &"special"]:
			for low: bool in [false, true]:
				var move: MoveData = _a.data.get_move(action, low, 0)
				if move.escape_distance > 0.0 or move == _a.homing:
					continue
				await _place(110.0 if action in [&"light", &"heavy"] else clampf((move.ai_range.x + move.ai_range.y) / 2.0, 100.0, 420.0))
				_a.meter = 100.0
				_key("p1_down", low)
				await _frames(1)
				_key("p2_up", true)
				await _frames(1)
				_key("p1_" + action, true)
				await _frames(1)
				_key("p2_up", false)
				await _frames(2)
				_key("p1_" + action, false)
				_key("p1_down", false)
				await _frames(110)
				tried += 1
				if _b.health < Fighter3D.MAX_HEALTH:
					wrong.append("%s took %.1f" % [move.display_name, Fighter3D.MAX_HEALTH - _b.health])
		for way: StringName in WAYS:
			await _place(WAYS[way])
			await _strike(way, "light", "", true)
			await _frames(100)
			tried += 1
			if _b.health < Fighter3D.MAX_HEALTH:
				wrong.append("%s took %.1f" % [way, Fighter3D.MAX_HEALTH - _b.health])
		_check("%s: a step avoids %d attacks, wrong: %s" % [_a.data.display_name, tried, wrong], wrong.is_empty())
		await _test_homing()
		await _end()


## The homing skill hits someone who steps early, in the middle of the windup or
## at the last moment, to either side. It can still be blocked and jumped.
func _test_homing() -> void:
	var move: MoveData = _a.homing
	var label: String = "%s %s" % [_a.data.display_name, move.display_name]
	var low: bool = _a.look.homing.ends_with("_low")
	var button: String = "p1_" + _a.look.homing.trim_suffix("_low")
	var live: int = move.active_steps.x if move.active_steps.x >= 0 else move.spawn_steps[0]
	var windup: int = int(live / move.clip.fps * 60.0)
	var missed: PackedStringArray = []
	for key: String in ["p2_up", "p2_down"]:
		for wait: int in [0, windup / 2, windup]:
			await _place(clampf((move.ai_range.x + move.ai_range.y) / 2.0, 100.0, 420.0))
			_key("p1_down", low)
			await _frames(1)
			_key(button, true)
			await _frames(maxi(wait, 1))
			await _tap(key)
			await _frames(2)           # the step begins once the key is let go
			_key(button, false)
			_key("p1_down", false)
			var stepped: bool = _b.is_stepping() or _b.health < Fighter3D.MAX_HEALTH
			await _frames(130)
			if not stepped or _b.health == Fighter3D.MAX_HEALTH:
				missed.append("%s after %d" % [key, wait])
	_check("%s follows a step, missed: %s" % [label, missed], missed.is_empty())
	await _place(clampf((move.ai_range.x + move.ai_range.y) / 2.0, 100.0, 420.0))
	_key("p2_down" if low else "p2_right", true)
	_key("p1_down", low)
	await _frames(12 if low else 1)
	await _tap(button)
	_key("p1_down", false)
	await _frames(100)
	_key("p2_down" if low else "p2_right", false)
	var full: float = move.damage * move.hits if move.active_steps.x >= 0 else move.projectile.damage * move.projectile.hits
	var hurt: float = Fighter3D.MAX_HEALTH - _b.health
	_check("%s can be blocked (%.1f of %.1f)" % [label, hurt, full], hurt > 0.0 and hurt <= full * (Fighter3D.CHIP_RATIO + 0.02))
	if move.projectile:
		await _test_homing_sight(button, low, label)


## A homing shot flies straight until it is close, follows for a moment and then
## loses sight for good.
func _test_homing_sight(button: String, low: bool, label: String) -> void:
	await _place(900)
	_key("p1_down", low)
	await _frames(1)
	await _tap(button)
	_key("p1_down", false)
	var shots: Callable = func() -> Array: return _match.effect_root.get_children().filter(func(n: Node) -> bool: return n is Projectile3D and not n.is_queued_for_deletion())
	await _until(func() -> bool: return not shots.call().is_empty(), 60)
	var shot: Projectile3D = shots.call()[0]
	shot.data = shot.data.duplicate()
	shot.data.lifetime = 9.0
	var first: Vector3 = shot.line
	_b.position = shot.position + (shot.line * 500.0 + shot.line.cross(Vector3.UP) * 200.0) * M
	_b.position.y = 0.0
	await _frames(10)
	_check(label + " ignores someone far away", shot.line.is_equal_approx(first))
	# Always ahead of it and to the side, so it would turn for as long as it sees them.
	var ticks: int = 0
	for i: int in 120:
		_b.position = shot.position + (shot.line * 200.0 + shot.line.cross(Vector3.UP) * 90.0) * M
		_b.position.y = 0.0
		var before: Vector3 = shot.line
		await _frames(1)
		if not is_instance_valid(shot):
			break
		if not shot.line.is_equal_approx(before):
			ticks = i + 1
	_check("%s follows for %.2f s" % [label, ticks / 60.0], ticks >= 12 and ticks <= 36)


func _faces(fighter: Fighter3D) -> bool:
	return fighter.heading.dot(FightAxis.flat(fighter.opponent.position - fighter.position).normalized()) > 0.995


func _test_moves() -> void:
	for id: int in _wanted_fighters():
		await _begin(id, 0, false)
		var data: FighterData = _a.data
		var named: Dictionary[String, Array] = {
			"light": [&"light", false, 110.0], "heavy": [&"heavy", false, 110.0],
			"skill1": [&"skill1", false, 0.0], "skill1_low": [&"skill1", true, 0.0],
			"skill2": [&"skill2", false, 0.0], "skill2_low": [&"skill2", true, 0.0],
			"special": [&"special", false, 0.0],
		}
		for key: String in named:
			var action: StringName = named[key][0]
			var low: bool = named[key][1]
			var move: MoveData = data.get_move(action, low, 0)
			if low and move == data.get_move(action, false, 0):
				continue
			var gap: float = named[key][2]
			if gap == 0.0:
				gap = clampf((move.ai_range.x + move.ai_range.y) / 2.0, 100.0, 420.0)
			await _place(gap)
			_a.meter = 100.0
			var before: float = _b.health
			if low:
				await _hold("p1_down", 2)
			await _tap("p1_" + action)
			_key("p1_down", false)
			await _frames(100)
			var label: String = "%s %s (%s)" % [data.display_name, key, move.display_name]
			if move.escape_distance > 0.0:
				_check(label + " escapes", absf(_b.position.x - _a.position.x) > (gap + 100.0) * M)
			else:
				_check("%s hits for %.1f" % [label, before - _b.health], _b.health < before)
			await _settle()
			_check(label + " recovers", _a.state == Fighter3D.State.IDLE)
			if move.follow_up:
				await _test_throw("p1_" + action, move)
			if move.middle_only:
				await _place(gap)
				_key("p1_up", true)
				await _frames(1)
				await _tap("p1_" + action)
				_check(label + " stays a middle hit", _a.move == move and _a.hit_height == HitHeight.Kind.MIDDLE)
				_key("p1_up", false)
		await _test_catch()
		await _end()


## A grab that carries its victim: the slam only follows a catch, a block does
## not help, a jump does, and both come out of it on their feet.

## A special or ultimate that starts while the opponent is stunned always hits,
## however they try to get away, from close by and from afar.
func _test_catch() -> void:
	for ultimate: bool in [false, true]:
		var key: String = "ultimate" if ultimate else "special"
		var failed: PackedStringArray = []
		for gap: float in [110.0, 300.0, 560.0]:
			for answer: String in ["p2_right", "p2_up", "p2_down"]:
				await _place(gap)
				_b.receive_hit(_a.data.lights[0], _a.heading, _a)
				_a.meter = 100.0
				_key(answer, true)
				await _frames(10 if gap == 110.0 else 2)
				if not await _strikes("p1_" + key, answer):
					failed.append("%d %s" % [gap, answer])
		_check("%s: the %s hits whoever is stunned %s" % [_a.data.display_name, key, failed], failed.is_empty())
	# Pressed together with the hit that stuns, which is still landing.
	await _place(110)
	for button: String in ["light", "light", "light"]:
		await _mash_until_hit("p1_" + button)
	_a.meter = 100.0
	_check(_a.data.display_name + ": a special pressed with the third hit comes out and hits", await _strikes("p1_special", ""))


## Whether the attack takes health away without being blocked.
func _strikes(attack: String, held: String) -> bool:
	var before: float = _b.health
	_key(attack, true)
	await _frames(2)
	_key(attack, false)
	for i: int in 240:
		await _frames(1)
		if _b.health < before:
			break
	if held != "":
		_key(held, false)
	return _b.health < before and _b.state != Fighter3D.State.BLOCK


func _test_throw(button: String, grab: MoveData) -> void:
	var slam: MoveData = grab.follow_up
	var label: String = "%s %s" % [_a.data.display_name, grab.display_name]
	var held: Callable = func() -> bool: return _b.holder == _a
	await _place(260)
	_key("p2_right", true)
	await _tap(button)
	await _until(held, 60)
	_check(label + " catches a blocker", held.call() and _a.move == slam and _b.health == Fighter3D.MAX_HEALTH)
	_key("p2_right", false)
	var highest: float = 0.0
	var ticks: int = 0
	while held.call() and ticks < 90:
		if ticks == 10:
			_key("p2_light", true)
		highest = maxf(highest, _b.position.y)
		ticks += 1
		await _frames(1)
	_key("p2_light", false)
	var hurt: float = Fighter3D.MAX_HEALTH - _b.health
	_check("%s lifts (%.2f m) and slams for %.1f" % [label, highest, hurt], highest > 0.6 and hurt > slam.damage * 0.9)
	_check(label + " leaves them on the floor", _b.state == Fighter3D.State.KNOCKDOWN and _b.position.y < 0.1 and _b.model.clip == _b.data.lying)
	await _settle()
	_check(label + ": both get up", _a.state == Fighter3D.State.IDLE and _b.state == Fighter3D.State.IDLE and _b.is_on_floor() and _b.holder == null)
	await _place(260)
	_b.position.y = 1.2
	_b.velocity.y = 6.0
	await _tap(button)
	await _frames(70)
	_check(label + " misses someone in the air, no slam", _b.health == Fighter3D.MAX_HEALTH and _a.move == grab)
	# With the edge of the ring behind them.
	await _place(260)
	_a.position.x = Fighter3D.RING - 1.4
	_b.position.x = Fighter3D.RING - 0.2
	await _tap(button)
	await _frames(100)
	_check(label + " works at the edge", _b.health < Fighter3D.MAX_HEALTH and _b.position.length() <= Fighter3D.RING + 0.05)
	await _place(260)
	_b.health = 5.0
	await _tap(button)
	await _until(func() -> bool: return _b.state == Fighter3D.State.KO, 120)
	_check(label + " can end the round", _b.state == Fighter3D.State.KO and _b.holder == null and not _match.fighting)
	await _until(func() -> bool: return _match.fighting, 900)
	await _place(260)
	_b.health = 5.0
	_key("p2_right", true)
	await _tap(button)
	await _until(held, 60)
	_key("p2_right", false)
	await _frames(100)
	_check(label + " does not finish a blocker", _b.health == 1.0 and _match.fighting)


## Player 1 attacks while holding toward or away, out of a run or a backdash.
## With `stepping`, player 2 sidesteps at the same moment.
func _strike(way: StringName, button: String, aim: String = "", stepping: bool = false) -> void:
	var direction: String = "p1_right" if way in [&"forward", &"dash_forward"] else "p1_left"
	if way in [&"dash_forward", &"dash_back"]:
		await _tap(direction)
	_key(direction, true)
	await _frames(5 if way == &"dash_forward" else 3)
	if aim != "":
		_key(aim, true)
	if stepping:
		_key("p2_up", true)
	await _frames(1)
	_key("p1_" + button, true)
	await _frames(1)
	if stepping:
		_key("p2_up", false)
	await _until(func() -> bool: return _a.is_attacking(), 12)
	_key("p1_" + button, false)
	_key(direction, false)
	if aim != "":
		_key(aim, false)


## Direction moves: the right one for every input and both buttons, all of them
## hit, and the normal attacks stay reachable.
func _test_directions() -> void:
	for id: int in _wanted_fighters():
		await _begin(id, 0, false)
		var who: String = _a.data.display_name
		var names: Dictionary[String, bool] = {}
		for way: StringName in WAYS:
			var wanted: MoveData = _a.look.get(way)
			names[wanted.display_name] = true
			for button: String in ["light", "heavy"]:
				await _place(WAYS[way])
				await _strike(way, button)
				var got: MoveData = _a.move if _a.is_attacking() else null
				await _frames(100)
				var hurt: float = Fighter3D.MAX_HEALTH - _b.health
				_check("%s %s + %s is %s and hits for %.1f" % [who, way, button, wanted.display_name, hurt],
					got == wanted and hurt >= wanted.damage * wanted.hits * 0.9 if not wanted.projectile else got == wanted and hurt >= wanted.projectile.damage * 0.9)
			_check("%s %s recovers" % [who, way], _a.state == Fighter3D.State.IDLE)
		_check("%s has four different moves" % who, names.size() == 4)
		for button: String in ["light", "heavy"]:
			await _place(110)
			await _tap("p1_" + button)
			_check("%s plain %s is unchanged" % [who, button], _a.move == _a.data.get_move(button, false, 0))
		await _end()
	if 0 in _wanted_fighters():
		await _begin(0, 0, false)
		# Holding toward the opponent must not break a running combo.
		await _place(110)
		await _tap("p1_light")
		_key("p1_right", true)
		await _until(func() -> bool: return _a.has_connected(), 20)
		await _tap("p1_light")
		await _until(func() -> bool: return _a.move == _a.data.lights[1], 20)
		_check("a held direction does not interrupt the combo", _a.move == _a.data.lights[1])
		_key("p1_right", false)
		# A direction move that hits leads into a skill.
		await _place(110)
		await _strike(&"forward", "light")
		await _until(func() -> bool: return _a.has_connected(), 30)
		await _tap("p1_skill1")
		await _until(func() -> bool: return _a.state == Fighter3D.State.SKILL1, 20)
		_check("a direction move cancels into a skill", _a.state == Fighter3D.State.SKILL1)
		# In the air there are only the normal attacks.
		await _place(400)
		await _hold("p1_up", 12)
		_key("p1_up", false)
		await _frames(8)
		_key("p1_right", true)
		await _frames(2)
		await _tap("p1_light")
		_check("no direction move in the air", _a.move == _a.data.lights[0])
		_key("p1_right", false)
		# Skills still have to wait for the backdash to end.
		await _place(400)
		await _tap("p1_left")
		_key("p1_left", true)
		await _frames(3)
		await _tap("p1_skill1")
		_check("no skill out of a backdash", _a.state == Fighter3D.State.BACKDASH)
		_key("p1_left", false)
		# Right after the other one stepped aside, toward and away still work.
		await _place(140)
		await _tap("p2_up")
		await _frames(16)
		await _strike(&"back", "heavy")
		_check("back works after a step", _a.move == _a.look.back)
		await _end()


## Upper, middle and lower hits against every stance.
func _test_heights() -> void:
	const U: HitHeight.Kind = HitHeight.Kind.UPPER
	const MID: HitHeight.Kind = HitHeight.Kind.MIDDLE
	const L: HitHeight.Kind = HitHeight.Kind.LOWER
	const HIT: Fighter3D.HitResult = Fighter3D.HitResult.HIT
	const BLOCKED: Fighter3D.HitResult = Fighter3D.HitResult.BLOCKED
	const MISS: Fighter3D.HitResult = Fighter3D.HitResult.MISS
	if 0 in _wanted_fighters():
		await _begin(0, 0, false)
		# stance: [keys held by player 2, height above the floor, upper, middle, lower]
		var stances: Dictionary[String, Array] = {
			"standing still": [[], 0, HIT, HIT, HIT],
			"walking back": [["p2_right"], 0, BLOCKED, BLOCKED, HIT],
			"ducking": [["p2_down"], 0, MISS, HIT, BLOCKED],
			"ducking and holding back": [["p2_down", "p2_right"], 0, MISS, HIT, BLOCKED],
			"walking forward": [["p2_left"], 0, HIT, HIT, HIT],
			"low in a jump": [[], 60, HIT, HIT, MISS],
			"high in a jump": [[], 170, HIT, MISS, MISS],
		}
		for stance: String in stances:
			var row: Array = stances[stance]
			for kind: HitHeight.Kind in [U, MID, L]:
				await _place(400)
				for key: String in row[0]:
					_key(key, true)
				await _frames(12)
				if row[1] > 0:
					_b.position.y = row[1] * M
					await _frames(2)
				var got: Fighter3D.HitResult = _b.receive_hit(_a.data.heavy, _a.heading, _a, true, kind)
				_check("%s vs %s: %s" % [HitHeight.Kind.keys()[kind], stance, Fighter3D.HitResult.keys()[got]], got == row[2 + kind])
				for key: String in row[0]:
					_key(key, false)
				await _frames(50)
		# Direction pressed a moment before or after the attack.
		await _place(110)
		_key("p1_up", true)
		await _frames(3)
		await _tap("p1_light")
		_check("up then hit is an upper hit, not a jump", _a.state == Fighter3D.State.LIGHT and _a.hit_height == U and _a.is_on_floor())
		_key("p1_up", false)
		await _place(110)
		_key("p1_light", true)
		await _frames(2)
		_key("p1_down", true)
		await _frames(2)
		_check("hit then down is a lower hit", _a.state == Fighter3D.State.LIGHT and _a.hit_height == L)
		_key("p1_light", false)
		_key("p1_down", false)
		await _place(110)
		await _tap("p1_light")
		_check("plain hit is a middle hit", _a.hit_height == MID)
		await _end()

	for id: int in _wanted_fighters():
		await _begin(id, 1, false)
		var wrong: PackedStringArray = []
		var tried: int = 0
		for action: StringName in Fighter3D.ATTACK_STATES:
			for kind: HitHeight.Kind in [U, MID, L]:
				var move: MoveData = _a.data.get_move(action, kind == L, 0)
				if move.escape_distance > 0.0:
					continue
				for ducks: bool in [false, true]:
					var gap: float = 110.0 if action in [&"light", &"heavy"] else clampf((move.ai_range.x + move.ai_range.y) / 2.0, 100.0, 420.0)
					await _place(gap)
					_a.meter = 100.0
					var before: float = _b.health
					_key("p2_down", ducks)
					await _frames(12)
					var aim_key: String = "p1_up" if kind == U else "p1_down"
					_key(aim_key, kind != MID)
					await _frames(1)
					await _tap("p1_" + action)
					_key(aim_key, false)
					await _frames(100)
					_key("p2_down", false)
					var hurt: float = before - _b.health
					var full: float = move.damage * move.hits if move.active_steps.x >= 0 else 0.0
					if move.projectile:
						full += move.projectile.damage * move.projectile.hits * move.spawn_steps.size()
					if move.follow_up:
						full = move.follow_up.damage
					var landed: HitHeight.Kind = MID if move.middle_only else kind
					var blocked: bool = hurt <= full * (Fighter3D.CHIP_RATIO + 0.02)
					var ok: bool = hurt > 0.0
					if ducks and not move.is_grab:
						ok = hurt == 0.0 if landed == U else (hurt > 0.0 and not blocked if landed == MID else hurt > 0.0 and blocked)
					tried += 1
					if not ok:
						wrong.append("%s %s vs %s: %.1f" % [HitHeight.Kind.keys()[kind], move.display_name, "duck" if ducks else "stand", hurt])
		for way: StringName in WAYS:
			for kind: HitHeight.Kind in [U, MID, L]:
				for ducks: bool in [false, true]:
					await _place(WAYS[way])
					_key("p2_down", ducks)
					await _frames(12)
					await _strike(way, "light", {U: "p1_up", MID: "", L: "p1_down"}[kind])
					await _frames(100)
					_key("p2_down", false)
					var move: MoveData = _a.look.get(way)
					var source: HitData = move.projectile if move.projectile else move
					var hurt: float = Fighter3D.MAX_HEALTH - _b.health
					var blocked: bool = hurt <= source.damage * (Fighter3D.CHIP_RATIO + 0.02)
					var ok: bool = hurt > 0.0 and not blocked
					if ducks:
						ok = hurt == 0.0 if kind == U else (ok if kind == MID else hurt > 0.0 and blocked)
					tried += 1
					if not ok:
						wrong.append("%s %s vs %s: %.1f" % [HitHeight.Kind.keys()[kind], move.display_name, "duck" if ducks else "stand", hurt])
		_check("%s: %d attacks at all heights, wrong: %s" % [_a.data.display_name, tried, wrong], wrong.is_empty())
		await _end()


## Split meter, healing, and the ultimate of every fighter against every defence.
func _test_ultimate() -> void:
	if 0 in _wanted_fighters():
		await _begin(0, 0, false)
		for p: int in 2:
			var me: Fighter3D = _match.fighters[p]
			var tag: String = "p%d" % (p + 1)
			await _place(600)
			me.meter = 49.0
			await _tap(tag + "_special")
			_check(tag + " no special below half", me.state == Fighter3D.State.IDLE and me.meter == 49.0)
			me.meter = 50.0
			await _tap(tag + "_special")
			_check(tag + " special with one half", me.state == Fighter3D.State.SPECIAL and me.meter == 0.0)
			await _place(600)
			me.meter = 99.0
			await _tap(tag + "_ultimate")
			_check(tag + " no ultimate before the bar is full", me.state == Fighter3D.State.IDLE and me.meter == 99.0)
			me.meter = 100.0
			var foe: Fighter3D = me.opponent
			_key(("p2" if p == 0 else "p1") + "_down", true)
			await _frames(12)
			await _tap(tag + "_ultimate")
			await _frames(4)
			var clock: float = _match.time_left
			var where: Vector3 = foe.position
			_check(tag + " ultimate starts its cutscene", me.is_posing() and me.meter == 0.0 and foe.frozen and not _match.hud.root.visible)
			await _snap("ultimate_%s" % tag)
			await _frames(60)
			_check(tag + " everything else waits", me.is_posing() and _match.time_left == clock and foe.position == where)
			await _until(func() -> bool: return not me.is_posing(), 120)
			_key(("p2" if p == 0 else "p1") + "_down", false)
			await _frames(3)
			_check(tag + " play goes on", me.is_ultimate and not foe.frozen and foe.visible and _match.hud.root.visible and _match.time_left < clock)
		await _place(110)
		_a.health = 50.0
		await _tap("p1_light")
		await _frames(12)
		_check("a clean hit heals a little (%.2f)" % (_a.health - 50.0), is_equal_approx(_a.health, 50.0 + _a.move.damage * Fighter3D.LIFE_STEAL))
		await _place(110)
		_a.health = 50.0
		_key("p2_right", true)
		await _frames(2)
		await _tap("p1_light")
		await _frames(12)
		_key("p2_right", false)
		_check("a blocked hit heals nothing", _a.health == 50.0 and _b.health < Fighter3D.MAX_HEALTH)
		await _place(110)
		await _tap("p1_light")
		await _frames(12)
		_check("healing stops at full health", _a.health == Fighter3D.MAX_HEALTH)
		await _end()

	for id: int in _wanted_fighters():
		await _begin(id, 0, false)
		var wrong: PackedStringArray = []
		var name_tag: String = "%s, %s" % [_a.data.display_name, _a.ultimate.display_name]
		# stance: [health before, damage expected]
		var cases: Dictionary[String, Array] = {
			"stepping aside": [80.0, 0.0], "standing": [80.0, 48.0], "holding back": [80.0, 48.0], "ducking": [80.0, 48.0], "jumping": [80.0, 0.0],
			"close": [80.0, 48.0], "at 50 health": [50.0, 30.0], "just below 50": [49.0, 30.0], "at 31 health": [31.0, 30.0],
		}
		for stance: String in cases:
			await _place(130 if stance == "close" else 420)
			_a.meter = 100.0
			_b.health = cases[stance][0]
			await _tap("p1_ultimate")
			await _until(func() -> bool: return _a.is_ultimate and not _a.is_posing(), 200)
			var key: String = {"holding back": "p2_right", "ducking": "p2_down", "jumping": "p2_up", "stepping aside": "p2_up"}.get(stance, "")
			if key != "":
				_key(key, true)
			await _frames(3 if stance == "stepping aside" else 12)
			if stance in ["jumping", "stepping aside"]:
				_key(key, false)
			await _frames(75)
			if key != "":
				_key(key, false)
			var hurt: float = cases[stance][0] - _b.health
			if absf(hurt - float(cases[stance][1])) > 0.01:
				wrong.append("%s took %.1f" % [stance, hurt])
			await _settle()
			if _a.state != Fighter3D.State.IDLE:
				wrong.append("stuck after " + stance)
		_check("%s: 60%% from 50 health up, 30 below, unless jumped, wrong: %s" % [name_tag, wrong], wrong.is_empty())
		await _place(420)
		_a.meter = 100.0
		_b.health = 30.0
		await _tap("p1_ultimate")
		await _until(func() -> bool: return _b.state == Fighter3D.State.KO, 220)
		_check("%s finishes someone with 30 health" % _a.data.display_name, _b.state == Fighter3D.State.KO and _b.health == 0.0 and not _match.fighting)
		await _until(func() -> bool: return _match.fighting, 900)
		await _test_ultimate_answers()
		await _end()


## Blocking an ultimate still hurts but never kills, and whoever steps around it
## can hit back at once.
func _test_ultimate_answers() -> void:
	var name_tag: String = "%s, %s" % [_a.data.display_name, _a.ultimate.display_name]
	for left: float in [30.0, 5.0]:
		await _place(420)
		_a.meter = 100.0
		_b.health = left
		await _tap("p1_ultimate")
		await _until(func() -> bool: return _a.is_ultimate and not _a.is_posing(), 200)
		_key("p2_right", true)
		await _frames(90)
		_key("p2_right", false)
		_check("%s leaves a blocker with %.0f health alive (%.1f)" % [name_tag, left, _b.health], _b.health == 1.0 and _match.fighting)
		await _until(func() -> bool: return _match.fighting, 900)
	for when: String in ["during", "after"]:
		await _place(110)
		_a.meter = 100.0
		_a.health = 100.0
		await _tap("p1_ultimate")
		await _until(func() -> bool: return _a.is_ultimate and not _a.is_posing(), 200)
		await _tap("p2_up")
		await _until(func() -> bool: return _b._step_left <= Fighter3D.STEP_TIME - Fighter3D.STEP_CANCEL, 30)
		if when == "after":
			await _until(func() -> bool: return _a.model.step > _a._last_live_step(), 60)
		# Some charge far past: kept beside them, because this is not about reach.
		var side: Vector3 = FightAxis.flat(_b.position - _a.position).normalized()
		var struck: bool = false
		for i: int in 16:
			_key("p2_light", i < 2)
			_b.position = Vector3(_a.position.x, 0.0, _a.position.z) + side * 105.0 * M
			struck = struck or (_a.health < 100.0 and _a.is_ultimate)
			await _frames(1)
		_check("%s: hitting back %s it lands (%.1f)" % [name_tag, when, 100.0 - _a.health], struck and _b.health == Fighter3D.MAX_HEALTH)
		await _frames(60)


func _test_combat() -> void:
	await _begin(0, 0, false)
	await _place(110)
	await _tap("p1_light")
	await _frames(9)
	_check("one light hit does not stun", _b.state == Fighter3D.State.IDLE and _b.health < Fighter3D.MAX_HEALTH)
	_check("hit fills both meters", _a.meter > 0.0 and _b.meter > 0.0)
	await _test_attack_delay()
	await _place(110)
	_b.meter = 0.0
	_key("p2_right", true)
	await _frames(1)
	await _tap("p1_heavy")
	await _frames(16)
	_check("holding back blocks", _b.state == Fighter3D.State.BLOCK)
	_check("block takes chip only (%.1f)" % (Fighter3D.MAX_HEALTH - _b.health), _b.health < Fighter3D.MAX_HEALTH and _b.health > Fighter3D.MAX_HEALTH - 3.0)
	_check("block fills meter", _b.meter > 0.0)
	await _frames(40)
	_key("p2_right", false)
	await _place(110)
	_b.health = 0.5
	_key("p2_right", true)
	await _frames(1)
	await _tap("p1_heavy")
	await _frames(30)
	_check("chip cannot finish a blocker", _b.health > 0.0 and _match.fighting)
	var grab: HitData = _a.data.heavy.duplicate()
	grab.is_grab = true
	for blocks: bool in [true, false]:
		await _place(400)
		_key("p2_right", blocks)
		await _frames(2)
		_b.health = 5.0
		_b.receive_hit(grab, _a.heading, _a, true)
		_check("a grab on someone who %s leaves %.0f of 5 health" % ["blocks" if blocks else "does not block", _b.health], _b.health == (1.0 if blocks else 0.0))
	_key("p2_right", false)
	await _until(func() -> bool: return _match.fighting, 900)
	_key("p2_right", false)
	await _place(110)
	for i: int in 3:
		await _tap("p1_light")
		await _frames(14)
	_check("three-hit light chain (%.1f)" % (Fighter3D.MAX_HEALTH - _b.health), _b.health < Fighter3D.MAX_HEALTH - 10.0)
	await _place(1000)
	_a.position.x = 900 * M
	_b.position.x = 700 * M
	await _hold("p1_right", 90)
	_key("p1_right", false)
	_check("wall stops fighters", _a.position.x <= 1000.0 * M)
	_check("auto-facing after swap", _a.facing == -1 and _b.facing == 1)
	await _end()
	await _test_sets()


## Light and heavy attacks stun only as the third clean one in a row.
func _test_sets() -> void:
	const STUNNED: Fighter3D.State = Fighter3D.State.HITSTUN
	await _begin(0, 0, false)
	for last: String in ["light", "heavy"]:
		await _place(110)
		var seen: Array[bool] = []
		for button: String in ["light", "light", last]:
			await _mash_until_hit("p1_" + button)
			await _frames(1)
			seen.append(_b.state == STUNNED)
		_check("light, light, %s: only the third stuns %s" % [last, seen], seen == ([false, false, true] as Array[bool]))
	await _place(110)
	var spot: float = _b.position.x
	await _tap("p1_heavy")
	var stunned: bool = false
	for i: int in 60:
		await _frames(1)
		stunned = stunned or _b.state == STUNNED
	_check("a heavy alone pushes (%.2f m) and does not stun" % (_b.position.x - spot), not stunned and _b.health < Fighter3D.MAX_HEALTH and _b.position.x > spot + 0.1)
	# The victim's own attack goes on.
	await _place(110)
	await _tap("p2_heavy")
	await _tap("p1_light")
	await _frames(40)
	_check("a light hit does not stop an attack", _b.health < Fighter3D.MAX_HEALTH and _a.health < Fighter3D.MAX_HEALTH)
	var hit: Callable = func(number: int) -> void: _b.receive_hit(_a.data.lights[0], _a.heading, _a, true, HitHeight.Kind.MIDDLE, false, number)
	await _place(400)
	for i: int in 3:
		hit.call(1)
	_check("one attack that connects three times counts once", _b.state == Fighter3D.State.IDLE)
	await _place(400)
	hit.call(11)
	hit.call(12)
	await _frames(80)
	hit.call(13)
	_check("the row is forgotten after a second", _b.state == Fighter3D.State.IDLE and _b._combo == 1)
	await _place(400)
	hit.call(21)
	hit.call(22)
	_key("p2_right", true)
	await _frames(12)
	hit.call(23)
	_check("the third one is blocked", _b.state == Fighter3D.State.BLOCK)
	_key("p2_right", false)
	await _frames(30)
	hit.call(24)
	_check("a block starts the row again", _b.state != STUNNED)
	await _place(400)
	_b.receive_hit(_a.data.skill2, _a.heading, _a, true)
	_check("a skill still knocks down", _b.state == Fighter3D.State.KNOCKDOWN)
	await _end()
	# Belal's heavy launches, but only as the third hit. Then a heavy that is a shot.
	await _begin(5, 0, false)
	await _place(110)
	await _tap("p1_heavy")
	await _until(func() -> bool: return _b.health < Fighter3D.MAX_HEALTH, 60)
	await _frames(2)
	_check("a launching heavy alone leaves them standing", not _b.is_down())
	await _place(110)
	for button: String in ["light", "light", "heavy"]:
		await _mash_until_hit("p1_" + button)
	await _frames(2)
	_check("as the third hit it launches", _b.is_down())
	await _end()
	await _begin(8, 0, false)
	await _place(200)
	await _tap("p1_heavy")
	await _until(func() -> bool: return _b.health < Fighter3D.MAX_HEALTH, 60)
	await _frames(2)
	_check("a heavy shot alone does not stun", _b.health < Fighter3D.MAX_HEALTH and _b.state == Fighter3D.State.IDLE)
	await _end()
	# Mo's Elbow Strike stays on the floor and stuns long enough to go on hitting.
	await _begin(4, 0, false)
	await _place(200)
	var highest: Array[float] = [0.0]
	await _tap("p1_skill1")
	await _until(func() -> bool:
		highest[0] = maxf(highest[0], _a.position.y)
		return _b.health < Fighter3D.MAX_HEALTH, 60)
	await _frames(2)
	_check("the elbow strike stays on the floor (%.2f m)" % highest[0], highest[0] < 0.05)
	_check("and stuns", _b.state == STUNNED)
	var after_elbow: float = _b.health
	await _until(func() -> bool: return _a.state == Fighter3D.State.IDLE and _a._attack_delay <= 0.0, 90)
	_check("and Mo can attack again first (%.2f s left)" % _b._stun, _b.state == STUNNED)
	await _tap("p1_light")
	await _until(func() -> bool: return _b.health < after_elbow or _b.state != STUNNED, 60)
	_check("in time for a jab", _b.health < after_elbow)
	await _end()


func _mash_until_hit(action: String) -> void:
	var before: float = _b.health
	for i: int in 12:
		await _tap(action)
		await _frames(1)
		if _b.health < before:
			return


## Knocks player 2 down and waits until they could get up.
func _knock_down(gap: float) -> void:
	await _place(400)
	_b.receive_hit(_a.data.skill2, _a.heading, _a, true)
	await _until(func() -> bool: return _b.lying_time() > 0.0, 200)
	_a.position = _b.position - _a.heading * gap * M
	_b.health = 100.0
	await _frames(2)


## Staying down, the three ways up, and what reaches someone on the floor.
func _test_floor() -> void:
	await _begin(0, 0, false)
	await _knock_down(300)
	await _frames(240)
	_check("nobody gets up unasked", _b.is_lying())
	await _tap("p2_up")
	await _until(func() -> bool: return not _b.is_down(), 60)
	_check("up stands", _b.state == Fighter3D.State.IDLE and _b._grace > 0.0)
	await _frames(20)
	_check("getting up neither jumps nor steps", _b.state == Fighter3D.State.IDLE and _b.is_on_floor())
	await _knock_down(300)
	_key("p2_up", true)
	await _frames(40)
	_check("holding up does not jump afterwards", _b.state == Fighter3D.State.IDLE)
	_key("p2_up", false)
	for way: String in ["left", "right"]:
		await _knock_down(300)
		var from: float = _b.position.x
		await _tap("p2_" + way)
		_check(way + " rolls", _b.state == Fighter3D.State.ROLL)
		var got: Fighter3D.HitResult = _b.receive_hit(_a.data.skill2, _a.heading, _a, true, HitHeight.Kind.LOWER)
		await _until(func() -> bool: return _b.state != Fighter3D.State.ROLL, 60)
		var moved: float = _b.position.x - from
		_check("rolls %s by %.2f m, safely, and stands" % [way, moved], got == Fighter3D.HitResult.MISS and absf(moved) > 1.5
			and signf(moved) == (-1.0 if way == "left" else 1.0) and _b.state == Fighter3D.State.IDLE)
	for button: String in ["light", "heavy"]:
		await _knock_down(100)
		_a.health = 100.0
		var gap: float = _a.distance_to_opponent()
		await _tap("p2_" + button)
		_check(button + " kicks from the floor", _b.move == Fighter3D.RISING_KICK and _b.is_attacking())
		await _until(func() -> bool: return _b.state == Fighter3D.State.IDLE, 90)
		_check("the kick hits (%.1f), pushes to %.0f and stands" % [100.0 - _a.health, _a.distance_to_opponent()],
			_a.health < 100.0 and _a.distance_to_opponent() > gap + 60.0 and _b.state == Fighter3D.State.IDLE and _a.state != Fighter3D.State.HITSTUN)
	# What lands on someone lying down.
	for aim: String in ["", "p1_up", "p1_down"]:
		for button: String in ["light", "heavy"]:
			await _knock_down(100)
			if aim != "":
				_key(aim, true)
				await _frames(1)
			await _tap("p1_" + button)
			if aim != "":
				_key(aim, false)
			await _frames(45)
			var hurt: float = 100.0 - _b.health
			var full: float = _a.data.get_move(button, false, 0).damage
			var low: bool = aim == "p1_down"
			_check("%s %s on the floor: %.1f" % [{"": "middle", "p1_up": "upper", "p1_down": "lower"}[aim], button, hurt],
				_b.is_lying() and (hurt > full * 0.3 and hurt <= full * 0.51 if low else hurt == 0.0))
	await _knock_down(100)
	const LOW: HitHeight.Kind = HitHeight.Kind.LOWER
	var grab: HitData = _a.data.lights[0].duplicate()
	grab.is_grab = true
	_check("grabs miss", _b.receive_hit(grab, _a.heading, _a, true, LOW) == Fighter3D.HitResult.MISS)
	_check("ultimates miss", _b.receive_hit(_a.ultimate, _a.heading, _a, true, HitHeight.Kind.MIDDLE, true) == Fighter3D.HitResult.MISS)
	for id: String in ["soldier:dash_forward", "elemental:back"]:
		var sweep: MoveData = load("res://assets/fighters/3d/%s.tres" % id.get_slice(":", 0)).get(id.get_slice(":", 1))
		_check(sweep.display_name + " reaches the floor", _b.receive_hit(sweep, _a.heading, _a, true) == Fighter3D.HitResult.HIT)
	_check("a launching sweep does not bounce them", _b.is_lying())
	await _knock_down(100)
	_b.receive_hit(_a.data.heavy, _a.heading, _a, true, LOW)
	await _tap("p2_up")
	await _frames(12)
	_check("a hit on the floor does not keep them there", not _b.is_lying())
	await _knock_down(100)
	_b.health = 1.0
	_b.receive_hit(_a.data.heavy, _a.heading, _a, true, LOW)
	await _frames(3)
	_check("a hit on the floor can end the round", _b.state == Fighter3D.State.KO and not _match.fighting)
	await _until(func() -> bool: return _match.fighting, 900)
	# The winner gets up for the pose.
	await _knock_down(300)
	_a.health = 10.0
	_match.time_left = 0.02
	await _until(func() -> bool: return _b.state == Fighter3D.State.VICTORY, 400)
	_check("whoever wins on the floor stands up", _b.state == Fighter3D.State.VICTORY)
	await _end()


## Mashing a missed attack: every new one waits for the pause.
func _test_attack_delay() -> void:
	await _place(600)
	var shortest: int = 999
	var waited: int = 0
	var attacks: int = 0
	var before: Fighter3D.State = _a.state
	for i: int in 150:
		_key("p1_light", i % 4 < 2)
		await _frames(1)
		if _a.state == Fighter3D.State.LIGHT and before != Fighter3D.State.LIGHT:
			attacks += 1
			if attacks > 1:
				shortest = mini(shortest, waited)
		waited = 0 if _a.state == Fighter3D.State.LIGHT else waited + 1
		before = _a.state
	_key("p1_light", false)
	_check("mashing waits between attacks (%d attacks, %d frames apart)" % [attacks, shortest], attacks > 2 and shortest >= 11 and shortest <= 18)
	await _place(110)
	_a.meter = 0.0
	await _tap("p1_light")
	await _frames(12)
	_check("one light hit fills %.2f meter" % _a.meter, is_equal_approx(_a.meter, _a.move.damage * Fighter3D.METER_HIT))


func _test_rounds() -> void:
	await _begin(0, 0, false)
	await _place(110)
	_b.health = 1.0
	await _tap("p1_heavy")
	await _frames(20)
	_check("KO state", _b.state == Fighter3D.State.KO and not _match.fighting)
	await _until(func() -> bool: return _match.wins[0] == 1, 400)
	_check("round won", _match.wins[0] == 1)
	await _until(func() -> bool: return _match.fighting, 600)
	_check("round 2 starts with full health", _match.round_number == 2 and _b.health == Fighter3D.MAX_HEALTH)
	_a.health = 40.0
	_match.time_left = 0.05
	await _until(func() -> bool: return _match.wins[1] == 1, 600)
	_check("timeout goes to the healthier fighter", _match.wins[1] == 1)
	await _until(func() -> bool: return _match.fighting, 600)
	_match.time_left = 0.05
	await _until(func() -> bool: return not _match.fighting, 60)
	await _until(func() -> bool: return _match.fighting, 900)
	_check("draw is replayed", _match.wins[0] == 1 and _match.wins[1] == 1 and _match.fighting)
	await _place(110)
	_b.health = 1.0
	await _tap("p1_light")
	await _until(func() -> bool: return _match.finished, 900)
	_check("match ends with result screen", _match.finished and _match.result_screen.visible)
	_check("winner celebrates", _a.state == Fighter3D.State.VICTORY)
	await _end()


## What a stage may cost all around: surfaces (each is a draw, about a third of
## them in view) and triangles, the crowd included. In the order of Game.STAGES.
const STAGE_SURFACES: Array[int] = [80, 114]
const STAGE_TRIANGLES: Array[int] = [36000, 130000]


func _test_stages() -> void:
	for i: int in Game.STAGES.size():
		var stage: Arena3D = (load(Game.STAGES[i]["scene"]) as PackedScene).instantiate()
		add_child(stage)
		await _frames(2)
		var surfaces: int = 0
		var triangles: int = 0
		var bare: Array[String] = []
		for node: Node in stage.find_children("*", "GeometryInstance3D", true, false):
			var mesh: Mesh = null
			var copies: int = 1
			if node is MeshInstance3D:
				mesh = (node as MeshInstance3D).mesh
			elif node is MultiMeshInstance3D:
				mesh = (node as MultiMeshInstance3D).multimesh.mesh
				copies = (node as MultiMeshInstance3D).multimesh.instance_count
			if mesh == null:
				continue
			surfaces += mesh.get_surface_count()
			triangles += mesh.get_faces().size() / 3 * copies
			for surface: int in mesh.get_surface_count():
				var look: Material = (node as GeometryInstance3D).material_override
				if look == null:
					look = mesh.surface_get_material(surface)
				if look == null or not look.resource_path.begins_with("res://assets/3d/"):
					bare.append("%s/%d" % [node.name, surface])
		var title: String = Game.STAGES[i]["name"]
		_check("%s has at most %d surfaces (%d)" % [title, STAGE_SURFACES[i], surfaces], surfaces > 0 and surfaces <= STAGE_SURFACES[i])
		_check("%s has at most %d triangles (%d)" % [title, STAGE_TRIANGLES[i], triangles], triangles <= STAGE_TRIANGLES[i])
		_check("%s: everything has its material, not: %s" % [title, bare.slice(0, 5)], bare.is_empty())
		_check("%s has props that can make way for the camera (%d)" % [title, stage.yard.get_child_count()], stage.yard.get_child_count() >= 20)
		var floors: Array[Node] = stage.find_children("*", "CollisionShape3D", true, false)
		_check("%s has a floor to stand on" % title, floors.size() == 1 and (floors[0] as CollisionShape3D).shape is WorldBoundaryShape3D)
		stage.queue_free()
		await _frames(2)


## Every move has its sounds, and they are heard when it is used: the swing no
## later than the hit, a shot for every projectile, the impact with the damage.
func _test_sounds() -> void:
	for id: int in _wanted_fighters():
		await _begin(id, 0, false)
		_match.sounds.played.connect(_on_sound)
		var data: FighterData = _a.data
		var folder: String = data.resource_path.get_file().get_basename()
		var missing: PackedStringArray = []
		var moves: Array[MoveData] = data.lights.duplicate()
		moves.append_array([data.heavy, data.skill1, data.skill1_low, data.skill2, data.skill2_low, data.special, _a.ultimate])
		moves.append_array(_a.look.direction_moves())
		for move: MoveData in moves.duplicate():
			if move and move.follow_up:
				moves.append(move.follow_up)
		for move: MoveData in moves:
			if move == null:
				continue
			var sound: String = "%s/%s" % [folder, "ultimate" if move == _a.ultimate else String(Fighter3D.clip_name_of(move))]
			for ending: String in _endings_of(move):
				if not _match.sounds.has_sound(sound + ending):
					missing.append(sound + ending)
		if not _match.sounds.has_sound(folder + "/ultimate_pose"):
			missing.append(folder + "/ultimate_pose")
		_check("%s has every sound, missing: %s" % [data.display_name, missing], missing.is_empty())

		await _place(110)
		_hush()
		for i: int in 40:
			if _a.move == data.lights.back():
				break
			_b.position = _a.position + _a.heading * 110.0 * M
			await _tap("p1_light")
		await _frames(60)
		for light: MoveData in data.lights:
			_check_heard(folder, light)
		var named: Dictionary[String, MoveData] = { "heavy": data.heavy, "skill1": data.skill1, "skill2": data.skill2, "special": data.special }
		for action: String in named:
			await _hear(folder, named[action], action, false)
		await _hear(folder, data.skill1_low, "skill1", true)
		await _hear(folder, data.skill2_low, "skill2", true)
		for way: StringName in WAYS:
			await _place(WAYS[way])
			_hush()
			await _strike(way, "heavy")
			await _frames(100)
			_check_heard(folder, _a.look.get(way))
		await _place(420)
		_a.meter = 100.0
		_hush()
		await _tap("p1_ultimate")
		await _frames(4)
		_check("%s ultimate builds up during the cutscene" % data.display_name, _a.is_posing() and _count(folder + "/ultimate_pose") == 1)
		await _frames(200)
		_check_heard(folder, _a.ultimate)
		await _settle()
		await _end()
	if 0 in _wanted_fighters():
		await _test_shared_sounds()


func _test_shared_sounds() -> void:
	await _begin(0, 2, false)
	_match.sounds.played.connect(_on_sound)
	await _place(110)
	_hush()
	_key("p2_right", true)
	await _frames(2)
	await _tap("p1_light")
	await _frames(20)
	_key("p2_right", false)
	_check("a shield is heard instead of the hit", _count("common/block_shield") == 1 and _count("ninja/slash_hit") == 0)
	await _place(110)
	_hush()
	_key("p1_left", true)
	await _frames(2)
	await _tap("p2_light")
	await _frames(20)
	_key("p1_left", false)
	_check("a block is heard instead of the hit", _count("common/block_1") + _count("common/block_2") + _count("common/block_3") == 1 and _count("elemental/gust_palm_hit") == 0)
	await _place(500)
	_hush()
	await _tap("p1_up")
	await _frames(30)
	_check("sidestep is heard once", _count("common/step") == 1)
	await _hold("p1_up", 12)
	_key("p1_up", false)
	await _frames(80)
	_check("jump and landing are heard once", _count("common/jump") == 1 and _count("common/land") == 1)
	await _knock_down(110)
	_check("a fall is heard", _count("common/fall") == 1)
	_hush()
	await _tap("p2_light")
	await _frames(30)
	_check("the rising kick is heard", _count("common/rising_kick") == 1)
	# A height chosen a moment late starts the attack again, but not its sound.
	await _place(500)
	_hush()
	_key("p1_heavy", true)
	await _frames(2)
	_key("p1_up", true)
	await _frames(40)
	_key("p1_heavy", false)
	_key("p1_up", false)
	_check("a late height does not double the swing", _match.sounds.voices_of("ninja/heavy_strike") <= 1)
	# A car or bomb that hits the floor is still heard.
	await _end()
	await _begin(3, 0, false)
	_match.sounds.played.connect(_on_sound)
	await _place(1100)
	_hush()
	await _hold("p1_down", 2)
	await _tap("p1_skill1")
	_key("p1_down", false)
	await _frames(130)
	_check("a grenade that hits nobody explodes once", _count("soldier/grenade_hit") == 1 and _b.health == Fighter3D.MAX_HEALTH)
	await _place(110)
	_hush()
	_b.health = 1.0
	await _tap("p1_heavy")
	await _frames(30)
	_check("a K.O. is heard once", _count("death") == 1)
	await _until(func() -> bool: return _match.fighting, 900)
	_check("nobody lands when a round starts", _count("common/land") == 0)
	_check("the next round is announced", _count("common/round") == 1 and _count("common/fight") == 1)
	await _end()

	var before: float = Sfx.volume
	var full: bool = Game.setting("video", "fullscreen", false)
	Sfx.set_volume(0.5)
	var bus: int = AudioServer.get_bus_index(Sfx.BUS)
	_check("half volume is quieter, not silent", bus > 0 and AudioServer.get_bus_volume_linear(bus) < 0.5 and not AudioServer.is_bus_mute(bus))
	Sfx.set_volume(0.0)
	_check("no volume is silence", AudioServer.is_bus_mute(bus))
	_check("volume is remembered next to the other settings", Game.setting("audio", "volume", 1.0) == 0.0 and Game.setting("video", "fullscreen", false) == full)
	Sfx.set_volume(before)


## Player 1 uses a skill or heavy attack from a distance it hits at.
func _hear(folder: String, move: MoveData, action: String, low: bool) -> void:
	if move == null:
		return
	var gap: float = 110.0 if action == "heavy" else clampf((move.ai_range.x + move.ai_range.y) / 2.0, 100.0, 420.0)
	await _place(gap)
	_a.meter = 100.0
	_hush()
	if low:
		await _hold("p1_down", 2)
	await _tap("p1_" + action)
	_key("p1_down", false)
	await _frames(110)
	_check_heard(folder, move)
	if move.follow_up:
		_check_heard(folder, move.follow_up)


func _endings_of(move: MoveData) -> PackedStringArray:
	var endings: PackedStringArray = [""]
	if move.projectile:
		endings.append("_shot")
	if move.projectile or move.active_steps.x >= 0:
		endings.append("_hit")
	return endings


func _check_heard(folder: String, move: MoveData) -> void:
	var sound: String = "%s/%s" % [folder, "ultimate" if move == _a.ultimate else String(Fighter3D.clip_name_of(move))]
	var wrong: PackedStringArray = []
	var endings: PackedStringArray = _endings_of(move)
	if _count(sound) != 1:
		wrong.append("swing %d times" % _count(sound))
	if "_shot" in endings and _count(sound + "_shot") != move.spawn_steps.size():
		wrong.append("%d of %d shots" % [_count(sound + "_shot"), move.spawn_steps.size()])
	if "_hit" in endings:
		if _count(sound + "_hit") == 0:
			wrong.append("no impact")
		elif _frame_of(sound + "_hit") < _frame_of(sound):
			wrong.append("impact before the swing")
		elif move.damage > 0.0 and _frame_of("hurt") >= 0 and not _heard.any(func(entry: Array) -> bool:
				return entry[0] == "hurt" and entry[1] == _frame_of(sound + "_hit")):
			wrong.append("impact without damage")
	_check("%s is heard, wrong: %s" % [sound, wrong], wrong.is_empty())


func _on_sound(sound: String) -> void:
	_heard.append([sound, Engine.get_physics_frames()])


func _on_hurt(current: float, _maximum: float) -> void:
	if current < Fighter3D.MAX_HEALTH:
		_heard.append(["hurt", Engine.get_physics_frames()])


func _hush() -> void:
	_heard.clear()
	if not _b.health_changed.is_connected(_on_hurt):
		_b.health_changed.connect(_on_hurt)


func _count(sound: String) -> int:
	return _heard.filter(func(entry: Array) -> bool: return entry[0] == sound).size()


func _frame_of(sound: String) -> int:
	for entry: Array in _heard:
		if entry[0] == sound:
			return entry[1]
	return -1


## Every pairing fights itself with two AIs. Also a rough balance report.
func _test_ai() -> void:
	var chance: int = 7
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("seed="):
			chance = int(arg.trim_prefix("seed="))
	seed(chance)
	var wins: Dictionary[int, int] = {}
	var used: Dictionary[String, int] = {}
	for i: int in _wanted_fighters():
		for k: int in Game.roster.size():
			await _begin(i, k, true)
			var brain: AIController3D = AIController3D.new()
			_a.controller.queue_free()
			_a.controller = brain
			_a.add_child(brain)
			brain.body = _a
			brain.enabled = true
			var blocks: int = 0
			var ticks: int = 0
			var last: Array[Fighter3D.State] = [Fighter3D.State.IDLE, Fighter3D.State.IDLE]
			while _match.fighting and ticks < 6200:
				await get_tree().physics_frame
				ticks += 1
				for p: int in 2:
					var now: Fighter3D = _match.fighters[p]
					if now.state != last[p]:
						last[p] = now.state
						if now.is_attacking():
							var name_key: String = "%s/%s" % [now.data.display_name, now.move.display_name]
							used[name_key] = used.get(name_key, 0) + 1
						elif now.state == Fighter3D.State.BLOCK:
							blocks += 1
			var winner: int = _match._round_winner()
			var who: int = [i, k][winner] if winner >= 0 else -1
			wins[who] = wins.get(who, 0) + 1
			print("  %s vs %s: %.0fs, health %.0f / %.0f, blocks %d" % [
				_a.data.display_name, _b.data.display_name, ticks / 60.0, _a.health, _b.health, blocks])
			_check("AI round %d-%d finishes" % [i, k], not _match.fighting and ticks > 200)
			await _end()
	print("  wins by roster index: ", wins)
	print("  moves used: ", used)


## Clicks through menu > select > match > pause > menu, and rematch, like a player.
func _test_menus() -> void:
	var tree: SceneTree = get_tree()
	reparent.call_deferred(tree.root)   # survive the scene changes below
	await _frames(3)
	tree.current_scene = null
	Game.go_to(Game.MAIN_MENU)
	await _until(func() -> bool: return _scene_is("MainMenu"), 60)
	await _snap("menu_main")
	_check("first entry has the glow", _focused() == "Fight")
	await _tap("p1_down")
	await _tap("p1_down")
	_check("S moves down the menu", _focused() == "Training")
	await _snap("menu_main_moved")
	await _tap("p1_up")
	await _tap("p1_up")
	await _tap("p1_up")
	_check("W wraps to the last entry", _focused() == "Quit")
	await _click("Buttons/Controls")
	_check("controls panel opens", (tree.current_scene.get_node(^"ControlsPanel") as Control).visible)
	await _snap("menu_controls")
	var slider: HSlider = tree.current_scene.get_node(^"ControlsPanel/Center/Panel/Box/Settings/Slider")
	var loud: float = Sfx.volume
	_check("the slider shows the volume", is_equal_approx(slider.value, loud * 100.0))
	slider.value = 40.0
	_check("the slider sets the volume", is_equal_approx(Sfx.volume, 0.4))
	slider.value = loud * 100.0
	await _tap("ui_up")
	_check("the keyboard reaches the slider", _focused() == "Slider")
	await _tap("ui_up")
	_check("and the fullscreen button above it", _focused() == "Fullscreen")
	await _click("ControlsPanel/Center/Panel/Box/Close")
	await _click("Buttons/Fight")
	await _until(func() -> bool: return _scene_is("CharacterSelect"), 60)
	_check("fight opens character select", _scene_is("CharacterSelect"))
	await _test_menu_keys()
	await _click("Modes/TwoPlayer")
	_check("2 player mode", not Game.vs_ai)
	await _click_node(tree.current_scene.get_node(^"Cards").get_child(3) as Control)
	await _click_node(tree.current_scene.get_node(^"Cards").get_child(1) as Control)
	_check("both fighters picked", Game.picks[0] == 3 and Game.picks[1] == 1)
	var stage: Label = tree.current_scene.get_node(^"Stage/Name")
	await _click("Stage")
	_check("the stage button picks the next stage", Game.stage == 1 and stage.text == (Game.STAGES[1]["name"] as String).to_upper())
	await _click("StageNext")
	_check("the arrows change the stage, too", Game.stage == 2 % Game.STAGES.size())
	await _click("StageBefore")
	_check("and back again", Game.stage == 1)
	_check("every button can be reached with the keys %s" % [_unreachable()], _unreachable().is_empty())
	await _snap("menu_select")
	await _click("Fight")
	await _until(func() -> bool: return _scene_is("Match3D"), 60)
	_check("the fight is on the picked stage", not _current_match().find_children("*", "Cage3D", false, false).is_empty())
	_check("match starts in 2P", _scene_is("Match3D") and _current_match().fighters[1].controller is PlayerController)
	await _until(func() -> bool: return _current_match().fighting, 300)
	await _tap("pause")
	await _snap("menu_pause")
	await _click("PauseMenu/Dim/Center/Panel/Box/Buttons/resume")
	await _frames(3)
	_check("no button keeps the focus in a fight", get_viewport().gui_get_focus_owner() == null)
	_check("resume click does not attack", not tree.paused and _current_match().fighters[0].state == Fighter3D.State.IDLE)
	_current_match().wins = [1, 0] as Array[int]
	_current_match().fighters[1].health = 0.0
	_current_match().time_left = 0.01
	await _until(func() -> bool: return _current_match().finished, 900)
	await _frames(10)
	await _snap("menu_result")
	var old: int = _current_match().get_instance_id()
	await _click("ResultScreen/Dim/Center/Panel/Box/Buttons/rematch")
	await _until(func() -> bool: return _scene_is("Match3D") and tree.current_scene.get_instance_id() != old, 60)
	_check("rematch keeps fighters, resets score", _current_match().wins[0] == 0 and _current_match().fighters[0].data == Game.roster[3])
	await _until(func() -> bool: return _current_match().fighting, 300)
	await _tap("pause")
	await _click("PauseMenu/Dim/Center/Panel/Box/Buttons/select")
	await _until(func() -> bool: return _scene_is("CharacterSelect"), 60)
	_check("pause to character select", _scene_is("CharacterSelect") and not tree.paused)
	await _click("Modes/VsAI")
	await _click("Fight")
	await _until(func() -> bool: return _scene_is("Match3D"), 60)
	_check("vs AI match", _current_match().fighters[1].controller is AIController3D)
	await _tap("pause")
	await _click("PauseMenu/Dim/Center/Panel/Box/Buttons/menu")
	await _until(func() -> bool: return _scene_is("MainMenu"), 60)
	_check("back to main menu", _scene_is("MainMenu"))
	await _click("Buttons/VersusAI")
	await _until(func() -> bool: return _scene_is("CharacterSelect"), 60)
	_check("versus ai entry", Game.vs_ai and not Game.training)
	await _click("Back")
	await _until(func() -> bool: return _scene_is("MainMenu"), 60)
	await _click("Buttons/CharacterSelect")
	await _until(func() -> bool: return _scene_is("CharacterSelect"), 60)
	_check("character select entry", _scene_is("CharacterSelect") and not Game.training)
	await _click("Back")
	await _until(func() -> bool: return _scene_is("MainMenu"), 60)
	await _click("Buttons/Training")
	await _until(func() -> bool: return _scene_is("CharacterSelect"), 60)
	_check("training entry", Game.training and not (tree.current_scene.get_node(^"Modes") as Control).visible)
	_check("training: every button can be reached with the keys %s" % [_unreachable()], _unreachable().is_empty())
	await _snap("menu_select_training")
	await _click("Fight")
	await _until(func() -> bool: return _scene_is("Match3D"), 60)
	await _until(func() -> bool: return _current_match().fighting, 300)
	var arena: Match3D = _current_match()
	var me: Fighter3D = arena.fighters[0]
	var dummy: Fighter3D = arena.fighters[1]
	await _frames(70)
	_check("training starts with a full meter", me.meter == 100.0)
	me.position.x = dummy.position.x - 110.0 * M
	var spot: float = dummy.position.x
	await _tap("p1_heavy")
	await _frames(30)
	_check("dummy takes damage (%.1f)" % (Fighter3D.MAX_HEALTH - dummy.health), dummy.health < Fighter3D.MAX_HEALTH)
	await _snap("training")
	await _frames(150)
	_check("dummy recovers and stays put", dummy.health == Fighter3D.MAX_HEALTH and not dummy.is_attacking() and dummy.position.x >= spot)
	_check("training has no time limit", arena.fighting and arena.time_left == Match3D.ROUND_TIME)
	me.position.x = dummy.position.x - 110.0 * M
	await _frames(2)
	await _tap("p1_heavy")
	dummy.health = 1.0
	await _frames(40)
	_check("a KO restarts training", not arena.fighting and arena.wins[0] == 0)
	await _until(func() -> bool: return arena.fighting, 300)
	_check("everyone is back on their feet", dummy.health == Fighter3D.MAX_HEALTH and dummy.state == Fighter3D.State.IDLE)
	await _tap("pause")
	await _click("PauseMenu/Dim/Center/Panel/Box/Buttons/menu")
	await _until(func() -> bool: return _scene_is("MainMenu"), 60)
	Game.training = false


## WASD on the select screen, and what a chosen button does.
func _test_menu_keys() -> void:
	var cards: Node = get_tree().current_scene.get_node(^"Cards")
	var last: int = cards.get_child_count() - 1
	(cards.get_child(0) as Control).grab_focus()
	await _tap("p1_right")
	_check("D goes to the next fighter", _focus_owner() == cards.get_child(1))
	await _tap("p1_left")
	await _tap("p1_left")
	_check("A goes back, and around to the last one", _focus_owner() == cards.get_child(last))
	await _tap("p1_up")
	_check("W goes to the row above", _focus_owner().get_parent() == cards and _focus_owner().get_index() < 5)
	await _tap("p1_down")
	await _tap("p1_down")
	_check("S goes down to the buttons", _focused() in ["Back", "Fight"])
	await _tap("p1_up")
	_check("and W back up to the fighters", _focus_owner().get_parent() == cards)
	var plate: Button = get_tree().current_scene.get_node(^"Panel1/Pick")
	await _click_node(plate)
	_check("a panel's button says CHANGE and leads to its fighter", plate.text == "CHOOSING"
		and (get_tree().current_scene.get_node(^"Panel2/Pick") as Button).text == "CHANGE" and _focus_owner() == cards.get_child(Game.picks[0]))
	var back: Button = get_tree().current_scene.get_node(^"Back")
	var mouse: InputEventMouseMotion = InputEventMouseMotion.new()
	mouse.position = get_viewport().get_final_transform() * back.get_global_rect().get_center()
	mouse.global_position = mouse.position
	mouse.relative = Vector2(5, 0)
	Input.parse_input_event(mouse)
	await _frames(30)
	_check("the button under the mouse is chosen and grows", _focus_owner() == back and back.offset_transform_scale.x > 1.03)
	(cards.get_child(0) as Control).grab_focus()
	mouse = mouse.duplicate()
	mouse.position = Vector2(2, 2)
	mouse.global_position = mouse.position
	Input.parse_input_event(mouse)
	await _frames(60)
	_check("and shrinks back when left", back.offset_transform_scale == Vector2.ONE and not back.offset_transform_enabled)


func _focus_owner() -> Control:
	return get_viewport().gui_get_focus_owner()


## Buttons of this screen that the arrow keys never get to from where the focus is.
func _unreachable() -> Array[String]:
	var seen: Array[Control] = [get_viewport().gui_get_focus_owner()]
	for from: Control in seen:
		for side: Side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
			var next: Control = from.find_valid_focus_neighbor(side)
			if next and next not in seen:
				seen.append(next)
	var missing: Array[String] = []
	for button: Node in get_tree().current_scene.find_children("*", "Button", true, false):
		if (button as Button).is_visible_in_tree() and button not in seen:
			missing.append(String(button.name))
	return missing


func _focused() -> String:
	var owner_now: Control = get_viewport().gui_get_focus_owner()
	return String(owner_now.name) if owner_now else ""


func _scene_is(wanted: String) -> bool:
	var scene: Node = get_tree().current_scene
	return scene != null and scene.is_node_ready() and scene.name == wanted


func _current_match() -> Match3D:
	return get_tree().current_scene as Match3D


func _click(path: String) -> void:
	await _click_node(get_tree().current_scene.get_node(path) as Control)


func _click_node(target: Control) -> void:
	await get_tree().process_frame
	var event: InputEventMouseButton = InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.position = get_viewport().get_final_transform() * target.get_global_rect().get_center()
	event.global_position = event.position
	for pressed: bool in [true, false]:
		event = event.duplicate()
		event.pressed = pressed
		Input.parse_input_event(event)
		await _frames(2)


## Saves a screenshot when run in a window with snaps=<folder>.
func _snap(file: String) -> void:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("snaps="):
			await get_tree().create_timer(0.4).timeout      # the curtain opens
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(arg.trim_prefix("snaps=") + "/" + file + ".png")


# --- Helpers -----------------------------------------------------------------

func _wanted_fighters() -> Array[int]:
	var ids: Array[int] = []
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("ids="):
			for id: String in arg.trim_prefix("ids=").split(","):
				ids.append(int(id))
	if ids.is_empty():
		ids.assign(range(Game.roster.size()))
	return ids


func _begin(p1: int, p2: int, ai: bool) -> void:
	Game.picks = [p1, p2]
	Game.vs_ai = ai
	_match = load(MATCH).instantiate()
	_match.process_mode = Node.PROCESS_MODE_PAUSABLE   # this test node never pauses
	add_child(_match)
	_a = _match.fighters[0]
	_b = _match.fighters[1]
	await _until(func() -> bool: return _match.fighting, 300)


func _end() -> void:
	_match.queue_free()
	Engine.time_scale = 1.0
	await _frames(3)


## Fresh standing start with a given gap.
func _place(gap: float) -> void:
	await _settle()
	for node: Node in _match.effect_root.get_children():
		node.queue_free()
	_match.time_left = Match3D.ROUND_TIME       # long parts must not run into the timeout
	_a.reset(-gap / 2.0, 1)
	_b.reset(gap / 2.0, -1)
	await _frames(4)


## Waits until both stand still. Nobody gets up by themselves, so this presses up.
func _settle() -> void:
	for i: int in 200:
		for p: int in 2:
			if _match.fighters[p].lying_time() > 0.0:
				await _tap("p%d_up" % (p + 1))
		if _a.state == Fighter3D.State.IDLE and _b.state == Fighter3D.State.IDLE:
			return
		await get_tree().physics_frame


func _until(condition: Callable, limit: int) -> void:
	for i: int in limit:
		if condition.call():
			return
		await get_tree().physics_frame


func _frames(count: int) -> void:
	for i: int in count:
		await get_tree().physics_frame


func _tap(action: String) -> void:
	await _hold(action, 2)
	_key(action, false)
	await _frames(1)


func _hold(action: String, count: int) -> void:
	_key(action, true)
	await _frames(count)


func _key(action: String, pressed: bool) -> void:
	var event: InputEvent = InputMap.action_get_events(action)[0].duplicate()
	event.set(&"pressed", pressed)
	if not action.begins_with("ui_"):          # those only listen to the real keyboard
		event.device = 0
	Input.parse_input_event(event)


func _check(label: String, ok: bool) -> void:
	if ok:
		_passed += 1
	else:
		_failed += 1
	print("%s %s" % ["ok  " if ok else "FAIL", label])
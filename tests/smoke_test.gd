extends Node
## Automated check of the whole game, driven by real key and mouse events.
## godot --headless --path . --fixed-fps 60 res://tests/smoke_test.tscn [-- only=<part> ids=0,4]
## ids limits the models, moves and ai parts to some roster entries (as player 1).
## Exit code = number of failed checks.

const PARTS: Array[String] = ["controls", "moves", "combat", "rounds", "ai", "menus"]

var _failed: int = 0
var _passed: int = 0
var _match: Match
var _a: Fighter
var _b: Fighter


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

func _test_controls() -> void:
	await _begin(0, 0, false)
	for p: int in 2:
		var me: Fighter = _match.fighters[p]
		var tag: String = "p%d" % (p + 1)
		var toward: String = tag + ("_right" if p == 0 else "_left")
		var away: String = tag + ("_left" if p == 0 else "_right")
		await _place(600)
		var x: float = me.position.x
		await _hold(toward, 12)
		_check(tag + " walk", me.state == Fighter.State.WALK and (me.position.x - x) * me.facing > 20)
		_key(toward, false)
		await _frames(20)
		await _tap(toward)
		await _hold(toward, 8)
		_check(tag + " double-tap run", me.state == Fighter.State.RUN and absf(me.velocity.x) > 400)
		_key(toward, false)
		await _place(600)
		x = me.position.x
		await _tap(away)
		await _hold(away, 4)
		_check(tag + " double-tap back is a backdash", me.state == Fighter.State.BACKDASH and me.velocity.x * me.facing < 0.0)
		var ran: bool = false
		for i: int in 40:
			await _frames(1)
			ran = ran or me.state == Fighter.State.RUN
		_check(tag + " cannot run backwards", not ran and me.state == Fighter.State.WALK)
		_key(away, false)
		await _place(600)
		x = me.position.x
		await _tap(away)
		await _tap(away)
		await _frames(30)
		_check("%s backdash covers %.2f" % [tag, absf(me.position.x - x)], absf(me.position.x - x) > 110 and absf(me.position.x - x) < 260)
		await _place(600)
		await _hold(tag + "_down", 6)
		_check(tag + " crouch", me.state == Fighter.State.CROUCH)
		_key(tag + "_down", false)
		await _frames(4)
		await _tap(tag + "_up")
		await _frames(8)
		_check(tag + " jump", me.state == Fighter.State.JUMP and me.position.y < -60)
		await _frames(60)
		_check(tag + " lands", me.state == Fighter.State.IDLE and absf(me.position.y) < 2)
		for action: StringName in Fighter.ATTACK_STATES:
			await _place(600)
			me.meter = 0.0
			await _tap("%s_%s" % [tag, action])
			await _frames(2)
			var started: bool = me.state == Fighter.ATTACK_STATES[action]
			if action == &"special":
				_check(tag + " special refused without meter", not started)
				me.meter = 100.0
				await _tap("%s_%s" % [tag, action])
				await _frames(2)
				_check(tag + " special spends meter", me.state == Fighter.State.SPECIAL and me.meter == 0.0)
			else:
				_check("%s %s" % [tag, action], started)
		await _place(600)
		await _hold(away, 6)
		_check(tag + " back walks when safe", me.state == Fighter.State.WALK)
		_key(away, false)
	# Pause: Esc stops play, and clicks made while paused never attack.
	await _place(600)
	await _tap("pause")
	_check("esc pauses", get_tree().paused and _match.pause_menu.visible)
	await _tap("p1_light")
	await _tap("pause")
	await _frames(3)
	_check("esc resumes", not get_tree().paused)
	_check("paused click ignored", _a.state == Fighter.State.IDLE)
	await _end()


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
				_check(label + " escapes", absf(_b.position.x - _a.position.x) > gap + 100.0)
			else:
				_check("%s hits for %.1f" % [label, before - _b.health], _b.health < before)
			await _settle()
			_check(label + " recovers", _a.state == Fighter.State.IDLE)
		await _end()


func _test_combat() -> void:
	await _begin(0, 0, false)
	await _place(110)
	await _tap("p1_light")
	await _frames(9)
	_check("light causes hitstun", _b.state == Fighter.State.HITSTUN)
	_check("hit fills both meters", _a.meter > 0.0 and _b.meter > 0.0)
	await _test_attack_delay()
	await _place(110)
	_b.meter = 0.0
	_key("p2_right", true)
	await _frames(1)
	await _tap("p1_heavy")
	await _frames(16)
	_check("holding back blocks", _b.state == Fighter.State.BLOCK)
	_check("block takes chip only (%.1f)" % (100.0 - _b.health), _b.health < 100.0 and _b.health > 97.0)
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
	_key("p2_right", false)
	await _place(110)
	for i: int in 3:
		await _tap("p1_light")
		await _frames(14)
	_check("three-hit light chain (%.1f)" % (100.0 - _b.health), _b.health < 90.0)
	await _place(1000)
	_a.position.x = 900
	_b.position.x = 700
	await _hold("p1_right", 90)
	_key("p1_right", false)
	_check("wall stops fighters", _a.position.x <= 1000.0)
	_check("auto-facing after swap", _a.facing == -1 and _b.facing == 1)
	await _end()


## Mashing a missed attack: every new one waits for the pause.
func _test_attack_delay() -> void:
	await _place(600)
	var shortest: int = 999
	var waited: int = 0
	var attacks: int = 0
	var before: Fighter.State = _a.state
	for i: int in 150:
		_key("p1_light", i % 4 < 2)
		await _frames(1)
		if _a.state == Fighter.State.LIGHT and before != Fighter.State.LIGHT:
			attacks += 1
			if attacks > 1:
				shortest = mini(shortest, waited)
		waited = 0 if _a.state == Fighter.State.LIGHT else waited + 1
		before = _a.state
	_key("p1_light", false)
	_check("mashing waits between attacks (%d attacks, %d frames apart)" % [attacks, shortest], attacks > 2 and shortest >= 11 and shortest <= 18)
	await _place(110)
	_a.meter = 0.0
	await _tap("p1_light")
	await _frames(12)
	_check("one light hit fills %.2f meter" % _a.meter, is_equal_approx(_a.meter, _a.move.damage * Fighter.METER_HIT))


func _test_rounds() -> void:
	await _begin(0, 0, false)
	await _place(110)
	_b.health = 1.0
	await _tap("p1_heavy")
	await _frames(20)
	_check("KO state", _b.state == Fighter.State.KO and not _match.fighting)
	await _until(func() -> bool: return _match.wins[0] == 1, 400)
	_check("round won", _match.wins[0] == 1)
	await _until(func() -> bool: return _match.fighting, 600)
	_check("round 2 starts with full health", _match.round_number == 2 and _b.health == 100.0)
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
	_check("winner celebrates", _a.state == Fighter.State.VICTORY)
	await _end()


## Every pairing fights itself with two AIs. Also a rough balance report.
func _test_ai() -> void:
	seed(7)
	var wins: Dictionary[int, int] = {}
	var used: Dictionary[String, int] = {}
	for i: int in _wanted_fighters():
		for k: int in Game.roster.size():
			await _begin(i, k, true)
			var brain: AIController = AIController.new()
			_a.controller.queue_free()
			_a.controller = brain
			_a.add_child(brain)
			brain.enabled = true
			var blocks: int = 0
			var ticks: int = 0
			var last: Array[Fighter.State] = [Fighter.State.IDLE, Fighter.State.IDLE]
			while _match.fighting and ticks < 6200:
				await get_tree().physics_frame
				ticks += 1
				for p: int in 2:
					var now: Fighter = _match.fighters[p]
					if now.state != last[p]:
						last[p] = now.state
						if now.is_attacking():
							var name_key: String = "%s/%s" % [now.data.display_name, now.move.display_name]
							used[name_key] = used.get(name_key, 0) + 1
						elif now.state == Fighter.State.BLOCK:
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
	Game.match_scene = Game.MATCH_2D
	Game.go_to(Game.MAIN_MENU)
	await _until(func() -> bool: return _scene_is("MainMenu"), 60)
	await _snap("menu_main")
	await _click("Buttons/Controls")
	_check("controls panel opens", (tree.current_scene.get_node(^"ControlsPanel") as Control).visible)
	await _snap("menu_controls")
	await _click("ControlsPanel/Center/Panel/Box/Close")
	await _click("Buttons/Fight")
	await _until(func() -> bool: return _scene_is("CharacterSelect"), 60)
	_check("fight opens character select", _scene_is("CharacterSelect"))
	await _click("Modes/TwoPlayer")
	_check("2 player mode", not Game.vs_ai)
	await _click_node(tree.current_scene.get_node(^"Cards").get_child(3) as Control)
	await _click_node(tree.current_scene.get_node(^"Cards").get_child(1) as Control)
	_check("both fighters picked", Game.picks[0] == 3 and Game.picks[1] == 1)
	await _snap("menu_select")
	await _click("Fight")
	await _until(func() -> bool: return _scene_is("Match"), 60)
	_check("match starts in 2P", _scene_is("Match") and _current_match().fighters[1].controller is PlayerController)
	await _until(func() -> bool: return _current_match().fighting, 300)
	await _tap("pause")
	await _snap("menu_pause")
	await _click("PauseMenu/Dim/Center/Panel/Box/Buttons/resume")
	await _frames(3)
	_check("resume click does not attack", not tree.paused and _current_match().fighters[0].state == Fighter.State.IDLE)
	_current_match().wins = [1, 0] as Array[int]
	_current_match().fighters[1].health = 0.0
	_current_match().time_left = 0.01
	await _until(func() -> bool: return _current_match().finished, 900)
	await _frames(10)
	await _snap("menu_result")
	var old: int = _current_match().get_instance_id()
	await _click("ResultScreen/Dim/Center/Panel/Box/Buttons/rematch")
	await _until(func() -> bool: return _scene_is("Match") and tree.current_scene.get_instance_id() != old, 60)
	_check("rematch keeps fighters, resets score", _current_match().wins[0] == 0 and _current_match().fighters[0].data == Game.roster[3])
	await _until(func() -> bool: return _current_match().fighting, 300)
	await _tap("pause")
	await _click("PauseMenu/Dim/Center/Panel/Box/Buttons/select")
	await _until(func() -> bool: return _scene_is("CharacterSelect"), 60)
	_check("pause to character select", _scene_is("CharacterSelect") and not tree.paused)
	await _click("Modes/VsAI")
	await _click("Fight")
	await _until(func() -> bool: return _scene_is("Match"), 60)
	_check("vs AI match", _current_match().fighters[1].controller is AIController)
	await _tap("pause")
	await _click("PauseMenu/Dim/Center/Panel/Box/Buttons/menu")
	await _until(func() -> bool: return _scene_is("MainMenu"), 60)
	_check("back to main menu", _scene_is("MainMenu"))


func _scene_is(wanted: String) -> bool:
	var scene: Node = get_tree().current_scene
	return scene != null and scene.is_node_ready() and scene.name == wanted


func _current_match() -> Match:
	return get_tree().current_scene as Match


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
	_match = load(Game.MATCH_2D).instantiate()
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
	_a.reset(-gap / 2.0, 1)
	_b.reset(gap / 2.0, -1)
	await _frames(4)


func _settle() -> void:
	await _until(func() -> bool:
		return _a.state == Fighter.State.IDLE and _b.state == Fighter.State.IDLE, 200)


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
	event.device = 0
	Input.parse_input_event(event)


func _check(label: String, ok: bool) -> void:
	if ok:
		_passed += 1
	else:
		_failed += 1
	print("%s %s" % ["ok  " if ok else "FAIL", label])
extends Node
## One player of an online evening. Two of these, each in a process of its own, meet
## through a room server and go through everything: room, picks, a fight, a rematch, other
## fighters, another fight, and the end. Runs in real time, so without --fixed-fps:
##   node tools/room_server/local.js 8787
##   godot --headless --max-fps 60 --path . res://tests/online_3d.tscn -- server=ws://127.0.0.1:8787 role=host folder=<folder>
##   godot --headless --max-fps 60 --path . res://tests/online_3d.tscn -- server=ws://127.0.0.1:8787 role=guest folder=<folder>
## The folder is for the code of the room and for what each of them has seen of the fights.
## snaps=<folder> saves pictures of the screens (in a window, without --headless).
## end=leave (default), quit (the guest's game is gone without a word) or dark (the room server is, too)
## Exit code = number of failed checks.

const Masher: GDScript = preload("res://tests/rollback_3d.gd")

var _args: Dictionary[String, String] = {"role": "host", "folder": "", "end": "leave", "expect": "", "seconds": "12"}
var _passed: int = 0
var _failed: int = 0
var _fight: int = 0
## The match that was last made ready, and how many so far.
var _last: int = 0
var _prepared: int = 0
var _masher: RefCounted
var _seen: FileAccess


func _ready() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if "=" in arg:
			_args[arg.get_slice("=", 0)] = arg.trim_prefix(arg.get_slice("=", 0) + "=")
	var is_host: bool = _args["role"] == "host"
	var file: String = _args["folder"] + "/code.txt"
	_seen = FileAccess.open("%s/%s.txt" % [_args["folder"], _args["role"]], FileAccess.WRITE)
	reparent.call_deferred(get_tree().root)
	get_tree().physics_frame.connect(_before_tick)
	await get_tree().process_frame
	await get_tree().process_frame
	get_tree().current_scene = null

	Game.go_to(Online.MENU)
	await _screen("OnlineMenu")
	await _snap("online_start")
	_check("every button can be reached with the keys %s" % [_unreachable()], _unreachable().is_empty())
	if is_host:
		_press("Center/Panel/Box/Start/Create")
		_check("a room has a code", await _until(func() -> bool: return Online.stage == Online.Stage.WAITING, 8.0) and Online.code.length() == 5)
		_check("which is on the screen", (_node("Center/Panel/Box/Room/Code") as Label).text == Online.code)
		await _snap("online_room")
		FileAccess.open(file, FileAccess.WRITE).store_string(Online.code)
	else:
		await _wrong_code()
		await _until(func() -> bool: return FileAccess.file_exists(file) and FileAccess.get_file_as_string(file).length() == 5, 15.0)
		await _type(FileAccess.get_file_as_string(file).to_lower())
		_press("Center/Panel/Box/Start/Row/Join")
	_check("both meet at character select", await _screen("CharacterSelect", 15.0))
	_check("on their own sides", Game.side == (0 if is_host else 1) and Online.is_together())

	await _choose(4 if is_host else 6, is_host)
	_check("both see the same picks and stage %s %d" % [Game.picks, Game.stage], Game.picks == [4, 6] and Game.stage == 1)
	await _play()
	if is_host:
		await _wait(1.0)
		_press("ResultScreen/Dim/Center/Panel/Box/Buttons/rematch")
		_snap("online_again")
	else:
		_check("the friend's wish for a rematch is seen", await _until(func() -> bool: return "rematch" in _match().result_screen.detail.text, 8.0))
		_press("ResultScreen/Dim/Center/Panel/Box/Buttons/rematch")
	await _play()
	if not is_host:
		_press("ResultScreen/Dim/Center/Panel/Box/Buttons/select")
	_check("both go back to character select", await _screen("CharacterSelect", 8.0))
	await _choose(8 if is_host else 2, is_host)
	_check("other fighters %s" % [Game.picks], Game.picks == [8, 2])
	await _last_fight(is_host)
	_seen.close()
	Online.leave()
	print("RESULT passed=%d failed=%d" % [_passed, _failed])
	get_tree().quit(_failed)


func _wrong_code() -> void:
	await _type("wasd2")
	_check("the field takes W, A, S and D as letters", (_node("Center/Panel/Box/Start/Row/Code") as LineEdit).text == "WASD2")
	_press("Center/Panel/Box/Start/Row/Join")
	_check("a wrong code is explained", await _until(func() -> bool: return "no room" in (_node("Center/Panel/Box/Status") as Label).text, 8.0))
	_check("and one can try again", (_node("Center/Panel/Box/Start") as Control).visible)


## With real key events.
func _type(text: String) -> void:
	var field: LineEdit = _node("Center/Panel/Box/Start/Row/Code")
	field.clear()
	field.grab_focus()
	await get_tree().process_frame
	await get_tree().process_frame
	for letter: String in text:
		var event: InputEventKey = InputEventKey.new()
		event.unicode = letter.unicode_at(0)
		event.physical_keycode = OS.find_keycode_from_string(letter.to_upper())
		event.keycode = event.physical_keycode
		event.pressed = true
		Input.parse_input_event(event)
		event = event.duplicate()
		event.pressed = false
		Input.parse_input_event(event)
		await get_tree().process_frame


func _choose(pick: int, is_host: bool) -> void:
	await _wait(0.5)
	(_node("Cards").get_child(pick) as Button).pressed.emit()
	if is_host and Game.stage == 0:
		_press("Stage")
	await _snap("online_select")
	_check("the guest cannot change the stage", is_host or (_node("Stage") as Button).disabled)
	await _wait(0.8 if is_host else 2.0)
	_press("Fight")
	_check("ready is final", (_node("Fight") as Button).disabled)
	if is_host:
		await _snap("online_ready")


## A short fight: each has won a round, and both are weak. Notes down every tick.
func _play() -> void:
	await _begin()
	var fight: Match3D = _match()
	var began: int = Time.get_ticks_msec()
	_check("fight %d ends" % _fight, await _until(func() -> bool: return fight.result_screen.visible, 110.0))
	var winner: int = 0 if fight.wins[0] > fight.wins[1] else 1
	_check("with the right words (%s)" % fight.result_screen.title.text, fight.result_screen.title.text == ("VICTORY" if winner == Game.side else "DEFEAT"))
	_report(fight, began)
	await _snap("online_result")


func _begin() -> void:
	_fight += 1
	_check("fight %d begins" % _fight, await _until(func() -> bool: return _prepared == _fight, 25.0))


## Right before the first tick, at the same moment for both.
func _before_tick() -> void:
	var fight: Match3D = _match()
	if fight == null or not fight.is_prepared or fight.online == null or fight.online._tick > 0 or fight.get_instance_id() == _last:
		return
	_last = fight.get_instance_id()
	_prepared += 1
	var number: int = _prepared
	_masher = Masher.Masher.new()
	_masher.dice.seed = number * 10 + Game.side
	fight.online._sample = _masher.keys
	fight.online.on_certain = func(tick: int, state: Array) -> void: _seen.store_line("%d %d %d" % [number, tick, fight.online._number_of(state)])
	if number < 3:
		fight.wins = [1, 1] as Array[int]
		fight.time_left = 14.0
		for fighter: Fighter3D in fight.fighters:
			fighter.health = 38.0


func _report(fight: Match3D, began: int) -> void:
	print("     fight %d: %d ticks in %.1f s, %s, played again %d times, at most %d ticks and %.1f ms, repaired %d" % [_fight, fight.online._tick,
		(Time.get_ticks_msec() - began) / 1000.0, "direct" if (Game.link as OnlineLink).is_direct else "through the server",
		fight.online.replays, fight.online.longest_replay, fight.online.slowest_replay, fight.online.repairs])
	_check("nothing had to be repaired", fight.online.repairs == 0)
	if _args["expect"] != "":
		_check("the way is %s" % _args["expect"], (Game.link as OnlineLink).is_direct == (_args["expect"] == "direct"))


func _last_fight(is_host: bool) -> void:
	await _begin()
	var fight: Match3D = _match()
	var began: int = Time.get_ticks_msec()
	await _wait(float(_args["seconds"]))
	_check("the fight goes on (%d ticks)" % fight.online._tick, fight.online._tick > float(_args["seconds"]) * 60 * 0.8)
	_report(fight, began)
	await _snap("online_fight")
	if not is_host:
		if _args["end"] in ["quit", "dark"]:
			_seen.close()
			print("RESULT passed=%d failed=%d" % [_passed, _failed])
			OS.kill(OS.get_process_id())
		await _pause_goes_on(fight)
		_press("PauseMenu/Dim/Center/Panel/Box/Buttons/menu")
		_check("leaving leads to the main menu", await _screen("MainMenu", 5.0) and not Game.online)
		return
	var patience: float = 15.0
	_check("the one who stays has won", await _until(func() -> bool: return fight.result_screen.visible, patience) and
		fight.result_screen.title.text == ("CONNECTION LOST" if _args["end"] == "dark" else "VICTORY"))
	await _snap("online_end")
	print("     told: %s" % fight.result_screen.detail.text)
	_check("and can only leave", not fight.result_screen.button(&"rematch").visible and fight.result_screen.button(&"menu").visible)
	_press("ResultScreen/Dim/Center/Panel/Box/Buttons/menu")
	_check("to the main menu", await _screen("MainMenu", 5.0))


## Esc opens the menu, but nobody waits.
func _pause_goes_on(fight: Match3D) -> void:
	var before: int = fight.online._tick
	for pressed: bool in [true, false]:
		var event: InputEvent = InputMap.action_get_events(&"pause")[0].duplicate()
		event.set(&"pressed", pressed)
		event.device = 0
		Input.parse_input_event(event)
	await _wait(0.5)
	_check("the menu does not stop the fight", fight.pause_menu.visible and not get_tree().paused and fight.online._tick > before + 15)


## Saves a picture when run in a window.
func _snap(title: String) -> void:
	if _args.has("snaps"):
		await _wait(0.6)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [_args["snaps"], title])


func _unreachable() -> Array[String]:
	var seen: Array[Control] = [get_viewport().gui_get_focus_owner()]
	for from: Control in seen:
		for direction: Side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
			var next: Control = from.find_valid_focus_neighbor(direction)
			if next and next not in seen:
				seen.append(next)
	var missing: Array[String] = []
	for button: Node in get_tree().current_scene.find_children("*", "Button", true, false):
		if (button as Button).is_visible_in_tree() and not (button as Button).disabled and button not in seen:
			missing.append(String(button.name))
	return missing


# --- Helpers -------------------------------------------------------------------------

func _match() -> Match3D:
	return get_tree().current_scene as Match3D


func _node(path: String) -> Node:
	return get_tree().current_scene.get_node(path)


func _press(path: String) -> void:
	var button: Button = _node(path)
	_check("%s can be pressed" % button.name, button.is_visible_in_tree() and not button.disabled)
	button.pressed.emit()


func _screen(wanted: String, seconds: float = 10.0) -> bool:
	return await _until(func() -> bool:
		var scene: Node = get_tree().current_scene
		return scene != null and scene.is_node_ready() and scene.name == wanted and not Game.is_leaving(), seconds)


func _until(condition: Callable, seconds: float) -> bool:
	var end: int = Time.get_ticks_msec() + int(seconds * 1000.0)
	while Time.get_ticks_msec() < end:
		if condition.call():
			return true
		await get_tree().process_frame
	return false


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout


func _check(label: String, ok: bool) -> void:
	if ok:
		_passed += 1
	else:
		_failed += 1
	print("%s %s" % ["ok  " if ok else "FAIL", label])

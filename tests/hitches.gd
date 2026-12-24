extends Node
## Looks for stutters: clicks through the menus like a player and prints the
## longest frame after every action that is seen, so not those behind the curtain
## between two screens, and how long that was closed. It needs a window (no --headless), and no
## --fixed-fps, because it measures real time.
## godot --path . res://tests/hitches.tscn -- limit=50
## The exit code is the number of actions with a frame longer than `limit` ms.

const WATCH: float = 0.7          ## Seconds to watch after an action.

var _limit: float = 50.0
var _worst: float = 0.0
var _last: int = 0
var _was_covered: bool = false
var _dark: float = 0.0
var _late: int = 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("limit="):
			_limit = float(arg.trim_prefix("limit="))
	RenderingServer.frame_post_draw.connect(_on_drawn)
	var tree: SceneTree = get_tree()
	reparent.call_deferred(tree.root)          # survive the scene changes below
	await tree.create_timer(0.5).timeout
	tree.current_scene = null
	await _run()
	print("RESULT hitches=%d limit=%.0f ms" % [_late, _limit])
	tree.quit(_late)


## While a frame is being made, the one before it is on the screen.
func _on_drawn() -> void:
	var now: int = Time.get_ticks_usec()
	var took: float = (now - _last) / 1000.0
	if _was_covered:
		_dark += took
	else:
		_worst = maxf(_worst, took)
	_was_covered = Game.is_covered()
	_last = now


func _run() -> void:
	await _measure("open main menu", Game.go_to.bind(Game.MAIN_MENU), "MainMenu")
	await _measure("nothing", Callable())
	for i: int in 2:
		await _measure("focus next button", _key.bind("ui_down"))
	await _measure("open options", _press.bind("Buttons/Controls"))
	await _measure("close options", _press.bind("ControlsPanel/Center/Panel/Box/Close"))
	await _measure("menu > select", _press.bind("Buttons/VersusAI"), "CharacterSelect")
	await _measure("nothing", Callable())
	for round_number: int in 2:
		for i: int in Game.roster.size():
			await _measure("focus card %d" % i, _focus_card.bind(i))
			await _measure("pick fighter %d" % i, _pick.bind(i))
	for i: int in 4:
		await _measure("change stage", _press.bind("StageNext"))
	await _measure("select > match", _press.bind("Fight"), "Match3D")
	await _measure("pause", _key.bind("pause"))
	await _measure("resume", _press.bind("PauseMenu/Dim/Center/Panel/Box/Buttons/resume"))
	await _measure("pause", _key.bind("pause"))
	await _measure("match > select", _press.bind("PauseMenu/Dim/Center/Panel/Box/Buttons/select"), "CharacterSelect")
	await _measure("change stage", _press.bind("StageNext"))
	await _measure("select > match, other stage", _press.bind("Fight"), "Match3D")
	await _measure("pause", _key.bind("pause"))
	await _measure("match > menu", _press.bind("PauseMenu/Dim/Center/Panel/Box/Buttons/menu"), "MainMenu")
	await _measure("menu > select", _press.bind("Buttons/VersusAI"), "CharacterSelect")
	await _measure("select > menu", _press.bind("Back"), "MainMenu")


## `scene`: also wait until this one is open.
func _measure(label: String, action: Callable, scene: String = "") -> void:
	var tree: SceneTree = get_tree()
	await tree.process_frame
	_worst = 0.0
	_dark = 0.0
	if action.is_valid():
		action.call()
	while scene != "" and not (tree.current_scene and tree.current_scene.is_node_ready() and tree.current_scene.name == scene):
		await tree.process_frame
	await tree.create_timer(WATCH, true, false, true).timeout
	var late: bool = _worst > _limit
	_late += int(late)
	print("%s %-28s longest frame %6.1f ms%s" % ["!!" if late else "  ", label, _worst, "  dark for %.0f ms" % _dark if scene != "" else ""])


func _press(path: String) -> void:
	(get_tree().current_scene.get_node(path) as Button).pressed.emit()


func _focus_card(index: int) -> void:
	(get_tree().current_scene.get_node(^"Cards").get_child(index) as Control).grab_focus()


func _pick(index: int) -> void:
	(get_tree().current_scene.get_node(^"Cards").get_child(index) as Button).pressed.emit()


func _key(action: String) -> void:
	for pressed: bool in [true, false]:
		var event: InputEventAction = InputEventAction.new()
		event.action = action
		event.pressed = pressed
		Input.parse_input_event(event)

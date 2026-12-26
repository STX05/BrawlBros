extends Node
## Choices that survive scene changes: who fights, and who controls player 2.

const ROUNDS_TO_WIN: int = 2
const SETTINGS: String = "user://settings.cfg"
const MAIN_MENU: String = "res://scenes/ui/main_menu.tscn"
const CHARACTER_SELECT: String = "res://scenes/ui/character_select.tscn"
const MATCH_3D: String = "res://scenes/3d/match_3d.tscn"
## Seconds the curtain takes between two screens.
const CLOSE_TIME: float = 0.12
const OPEN_TIME: float = 0.2
## Drawn behind the curtain: the first ones of a new screen are the slow ones.
const FIRST_FRAMES: int = 4
const ROSTER_PATHS: Array[String] = [
	"res://assets/fighters/ninja.tres",
	"res://assets/fighters/wrestler.tres",
	"res://assets/fighters/elemental.tres",
	"res://assets/fighters/soldier.tres",
	"res://assets/fighters/mo.tres",
	"res://assets/fighters/belal.tres",
	"res://assets/fighters/sami.tres",
	"res://assets/fighters/rabaa.tres",
	"res://assets/fighters/abumeshal.tres",
]

## Where to fight. The picture is what character select shows.
const STAGES: Array[Dictionary] = [
	{"name": "Temple Courtyard", "scene": "res://scenes/3d/arena_3d.tscn", "picture": "res://assets/ui/stage_courtyard.png"},
	{"name": "Brawl Arena", "scene": "res://scenes/3d/arena_cage.tscn", "picture": "res://assets/ui/stage_cage.png"},
]

var roster: Array[FighterData] = []
var picks: Array[int] = [0, 1]
var stage: int = 0
var vs_ai: bool = true
## Practice against a fighter who stands still.
var training: bool = false

## Against somebody at another computer: which side this one plays (0 or 1), and what
## sends and receives packets (OnlineLink).
var online: bool = false
var side: int = 0
var link: Object
## Tells the fights of one evening apart.
var game_number: int = 0

## Resources that stay loaded, by path, and those still on their way.
var _kept: Dictionary[String, Resource] = {}
var _coming: Array[String] = []
var _curtain: ColorRect
var _fade: Tween
var _leaving: bool = false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS          # the pause menu changes scenes, too
	_hang_curtain()
	# Only fighters, projectiles and the fight camera ask to be drawn between ticks.
	get_tree().root.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	# Player 1's direction keys (WASD) move through the menus, like the arrow keys.
	for way: String in ["up", "down", "left", "right"]:
		for event: InputEvent in InputMap.action_get_events("p1_" + way):
			InputMap.action_add_event("ui_" + way, event)
	for path: String in ROSTER_PATHS:
		if ResourceLoader.exists(path):
			roster.append(load(path))
	if setting("video", "fullscreen", false):
		set_fullscreen(true)


func setting(section: String, key: String, otherwise: Variant) -> Variant:
	var settings: ConfigFile = ConfigFile.new()
	settings.load(SETTINGS)          # there is no file before the first change
	return settings.get_value(section, key, otherwise)


## Keeps all the other settings.
func save_setting(section: String, key: String, value: Variant) -> void:
	var settings: ConfigFile = ConfigFile.new()
	settings.load(SETTINGS)
	settings.set_value(section, key, value)
	settings.save(SETTINGS)


func is_fullscreen() -> bool:
	return DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN


## Remembered for the next start.
func set_fullscreen(on: bool) -> void:
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if on else DisplayServer.WINDOW_MODE_WINDOWED)
	save_setting("video", "fullscreen", on)


func fighter(player: int) -> FighterData:
	return roster[picks[player] % roster.size()]


## Building a screen takes longer than a frame, so it happens behind a curtain.
func go_to(scene: String) -> void:
	if _leaving:
		return
	_leaving = true
	await _draw_curtain(1.0, CLOSE_TIME).finished
	await get_tree().process_frame                   # the closed curtain is on the screen now
	if scene == MATCH_3D:
		prepare_fighters()
		for path: String in _coming.duplicate():
			_collect(path)
	elif scene in _coming:
		_collect(scene)
	get_tree().paused = false
	Engine.time_scale = 1.0
	get_tree().change_scene_to_packed(load(scene))
	await get_tree().scene_changed
	_leaving = false
	var screen: Node = get_tree().current_scene
	while is_instance_valid(screen) and screen.get(&"is_prepared") == false:
		await get_tree().process_frame
	for i: int in FIRST_FRAMES:
		await get_tree().process_frame
	if not _leaving:
		_draw_curtain(0.0, OPEN_TIME)


## On the way to another screen: go_to does nothing now.
func is_leaving() -> bool:
	return _leaving


## Nothing but black is on the screen.
func is_covered() -> bool:
	return _curtain.visible and _curtain.modulate.a >= 1.0


## Loads all the screens and stages in the background, and keeps them.
func prepare_scenes() -> void:
	for path: String in [MAIN_MENU, CHARACTER_SELECT, MATCH_3D, Online.MENU]:
		_fetch(path)
	for option: Dictionary in STAGES:
		_fetch(option["picture"])
		_fetch(option["scene"])


## The same for the models of the two chosen fighters. The others are dropped:
## each one takes about 50 MB of video memory.
func prepare_fighters() -> void:
	var wanted: Array[String] = [FighterLook3D.path_for(fighter(0)), FighterLook3D.path_for(fighter(1))]
	for path: String in _kept.keys():
		if path.begins_with(FighterLook3D.FOLDER) and path not in wanted:
			_kept.erase(path)
	for path: String in wanted:
		_fetch(path)


func _process(_delta: float) -> void:
	if _coming.is_empty():
		return
	match ResourceLoader.load_threaded_get_status(_coming[0]):
		ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:          # not asked for yet
			if ResourceLoader.load_threaded_request(_coming[0]) != OK:
				_coming.remove_at(0)
		ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			pass
		_:
			_collect(_coming[0])


## One after the other, or their textures would all reach the graphics card in
## the same frame.
func _fetch(path: String) -> void:
	if not _kept.has(path) and path not in _coming:
		_coming.append(path)


## Waits for it if it is not there yet.
func _collect(path: String) -> void:
	_coming.erase(path)
	var asked: bool = ResourceLoader.load_threaded_get_status(path) != ResourceLoader.THREAD_LOAD_INVALID_RESOURCE
	_kept[path] = ResourceLoader.load_threaded_get(path) if asked else load(path)


func _hang_curtain() -> void:
	var layer: CanvasLayer = CanvasLayer.new()
	layer.layer = 100
	_curtain = ColorRect.new()
	_curtain.color = Color.BLACK
	_curtain.modulate.a = 0.0
	_curtain.visible = false
	_curtain.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_curtain.set_anchors_preset(Control.PRESET_FULL_RECT)
	layer.add_child(_curtain)
	add_child(layer)


func _draw_curtain(to: float, time: float) -> Tween:
	if _fade:
		_fade.kill()
	_curtain.show()
	_fade = create_tween().set_ignore_time_scale()
	_fade.tween_property(_curtain, ^"modulate:a", to, time)
	if to == 0.0:
		_fade.tween_callback(_curtain.hide)
	return _fade

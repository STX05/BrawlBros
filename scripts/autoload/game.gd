extends Node
## Choices that survive scene changes: who fights, and who controls player 2.

const ROUNDS_TO_WIN: int = 2
const SETTINGS: String = "user://settings.cfg"
const MAIN_MENU: String = "res://scenes/ui/main_menu.tscn"
const CHARACTER_SELECT: String = "res://scenes/ui/character_select.tscn"
const MATCH_3D: String = "res://scenes/3d/match_3d.tscn"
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


func _ready() -> void:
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


func go_to(scene: String) -> void:
	get_tree().paused = false
	Engine.time_scale = 1.0
	get_tree().change_scene_to_file(scene)
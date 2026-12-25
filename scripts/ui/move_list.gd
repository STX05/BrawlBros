class_name MoveList
extends CanvasLayer
## All attacks of both fighters with their keys. The pause menu opens it.

signal closed

## What stands on the keys that are called u, i, o, j, k and l in the data.
const KEY_NAMES: Array[Dictionary] = [
	{ "u": "U", "i": "I", "o": "O", "j": "J", "k": "K", "l": "L" },
	{ "u": "4", "i": "5", "o": "6", "j": "1", "k": "2", "l": "3" },
]
const KEY_COLOUR: Color = Color(1, 0.36, 0.46)
const NAME_COLOUR: Color = Color(0.96, 0.92, 0.87)
const FONT_SIZE: int = 15

@export var titles: Array[Label] = []
@export var tables: Array[GridContainer] = []
@export var close_button: Button


func _ready() -> void:
	hide()
	close_button.pressed.connect(_close)


func _unhandled_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed(&"pause"):
		get_viewport().set_input_as_handled()
		_close()


func open(fighters: Array[Fighter3D]) -> void:
	for player: int in 2:
		var fighter: Fighter3D = fighters[player]
		titles[player].text = fighter.data.display_name.to_upper()
		if tables[player].get_child_count() == 0:
			_fill(tables[player], fighter, KEY_NAMES[player], "SPACE" if player == 0 else "NUM 0")
	show()
	close_button.grab_focus()


func _fill(table: GridContainer, fighter: Fighter3D, names: Dictionary, ultimate_key: String) -> void:
	for keys: StringName in FighterData.KEYS + FighterData.PAIRS:
		var move: MoveData = fighter.data.get_move(keys)
		if move == null:
			continue
		var pressed: PackedStringArray = []
		for key: String in String(keys):
			pressed.append(names[key])
		var title: String = move.display_name
		if keys == FighterData.SPECIAL:
			title += "  (special)"
		_add(table, " + ".join(pressed), title)
		for key: StringName in move.stance:
			_add(table, "    then " + names[String(key)], move.stance[key].display_name)
	_add(table, ultimate_key, fighter.ultimate.display_name + "  (ultimate)")


func _add(table: GridContainer, keys: String, title: String) -> void:
	for text: String in [keys, title]:
		var label: Label = Label.new()
		label.text = text
		label.add_theme_font_size_override(&"font_size", FONT_SIZE)
		label.add_theme_color_override(&"font_color", KEY_COLOUR if text == keys else NAME_COLOUR)
		table.add_child(label)


func _close() -> void:
	hide()
	closed.emit()

extends Control
## Pick both fighters and who controls the second one.

@export var card_scene: PackedScene
@export var cards_box: HBoxContainer
@export var panels: Array[FighterPanel] = []
@export var ai_button: Button
@export var versus_button: Button
@export var fight_button: Button
@export var back_button: Button

var _cards: Array[FighterCard] = []
## Which side the next card click fills.
var _side: int = 0


func _ready() -> void:
	for i: int in Game.roster.size():
		var card: FighterCard = card_scene.instantiate()
		cards_box.add_child(card)
		card.show_fighter(Game.roster[i])
		card.pressed.connect(_on_card_pressed.bind(i))
		_cards.append(card)
	for side: int in 2:
		panels[side].pick_button.pressed.connect(_set_side.bind(side))
	ai_button.pressed.connect(_set_mode.bind(true))
	versus_button.pressed.connect(_set_mode.bind(false))
	fight_button.pressed.connect(Game.go_to.bind(Game.MATCH_3D if Game.training else Game.match_scene))
	(ai_button.get_parent() as Control).visible = not Game.training
	back_button.pressed.connect(Game.go_to.bind(Game.MAIN_MENU))
	_refresh()
	_cards[Game.picks[0]].grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"pause"):
		get_viewport().set_input_as_handled()
		Game.go_to(Game.MAIN_MENU)


func _on_card_pressed(index: int) -> void:
	Game.picks[_side] = index
	if _side == 0:
		_side = 1
	else:
		fight_button.grab_focus()
	_refresh()


func _set_side(side: int) -> void:
	_side = side
	_refresh()


func _set_mode(vs_ai: bool) -> void:
	Game.vs_ai = vs_ai
	_refresh()


func _refresh() -> void:
	var names: Array[String] = ["PLAYER 1", "DUMMY" if Game.training else ("CPU" if Game.vs_ai else "PLAYER 2")]
	for side: int in 2:
		panels[side].show_fighter(Game.fighter(side))
		panels[side].pick_button.text = names[side] + ("  -  CHOOSING" if side == _side else "")
		panels[side].pick_button.set_pressed_no_signal(side == _side)
	for i: int in _cards.size():
		var marks: PackedStringArray = []
		for side: int in 2:
			if Game.picks[side] == i:
				marks.append(names[side])
		_cards[i].show_marks(" + ".join(marks))
	ai_button.set_pressed_no_signal(Game.vs_ai)
	versus_button.set_pressed_no_signal(not Game.vs_ai)
extends Control
## Pick both fighters, who controls the second one, and the stage. Online each player
## picks their own fighter, and the creator of the room the stage.

## Seconds without any input before newly picked fighters are loaded. That costs
## a few slightly longer frames, which nobody sees while nothing moves.
const SETTLED_AFTER: float = 0.5

@export var card_scene: PackedScene
@export var cards_box: HFlowContainer
@export var panels: Array[FighterPanel] = []
@export var ai_button: Button
@export var versus_button: Button
@export var fight_button: Button
@export var back_button: Button
@export var stage_button: Button
@export var stage_name: Label
@export var stage_picture: TextureRect
## Before and next.
@export var stage_arrows: Array[Button] = []

var _cards: Array[FighterCard] = []
## Which side the next card click fills.
var _side: int = 0
## The fighters on the panels.
var _shown: Array[int] = [-1, -1]
var _settled: Timer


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
	fight_button.pressed.connect(_start)
	(ai_button.get_parent() as Control).visible = not Game.training and not Game.online
	back_button.pressed.connect(_go_back)
	stage_button.pressed.connect(_change_stage.bind(1))
	stage_arrows[0].pressed.connect(_change_stage.bind(-1))
	stage_arrows[1].pressed.connect(_change_stage.bind(1))
	for i: int in _cards.size():
		# Left and right run through all the cards, over the ends of the rows.
		_cards[i].focus_neighbor_left = _cards[i].get_path_to(_cards[i - 1])
		_cards[i].focus_neighbor_right = _cards[i].get_path_to(_cards[(i + 1) % _cards.size()])
	_settled = Timer.new()
	_settled.one_shot = true
	_settled.wait_time = SETTLED_AFTER
	_settled.timeout.connect(Game.prepare_fighters)
	add_child(_settled)
	Game.prepare_scenes()
	if Game.online:
		_set_up_online()
	_refresh()
	_show_stage()
	_cards[Game.picks[_side]].grab_focus()


func _input(_event: InputEvent) -> void:
	if not _settled.is_stopped():
		_settled.start()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"pause"):
		get_viewport().set_input_as_handled()
		_go_back()


func _start() -> void:
	if Game.online:
		Online.be_ready()          # it begins once both are
	else:
		Game.go_to(Game.MATCH_3D)


func _go_back() -> void:
	if Game.online:
		Online.leave()
		Game.go_to(Online.MENU)
	else:
		Game.go_to(Game.MAIN_MENU)


func _set_up_online() -> void:
	_side = Online.side
	Online.choose(Game.picks[_side])
	Online.choose_stage(Game.stage)
	Online.changed.connect(_on_online_changed)
	Online.ended.connect(_leave_online.unbind(2))
	if not Online.is_together():
		_leave_online()          # the friend left while this was loading


## The online menu says why.
func _leave_online() -> void:
	while Game.is_leaving():
		await get_tree().process_frame
	Game.go_to(Online.MENU)


func _on_online_changed() -> void:
	if Online.is_together():
		_refresh()
		_show_stage()


func _on_card_pressed(index: int) -> void:
	Game.picks[_side] = index
	if Game.online:
		Online.choose(index)
		fight_button.grab_focus()
		_refresh()
		return
	if _side == 0:
		_side = 1
	else:
		fight_button.grab_focus()
	_refresh()


func _set_side(side: int) -> void:
	_side = side
	_cards[Game.picks[side]].grab_focus()
	_refresh()


func _change_stage(by: int) -> void:
	Game.stage = posmod(Game.stage + by, Game.STAGES.size())
	Online.choose_stage(Game.stage)
	_show_stage()


func _set_mode(vs_ai: bool) -> void:
	Game.vs_ai = vs_ai
	_refresh()


func _refresh() -> void:
	var names: Array[String] = ["PLAYER 1", "DUMMY" if Game.training else ("COMPUTER" if Game.vs_ai else "PLAYER 2")]
	var tags: Array[String] = ["P1", "CPU" if Game.vs_ai and not Game.training else "P2"]
	if Game.online:
		names[_side] = "YOU"
		names[1 - _side] = "FRIEND"
		tags[1] = "P2"
	for side: int in 2:
		if _shown[side] != Game.picks[side]:
			_shown[side] = Game.picks[side]
			panels[side].show_fighter(Game.fighter(side))
			_settled.start()
		panels[side].show_player(tags[side], names[side], side == _side)
	for i: int in _cards.size():
		var marks: PackedStringArray = []
		for side: int in 2:
			if Game.picks[side] == i:
				marks.append(tags[side])
		_cards[i].show_marks(" + ".join(marks))
	if Game.online:
		_refresh_online()
	ai_button.set_pressed_no_signal(Game.vs_ai)
	versus_button.set_pressed_no_signal(not Game.vs_ai)


## Nothing can be changed any more once this player is ready.
func _refresh_online() -> void:
	var is_ready: bool = Online.am_ready()
	fight_button.text = "WAITING..." if is_ready else "READY"
	fight_button.disabled = is_ready
	for card: FighterCard in _cards:
		card.disabled = is_ready
	for button: Button in [stage_button] + stage_arrows:
		button.disabled = is_ready or _side == 1
		button.focus_mode = Control.FOCUS_NONE if button.disabled else Control.FOCUS_ALL
	for side: int in 2:
		var plate: Button = panels[side].pick_button
		plate.text = "READY" if (is_ready if side == _side else Online.is_friend_ready()) else "CHOOSING"
		plate.mouse_filter = Control.MOUSE_FILTER_IGNORE          # only says how things are
		plate.focus_mode = Control.FOCUS_NONE
	if is_ready:
		back_button.grab_focus()


func _show_stage() -> void:
	stage_name.text = (Game.STAGES[Game.stage]["name"] as String).to_upper()
	stage_picture.texture = load(Game.STAGES[Game.stage]["picture"])

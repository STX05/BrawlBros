extends Control
## Make a room and pass its code on, or type in the code of a friend.

@export var start_box: Control
@export var create_button: Button
@export var code_field: LineEdit
@export var join_button: Button
@export var room_box: Control
@export var code_label: Label
@export var copy_button: Button
@export var status: Label
@export var back_button: Button


func _ready() -> void:
	create_button.pressed.connect(Online.create_room)
	join_button.pressed.connect(_join)
	copy_button.pressed.connect(_copy)
	back_button.pressed.connect(_go_back)
	code_field.text_changed.connect(_on_typed)
	code_field.text_submitted.connect(func(_text: String) -> void: _join())
	# Letters are for the code as soon as the field is chosen, WASD included.
	code_field.focus_entered.connect(func() -> void: code_field.edit.call_deferred())
	Online.changed.connect(_refresh)
	Online.ended.connect(func(_reason: String, _by_them: bool) -> void: _refresh())
	Game.online = false
	Game.prepare_scenes()
	_refresh()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"pause"):
		get_viewport().set_input_as_handled()
		_go_back()


## Out of a room first, then out of this screen.
func _go_back() -> void:
	if Online.stage != Online.Stage.OFF and not Online.is_together():
		Online.leave()
		Online.last_words = ""
		_refresh()
		return
	Online.last_words = ""
	Game.go_to(Game.MAIN_MENU)


func _on_typed(text: String) -> void:
	var caret: int = code_field.caret_column
	code_field.text = Online.clean(text)
	code_field.caret_column = caret
	join_button.disabled = code_field.text.length() < Online.CODE_LENGTH


func _join() -> void:
	if not join_button.disabled:
		Online.join_room(code_field.text)


func _copy() -> void:
	DisplayServer.clipboard_set(Online.code)
	copy_button.text = "COPIED"


func _refresh() -> void:
	if not is_inside_tree():
		return
	var was_open: bool = start_box.visible
	start_box.visible = Online.stage == Online.Stage.OFF
	room_box.visible = Online.stage == Online.Stage.WAITING
	match Online.stage:
		Online.Stage.OFF:
			status.text = Online.last_words
			_on_typed(code_field.text)
			if not was_open or get_viewport().gui_get_focus_owner() == null:
				create_button.grab_focus()
		Online.Stage.CONNECTING:
			status.text = "Connecting..."
			back_button.grab_focus()
		Online.Stage.WAITING:
			code_label.text = Online.code
			copy_button.text = "COPY"
			status.text = "Your friend types it in under PLAY ONLINE."
			copy_button.grab_focus()
		_:
			status.text = "Your friend is here!"
			back_button.grab_focus()

class_name OverlayMenu
extends CanvasLayer
## Dimmed panel with a column of buttons. Used for both pause and results.

signal chosen(action: StringName)

@export var title: Label
@export var detail: Label
@export var buttons: VBoxContainer


func _ready() -> void:
	hide()
	for child: Node in buttons.get_children():
		var button: Button = child
		button.pressed.connect(_on_pressed.bind(StringName(button.name)))


## Esc also closes the pause menu (the result screen has no resume button).
func _unhandled_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed(&"pause") and buttons.has_node(^"resume"):
		get_viewport().set_input_as_handled()
		_on_pressed(&"resume")


func open(title_text: String = "", detail_text: String = "") -> void:
	if title_text != "":
		title.text = title_text
	if detail_text != "":
		detail.text = detail_text
	show()
	for child: Node in buttons.get_children():
		if (child as Button).visible and not (child as Button).disabled:
			(child as Button).grab_focus()
			return


## One of the buttons, by the name of its action.
func button(action: StringName) -> Button:
	return buttons.get_node(NodePath(action))


func _on_pressed(action: StringName) -> void:
	hide()
	chosen.emit(action)
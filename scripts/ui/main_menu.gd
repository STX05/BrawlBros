extends Control
## Title screen. The picture holds the logo; the buttons stand below it.

@export var buttons: Control
@export var controls_panel: Control
@export var close_button: Button
@export var fullscreen_button: Button
@export var version_label: Label
@export var volume_slider: HSlider


func _ready() -> void:
	_on_press(^"Fight", _choose_fighters.bind(false, false))
	_on_press(^"VersusAI", _choose_fighters.bind(true, false))
	_on_press(^"Training", _choose_fighters.bind(true, true))
	_on_press(^"CharacterSelect", _choose_fighters.bind(Game.vs_ai, false))
	_on_press(^"Controls", _show_options.bind(true))
	_on_press(^"Quit", get_tree().quit)
	close_button.pressed.connect(_show_options.bind(false))
	fullscreen_button.pressed.connect(_toggle_fullscreen)
	for button: Button in buttons.get_children():
		button.mouse_entered.connect(button.grab_focus)     # the glow follows the mouse too
	(buttons.get_child(0) as Button).grab_focus()
	version_label.text = "v%s  •  © 2026 BRAWLBROS TEAM" % ProjectSettings.get_setting("application/config/version")
	_label_fullscreen()
	volume_slider.set_value_no_signal(Sfx.volume * 100.0)
	volume_slider.value_changed.connect(_on_volume)


func _unhandled_input(event: InputEvent) -> void:
	if controls_panel.visible:
		if event.is_action_pressed(&"pause"):
			_show_options(false)
		return
	# Arrow keys already move the focus; W and S do the same.
	if event.is_action_pressed(&"p1_up"):
		_step(-1)
	elif event.is_action_pressed(&"p1_down"):
		_step(1)


func _on_press(path: NodePath, action: Callable) -> void:
	(buttons.get_node(path) as Button).pressed.connect(action)


func _choose_fighters(vs_ai: bool, training: bool) -> void:
	Game.vs_ai = vs_ai
	Game.training = training
	Game.go_to(Game.CHARACTER_SELECT)


func _step(by: int) -> void:
	var now: Control = get_viewport().gui_get_focus_owner()
	var index: int = now.get_index() if now and now.get_parent() == buttons else 0
	(buttons.get_child(posmod(index + by, buttons.get_child_count())) as Button).grab_focus()


func _show_options(on: bool) -> void:
	controls_panel.visible = on
	if on:
		close_button.grab_focus()
	else:
		(buttons.get_node(^"Controls") as Button).grab_focus()


func _toggle_fullscreen() -> void:
	Game.set_fullscreen(not Game.is_fullscreen())
	_label_fullscreen()


## A sound at the new volume shows what it is like.
func _on_volume(percent: float) -> void:
	Sfx.set_volume(percent / 100.0)
	Sfx.play(&"press")


func _label_fullscreen() -> void:
	fullscreen_button.text = "FULLSCREEN:  %s" % ("ON" if Game.is_fullscreen() else "OFF")

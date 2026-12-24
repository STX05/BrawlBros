extends Node
## Brings every button in the game to life: the one under the mouse, or chosen
## with the keys, grows a little, breathes, and has light running over it. It
## gives way when it is pressed. Buttons need nothing for this.

const SHEEN: Shader = preload("res://assets/ui/sheen.gdshader")
const GROWTH: float = 0.05
const BREATH: float = 0.008
const PRESSED: float = 0.05
## How fast a button gets there and back.
const SPEED: float = 14.0
## Cut-off corners of the button pictures, as a share of the button's height.
const CORNERS: Dictionary[StringName, float] = {
	&"MainButton": 0.5, &"MainButtonRed": 0.5, &"MainButtonQuit": 0.5,
	&"PlateButton": 0.35, &"ArrowButton": 0.24, &"CardButton": 0.04, &"StageButton": 0.055,
}
const OTHER_CORNERS: float = 0.2

## What is moving right now.
var _moving: Dictionary[BaseButton, Motion] = {}


class Motion:
	var hovered: bool = false
	var held: bool = false
	var level: float = 0.0
	var push: float = 0.0
	var clock: float = 0.0
	var sheen: ColorRect


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS          # the pause menu, too
	get_tree().node_added.connect(_on_node_added)


## One choice for mouse and keys: a moving mouse takes the focus along. A button
## that merely appears under a resting mouse does not get it.
func _input(event: InputEvent) -> void:
	var motion: InputEventMouseMotion = event as InputEventMouseMotion
	if motion == null or motion.relative.is_zero_approx():
		return
	var button: BaseButton = get_viewport().gui_get_hovered_control() as BaseButton
	if button and not button.disabled and button.focus_mode == Control.FOCUS_ALL and not button.has_focus():
		button.grab_focus()


func _process(delta: float) -> void:
	var weight: float = 1.0 - exp(-SPEED * delta)
	for button: BaseButton in _moving.keys():
		var motion: Motion = _moving[button]
		var chosen: bool = (motion.hovered or button.has_focus()) and button.is_visible_in_tree() and not button.disabled
		motion.level = lerpf(motion.level, 1.0 if chosen else 0.0, weight)
		motion.push = lerpf(motion.push, 1.0 if motion.held else 0.0, minf(weight * 1.6, 1.0))
		motion.clock += delta
		if not chosen and motion.level < 0.002 and motion.push < 0.002:
			_rest(button)
			continue
		var grown: float = 1.0 + motion.level * (GROWTH + BREATH * sin(motion.clock * 3.6)) - motion.push * PRESSED
		button.offset_transform_scale = Vector2.ONE * grown
		var look: ShaderMaterial = motion.sheen.material
		look.set_shader_parameter(&"clock", motion.clock)
		look.set_shader_parameter(&"strength", motion.level)
		look.set_shader_parameter(&"size", button.size)
		look.set_shader_parameter(&"corner", button.size.y * CORNERS.get(button.theme_type_variation, OTHER_CORNERS))


func _on_node_added(node: Node) -> void:
	var button: BaseButton = node as BaseButton
	if button == null or button.mouse_entered.is_connected(_on_hovered.bind(button, true)):
		return
	button.mouse_entered.connect(_on_hovered.bind(button, true))
	button.mouse_exited.connect(_on_hovered.bind(button, false))
	button.focus_entered.connect(_wake.bind(button))
	button.button_down.connect(_on_held.bind(button, true))
	button.button_up.connect(_on_held.bind(button, false))
	button.tree_exited.connect(_rest.bind(button))


func _on_hovered(button: BaseButton, on: bool) -> void:
	# Leaving is also heard while a screen is being removed, so it must not wake it.
	if on:
		_wake(button).hovered = true
	elif _moving.has(button):
		_moving[button].hovered = false


func _on_held(button: BaseButton, on: bool) -> void:
	if on:
		_wake(button).held = true
	elif _moving.has(button):
		_moving[button].held = false


func _wake(button: BaseButton) -> Motion:
	if _moving.has(button):
		return _moving[button]
	var motion: Motion = Motion.new()
	motion.sheen = ColorRect.new()
	motion.sheen.mouse_filter = Control.MOUSE_FILTER_IGNORE
	motion.sheen.material = ShaderMaterial.new()
	(motion.sheen.material as ShaderMaterial).shader = SHEEN
	button.add_child(motion.sheen, false, Node.INTERNAL_MODE_BACK)
	motion.sheen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	button.offset_transform_enabled = true
	button.z_index = 1                                   # over its neighbours
	_moving[button] = motion
	return motion


func _rest(button: BaseButton) -> void:
	if not _moving.has(button):
		return
	_moving[button].sheen.queue_free()
	_moving.erase(button)
	button.offset_transform_scale = Vector2.ONE
	button.offset_transform_enabled = false
	button.z_index = 0

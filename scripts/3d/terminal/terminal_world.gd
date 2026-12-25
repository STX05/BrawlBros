class_name TerminalWorld
extends Node3D
## The place of Kernel Panic: a terminal all around, on which the text of the
## attack appears. It belongs to Belal's scene.

const GLITCH_TIME: float = 0.2

@export var environment: Environment
@export var screen: MeshInstance3D
@export var glitch: ColorRect
@export var lights: Node3D

## How much of the text can be read.
var rows: float = 0.0

var _glitch: float = 0.0
var _screen_look: ShaderMaterial
var _glitch_look: ShaderMaterial


func _ready() -> void:
	_screen_look = screen.material_override
	_glitch_look = glitch.material
	glitch.visible = false
	# The scene around this is switched off when it ends, but the last tear still has to fade.
	process_mode = Node.PROCESS_MODE_PAUSABLE


## No tear at once, whatever is left of it.
func calm() -> void:
	_glitch = 0.0
	glitch.visible = false


## The torn picture that hides the change of scene.
func tear() -> void:
	_glitch = 1.0
	glitch.visible = true
	_glitch_look.set_shader_parameter(&"amount", 1.0)


func _process(delta: float) -> void:
	if _glitch > 0.0:
		_glitch -= delta / GLITCH_TIME
		glitch.visible = _glitch > 0.0
		_glitch_look.set_shader_parameter(&"amount", maxf(_glitch, 0.0))
	if visible:
		_screen_look.set_shader_parameter(&"progress", rows)

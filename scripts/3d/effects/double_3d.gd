class_name Double3D
extends Node3D
## A dark copy of a fighter that runs along with its projectile and strikes.

@export var model: PackedScene
@export var item: PackedScene
@export var look: Material
@export var run: StringName = &"run"
@export var strike: StringName
## Seconds of running before the strike, and where in its clip that begins.
@export var strike_after: float = 0.3
@export var strike_from: float = 0.0
## The shot's middle is this far above the floor.
@export var drop: float = 0.75

var _age: float = 0.0
var _player: AnimationPlayer


func _ready() -> void:
	var body: Node3D = model.instantiate()
	body.rotation.y = PI / 2.0          # models look along +Z, shots fly along +X
	body.position.y = -drop
	add_child(body)
	_player = body.find_children("*", "AnimationPlayer", true, false)[0]
	for mesh: Node in body.find_children("*", "MeshInstance3D", true, false):
		(mesh as MeshInstance3D).material_override = look
	if item:
		var hand: BoneAttachment3D = BoneAttachment3D.new()
		body.find_children("*", "Skeleton3D", true, false)[0].add_child(hand)
		hand.bone_name = &"RightGrip"
		hand.add_child(item.instantiate())
	_player.play(run)


func _process(delta: float) -> void:
	var before: bool = _age < strike_after
	_age += delta
	if before and _age >= strike_after and strike != &"":
		_player.play(strike)
		_player.seek(strike_from)

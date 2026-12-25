class_name Bow3D
extends Node3D
## Abu Meshal's bow, in his left hand. Its string follows the right hand while
## that pulls, with an arrow on it, and snaps back when the shot leaves.

## Where the string ends, and the middle of it when nobody pulls.
const TIP: float = 0.357
const REST: Vector3 = Vector3(0, 0, -0.265)
const CUBES: int = 14
const SIZE: float = 0.052
## The hand takes the string again this close to its middle, and lets go of it
## this far to the side.
const REACH: float = 0.2
const ASIDE: float = 0.3
const LONGEST: float = 0.75
const SHIVER: float = 0.22

@export var string: MultiMeshInstance3D
@export var arrow: Node3D

var _skeleton: Skeleton3D
var _hand: int = -1
var _own: int = -1
var _pulling: bool = false
var _armed: bool = true
var _loosed: float = 0.0


func _ready() -> void:
	string.multimesh = string.multimesh.duplicate()
	string.multimesh.instance_count = CUBES
	var node: Node = get_parent()
	while node and not node is Skeleton3D:
		node = node.get_parent()
	_skeleton = node
	if _skeleton:
		_hand = _skeleton.find_bone(&"RightGrip")
		_own = _skeleton.find_bone(&"LeftGrip")
	visibility_changed.connect(_let_go)
	_draw_string(REST)
	arrow.visible = false


## The shot has left.
func loose() -> void:
	_pulling = false
	_armed = false
	_loosed = SHIVER


func _let_go() -> void:
	_pulling = false
	_armed = true
	_loosed = 0.0


func _process(delta: float) -> void:
	if not is_visible_in_tree() or _skeleton == null:
		return
	_loosed = maxf(_loosed - delta, 0.0)
	var bow: Transform3D = _skeleton.get_bone_global_pose(_own)
	var hand: Vector3 = bow.affine_inverse() * _skeleton.get_bone_global_pose(_hand).origin
	_armed = _armed or (_loosed <= 0.0 and hand.distance_to(REST) < REACH)
	_pulling = _armed and hand.z < REST.z + REACH and hand.z > -LONGEST - 0.2 and Vector2(hand.x, hand.y).length() < ASIDE
	var middle: Vector3 = REST
	if _pulling:
		middle = Vector3(hand.x, hand.y, clampf(hand.z, -LONGEST, REST.z))
	elif _loosed > 0.0:
		middle.z += sin(_loosed * 160.0) * 0.05 * _loosed / SHIVER
	arrow.visible = _pulling
	if _pulling:
		arrow.position = middle
		arrow.basis = Basis.looking_at(-(Vector3(0, 0.03, 0) - middle).normalized())
	_draw_string(middle)


func _draw_string(middle: Vector3) -> void:
	for i: int in CUBES:
		var half: int = CUBES / 2
		var top: bool = i < half
		var share: float = (i % half + 0.5) / half
		var end: Vector3 = Vector3(0, TIP if top else -TIP, REST.z)
		var way: Vector3 = middle - end
		var turn: Basis = Basis(Vector3.RIGHT, -atan2(way.z, -way.y) if top else atan2(way.z, way.y))
		turn = turn.scaled_local(Vector3(0.6, way.length() / half / SIZE * 1.02, 0.6))
		string.multimesh.set_instance_transform(i, Transform3D(turn, end + way * share))

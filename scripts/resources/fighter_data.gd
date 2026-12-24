class_name FighterData
extends Resource
## Everything that makes one fighter different from another.

@export var display_name: String = ""
@export var style: String = ""
@export var accent: Color = Color.WHITE

@export_group("Stats")
@export var max_health: float = 100.0
@export var walk_speed: float = 230.0
@export var run_speed: float = 520.0
@export var jump_velocity: float = 1050.0
## 1-5 ratings for the select screen: power, speed, range.
@export var ratings: Vector3i = Vector3i(3, 3, 3)

@export_group("Visuals")
## Picture for the roster card. Empty: cut from the idle sprite.
@export var portrait: Texture2D
@export var sprite_frames: SpriteFrames
@export var sprite_offset_y: float = -107.0
@export var idle: AnimClip
@export var walk: AnimClip
@export var run: AnimClip
@export var crouch: AnimClip
## Rise, apex and fall pose.
@export var jump: AnimClip
@export var block: AnimClip
@export var block_hit: AnimClip
@export var hitstun: AnimClip
@export var launched: AnimClip
@export var lying: AnimClip
@export var get_up: AnimClip
@export var victory: AnimClip

@export_group("Moves")
## Light attacks chain into each other in this order.
@export var lights: Array[MoveData] = []
@export var heavy: MoveData
@export var skill1: MoveData
@export var skill1_low: MoveData
@export var skill2: MoveData
@export var skill2_low: MoveData
@export var special: MoveData
## The same as in the look, for the select screen: the look brings the whole 3D
## model along, which would take a third of a second to load for its name.
@export var ultimate_name: String = ""


func get_move(action: StringName, low: bool, chain: int) -> MoveData:
	match action:
		&"light":
			return lights[chain % lights.size()]
		&"heavy":
			return heavy
		&"skill1":
			return skill1_low if low and skill1_low else skill1
		&"skill2":
			return skill2_low if low and skill2_low else skill2
		&"special":
			return special
	return null
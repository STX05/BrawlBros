class_name FighterData
extends Resource
## Everything that makes one fighter different from another.

## Light punch 1 and 2, heavy punch, light kick 1 and 2, heavy kick.
const KEYS: Array[StringName] = [&"u", &"i", &"o", &"j", &"k", &"l"]
const HEAVY_KEYS: Array[StringName] = [&"o", &"l"]
const PUNCH_KEYS: Array[StringName] = [&"u", &"i", &"o"]
const PAIRS: Array[StringName] = [&"ui", &"uo", &"io", &"uj", &"uk", &"ul", &"oj", &"ok", &"ol", &"ij", &"ik", &"il", &"jk", &"jl", &"kl"]
## Costs meter, and follows someone who sidesteps.
const SPECIAL: StringName = &"ol"
const HOMING: StringName = &"uk"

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
## Every attack by its keys, which are named after player 1's: "u", "uj".
@export var moves: Dictionary[StringName, MoveData] = {}
## The same as in the look, for the select screen: the look brings the whole 3D
## model along, which would take a third of a second to load for its name.
@export var ultimate_name: String = ""

var special: MoveData:
	get:
		return get_move(SPECIAL)


## Null if this fighter has nothing on these keys.
func get_move(keys: StringName) -> MoveData:
	return moves.get(keys)


## Every attack once, with the second halves of throws and counters, and what
## comes out of a stance.
func all_moves() -> Array[MoveData]:
	var all: Array[MoveData] = []
	for keys: StringName in KEYS + PAIRS:
		var move: MoveData = get_move(keys)
		while move and move not in all:
			all.append(move)
			all.append_array(move.stance.values())
			move = move.follow_up if move.follow_up else move.counter
	return all


## Two keys pressed together, in either order: "j" and "u" are "uj".
static func pair_of(one: StringName, other: StringName) -> StringName:
	return StringName(one + other if KEYS.find(one) < KEYS.find(other) else other + one)


static func is_pair(keys: StringName) -> bool:
	return keys in PAIRS

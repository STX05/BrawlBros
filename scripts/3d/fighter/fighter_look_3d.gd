class_name FighterLook3D
extends Resource
## The 3D side of a fighter: model, held items and effects. Stats and moves
## still come from the shared FighterData.

const FOLDER: String = "res://assets/fighters/3d/"

@export var model: PackedScene
## The strike that follows the ultimate's cutscene. Its clips are called
## "ultimate_pose" and "ultimate"; display_name is the title on screen.
@export var ultimate: MoveData
@export_group("Direction moves")
## Light or heavy while holding toward or away from the opponent, out of a run
## and out of a backdash.
@export var forward: MoveData
@export var back: MoveData
@export var dash_forward: MoveData
@export var dash_back: MoveData
## The one skill that follows a sidestep, as a FighterData property: &"skill2_low".
@export var homing: StringName
@export_group("Items and effects")
## Item in the right hand. held_for replaces it during single clips; an empty
## entry there means bare hands.
@export var held: PackedScene
@export var held_for: Dictionary[StringName, PackedScene] = {}
## The same for the left hand: a second blade, a laptop.
@export var held_left: PackedScene
@export var held_left_for: Dictionary[StringName, PackedScene] = {}
## Gear worn on the chest during single clips.
@export var worn_for: Dictionary[StringName, PackedScene] = {}
## A dragon that hovers next to the fighter during single clips and breathes
## fire whenever a shot leaves.
@export var summon_for: Dictionary[StringName, PackedScene] = {}
## Room between the fighter and the dark wall of the ultimate's cutscene.
@export var backdrop_distance: float = 1.5
## Above 1 the cutscene's camera stays further away, for bigger scenes.
@export var closeup_room: float = 1.0
## Shown in front of the fighter while blocking.
@export var guard: PackedScene
## Particle effects during single clips, and the bone they follow.
@export var effect_for: Dictionary[StringName, PackedScene] = {}
@export var effect_bone: Dictionary[StringName, StringName] = {}
## Flash where a shot leaves the weapon.
@export var muzzle_for: Dictionary[StringName, PackedScene] = {}
## Clips whose held item leaves the hand when the projectile appears.
@export var thrown: Array[StringName] = []
@export_group("Strike trail")
@export var trail_color: Color = Color(1, 1, 1, 0.5)
## Trail width, from the striking bone outward (a blade, or just a fist).
@export var trail_from: float = 0.0
@export var trail_to: float = 0.12
## Longer or shorter weapons used by single clips.
@export var trail_to_for: Dictionary[StringName, float] = {}
@export var strike_bone: Dictionary[StringName, StringName] = {}


func direction_moves() -> Array[MoveData]:
	return [forward, back, dash_forward, dash_back]


## The look that belongs to a FighterData file (same file name, 3d folder).
static func for_fighter(data: FighterData) -> FighterLook3D:
	return load(path_for(data))


static func path_for(data: FighterData) -> String:
	return FOLDER + data.resource_path.get_file()
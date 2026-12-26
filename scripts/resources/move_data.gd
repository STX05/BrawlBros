class_name MoveData
extends HitData

@export_group("Move")
@export var display_name: String = ""
@export var clip: AnimClip
## First and last clip step where the hitbox is live (-1 = never).
@export var active_steps: Vector2i = Vector2i(-1, -1)
## Hitbox relative to the feet, for a fighter facing right.
@export var hit_rect: Rect2 = Rect2(20, -170, 110, 70)
@export var meter_cost: float = 0.0
@export var cooldown: float = 0.0
@export var invulnerable: bool = false
## Without a hit the move stops at this step (-1 = plays in full).
@export var whiff_step: int = -1
## Always a middle hit, or always a lower one, whatever direction is held.
@export var middle_only: bool = false
@export var lower_only: bool = false

@export_group("Motion")
@export var lunge: Vector2 = Vector2.ZERO
@export var lunge_steps: Vector2i = Vector2i(0, 0)
## Instant hop away from the opponent, in pixels.
@export var escape_distance: float = 0.0

@export_group("Warp")
## Gone during these steps (-1 = never). Comes back in front of the opponent, at
## most warp_reach away from where it left.
@export var warp_steps: Vector2i = Vector2i(-1, -1)
@export var warp_reach: float = 0.0
## How far from the opponent, and how high above the floor.
@export var warp_spot: Vector2 = Vector2(105, 0)

@export_group("Throw")
## A grab that connects turns into this move, and its victim is carried along.
@export var follow_up: MoveData
## For a follow-up: where the victim is at each step, in pixels (forward, up).
## They are let go, and take the hit, on the first active step.
@export var carry: PackedVector2Array = PackedVector2Array()

@export_group("Tricks")
## Hit during these steps, this fighter takes no harm and answers with
## counter. One that carries (a throw) only answers someone within reach.
@export var counter: MoveData
@export var counter_steps: Vector2i = Vector2i(-1, -1)
## From the middle of the move on, for so many seconds: hits do not interrupt this
## fighter, or they walk and run faster. trick_effect shows it.
@export var armour_time: float = 0.0
@export var haste_time: float = 0.0
@export var trick_effect: PackedScene
## Trades places with the opponent in the middle of the move, if they are not
## further away than this.
@export var swap_reach: float = 0.0
## The step at which a trick happens (-1 = the middle).
@export var trick_step: int = -1

@export_group("Stance")
## This move is a stance: during stance_steps this fighter is ducked, and each
## attack key begins the move that is listed for it here.
@export var stance: Dictionary[StringName, MoveData] = {}
@export var stance_steps: Vector2i = Vector2i(-1, -1)

@export_group("Extras")
@export var projectile: ProjectileData
@export var spawn_steps: PackedInt32Array = PackedInt32Array()
## Takes the place of the last shot.
@export var last_projectile: ProjectileData
@export var effect: Texture2D

@export_group("AI")
@export var ai_range: Vector2 = Vector2(0, 170)


func is_active(step: int) -> bool:
	return active_steps.x >= 0 and step >= active_steps.x and step <= active_steps.y


## The height this move hits at when `wanted` is held.
func height_for(wanted: HitHeight.Kind) -> HitHeight.Kind:
	if lower_only:
		return HitHeight.Kind.LOWER
	return HitHeight.Kind.MIDDLE if middle_only else wanted


func is_gone(step: int) -> bool:
	return step >= warp_steps.x and step <= warp_steps.y


func is_stance(step: int) -> bool:
	return not stance.is_empty() and step >= stance_steps.x and step <= stance_steps.y


func active_time() -> float:
	return (active_steps.y - active_steps.x + 1) / clip.fps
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
## Always a middle hit, also while up is held.
@export var middle_only: bool = false

@export_group("Motion")
@export var lunge: Vector2 = Vector2.ZERO
@export var lunge_steps: Vector2i = Vector2i(0, 0)
## Instant hop away from the opponent, in pixels.
@export var escape_distance: float = 0.0

@export_group("Throw")
## A grab that connects turns into this move, and its victim is carried along.
@export var follow_up: MoveData
## For a follow-up: where the victim is at each step, in pixels (forward, up).
## They are let go, and take the hit, on the first active step.
@export var carry: PackedVector2Array = PackedVector2Array()

@export_group("Extras")
@export var projectile: ProjectileData
@export var spawn_steps: PackedInt32Array = []
@export var effect: Texture2D

@export_group("AI")
@export var ai_range: Vector2 = Vector2(0, 170)


func is_active(step: int) -> bool:
	return active_steps.x >= 0 and step >= active_steps.x and step <= active_steps.y


func active_time() -> float:
	return (active_steps.y - active_steps.x + 1) / clip.fps
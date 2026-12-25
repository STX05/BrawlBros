class_name HitData
extends Resource
## What happens to a fighter who is touched. Shared by melee moves and projectiles.

@export_group("Hit")
@export var damage: float = 5.0
@export var knockback: Vector2 = Vector2(240, 0)
@export var hitstun: float = 0.32
@export var blockstun: float = 0.22
## Number of times this can connect.
@export var hits: int = 1
## Knocks the victim off their feet.
@export var launches: bool = false
## Grabs ignore blocking but miss airborne fighters.
@export var is_grab: bool = false
## Travels along the floor: reaches someone lying there at any height.
@export var hits_floor: bool = false
## The last hit goes through a block, though it cannot kill then.
@export var breaks_guard: bool = false
## Seconds the victim walks and runs slower, and what shows it.
@export var slow_time: float = 0.0
@export var slow_effect: PackedScene
## Hurts, but neither stuns nor knocks down.
@export var soft: bool = false
## Sends the victim over the attacker's shoulder.
@export var throws_behind: bool = false
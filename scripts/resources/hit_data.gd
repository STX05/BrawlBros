class_name HitData
extends Resource
## What happens to a fighter who is touched. Shared by melee moves and projectiles.

@export_group("Hit")
@export var damage: float = 5.0
@export var knockback: Vector2 = Vector2(240, 0)
@export var hitstun: float = 0.32
@export var blockstun: float = 0.22
@export var hitstop: float = 0.07
## Number of times this can connect.
@export var hits: int = 1
## Knocks the victim off their feet.
@export var launches: bool = false
## Grabs ignore blocking but miss airborne fighters.
@export var is_grab: bool = false
## Travels along the floor: reaches someone lying there at any height.
@export var hits_floor: bool = false
## Sends the victim over the attacker's shoulder.
@export var throws_behind: bool = false
class_name ProjectileData
extends HitData

@export_group("Projectile")
@export var texture: Texture2D
@export var scale: float = 1.0
@export var box: Vector2 = Vector2(40, 30)
@export var spawn_offset: Vector2 = Vector2(90, -150)
@export var speed: float = 800.0
@export var lift: float = 0.0
@export var gravity: float = 0.0
@export var spin: float = 0.0
@export var lifetime: float = 2.0
@export var hit_interval: float = 0.14
## Vertical spacing between shots of the same volley.
@export var spread: float = 0.0
## Extra horizontal distance for every further shot of the same volley.
@export var scatter: float = 0.0
## Appears where the opponent stands, if that is at most this far away.
@export var seeks: float = 0.0
@export var explodes: bool = false
## Harmless for so many seconds, and goes off when its lifetime ends.
@export var delay: float = 0.0
## A thing that stands there and fires these at the opponent.
@export var fires: ProjectileData
@export var fire_every: float = 0.6
## What is left of it after its last hit, instead of a fiery blast.
@export var debris: PackedScene
## Stationary wall that rises from the floor and stops enemy projectiles.
@export var is_wall: bool = false
## Keeps going after its last hit (cars, beams) and is as tough as a wall.
@export var pierces: bool = false


func is_tough() -> bool:
	return is_wall or pierces


## Centre height at which a falling shot touches the floor.
func landing_height() -> float:
	return box.y / 2.0 if pierces or (explodes and box.y > 80.0) else 12.0


## How far ahead of its centre a shot is already dangerous.
func threat_reach() -> float:
	return box.x / 2.0 if pierces else 0.0
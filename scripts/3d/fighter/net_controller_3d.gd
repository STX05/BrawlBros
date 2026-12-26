class_name NetController3D
extends PlayerController3D
## Player 1's keys as they come out of an online fight (Rollback), for either fighter:
## one number per tick, a bit for every key.

## The order matters: directions first, as an attack looks at them.
const KEYS: Array[StringName] = [&"left", &"right", &"up", &"down", &"ultimate", &"u", &"i", &"o", &"j", &"k", &"l"]
const ALL: int = (1 << 11) - 1

## The keys that are down in this tick.
var _now: int = 0


## Before each tick. `before` are the keys of the tick before it.
func take(before: int, now: int) -> void:
	_now = now
	if not enabled:
		return
	for i: int in KEYS.size():
		var bit: int = 1 << i
		if now & bit and not before & bit:
			key_down(KEYS[i])
		elif before & bit and not now & bit:
			key_up(KEYS[i])


func is_held(key: StringName) -> bool:
	return _now & (1 << KEYS.find(key)) != 0


## Only take() presses keys.
func _unhandled_input(_event: InputEvent) -> void:
	pass


## Fights online always count in ticks.
func _seconds(delta: float) -> float:
	return delta

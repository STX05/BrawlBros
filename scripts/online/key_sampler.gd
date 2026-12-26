class_name KeySampler
extends Node
## Collects player 1's keys between two ticks of an online fight. A key that was pressed
## and let go in between still counts for one tick.

var _pressed: int = 0


func _unhandled_input(event: InputEvent) -> void:
	if event.is_echo():
		return
	for i: int in NetController3D.KEYS.size():
		if event.is_action_pressed("p1_" + NetController3D.KEYS[i]):
			_pressed |= 1 << i


## Empty-handed while a menu is open.
func take(listens: bool) -> int:
	var keys: int = _pressed
	_pressed = 0
	if not listens:
		return 0
	for i: int in NetController3D.KEYS.size():
		if Input.is_action_pressed("p1_" + NetController3D.KEYS[i]):
			keys |= 1 << i
	return keys

class_name Journal
extends RefCounted
## What has already been seen and heard of a fight. Online the last moments are played
## again whenever the other player's keys turn out to be different from the guess
## (Rollback): a spark that was there the first time does not come twice, and what
## should never be taken back waits until it is certain. Offline everything is certain.

## The same thing this many ticks earlier or later is still the same thing.
const NEAR: int = 4

## Nothing is ever played again.
var is_certain: bool = true
## This tick has been on the screen before, or a later one has: it is only worked out.
var is_replaying: bool = false
## The tick that runs right now, and the first one that may still change.
var tick: int = 0
var sure_until: int = 0

## What was shown: tick, name, and whether the current version of the fight has it, too.
var _told: Array[Array] = []
## What waits: tick and action.
var _waiting: Array[Array] = []


## Whether something should be shown. It counts as shown from then on.
func is_news(what: String) -> bool:
	if is_certain:
		return true
	for entry: Array in _told:
		if entry[1] == what and not entry[2] and absi((entry[0] as int) - tick) <= NEAR:
			entry[0] = tick
			entry[2] = true
			return false
	_told.append([tick, what, true])
	return true


## Does it as soon as this tick cannot change any more.
func when_sure(action: Callable) -> void:
	if is_certain or tick < sure_until:
		action.call()
	else:
		_waiting.append([tick, action])


## All ticks before `first_open` are certain.
func settle(first_open: int) -> void:
	sure_until = first_open
	while not _waiting.is_empty() and (_waiting[0][0] as int) < first_open:
		((_waiting.pop_front() as Array)[1] as Callable).call()
	while not _told.is_empty() and (_told[0][0] as int) < first_open - 2 * NEAR:
		_told.pop_front()


## Everything from this tick on is played again.
func rewind(to: int) -> void:
	for entry: Array in _told:
		if (entry[0] as int) >= to:
			entry[2] = false
	_waiting = _waiting.filter(func(entry: Array) -> bool: return (entry[0] as int) < to)

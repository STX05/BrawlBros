class_name Rollback
extends RefCounted
## Runs a fight on two computers at once. Only keys travel. The own ones count after DELAY
## ticks; the other player's are guessed (they go on holding what they held) until they
## arrive. If a guess was wrong, the fight goes back to that tick and plays the moments
## since then again, in the same frame.
##
## An ultimate's scene cannot be played again, but keys do nothing in it: before one
## begins and before it ends this waits until nothing is guessed.
##
## Both compare a number that stands for the whole state now and then. Should they ever
## differ, the creator of the room sends their state, and the guest goes on from that.

const DELAY: int = 2
## Ticks to go on without news of the other player.
const MOST_GUESSED: int = 8
## Ticks between two comparisons.
const CHECK_EVERY: int = 30
## Whoever is ahead waits for a tick, but not more often than this.
const WAIT_EVERY: int = 10
const MOST_KEYS: int = 120
## A state is sent in pieces that fit into one packet.
const PIECE: int = 900

enum Kind { KEYS = 1, STATE = 2 }

## Number of this fight, so that packets of the one before do not count.
var game: int = 0
## Ticks since the fight last went on.
var waited: int = 0
## For tests: how often it went back, how far at most, and how often states differed.
var replays: int = 0
var longest_replay: int = 0
## Milliseconds.
var slowest_replay: float = 0.0
var repairs: int = 0
## For tests: called with every tick and its state once that is certain.
var on_certain: Callable

var _match: Match3D
## 0 for the creator of the room, who is player 1, and 1 for the guest.
var _me: int
var _link: Object
## Asks for the keys that are down right now.
var _sample: Callable
## The next tick to run.
var _tick: int = 0
var _mine: PackedInt32Array = []
var _theirs: PackedInt32Array = []
## What was taken for their keys in every tick.
var _used: PackedInt32Array = []
## The state before each tick that may still have to be played again.
var _states: Dictionary[int, Array] = {}
## The fight cannot go back further than this.
var _floor: int = 0
## The first tick with a wrong guess, or -1.
var _wrong: int = -1
## All ticks before it are certain, and have been looked at.
var _settled: int = 0
## So many of the own keys have arrived there.
var _arrived: int = 0
var _their_tick: int = 0
## How many ticks this computer is ahead of the other one, on average.
var _ahead: float = 0.0
var _since_wait: int = 0
var _book: Array[Resource] = []
var _checks: Dictionary[int, int] = {}
var _their_checks: Dictionary[int, int] = {}
var _last_check: int = 0
## Creator: the state that is being sent, and its tick. Guest: the pieces so far.
var _parcel: PackedByteArray = []
var _parcel_tick: int = -1
var _parcel_left: int = 0
var _pieces: Dictionary[int, PackedByteArray] = {}


func _init(fight: Match3D, me: int, link: Object, sample: Callable) -> void:
	_match = fight
	_me = me
	_link = link
	_sample = sample
	_mine.resize(DELAY)
	_theirs.resize(DELAY)
	_match.journal.is_certain = false
	_book = Snapshot.book_of(_match.fighters)


## Every 60th of a second. Usually the fight goes on by one tick.
func advance() -> void:
	for packet: PackedByteArray in _link.poll():
		_read(packet)
	if _wrong >= 0:
		_replay()
	_settle()
	_since_wait += 1
	if _has_to_wait():
		waited += 1
	else:
		waited = 0
		_mine.append((_sample.call() as int) & NetController3D.ALL)
		_run(false)
		_settle()
	_send()


func _has_to_wait() -> bool:
	if _tick - _theirs.size() >= MOST_GUESSED:
		return true
	if _match.needs_certainty(_match.moment()) and _theirs.size() <= _tick:
		return true
	if _ahead >= 1.0 and _since_wait >= WAIT_EVERY:
		_since_wait = 0
		_ahead -= 1.0
		return true
	return false


# --- Ticks ---------------------------------------------------------------------

func _run(again: bool) -> void:
	var delta: float = _match.moment()
	var plays_scene: bool = _match.in_scene()
	if not plays_scene:
		_states[_tick] = _match.save()
	if _used.size() <= _tick:
		_used.resize(_tick + 1)
	_used[_tick] = _their_key(_tick)
	_match.journal.tick = _tick
	_match.journal.is_replaying = again
	if not plays_scene or _match.needs_certainty(delta):
		for player: int in 2:
			var controller: NetController3D = _match.fighters[player].controller
			if player == _me:
				controller.take(_mine[_tick - 1] if _tick > 0 else 0, _mine[_tick])
			else:
				controller.take(_their_key(_tick - 1), _their_key(_tick))
	_match.tick(delta)
	_tick += 1
	if plays_scene or _match.in_scene():
		_states.clear()
		_floor = _tick


## As long as it has not arrived, they are still holding the last one.
func _their_key(tick: int) -> int:
	if tick < 0:
		return 0
	return _theirs[mini(tick, _theirs.size() - 1)]


func _replay() -> void:
	var began: int = Time.get_ticks_usec()
	var now: int = _tick
	replays += 1
	longest_replay = maxi(longest_replay, now - _wrong)
	_match.journal.tick = now
	_match.restore(_states[_wrong])
	_match.journal.rewind(_wrong)
	_tick = _wrong
	_wrong = -1
	while _tick < now:
		_run(true)
	_match.journal.is_replaying = false
	_match.catch_up()
	slowest_replay = maxf(slowest_replay, (Time.get_ticks_usec() - began) / 1000.0)


## Whatever nobody can change any more.
func _settle() -> void:
	var certain: int = mini(_theirs.size(), _tick)
	while _settled < certain:
		if _states.has(_settled):
			if on_certain.is_valid():
				on_certain.call(_settled, _states[_settled])
			if _settled % CHECK_EVERY == 0:
				_checks[_settled] = _number_of(_states[_settled])
				_last_check = _settled
				_compare(_settled)
		_settled += 1
	_match.journal.settle(certain)
	# The last comparison may still need its state (_begin_repair).
	for old: int in _states.keys():
		if old < certain and old != _last_check:
			_states.erase(old)
	_match.forget(certain)


# --- Packets -------------------------------------------------------------------

func _send() -> void:
	var first: int = _arrived
	var count: int = mini(_mine.size() - first, MOST_KEYS)
	var packet: PackedByteArray = []
	packet.resize(24 + count * 2)
	packet.encode_u8(0, Kind.KEYS)
	packet.encode_u8(1, game)
	packet.encode_u32(2, _tick)
	packet.encode_s8(6, clampi(_tick - _their_tick, -127, 127))
	packet.encode_u8(7, count)
	packet.encode_u32(8, _theirs.size())
	packet.encode_u32(12, first)
	packet.encode_u32(16, _last_check)
	packet.encode_u32(20, _checks.get(_last_check, 0))
	for i: int in count:
		packet.encode_u16(24 + i * 2, _mine[first + i])
	_link.send(packet)
	if _parcel_left > 0:
		_parcel_left -= 1
		_send_piece(_parcel_left)


## Anything may arrive here: late, twice, or made up.
func _read(packet: PackedByteArray) -> void:
	if packet.size() < 2 or packet.decode_u8(1) != game:
		return
	match packet.decode_u8(0):
		Kind.KEYS:
			_read_keys(packet)
		Kind.STATE:
			_read_piece(packet)


func _read_keys(packet: PackedByteArray) -> void:
	if packet.size() < 24 or packet.size() != 24 + packet.decode_u8(7) * 2:
		return
	var tick: int = packet.decode_u32(2)
	if tick >= _their_tick:
		_their_tick = tick
		# Both see the other one late by the way of a packet. Half of the difference is what
		# one of them is really ahead.
		_ahead = lerpf(_ahead, ((_tick - tick) - packet.decode_s8(6)) / 2.0, 0.1)
	_arrived = clampi(packet.decode_u32(8), _arrived, _mine.size())
	var first: int = packet.decode_u32(12)
	for i: int in packet.decode_u8(7):
		var at: int = first + i
		if at != _theirs.size() or at > _tick + MOST_KEYS:
			continue
		var keys: int = packet.decode_u16(24 + i * 2) & NetController3D.ALL
		_theirs.append(keys)
		if at < _tick and at >= _floor and _used[at] != keys and (_wrong < 0 or at < _wrong):
			_wrong = at
	var check: int = packet.decode_u32(16)
	if check > 0 and check < _tick + MOST_KEYS and not _their_checks.has(check):
		_their_checks[check] = packet.decode_u32(20)
		_compare(check)


# --- If the fights ever differ ---------------------------------------------------

func _number_of(state: Array) -> int:
	return hash(var_to_bytes(Snapshot.pack(state, _book))) & 0xffffffff


func _compare(tick: int) -> void:
	if not _checks.has(tick) or not _their_checks.has(tick):
		return
	if _checks[tick] != _their_checks[tick]:
		repairs += 1
		if _me == 0 and _parcel_left == 0:
			_begin_repair()
	for old: int in _checks.keys():
		if old < tick:
			_checks.erase(old)
	for old: int in _their_checks.keys():
		if old < tick:
			_their_checks.erase(old)


func _begin_repair() -> void:
	if not _states.has(_last_check):
		return
	_parcel = var_to_bytes(Snapshot.pack(_states[_last_check], _book)).compress(FileAccess.COMPRESSION_DEFLATE)
	_parcel_tick = _last_check
	_parcel_left = _count_pieces(_parcel.size()) * 3          # each of them three times, as some get lost


func _count_pieces(size: int) -> int:
	return ceili(size / float(PIECE))


func _send_piece(number: int) -> void:
	var count: int = _count_pieces(_parcel.size())
	var piece: int = number % count
	var packet: PackedByteArray = []
	packet.resize(8)
	packet.encode_u8(0, Kind.STATE)
	packet.encode_u8(1, game)
	packet.encode_u32(2, _parcel_tick)
	packet.encode_u8(6, piece)
	packet.encode_u8(7, count)
	packet.append_array(_parcel.slice(piece * PIECE, (piece + 1) * PIECE))
	_link.send(packet)


func _read_piece(packet: PackedByteArray) -> void:
	if _me == 0 or packet.size() <= 8 or packet.size() > 8 + PIECE:
		return
	var tick: int = packet.decode_u32(2)
	if tick < _parcel_tick or tick < _floor or tick >= _tick:
		return
	if tick > _parcel_tick:
		_parcel_tick = tick
		_pieces.clear()
	_pieces[packet.decode_u8(6)] = packet.slice(8)
	var count: int = packet.decode_u8(7)
	if _pieces.size() < count:
		return
	var whole: PackedByteArray = []
	for i: int in count:
		if not _pieces.has(i):
			return
		whole.append_array(_pieces[i])
	_pieces.clear()
	_parcel_tick += 1          # not the same one again
	var state: Variant = bytes_to_var(whole.decompress_dynamic(1 << 20, FileAccess.COMPRESSION_DEFLATE))
	if state is Array and (state as Array).size() == 5:
		_states[tick] = Snapshot.unpack(state, _book, _match.fighters)
		_wrong = tick if _wrong < 0 else mini(_wrong, tick)
		_settled = mini(_settled, tick)
		for old: int in _checks.keys():
			if old >= tick:
				_checks.erase(old)

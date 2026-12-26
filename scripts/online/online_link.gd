class_name OnlineLink
extends RefCounted
## Brings packets to the other player and back. Straight to their computer if possible:
## both ask a public server which address the internet sees them at, tell each other
## through the room, and send to each other at once, which opens the way in most home
## routers. Until that works, and whenever it stops, packets go through the room server.

## Where to ask for one's own address (STUN, RFC 8489).
const MIRRORS: Array[String] = ["stun.cloudflare.com:3478", "stun.l.google.com:19302"]
const COOKIE: int = 0x2112A442
## Every packet between the players begins with this and the secret of the room, so that
## nobody else can get one in.
const MARK: int = 0xB7
const SECRET_SIZE: int = 8
const HEAD: int = 1 + SECRET_SIZE + 1
const MOST_BYTES: int = 1200
## Addresses to try, at most.
const MOST_ADDRESSES: int = 5
## Milliseconds: between two knocks while the direct way is not open and once it is, until it
## counts as closed, and between two questions for one's own address.
const KNOCK_EVERY: int = 100
const KNOCK_OPEN: int = 1000
const CLOSED_AFTER: int = 1500
const ASK_EVERY: int = 500
const MOST_ASKED: int = 12

enum Kind { KNOCK = 0, KEYS = 1, STATE = 2, LOBBY = 10 }

## Own addresses have changed: the other one has to know them.
signal found

var is_direct: bool = false
## What arrived for the lobby.
var lobby: Array[PackedByteArray] = []

## Sends bytes through the room server.
var _relay: Callable
var _secret: PackedByteArray = []
var _socket: PacketPeerUDP = PacketPeerUDP.new()
var _public: Array = []
var _theirs: Array[Array] = []
## The address that answers.
var _way: Array = []
var _heard_direct: int = -CLOSED_AFTER
var _heard: int = 0
var _knocked: int = 0
var _asked: int = 0
var _asked_at: int = -ASK_EVERY
var _question: PackedByteArray = []
var _lookups: Dictionary[int, int] = {}
var _mirrors: Array[Array] = []
var _fight: Array[PackedByteArray] = []
var _skip: bool = false


func _init(relay: Callable) -> void:
	_relay = relay
	_socket.bind(0)
	_heard = Time.get_ticks_msec()
	for mirror: String in MIRRORS:
		_lookups[IP.resolve_hostname_queue_item(mirror.get_slice(":", 0), IP.TYPE_IPV4)] = int(mirror.get_slice(":", 1))
	_question = Crypto.new().generate_random_bytes(20)
	_question.encode_u32(0, 0x00000100)          # a question without anything in it, in network order
	for i: int in 4:
		_question[4 + i] = (COOKIE >> (24 - 8 * i)) & 255


func close() -> void:
	for lookup: int in _lookups:
		IP.erase_resolve_item(lookup)
	_lookups.clear()
	_socket.close()


## The same one on both sides.
func set_secret(secret: PackedByteArray) -> void:
	_secret = secret


## Where this computer can perhaps be reached: [address, port].
func addresses() -> Array:
	var list: Array = _public.duplicate()
	for address: String in IP.get_local_addresses():
		if address.count(".") == 3 and not address.begins_with("127.") and not address.begins_with("169.254."):
			list.append([address, _socket.get_local_port()])
	return list.slice(0, MOST_ADDRESSES)


## What the other one has sent as their addresses. Not to be trusted.
func set_their_addresses(list: Array) -> void:
	_theirs.clear()
	for entry: Variant in list.slice(0, MOST_ADDRESSES):
		if entry is Array and (entry as Array).size() == 2 and entry[0] is String and (entry[1] is int or entry[1] is float):
			var address: String = entry[0]
			var port: int = int(entry[1])
			if address.is_valid_ip_address() and address.count(".") == 3 and port > 0 and port < 65536:
				_theirs.append([address, port])


## Seconds since anything has come from the other one.
func silence() -> float:
	return (Time.get_ticks_msec() - _heard) / 1000.0


# --- Packets --------------------------------------------------------------------

func send(packet: PackedByteArray) -> void:
	if _secret.is_empty() or packet.is_empty():
		return
	if is_direct:
		_post(_way, packet[0], packet.slice(1))
		return
	# The room server counts messages. Every packet of keys also has those of the last ones.
	if packet[0] == Kind.KEYS:
		_skip = not _skip
		if _skip:
			return
	_relay.call(_wrap(packet[0], packet.slice(1)))


## Packets for the fight (Rollback).
func poll() -> Array[PackedByteArray]:
	pump()
	var here: Array[PackedByteArray] = _fight
	_fight = []
	return here


## Something came through the room server.
func take(raw: PackedByteArray) -> void:
	_open(raw)


## As often as possible.
func pump() -> void:
	var now: int = Time.get_ticks_msec()
	_look_for_mirrors()
	if _public.is_empty() and _asked < MOST_ASKED and now - _asked_at >= ASK_EVERY and not _mirrors.is_empty():
		_asked_at = now
		_asked += 1
		for mirror: Array in _mirrors:
			_socket.set_dest_address(mirror[0], mirror[1])
			_socket.put_packet(_question)
	while _socket.get_available_packet_count() > 0:
		var raw: PackedByteArray = _socket.get_packet()
		if _socket.get_packet_error() != OK:
			continue
		var from: Array = [_socket.get_packet_ip(), _socket.get_packet_port()]
		if from in _mirrors:
			_read_mirror(raw)
		elif _open(raw):
			_way = from
			_heard_direct = now
			# Whoever sends more than knocks this way knows that it is open.
			if raw[HEAD - 1] != Kind.KNOCK or (raw.size() > HEAD and raw[HEAD] == 1):
				if not is_direct:
					_knocked = 0          # tell them at once
				is_direct = true
	if is_direct and now - _heard_direct > CLOSED_AFTER:
		is_direct = false
	if _secret.is_empty() or now - _knocked < (KNOCK_OPEN if is_direct else KNOCK_EVERY):
		return
	_knocked = now
	var hears: PackedByteArray = [int(now - _heard_direct < CLOSED_AFTER)]
	for address: Array in _theirs:
		_post(address, Kind.KNOCK, hears)
	if not _way.is_empty() and _way not in _theirs:
		_post(_way, Kind.KNOCK, hears)


func _wrap(kind: int, body: PackedByteArray) -> PackedByteArray:
	var raw: PackedByteArray = [MARK]
	raw.append_array(_secret)
	raw.append(kind)
	raw.append_array(body)
	return raw


func _post(to: Array, kind: int, body: PackedByteArray) -> void:
	_socket.set_dest_address(to[0], to[1])
	_socket.put_packet(_wrap(kind, body))


## True if it really comes from the other player.
func _open(raw: PackedByteArray) -> bool:
	if _secret.is_empty() or raw.size() < HEAD or raw.size() > MOST_BYTES or raw[0] != MARK or raw.slice(1, 1 + SECRET_SIZE) != _secret:
		return false
	_heard = Time.get_ticks_msec()
	match raw[HEAD - 1]:
		Kind.KNOCK:
			pass
		Kind.LOBBY:
			lobby.append(raw.slice(HEAD))
		_:
			_fight.append(raw.slice(HEAD - 1))
	return true


# --- One's own address -------------------------------------------------------------

func _look_for_mirrors() -> void:
	for lookup: int in _lookups.keys():
		var status: IP.ResolverStatus = IP.get_resolve_item_status(lookup)
		if status == IP.RESOLVER_STATUS_WAITING:
			continue
		if status == IP.RESOLVER_STATUS_DONE:
			_mirrors.append([IP.get_resolve_item_address(lookup), _lookups[lookup]])
		IP.erase_resolve_item(lookup)
		_lookups.erase(lookup)


## The answer lists the address the question came from, mixed with the cookie.
func _read_mirror(raw: PackedByteArray) -> void:
	if raw.size() < 20 or raw[0] != 1 or raw[1] != 1 or raw.slice(4, 20) != _question.slice(4, 20) or not _public.is_empty():
		return
	var at: int = 20
	while at + 4 <= raw.size():
		var what: int = raw[at] << 8 | raw[at + 1]
		var size: int = raw[at + 2] << 8 | raw[at + 3]
		if what == 0x0020 and size >= 8 and at + 12 <= raw.size() and raw[at + 5] == 1:
			var port: int = (raw[at + 6] << 8 | raw[at + 7]) ^ (COOKIE >> 16)
			var parts: PackedStringArray = []
			for i: int in 4:
				parts.append(str(raw[at + 8 + i] ^ ((COOKIE >> (24 - 8 * i)) & 255)))
			_public = [[".".join(parts), port]]
			found.emit()
			return
		at += 4 + size + (4 - size % 4) % 4

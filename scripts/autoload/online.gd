extends Node
## Playing with a friend at another computer: finds them by the code of a room, and keeps
## both games on the same screen. In the lobby each side only says how things are with
## them (_mine), again and again, so nothing has to arrive for certain.

## Something about the room or the friend is different now.
signal changed
## The friend is gone, or never came. `reason` is for the player to read; `by_them` if
## it was not this computer that dropped out.
signal ended(reason: String, by_them: bool)

enum Stage { OFF, CONNECTING, WAITING, GREETING, TOGETHER }

const SERVER_SETTING: String = "brawl_bros/online/room_server"
const MENU: String = "res://scenes/ui/online.tscn"
const CODE_LENGTH: int = 5
const REFUSED: Dictionary[String, String] = {
	"no_room": "There is no room with this code.",
	"full": "This room is already full.",
	"taken": "That did not work. Please try again.",
	"gone": "Your friend has left.",
	"nobody came": "Nobody came for a long time, so the room is closed.",
}
## Seconds: to reach the room server, to greet each other, and without a sign of life
## until the friend counts as gone. Loading a fight takes a while on slow computers.
const REACH_TIME: float = 10.0
const GREET_TIME: float = 10.0
const LOST_AFTER: float = 10.0
## Ticks between two messages about oneself.
const SAY_EVERY: int = 6

var stage: Stage = Stage.OFF
var code: String = ""
## 0 for the creator of the room, who is player 1.
var side: int = 0
## Why the last meeting ended, for the online menu.
var last_words: String = ""

var _room: WebSocketPeer
var _link: OnlineLink
var _secret: PackedByteArray = []
var _was_open: bool = false
## The room server says that the friend is no longer there.
var _has_vanished: bool = false
var _clock: float = 0.0
var _ticks: int = 0
## Number of the current fight, or of the last one.
var _game: int = 0
## "pick", "stage", "ready": the fight they are ready for, "left": the fight after which they
## wanted to choose other fighters, "gone".
var _mine: Dictionary = {}
var _friend: Dictionary = {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if not ProjectSettings.has_setting(SERVER_SETTING):
		ProjectSettings.set_setting(SERVER_SETTING, "")
	_forget()


## Where the rooms are. "server=ws://..." after -- on the command line comes first, for tests.
func server() -> String:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("server="):
			return arg.trim_prefix("server=")
	return (ProjectSettings.get_setting(SERVER_SETTING) as String).trim_suffix("/")


func create_room() -> void:
	_connect_to("/new", 0)


func join_room(wanted: String) -> void:
	code = clean(wanted)
	_connect_to("/join/" + code, 1)


## What can be part of a code, in capitals.
static func clean(text: String) -> String:
	var out: String = ""
	for letter: String in text.to_upper():
		if letter in "ABCDEFGHJKLMNPQRSTUVWXYZ23456789":
			out += letter
	return out.left(CODE_LENGTH)


func leave() -> void:
	if stage == Stage.TOGETHER:
		_mine["gone"] = true
		for i: int in 5:          # one of them will arrive
			_say()
	Game.online = false
	_close()


func is_together() -> bool:
	return stage == Stage.TOGETHER


# --- Before and after a fight ----------------------------------------------------

func choose(pick: int) -> void:
	_mine["pick"] = pick
	Game.picks[side] = pick


func choose_stage(stage_number: int) -> void:
	_mine["stage"] = stage_number


## For the next fight. There is no way back, or one could begin without the other.
func be_ready() -> void:
	_mine["ready"] = _game + 1
	_say()
	changed.emit()


func am_ready() -> bool:
	return _mine["ready"] == _game + 1


func is_friend_ready() -> bool:
	return _friend.get("ready", 0) == _game + 1


## Both go back to character select.
func change_fighters() -> void:
	_mine["left"] = _game
	_say()
	_go_choosing()


func _go_choosing() -> void:
	_game += 1          # a wish for a rematch is void now
	Game.go_to(Game.CHARACTER_SELECT)


# --- The room -----------------------------------------------------------------------

func _connect_to(path: String, new_side: int) -> void:
	_close()
	last_words = ""
	side = new_side
	if server() == "":
		_end("The room server is not set up yet.\nSee tools/room_server/README.md", false)
		return
	_room = WebSocketPeer.new()
	_room.heartbeat_interval = 3.0
	_clock = 0.0
	if _room.connect_to_url(server() + path) != OK:
		_end("The room server's address is not valid.", false)
		return
	_enter(Stage.CONNECTING)


func _enter(next: Stage) -> void:
	stage = next
	_clock = 0.0
	changed.emit()


func _process(delta: float) -> void:
	if stage == Stage.OFF:
		return
	_clock += delta / Engine.time_scale
	_read_room()
	if stage == Stage.CONNECTING and _clock > REACH_TIME:
		_end("The room server does not answer.", false)
	elif stage == Stage.GREETING and _clock > GREET_TIME:
		_end("Your friend does not answer.", true)


func _physics_process(_delta: float) -> void:
	if _link == null:
		return
	_link.pump()
	_ticks += 1
	if _ticks % SAY_EVERY == 0:
		_say()
	for packet: PackedByteArray in _link.lobby:
		_read_friend(packet)
		if _link == null:
			return
	_link.lobby.clear()
	if stage != Stage.TOGETHER:
		return
	if _link.silence() > LOST_AFTER:
		# Who still reaches the room server is not the one who dropped out.
		if _is_room_open() or _has_vanished:
			_end("Your friend has lost the connection.", true)
		else:
			_end("The connection is lost.", false)
	elif Game.is_leaving():
		return
	elif am_ready() and is_friend_ready():
		_begin_fight()
	elif _game > 0 and _friend.get("left", 0) == _game:
		_go_choosing()


func _is_room_open() -> bool:
	return _room != null and _room.get_ready_state() == WebSocketPeer.STATE_OPEN


func _read_room() -> void:
	if _room == null:
		return
	_room.poll()
	while _room != null and _room.get_available_packet_count() > 0:
		var packet: PackedByteArray = _room.get_packet()
		if _room.was_string_packet():
			var message: Variant = JSON.parse_string(packet.get_string_from_utf8())
			if message is Dictionary:
				_read_message(message)
		elif _link:
			_link.take(packet)
	if _room == null:
		return
	if _room.get_ready_state() == WebSocketPeer.STATE_OPEN:
		_was_open = true
	elif _room.get_ready_state() == WebSocketPeer.STATE_CLOSED and _room.get_close_reason() == "gone":
		_lose_friend()
	elif _room.get_ready_state() == WebSocketPeer.STATE_CLOSED and stage != Stage.TOGETHER:
		# Its last message may have been lost on the way out, but the reason is not.
		_end(REFUSED.get(_room.get_close_reason(), "The connection to the room server is lost." if _was_open else "The room server cannot be reached."), false)


func _read_message(message: Dictionary) -> void:
	match message.get("t"):
		"room":
			code = clean(str(message.get("code", "")))
			_enter(Stage.WAITING)
		"friend":
			if side == 0:
				_secret = Crypto.new().generate_random_bytes(OnlineLink.SECRET_SIZE)
			_link = OnlineLink.new(_relay)
			_link.found.connect(_greet)
			_enter(Stage.GREETING)
			_greet()
		"hello":
			_read_greeting(message)
		"refused":
			_end(REFUSED.get(message.get("why"), "The room server said no."), false)
		"gone":
			_lose_friend()


## Their connection to the server has ended. If they still answer directly, that is all.
func _lose_friend() -> void:
	_has_vanished = true
	if stage != Stage.TOGETHER or not _link.is_direct:
		_end("Your friend has left.", true)


func _relay(raw: PackedByteArray) -> void:
	if _is_room_open():
		_room.put_packet(raw)


func _greet() -> void:
	if _is_room_open():
		_room.send_text(JSON.stringify({"t": "hello", "game": fingerprint(), "secret": _secret.hex_encode() if side == 0 else "", "at": _link.addresses()}))


func _read_greeting(message: Dictionary) -> void:
	if _link == null:
		return
	if message.get("game") != fingerprint():
		_end("You and your friend have different versions of the game.", false)
		return
	if side == 1:
		var secret: PackedByteArray = str(message.get("secret", "")).hex_decode()
		if secret.size() != OnlineLink.SECRET_SIZE:
			return
		_secret = secret
	_link.set_secret(_secret)
	if message.get("at") is Array:
		_link.set_their_addresses(message["at"])
	if stage == Stage.GREETING:
		_say()


# --- The friend -----------------------------------------------------------------------

func _say() -> void:
	if _link:
		var packet: PackedByteArray = [OnlineLink.Kind.LOBBY]
		packet.append_array(var_to_bytes(_mine))
		_link.send(packet)


func _read_friend(packet: PackedByteArray) -> void:
	var news: Variant = bytes_to_var(packet)
	if not news is Dictionary:
		return
	var clean_news: Dictionary = _blank()
	for key: String in clean_news:
		var value: Variant = (news as Dictionary).get(key)
		if typeof(value) != typeof(clean_news[key]):
			return
		clean_news[key] = value
	clean_news["pick"] = clampi(clean_news["pick"], 0, Game.roster.size() - 1)
	clean_news["stage"] = clampi(clean_news["stage"], 0, Game.STAGES.size() - 1)
	if clean_news["gone"]:
		_end("Your friend has left.", true)
		return
	var is_new: bool = clean_news != _friend
	_friend = clean_news
	Game.picks[1 - side] = _friend["pick"]
	if side == 1:
		Game.stage = _friend["stage"]
	if stage == Stage.GREETING:
		_begin_together()
	elif is_new:
		changed.emit()


func _begin_together() -> void:
	Game.online = true
	Game.side = side
	Game.link = _link
	Game.vs_ai = false
	Game.training = false
	_enter(Stage.TOGETHER)
	Game.go_to(Game.CHARACTER_SELECT)


func _begin_fight() -> void:
	_game += 1
	Game.game_number = _game % 256
	Game.picks[side] = _mine["pick"]
	Game.picks[1 - side] = _friend["pick"]
	Game.stage = _friend["stage"] if side == 1 else _mine["stage"]
	Game.go_to(Game.MATCH_3D)


# --- The end -----------------------------------------------------------------------------

func _end(reason: String, by_them: bool) -> void:
	last_words = reason
	_close()
	ended.emit(reason, by_them)


func _close() -> void:
	if _link:
		_link.close()
	if _room:
		_room.close()
		for i: int in 3:
			_room.poll()
	_forget()
	if stage != Stage.OFF:
		_enter(Stage.OFF)


## Game.online stays: a screen that is just being built must not take this for a local fight.
func _forget() -> void:
	_link = null
	_room = null
	_secret = []
	_was_open = false
	_has_vanished = false
	_game = 0
	_friend = {}
	_mine = _blank()
	_mine["pick"] = Game.picks[side]
	_mine["stage"] = Game.stage


func _blank() -> Dictionary:
	return {"pick": 0, "stage": 0, "ready": 0, "left": -1, "gone": false}


## Two games fit together if the numbers behind all fighters and the rules are the same.
static func fingerprint() -> String:
	var parts: Array = [ProjectSettings.get_setting("application/config/version")]
	for data: FighterData in Game.roster:
		parts.append(Snapshot.describe(data))
	for script: Script in [Fighter3D, Match3D, Rollback, HitHeight, Hitbox3D, Projectile3D, FighterController, PlayerController, PlayerController3D]:
		var constants: Dictionary = script.get_script_constant_map()
		for title: Variant in constants:
			var value: Variant = constants[title]
			if not value is Object:
				parts.append([title, str(value) if not value is Resource else ""])
	return "%08x" % hash(var_to_str(parts))

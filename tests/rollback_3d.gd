extends Node
## Two copies of a fight that only know each other's keys, as in an online fight, with a
## bad connection between them. Both have to be the same at every tick, and the same as the
## fight without any delay.
## godot --headless --path . --fixed-fps 60 res://tests/rollback_3d.tscn -- ids=4,6 ticks=3000 late=5 loss=10
##   health: what both begin the first round with, so that ultimates and K.O.s come soon
##   late: ticks a packet needs, changing by up to jitter=; loss, twice: percent; seed
##   only=lists compares the lists of variables, only=repair makes the fights differ on purpose,
##   only=link tests the way between two games (in real time, so without --fixed-fps)
## Exit code = number of failed checks.

const MATCH: String = "res://scenes/3d/match_3d.tscn"

var _args: Dictionary[String, String] = {"ids": "4,6", "ticks": "3000", "late": "5", "jitter": "3", "loss": "10", "twice": "5", "seed": "1", "only": "fight", "health": "70"}
var _passed: int = 0
var _failed: int = 0


## One end of a connection. Packets of the other end arrive late, not at all, or twice.
class Wire:
	var other: Wire
	var dice: RandomNumberGenerator = RandomNumberGenerator.new()
	var late: int = 0
	var jitter: int = 0
	var loss: int = 0
	var twice: int = 0
	var now: int = 0
	var coming: Array[Array] = []

	func send(packet: PackedByteArray) -> void:
		if dice.randi() % 100 < loss:
			return
		for copy: int in 2 if dice.randi() % 100 < twice else 1:
			other.coming.append([now + late + (dice.randi() % (jitter + 1)), packet])

	func poll() -> Array[PackedByteArray]:
		now += 1
		var here: Array[PackedByteArray] = []
		for entry: Array in coming.duplicate():
			if (entry[0] as int) <= now:
				here.append(entry[1])
				coming.erase(entry)
		return here


## Somebody who hammers on the keys. The keys only depend on the tick and the seed.
class Masher:
	var dice: RandomNumberGenerator = RandomNumberGenerator.new()
	var way: int = 0
	var way_left: int = 0
	var hits: int = 0
	var hits_left: int = 0

	func keys() -> int:
		way_left -= 1
		hits_left -= 1
		if way_left <= 0:
			way_left = dice.randi_range(2, 25)
			way = [0, 1, 2, 1, 2, 4, 8, 6, 5, 9, 10][dice.randi() % 11]
		if hits_left <= 0:
			hits = 0
			if dice.randf() < 0.13:
				hits_left = dice.randi_range(1, 5)
				hits = 1 << dice.randi_range(5, 10)
				if dice.randf() < 0.5:
					hits |= 1 << dice.randi_range(5, 10)
				if dice.randf() < 0.12:
					hits = 1 << 4
		return way | hits


func _ready() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if "=" in arg:
			_args[arg.get_slice("=", 0)] = arg.get_slice("=", 1)
	match _args["only"]:
		"lists":
			await _test_lists()
		"link":
			await _test_link()
		"repair":
			await _test_repair()
		_:
			await _test_fight()
	print("RESULT passed=%d failed=%d" % [_passed, _failed])
	get_tree().quit(_failed)


func _test_fight() -> void:
	var plain: Array = await _fight(false)
	var late: Array = await _fight(true)
	var told: Array[Dictionary] = [plain[0], late[0], late[1]]
	var ticks: int = told.map(func(one: Dictionary) -> int: return one.keys().max()).min()
	var differs: Array[int] = [-1, -1]
	for i: int in ticks:
		for k: int in 2:
			if differs[k] < 0 and told[0].has(i) and told[k + 1].get(i) != told[0][i]:
				differs[k] = i
				_explain(told[0][i], told[k + 1].get(i))
	_check("late keys change nothing in %d ticks (first difference: %s)" % [ticks, differs], ticks >= int(_args["ticks"]) * (0.8 if int(_args["late"]) < 8 else 0.4) and differs == [-1, -1])
	print("     %d ticks of ultimates' scenes in between" % (ticks + 1 - told[0].size()))
	_check("no state had to be repaired (%d)" % late[3], late[3] == 0)
	_check("moments were played again (%d times, at most %d ticks)" % [late[2], late[4]], (late[2] as int) > 50 or int(_args["late"]) <= Rollback.DELAY)


## Every state of both copies by its tick, how often they went back and how often they
## were repaired, and the longest way back.
func _fight(bad: bool, disturb: int = -1) -> Array:
	var ids: PackedStringArray = _args["ids"].split(",")
	Game.picks = [int(ids[0]), int(ids[1])]
	Game.vs_ai = false
	Game.online = true
	var wires: Array[Wire] = [Wire.new(), Wire.new()]
	var fights: Array[Match3D] = []
	var mashers: Array[Masher] = []          # a Callable alone does not keep them
	var told: Array[Dictionary] = [{}, {}]
	for side: int in 2:
		wires[side].other = wires[1 - side]
		wires[side].dice.seed = int(_args["seed"]) * 10 + side
		if bad:
			wires[side].late = int(_args["late"])
			wires[side].jitter = int(_args["jitter"])
			wires[side].loss = int(_args["loss"])
			wires[side].twice = int(_args["twice"])
		Game.side = side
		Game.link = wires[side]
		var fight: Match3D = load(MATCH).instantiate()
		add_child(fight)
		for fighter: Fighter3D in fight.fighters:
			fighter.health = float(_args["health"])
		var masher: Masher = Masher.new()
		mashers.append(masher)
		masher.dice.seed = int(_args["seed"]) * 100 + side
		fight.online._sample = masher.keys
		fight.online.on_certain = func(tick: int, state: Array) -> void: told[side][tick] = Snapshot.pack(state, fight.online._book)
		fights.append(fight)
	var began: int = Time.get_ticks_usec()
	for i: int in int(_args["ticks"]):
		if i == disturb:
			# The states to go back to as well, or the next correction would put it right.
			fights[1].fighters[0].health = 77.0
			for state: Array in fights[1].online._states.values():
				state[2][0][Fighter3D.STATE.find(&"health")] = 77.0
		await get_tree().physics_frame
	print("     %s: %.2f ms a frame for both, round %d, waited %d" % ["late" if bad else "plain", (Time.get_ticks_usec() - began) / 1000.0 / int(_args["ticks"]),
		fights[0].round_number, int(_args["ticks"]) - fights[0].online._tick])
	var out: Array = [told[0], told[1], fights[0].online.replays + fights[1].online.replays, fights[0].online.repairs + fights[1].online.repairs,
		maxi(fights[0].online.longest_replay, fights[1].online.longest_replay)]
	for fight: Match3D in fights:
		fight.queue_free()
	Engine.time_scale = 1.0
	await get_tree().physics_frame
	await get_tree().physics_frame
	return out


## Which variables differ.
func _explain(one: Array, other: Variant) -> void:
	if other == null:
		print("     that tick is missing")
		return
	var names: Array = [Match3D.STATE, null, Fighter3D.STATE, Fighter3D.STATE, null]
	for i: int in one.size():
		if one[i] == other[i]:
			continue
		if i == 2 or i == 3:
			var parts: Array = [Fighter3D.STATE, Hitbox3D.STATE, null, null, FighterModel3D.STATE, NetController3D.new().saved_names()]
			for k: int in parts.size():
				_explain_list("fighter %d" % (i - 1), parts[k], one[i][k], other[i][k])
		else:
			_explain_list("part %d" % i, names[i], one[i], other[i])


func _explain_list(title: String, names: Variant, one: Variant, other: Variant) -> void:
	if one == other:
		return
	if names == null:
		print("     %s: %s / %s" % [title, one, other])
		return
	for i: int in (names as Array).size():
		if one[i] != other[i]:
			print("     %s %s: %s / %s" % [title, names[i], one[i], other[i]])


func _test_repair() -> void:
	var out: Array = await _fight(true, 700)
	var told: Array[Dictionary] = [out[0], out[1]]
	var last: int = mini(told[0].keys().max(), told[1].keys().max())
	var apart: Array = told[0].keys().filter(func(tick: int) -> bool: return tick <= last and told[1].has(tick) and told[0][tick] != told[1][tick])
	print("     differed from %s to %s" % [apart.min(), apart.max()])
	_check("a difference is noticed (%d)" % out[3], (out[3] as int) > 0)
	_check("and gone within two seconds", apart.is_empty() or (apart.max() as int) < 700 + 120)


## Two ends in this process, with a relay in between that only counts.
func _test_link() -> void:
	var ends: Array[OnlineLink] = [null, null]
	var relayed: Array[int] = [0]
	for i: int in 2:
		ends[i] = OnlineLink.new(func(raw: PackedByteArray) -> void:
			relayed[0] += 1
			ends[1 - i].take(raw))
	var secret: PackedByteArray = [1, 2, 3, 4, 5, 6, 7, 8]
	for end: OnlineLink in ends:
		end.set_secret(secret)
	var word: PackedByteArray = [OnlineLink.Kind.STATE, 42]
	ends[0].send(word)
	_check("before there is a direct way it goes through the server", relayed[0] == 1 and ends[1].poll() == [word])
	var port: int = ends[1]._socket.get_local_port()
	for i: int in 2:
		ends[i].set_their_addresses([["127.0.0.1", ends[1 - i]._socket.get_local_port()], ["nonsense", 5], ["1.2.3.4", 99999], 7])
	_check("addresses that make no sense are left out", ends[0]._theirs.size() == 1)
	await _pump(ends, 0.6)
	_check("the direct way opens on both sides", ends[0].is_direct and ends[1].is_direct)
	relayed[0] = 0
	ends[0].send(word)
	await _pump_until(ends, 1)
	_check("and is used", relayed[0] == 0 and ends[1].poll() == [word])

	var stranger: PacketPeerUDP = PacketPeerUDP.new()
	stranger.set_dest_address("127.0.0.1", port)
	var wrong: PackedByteArray = [OnlineLink.MARK, 8, 7, 6, 5, 4, 3, 2, 1, OnlineLink.Kind.STATE, 42]
	var huge: PackedByteArray = ends[0]._wrap(OnlineLink.Kind.STATE, word)
	huge.resize(1400)
	for junk: PackedByteArray in [[1] as PackedByteArray, wrong, ends[0]._wrap(OnlineLink.Kind.STATE, word).slice(0, 5), huge]:
		stranger.put_packet(junk)
	await _pump(ends, 0.3)
	_check("packets of strangers and broken ones are thrown away", ends[1].poll().is_empty() and ends[0].is_direct)

	ends[1]._socket = PacketPeerUDP.new()          # the way is suddenly closed
	ends[1]._socket.bind(0)
	ends[1].set_their_addresses([])
	ends[1]._way = []
	await _pump(ends, 2.0)
	ends[0].send(word)
	_check("when it closes, the server takes over", not ends[0].is_direct and relayed[0] > 0 and ends[1].poll() == [word])
	await _pump(ends, 1.0)
	print("     this computer's address as the internet sees it: %s" % ("found" if not ends[0]._public.is_empty() else "NOT found (no internet, or STUN is blocked)"))
	for end: OnlineLink in ends:
		end.close()

	var sampler: KeySampler = KeySampler.new()
	add_child(sampler)
	for pressed: bool in [true, false]:
		var event: InputEvent = InputMap.action_get_events(&"p1_u")[0].duplicate()
		event.set(&"pressed", pressed)
		event.device = 0
		Input.parse_input_event(event)
	Input.flush_buffered_events()
	var bit: int = 1 << NetController3D.KEYS.find(&"u")
	_check("a key that is let go at once counts for one tick", sampler.take(true) == bit and sampler.take(true) == 0)
	sampler.queue_free()


func _pump(ends: Array[OnlineLink], seconds: float) -> void:
	var until: int = Time.get_ticks_msec() + int(seconds * 1000.0)
	while Time.get_ticks_msec() < until:
		for end: OnlineLink in ends:
			end.pump()
		await get_tree().process_frame


func _pump_until(ends: Array[OnlineLink], count: int) -> void:
	for i: int in 200:
		ends[1].pump()
		if ends[1]._fight.size() >= count:
			return
		await get_tree().process_frame


## Whoever adds a variable has to say whether it decides a fight.
func _test_lists() -> void:
	Game.online = false
	Game.vs_ai = false
	var fight: Match3D = load(MATCH).instantiate()
	add_child(fight)
	await get_tree().physics_frame
	var shot: Projectile3D = fight.projectile_scene.instantiate()
	var net: NetController3D = NetController3D.new()
	_compare(fight, Match3D.STATE, Match3D.NOT_STATE)
	_compare(fight.fighters[0], Fighter3D.STATE, Fighter3D.NOT_STATE)
	_compare(fight.fighters[0].hitbox, Hitbox3D.STATE, Hitbox3D.NOT_STATE)
	_compare(shot, Projectile3D.STATE, Projectile3D.NOT_STATE)
	_compare(net, net.saved_names(), [&"prefix", &"_now"])
	shot.free()
	net.free()
	_test_defaults()
	fight.queue_free()


## Exporting puts a list back to its default if that is not of the very same type: a plain
## [0] for a PackedInt32Array once cost all clips their frames in the exported game.
func _test_defaults() -> void:
	var wrong: Array[String] = []
	for script: Script in [AnimClip, HitData, MoveData, ProjectileData, FighterData, FighterLook3D, UltimateScene, TemplateBox]:
		for property: Dictionary in script.get_script_property_list():
			var kind: int = property["type"]
			var otherwise: Variant = script.get_property_default_value(property["name"])          # null if it is worked out
			if kind >= TYPE_PACKED_BYTE_ARRAY and otherwise != null and typeof(otherwise) != kind:
				wrong.append("%s.%s" % [script.get_global_name(), property["name"]])
	_check("packed lists have packed defaults, not: %s" % [wrong], wrong.is_empty())


func _compare(what: Object, saved: Array[StringName], other: Array[StringName]) -> void:
	var missing: Array[StringName] = []
	var known: Array[StringName] = []
	for property: Dictionary in what.get_property_list():
		if (property["usage"] as int) & PROPERTY_USAGE_SCRIPT_VARIABLE:
			known.append(property["name"])
			if property["name"] not in saved and property["name"] not in other:
				missing.append(property["name"])
	var gone: Array = (saved + other).filter(func(wanted: StringName) -> bool: return wanted not in known and wanted not in [&"position", &"rotation"])
	_check("%s lists all of its variables, missing: %s, too many: %s" % [(what.get_script() as Script).get_global_name(), missing, gone], missing.is_empty() and gone.is_empty())


func _check(label: String, ok: bool) -> void:
	if ok:
		_passed += 1
	else:
		_failed += 1
	print("%s %s" % ["ok  " if ok else "FAIL", label])

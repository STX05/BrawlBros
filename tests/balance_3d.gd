extends Node
## Balance report for the 3D version: computer-controlled fighters play many
## single rounds and the results are printed as JSON.
## godot --headless --path . --fixed-fps 60 res://tests/balance_3d.tscn -- shard=0/8 rounds=2 seed=1
## Every ordered pair (no mirror matches) plays `rounds` rounds; shards split the pairs.
## only=4 plays just the pairs with that roster entry.

## Ticks, for 100 seconds of the fight.
const LIMIT: int = int(6000 / Match3D.PACE)

var _damage: Dictionary[String, float] = {}
var _uses: Dictionary[String, int] = {}
var _wins: Dictionary[String, int] = {}


func _ready() -> void:
	var args: Dictionary[String, String] = {"shard": "0/1", "rounds": "2", "seed": "1", "only": "-1"}
	for arg: String in OS.get_cmdline_user_args():
		var pair: PackedStringArray = arg.split("=")
		args[pair[0]] = pair[1]
	var part: PackedStringArray = args["shard"].split("/")
	seed(int(args["seed"]) * 1000 + int(part[0]))
	var index: int = 0
	for i: int in Game.roster.size():
		for k: int in Game.roster.size():
			if i == k or (int(args["only"]) >= 0 and int(args["only"]) not in [i, k]):
				continue
			if index % int(part[1]) == int(part[0]):
				await _play(i, k, int(args["rounds"]))
			index += 1
	print("BALANCE ", JSON.stringify({"wins": _wins, "damage": _damage, "uses": _uses}))
	get_tree().quit()


func _play(i: int, k: int, rounds: int) -> void:
	Game.picks = [i, k]
	Game.vs_ai = true
	var arena: Match3D = load(Game.MATCH_3D).instantiate()
	add_child(arena)
	var brain: AIController3D = AIController3D.new()
	var first: Fighter3D = arena.fighters[0]
	first.controller.queue_free()
	first.controller = brain
	brain.body = first
	first.add_child(brain)
	for fighter: Fighter3D in arena.fighters:
		fighter.knocked_out.disconnect(arena._on_knocked_out)      # rounds are counted here instead
	while not arena.fighting:
		await get_tree().physics_frame
	for r: int in rounds:
		for child: Node in arena.effect_root.get_children():
			child.queue_free()
		for p: int in 2:
			arena.fighters[p].meter = 0.0
			arena.fighters[p].reset(-Match3D.START_X if p == 0 else Match3D.START_X, 1 if p == 0 else -1)
			arena.fighters[p].controller.enabled = true
		arena.time_left = 1000.0
		await _round(arena)
	arena.queue_free()
	await get_tree().physics_frame


func _round(arena: Match3D) -> void:
	var a: Fighter3D = arena.fighters[0]
	var b: Fighter3D = arena.fighters[1]
	var last_move: Array[MoveData] = [null, null]
	var health: Array[float] = [a.health, b.health]
	for tick: int in LIMIT:
		await get_tree().physics_frame
		for p: int in 2:
			var me: Fighter3D = arena.fighters[p]
			if me.is_attacking() and (me.move != last_move[p] or me._attack_age < 0.001):
				last_move[p] = me.move
				var used: String = me.data.display_name + "/" + me.move.display_name
				_uses[used] = _uses.get(used, 0) + 1
			if me.health < health[p] and last_move[1 - p]:
				var by: String = arena.fighters[1 - p].data.display_name + "/" + last_move[1 - p].display_name
				_damage[by] = _damage.get(by, 0.0) + health[p] - me.health
			health[p] = me.health
		if a.state == Fighter3D.State.KO or b.state == Fighter3D.State.KO:
			break
	var ahead: float = a.health / Fighter3D.MAX_HEALTH - b.health / Fighter3D.MAX_HEALTH
	if ahead != 0.0:
		var key: String = "%s>%s" % ([a.data.display_name, b.data.display_name] if ahead > 0.0 else [b.data.display_name, a.data.display_name])
		_wins[key] = _wins.get(key, 0) + 1

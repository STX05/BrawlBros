class_name Projectile3D
extends Area3D
## A flying attack or a rising rock wall, driven by the shared ProjectileData.
## Match3D calls tick(), and says before every tick what it touches.

## It is no longer part of the fight, but may still be fading.
signal gone(shot: Projectile3D, fades: bool)
## The rest is only for eyes and ears, except fired.
signal impact(at: Vector3, strength: float, blocked: bool)
## It went off, on a fighter or anywhere else.
signal exploded(data: ProjectileData, at: Vector3)
signal broke(debris: PackedScene, at: Vector3, way: Vector3)
signal fired(data: ProjectileData, origin: Vector3, way: Vector3)

const DEPTH: float = 1.0
const WALL_TOUGHNESS: int = 4
## Height a small shot settles at, by the height of the hit, and how fast.
const LANE_UPPER: float = 212.0
const LANE_LOWER: float = 48.0
const LANE_SPEED: float = 900.0
## How fast a homing shot turns (radians a second). It never turns back.
const TURN_SPEED: float = 7.0
## Once close (Fighter3D.HOMING_SIGHT) it follows for this long, then flies straight on.
const HOMING_TIME: float = 0.45
const STATE: Array[StringName] = [
	&"position", &"rotation", &"line", &"height", &"is_ultimate", &"is_homing", &"basic", &"_catches", &"_homing_left", &"_lane",
	&"_velocity", &"_age", &"_until_shot", &"_wait", &"_hits_left", &"_toughness",
]
const NOT_STATE: Array[StringName] = [
	&"shape", &"data", &"shooter", &"serial", &"dead", &"journal", &"box", &"touches_opponent", &"crossing", &"_visual", &"_fade",
]
const EFFECTS: String = "res://scenes/3d/effects/%s.tscn"

@export var shape: CollisionShape3D

var data: ProjectileData
var shooter: Fighter3D
## Counts the shots of a match. Two that meet need an order that is the same everywhere.
var serial: int = 0
## Gone for the fight.
var dead: bool = false
var journal: Journal = Journal.new()
## At the end of the last tick: its box (none while it is harmless) and what it touched.
var box: Box3D
var touches_opponent: bool = false
var crossing: Array[Projectile3D] = []
## Flat direction of flight. The node's own +X points along it.
var line: Vector3 = Vector3.RIGHT
var height: HitHeight.Kind = HitHeight.Kind.MIDDLE
var is_ultimate: bool = false
## Still follows a close opponent who sidesteps.
var is_homing: bool = false
## Fired at someone who was stunned: they stay so until it has struck.
var _catches: bool = false
## Number of the light or heavy attack that fired it, otherwise 0.
var basic: int = 0

var _homing_left: float = HOMING_TIME
var _lane: float = 0.0
var _visual: Node3D
var _fade: Tween
var _velocity: Vector3
var _age: float = 0.0
var _until_shot: float = 0.0
var _wait: float = 0.0
var _hits_left: int = 1
var _toughness: int = 1


func setup(new_data: ProjectileData, new_shooter: Fighter3D) -> void:
	data = new_data
	shooter = new_shooter
	line = shooter.heading
	rotation.y = FightAxis.yaw_of(line)
	height = shooter.hit_height
	is_ultimate = shooter.is_ultimate
	basic = shooter.basic_attack()
	_catches = shooter.is_catching()
	is_homing = not is_ultimate and shooter.move == shooter.homing
	dead = false
	visible = true
	if _fade:
		_fade.kill()
	_age = 0.0
	_wait = 0.0
	_homing_left = HOMING_TIME
	_velocity = (line * (data.speed + _throw_further()) + Vector3(0, data.lift, 0)) * WorldScale.M
	_hits_left = data.hits
	_until_shot = data.fire_every
	shape.disabled = data.delay > 0.0
	_toughness = WALL_TOUGHNESS if data.is_tough() else data.hits
	(shape.shape as BoxShape3D).size = WorldScale.size(data.box, DEPTH)
	# The 3D effect shares its name with the picture: fireball.png -> fireball.tscn
	if _visual:
		_visual.free()
	_visual = (load(EFFECTS % kind()) as PackedScene).instantiate()
	_visual.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF     # moves with this node
	add_child(_visual)
	if is_ultimate:
		_visual.scale = Vector3.ONE * data.scale
	if data.is_wall:
		position.y = data.box.y * WorldScale.M / 2.0
		_visual.position.y = -position.y
		_visual.scale.y = 0.1
	_lane = _find_lane()
	_fit_height()


## Falling shots at someone who is caught beyond their reach: the middle of the
## volley comes down on them.
func _throw_further() -> float:
	if not _catches or data.gravity <= 0.0:
		return 0.0
	var height_left: float = maxf(position.y / WorldScale.M - Fighter3D.STAND_HEIGHT / 2.0, 0.0)
	var fall_time: float = (data.lift + sqrt(data.lift * data.lift + 2.0 * data.gravity * height_left)) / data.gravity
	var nearest: float = data.spawn_offset.x + data.speed * fall_time
	var spread_out: float = data.scatter * (shooter.move.spawn_steps.size() - 1)
	var gap: float = shooter.distance_to_opponent()
	return (gap - nearest - spread_out / 2.0) / fall_time if gap > nearest + spread_out else 0.0


func kind() -> String:
	return data.texture.resource_path.get_file().get_basename()


func save() -> Array:
	return [Snapshot.read(self, STATE), (shape.shape as BoxShape3D).size, shape.position, shape.disabled]


## Also brings it back if it is already gone.
func restore(saved: Array) -> void:
	Snapshot.write(self, STATE, saved[0])
	(shape.shape as BoxShape3D).size = saved[1]
	shape.position = saved[2]
	shape.disabled = saved[3]
	if not dead:
		return
	dead = false
	visible = true
	if _fade:
		_fade.kill()
	_visual.scale = Vector3.ONE * (data.scale if is_ultimate else 1.0)


## What it could hit in the coming tick.
func find_box() -> void:
	crossing.clear()
	box = null if shape.disabled else Box3D.new(position, rotation.y, shape)
	touches_opponent = box != null and box.touches(shooter.opponent.hurtbox.box())


func tick(delta: float) -> void:
	_age += delta
	_wait -= delta
	if _age > data.lifetime:
		if data.delay > 0.0:
			_burst(false)
		else:
			_fade_out()
		return
	if data.fires:
		_shoot(delta)
		return
	if _age < data.delay:
		return
	shape.disabled = false
	if data.is_wall:
		_visual.scale.y = minf(0.1 + (_age - data.delay) * 8.0, 1.0)
	if is_homing:
		_follow(shooter.opponent, delta)
	_velocity.y -= data.gravity * WorldScale.M * delta
	position += _velocity * delta
	if data.gravity == 0.0:
		position.y = move_toward(position.y, _lane, LANE_SPEED * WorldScale.M * delta)
		_fit_height()
	if data.spin != 0.0 and not journal.is_replaying:
		_visual.rotate_object_local(Vector3.FORWARD, data.spin * delta)
	if data.gravity > 0.0:
		_fit_height()
		if position.y < _floor_height():
			if data.explodes:
				_burst(false)
			else:
				_roll_out()
			return
	_check_contacts()


## Always at the opponent, wherever they have gone.
func _shoot(delta: float) -> void:
	_until_shot -= delta
	var way: Vector3 = FightAxis.flat(shooter.opponent.position - position)
	if way.length() > 0.1:
		rotation.y = lerp_angle(rotation.y, FightAxis.yaw_of(way.normalized()), 1.0 - exp(-10.0 * delta))
	if _until_shot <= 0.0 and not shooter.opponent.is_down():
		_until_shot = data.fire_every
		line = way.normalized()
		fired.emit(data.fires, position + line * 0.35 + Vector3(0, 0.12, 0), line)


## Flies this way instead of the way its shooter looks.
func turn_to(way: Vector3) -> void:
	line = way
	rotation.y = FightAxis.yaw_of(line)
	_velocity = line * data.speed * WorldScale.M
	height = HitHeight.Kind.MIDDLE
	_lane = position.y
	_catches = false
	is_homing = false
	is_ultimate = false
	basic = 0
	_fit_height()


func is_catch_of(fighter: Fighter3D) -> bool:
	return _catches and shooter == fighter and _hits_left > 0 and not dead


func is_threat_to(target: Fighter3D) -> bool:
	if dead or shooter != target.opponent or data.is_wall or data.soft or data.fires or data.delay > 0.0:
		return false
	var offset: Vector3 = target.position - position
	if absf(offset.dot(line.cross(Vector3.UP))) > Fighter3D.LANE:
		return false
	var gap: float = offset.dot(line) / WorldScale.M
	var reach: float = data.threat_reach()
	return gap > -40.0 - reach and gap < 420.0 + reach


func _follow(target: Fighter3D, delta: float) -> void:
	var way: Vector3 = FightAxis.flat(target.position - position)
	if way.length() > Fighter3D.HOMING_SIGHT * WorldScale.M:
		return
	_homing_left -= delta
	if _homing_left <= 0.0 or way.dot(line) <= 0.0:
		is_homing = false          # lost sight: from now on a step avoids it
		return
	line = line.rotated(Vector3.UP, clampf(line.signed_angle_to(way, Vector3.UP), -TURN_SPEED * delta, TURN_SPEED * delta))
	rotation.y = FightAxis.yaw_of(line)
	_velocity = line * data.speed * WorldScale.M + Vector3(0, _velocity.y, 0)


## Small shots fly at head or shin height, beams tilt a little that way, and
## anything big keeps to its place on the floor.
func _find_lane() -> float:
	var metres: float = WorldScale.M
	if height == HitHeight.Kind.MIDDLE or data.is_wall or data.soft or data.box.y > 100.0:
		return position.y
	if data.speed == 0.0:
		return position.y + (30.0 if height == HitHeight.Kind.UPPER else -40.0) * metres
	return (LANE_UPPER if height == HitHeight.Kind.UPPER else LANE_LOWER) * metres


func _floor_height() -> float:
	return (data.landing_height() if data.explodes else data.box.y / 2.0) * WorldScale.M


## The hitbox reaches as high and low as its kind of hit does. Falling bombs
## keep their real size.
func _fit_height() -> void:
	if data.gravity > 0.0 and data.explodes:
		return
	var centre: float = position.y / WorldScale.M
	var span: Vector2 = HitHeight.reach(height, centre - data.box.y / 2.0, centre + data.box.y / 2.0)
	(shape.shape as BoxShape3D).size.y = (span.y - span.x) * WorldScale.M
	shape.position.y = ((span.x + span.y) / 2.0 - centre) * WorldScale.M


## Another projectile ran into this one.
func absorb(power: int) -> void:
	_toughness -= power
	if _toughness <= 0:
		_burst(true)


func _check_contacts() -> void:
	if touches_opponent:
		_touch_fighter(shooter.opponent)
	for other: Projectile3D in crossing:
		if dead:
			return
		if other.dead or data.soft or other.data.soft:
			continue
		# Only one of the pair resolves the clash. Turrets leave it to the other one.
		if other.shooter != shooter and (serial < other.serial or other.data.fires):
			var power: int = mini(_toughness, other._toughness)
			other.absorb(power)
			absorb(power)


func _touch_fighter(target: Fighter3D) -> void:
	if _wait > 0.0 or _hits_left <= 0:
		return
	if not is_homing and target.sidesteps(position, line, shooter):
		return
	if target.receive_hit(data, line, shooter, _hits_left == 1, height, is_ultimate, basic) == Fighter3D.HitResult.MISS:
		return
	_hits_left -= 1
	_wait = data.hit_interval
	if _hits_left <= 0 and not data.is_tough():
		_burst(false)


## The fighter who was hit already shows a spark, so only clashes add their own.
func _burst(clashed: bool) -> void:
	if data.debris:
		_tell(broke, [data.debris, position, line])
		_tell(exploded, [data, position])
	elif data.explodes:
		_tell(impact, [position, maxf(3.0, data.box.x / 60.0), false])   # a car makes a bigger blast
		_tell(exploded, [data, position])
	elif clashed:
		_tell(impact, [position, 0.6, true])
	leave(false)


## Ends its part in the fight. While it fades it is only something to look at.
func leave(fades: bool = false) -> void:
	dead = true
	gone.emit(self, fades)


## What has been seen or heard does not come again (Journal).
func _tell(what: Signal, args: Array) -> void:
	if journal.is_news("shot %d %s" % [serial, what.get_name()]):
		what.emit.callv(args)


## A thrown weight that missed: harmless once it is on the ground.
func _roll_out() -> void:
	leave(true)
	position.y = _floor_height()
	var tween: Tween = create_tween().set_parallel()
	_fade = tween
	tween.tween_property(self, ^"position", position + line * 0.9, 0.6).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tween.tween_property(_visual, ^"rotation:z", _visual.rotation.z - 4.0, 0.6).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tween.chain().tween_property(_visual, ^"scale", Vector3.ONE * 0.05, 0.2)
	tween.chain().tween_callback(_vanish)


func _fade_out() -> void:
	leave(true)
	var tween: Tween = create_tween()
	_fade = tween
	# A beam thins out along its whole length, everything else shrinks away.
	var is_beam: bool = data.pierces and data.speed == 0.0
	tween.tween_property(_visual, ^"scale", Vector3(1, 0.02, 0.02) if is_beam else Vector3.ONE * 0.05, 0.18)
	tween.tween_callback(_vanish)


## Online it may still have to come back, so Match3D frees it later.
func _vanish() -> void:
	visible = false
	if journal.is_certain:
		queue_free()

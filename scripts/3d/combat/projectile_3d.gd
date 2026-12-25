class_name Projectile3D
extends Area3D
## A flying attack or a rising rock wall, driven by the shared ProjectileData.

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
const EFFECTS: String = "res://scenes/3d/effects/%s.tscn"

@export var shape: CollisionShape3D

var data: ProjectileData
var shooter: Fighter3D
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
	_velocity = (line * (data.speed + _throw_further()) + Vector3(0, data.lift, 0)) * WorldScale.M
	_hits_left = data.hits
	_until_shot = data.fire_every
	shape.disabled = data.delay > 0.0
	_toughness = WALL_TOUGHNESS if data.is_tough() else data.hits
	(shape.shape as BoxShape3D).size = WorldScale.size(data.box, DEPTH)
	# The 3D effect shares its name with the picture: fireball.png -> fireball.tscn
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


func _physics_process(delta: float) -> void:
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
		_visual.scale.y = minf(_visual.scale.y + delta * 8.0, 1.0)
	if is_homing:
		_follow(shooter.opponent, delta)
	_velocity.y -= data.gravity * WorldScale.M * delta
	position += _velocity * delta
	if data.gravity == 0.0:
		position.y = move_toward(position.y, _lane, LANE_SPEED * WorldScale.M * delta)
		_fit_height()
	if data.spin != 0.0:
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
	return _catches and shooter == fighter and _hits_left > 0 and not is_queued_for_deletion()


func is_threat_to(target: Fighter3D) -> bool:
	if shooter == target or data.is_wall or data.soft or data.fires or data.delay > 0.0:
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
	for area: Area3D in get_overlapping_areas():
		if area is Hurtbox3D:
			_touch_fighter((area as Hurtbox3D).fighter)
		elif area is Projectile3D:
			var other: Projectile3D = area
			if data.soft or other.data.soft:
				continue
			# Only one of the pair resolves the clash. Turrets leave it to the other one.
			if other.shooter != shooter and (get_instance_id() < other.get_instance_id() or other.data.fires):
				var power: int = mini(_toughness, other._toughness)
				other.absorb(power)
				absorb(power)
		if is_queued_for_deletion():
			return


func _touch_fighter(target: Fighter3D) -> void:
	if target == shooter or _wait > 0.0 or _hits_left <= 0:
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
		broke.emit(data.debris, position, line)
		exploded.emit(data, position)
	elif data.explodes:
		impact.emit(position, maxf(3.0, data.box.x / 60.0), false)   # a car makes a bigger blast
		exploded.emit(data, position)
	elif clashed:
		impact.emit(position, 0.6, true)
	queue_free()


## A thrown weight that missed: harmless once it is on the ground.
func _roll_out() -> void:
	set_physics_process(false)
	shape.set_deferred(&"disabled", true)
	position.y = _floor_height()
	var tween: Tween = create_tween().set_parallel()
	tween.tween_property(self, ^"position", position + line * 0.9, 0.6).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tween.tween_property(_visual, ^"rotation:z", _visual.rotation.z - 4.0, 0.6).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tween.chain().tween_property(_visual, ^"scale", Vector3.ONE * 0.05, 0.2)
	tween.chain().tween_callback(queue_free)


func _fade_out() -> void:
	set_physics_process(false)
	shape.set_deferred(&"disabled", true)
	var tween: Tween = create_tween()
	# A beam thins out along its whole length, everything else shrinks away.
	var is_beam: bool = data.pierces and data.speed == 0.0
	tween.tween_property(_visual, ^"scale", Vector3(1, 0.02, 0.02) if is_beam else Vector3.ONE * 0.05, 0.18)
	tween.tween_callback(queue_free)
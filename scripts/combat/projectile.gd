class_name Projectile
extends Area2D
## A flying attack (shuriken, fireball, rocket...) or a rising rock wall.

signal impact(at: Vector2, strength: float, blocked: bool)

const WALL_TOUGHNESS: int = 4

@export var sprite: Sprite2D
@export var shape: CollisionShape2D

var data: ProjectileData
var shooter: Fighter
var direction: int = 1

var _velocity: Vector2
var _age: float = 0.0
var _wait: float = 0.0
var _hits_left: int = 1
var _toughness: int = 1


func setup(new_data: ProjectileData, new_shooter: Fighter, new_direction: int) -> void:
	data = new_data
	shooter = new_shooter
	direction = new_direction
	_velocity = Vector2(data.speed * direction, -data.lift)
	_hits_left = data.hits
	_toughness = WALL_TOUGHNESS if data.is_tough() else data.hits
	sprite.texture = data.texture
	sprite.scale = Vector2(data.scale * direction, data.scale)
	var rect: RectangleShape2D = shape.shape
	rect.size = data.box
	if data.is_wall:
		sprite.scale.y = 0.1
		_rest_on_floor()


func _physics_process(delta: float) -> void:
	_age += delta
	_wait -= delta
	if _age > data.lifetime:
		_fade_out()
		return
	if data.is_wall:
		sprite.scale.y = minf(sprite.scale.y + delta * data.scale * 8.0, data.scale)
		_rest_on_floor()
	_velocity.y += data.gravity * delta
	position += _velocity * delta
	if data.gravity > 0.0 and data.spin == 0.0:
		rotation = _velocity.angle() + (PI if direction < 0 else 0.0)
	else:
		rotation += data.spin * direction * delta
	if data.gravity > 0.0 and position.y > -data.landing_height():
		_burst(false)
		return
	_check_contacts()


func is_threat_to(target: Fighter) -> bool:
	if shooter == target or data.is_wall:
		return false
	var gap: float = (target.position.x - position.x) * direction
	var reach: float = data.threat_reach()
	return gap > -40.0 - reach and gap < 420.0 + reach


## Another projectile ran into this one.
func absorb(power: int) -> void:
	_toughness -= power
	if _toughness <= 0:
		_burst(true)


func _check_contacts() -> void:
	for area: Area2D in get_overlapping_areas():
		if area is Hurtbox:
			_touch_fighter((area as Hurtbox).fighter)
		elif area is Projectile:
			var other: Projectile = area
			# Only one of the pair resolves the clash.
			if other.shooter != shooter and get_instance_id() < other.get_instance_id():
				var power: int = mini(_toughness, other._toughness)
				other.absorb(power)
				absorb(power)
		if is_queued_for_deletion():
			return


func _touch_fighter(target: Fighter) -> void:
	if target == shooter or _wait > 0.0 or _hits_left <= 0:
		return
	var result: Fighter.HitResult = target.receive_hit(data, direction, shooter, _hits_left == 1)
	if result == Fighter.HitResult.MISS:
		return
	_hits_left -= 1
	_wait = data.hit_interval
	if _hits_left <= 0 and not data.is_tough():
		_burst(false)


func _rest_on_floor() -> void:
	position.y = -data.texture.get_height() * sprite.scale.y / 2.0


## The fighter who was hit already shows a spark, so only clashes add their own.
func _burst(clashed: bool) -> void:
	if data.explodes:
		impact.emit(position, 3.0, false)
	elif clashed:
		impact.emit(position, 0.6, true)
	queue_free()


func _fade_out() -> void:
	set_physics_process(false)
	shape.set_deferred(&"disabled", true)
	var tween: Tween = create_tween()
	tween.tween_property(self, ^"modulate:a", 0.0, 0.15)
	tween.tween_callback(queue_free)
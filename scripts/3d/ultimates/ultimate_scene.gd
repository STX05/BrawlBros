class_name UltimateScene
extends Node3D
## What follows when an ultimate has landed: a short film with both fighters in
## it, which deals the damage in parts. The scene of each fighter fills the
## timeline in _compose(); Match3D runs it and takes the fighters back afterwards.
##
## Everything is in metres and seconds, as the star sees it: +X is where the star
## was looking, +Z points to the camera's side, and the star begins at the origin.

## Something hits the victim. The place is in the world.
signal struck(at: Vector3, strength: float)
signal shaken(pixels: float)
signal flashed(colour: Color, seconds: float)
signal heard(sound: String, at: Vector3)
## Whether the scene now plays in its own world instead of on the stage.
signal moved(away: bool)

## Fighters turn over around the middle of their body.
const MIDDLE: Vector3 = Vector3(0, 0.95, 0)
const FOV: float = 30.0
const TITLE_TIME: float = 1.15
## The head of someone who is held by the feet stays this far above the floor.
const HEAD_ROOM: float = 0.17
## Fighters have clips here, but no steps to count.
const NO_STEPS: AnimClip = preload("res://assets/fighters/shared/no_steps.tres")
const BACKDROP: PackedScene = preload("res://scenes/3d/effects/ultimate_backdrop.tscn")

## Shown while the scene is away from the stage. Without one it stays there.
@export var world: Node3D
## Shown on the stage.
@export var props: Node3D
@export var environment: Environment
## Sounds that only this scene has, in the fighter's folder of assets/audio/moves.
@export var sounds: PackedStringArray = PackedStringArray()

var star: Fighter3D
var victim: Fighter3D
var time: float = 0.0
## Set by _compose().
var length: float = 5.0
## The scene's own clock runs this much slower or faster.
var pace: float = 1.0
var away: bool = false

var _cues: Array[Cue] = []
var _next: int = 0
var _paths: Dictionary[Node3D, Array] = {}
var _passed: Dictionary[Node3D, int] = {}
var _sizes: Dictionary[Node3D, Vector3] = {}
var _speeds: Dictionary[Fighter3D, float] = {}
var _ties: Array[Tie] = []
## Where the middle of each fighter was in the last tick, and how they were turned.
var _was: Dictionary[Fighter3D, Transform3D] = {}
## The middle between their hands in the last tick, as their model sees it.
var _hands: Dictionary[Fighter3D, Vector3] = {}
var _shots: Array[Shot] = []
var _shot: int = -1
var _damage: float = 0.0
## The share of it that is done, and the victim's health before.
var _dealt: float = 0.0
var _health: float = 0.0
## What this showing has added. Gone when it ends.
var _extras: Node3D


class Cue:
	var at: float
	var action: Callable


class Mark:
	var at: float
	var place: Vector3
	## turn, tilt and spin in degrees.
	var angles: Vector3
	var cut: bool


## A place the camera passes: where it looks, and through what lens (angle, roll).
class View extends Mark:
	var look: Vector3
	var lens: Vector3


class Tie:
	var at: float
	var until: float
	var bone: StringName
	var holder: Fighter3D
	var who: Fighter3D
	var places: Array[Vector3]
	var angles: Array[Vector3]
	## These two bones of theirs are in the holder's hands.
	var held: Array[StringName] = []
	## Comes there from wherever they are within so many seconds.
	var soft: float = 0.0
	var begun: bool = false
	var before: Transform3D


class Shot:
	var at: float
	var eyes: Array[Vector3]
	var looks: Array[Vector3]
	var fov: float
	var follows: Node3D
	var roll: float
	## Where it goes on to (pan), beginning with its own place.
	var path: Array[View] = []


func _ready() -> void:
	_extras = Node3D.new()
	add_child(_extras)
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON
	visible = false
	_show_place(false)
	process_mode = Node.PROCESS_MODE_DISABLED


## The timeline: the functions below, in any order.
func _compose() -> void:
	pass


## For whatever has to be worked out anew every tick.
func _act(_delta: float) -> void:
	pass


# --- Timeline ------------------------------------------------------------------

func cue(at: float, action: Callable) -> void:
	var entry: Cue = Cue.new()
	entry.at = at
	entry.action = action
	_cues.append(entry)


## A cue that another one adds while the scene runs.
func cue_now(moment: float, action: Callable) -> void:
	var entry: Cue = Cue.new()
	entry.at = moment
	entry.action = action
	var i: int = _next
	while i < _cues.size() and _cues[i].at <= moment:
		i += 1
	_cues.insert(i, entry)


## Where somebody or something is at that moment; in between it glides. `turn` 0
## looks along +X, 90 toward the camera, 180 back at the star. `tilt` turns over in
## the picture (counter-clockwise), then `spin` swings everything around the
## vertical axis. With `cut` it is there at once.
func at(who: Node3D, moment: float, place: Vector3, turn: float = 0.0, tilt: float = 0.0, spin: float = 0.0, cut: bool = false) -> void:
	var key: Mark = Mark.new()
	key.at = moment
	key.place = place
	key.angles = Vector3(turn, tilt, spin)
	key.cut = cut
	if not _paths.has(who):
		_paths[who] = []
		_passed.erase(who)
		if not _sizes.has(who):
			_sizes[who] = who.scale
	_paths[who].append(key)


func put(who: Node3D, moment: float, place: Vector3, turn: float = 0.0, tilt: float = 0.0, spin: float = 0.0) -> void:
	at(who, moment, place, turn, tilt, spin, true)


## Somebody hangs on a bone of the other one, for throws. The middle of their body
## is at `place`, seen from that bone (forward, up, right); so are the angles. With
## `soft` they get there from wherever they are in so many seconds.
func tie(who: Fighter3D, moment: float, until: float, bone: StringName, place: Vector3, angles: Vector3, place_to: Vector3 = Vector3.INF, angles_to: Vector3 = Vector3.INF, soft: float = 0.0) -> Tie:
	var entry: Tie = Tie.new()
	entry.at = moment
	entry.until = until
	entry.bone = bone
	entry.who = who
	entry.holder = who.opponent
	entry.places = [place, place if place_to == Vector3.INF else place_to]
	entry.angles = [angles, angles if angles_to == Vector3.INF else angles_to]
	entry.soft = soft
	_ties.append(entry)
	return entry


## The other one has them by both ankles: these are in the hands, whatever the size
## of the two. The angles are seen from the holder.
func hold_ankles(who: Fighter3D, moment: float, until: float, angles: Vector3, angles_to: Vector3 = Vector3.INF, soft: float = 0.0) -> void:
	tie(who, moment, until, &"", Vector3.ZERO, angles, Vector3.INF, angles_to, soft).held = [&"LeftFoot", &"RightFoot"]


## Let go: goes from wherever they are to a place on the stage, and stays there.
func settle(who: Fighter3D, moment: float, seconds: float, place: Vector3, turn: float = 0.0, tilt: float = 0.0) -> void:
	tie(who, moment, moment + seconds, &"", place, Vector3(turn, tilt, 0.0), Vector3.INF, Vector3.INF, seconds)
	put(who, moment + seconds, place, turn, tilt)


func act(who: Fighter3D, moment: float, clip: StringName, speed: float = 1.0) -> void:
	cue(moment, func() -> void:
		who.model.play_clip(NO_STEPS, clip)
		_speeds[who] = speed)


## The camera, until the next shot. It drifts from the first to the second place.
func shot(moment: float, eye: Vector3, look: Vector3, eye_to: Vector3 = Vector3.INF, look_to: Vector3 = Vector3.INF, fov: float = FOV, roll: float = 0.0) -> void:
	var entry: Shot = Shot.new()
	entry.at = moment
	entry.eyes = [eye, eye if eye_to == Vector3.INF else eye_to]
	entry.looks = [look, look if look_to == Vector3.INF else look_to]
	entry.fov = fov
	entry.roll = roll
	_shots.append(entry)


## The last shot goes on to this view without a cut, and passes through it.
func pan(moment: float, eye: Vector3, look: Vector3, fov: float = FOV, roll: float = 0.0) -> void:
	var entry: Shot = _shots[-1]
	if entry.path.is_empty():
		entry.path.append(_view(entry.at, entry.eyes[0], entry.looks[0], entry.fov, entry.roll))
	entry.path.append(_view(moment, eye, look, fov, roll))


func _view(moment: float, eye: Vector3, look: Vector3, fov: float, roll: float) -> View:
	var view: View = View.new()
	view.at = moment
	view.place = eye
	view.look = look
	view.lens = Vector3(fov, roll, 0.0)
	return view


## The same as shot(), but all places are seen from `who`, wherever they go.
func follow(moment: float, who: Node3D, eye: Vector3, look: Vector3, eye_to: Vector3 = Vector3.INF, look_to: Vector3 = Vector3.INF, fov: float = FOV, roll: float = 0.0) -> void:
	shot(moment, eye, look, eye_to, look_to, fov, roll)
	_shots[-1].follows = who


## A part of the damage. All shares together are 1; the last hit takes the rest.
func hurt(moment: float, share: float, strength: float = 1.5, place: Vector3 = Vector3.INF) -> void:
	cue(moment, func() -> void:
		_dealt += share
		victim.suffer(_health - _damage * _dealt if _dealt < 0.999 else _health - _damage)
		struck.emit(to_global(place) if place != Vector3.INF else victim.model.bone_position(&"UpperChest"), strength))


func shake(moment: float, pixels: float) -> void:
	cue(moment, func() -> void: shaken.emit(pixels))


func flash(moment: float, colour: Color = Color.WHITE, seconds: float = 0.18) -> void:
	cue(moment, func() -> void: flashed.emit(colour, seconds))


## A sound of this scene, or of any move of the star ("mo/ground_and_pound_hit").
func sound(moment: float, wanted: String, place: Vector3 = Vector3(0, 1, 0)) -> void:
	cue(moment, func() -> void: heard.emit(wanted if "/" in wanted else _folder() + wanted, to_global(place)))


func slow(moment: float, speed: float) -> void:
	cue(moment, func() -> void: pace = speed)


func show_at(moment: float, who: Node3D, on: bool = true) -> void:
	cue(moment, func() -> void: who.visible = on)


## An effect that comes and goes by itself, or after `life` seconds.
func spawn(moment: float, scene: PackedScene, place: Vector3, size: float = 1.0, turn: float = 0.0, life: float = 0.0) -> void:
	cue(moment, func() -> void: add(scene, place, size, turn, life))


## Leaves the stage for the scene's own world, or comes back.
func go_away(moment: float, on: bool = true) -> void:
	cue(moment, func() -> void:
		_show_place(on)
		moved.emit(on))


## The star's pose in front of a wall of speed lines, while the title is shown.
func title(seconds: float = TITLE_TIME, room: float = 1.0, behind: float = 1.5, clip_speed: float = 1.0) -> void:
	put(star, 0.0, Vector3.ZERO, 20.0)
	put(victim, 0.0, Vector3(0, 0, 60.0))          # out of the picture
	act(star, 0.0, &"ultimate_pose", clip_speed)
	sound(0.02, "ultimate_pose")
	var eye: Vector3 = Vector3(2.1, 0.85, 5.5 * room)
	var look: Vector3 = Vector3(0, 1.22 * room, 0)
	shot(0.0, eye, look, Vector3(1.3, 1.35, 4.9 * room), look)
	cue(0.0, func() -> void:
		var wall: UltimateBackdrop = BACKDROP.instantiate()
		wall.top_level = true
		_extras.add_child(wall)
		wall.setup(to_global(Vector3.ZERO), to_global(eye), star.data.accent, behind)
		get_tree().create_timer(seconds, false, true).timeout.connect(wall.queue_free))


# --- Running it ----------------------------------------------------------------

func begin(new_star: Fighter3D, damage: float) -> void:
	star = new_star
	victim = star.opponent
	_damage = damage
	_health = victim.health
	_dealt = 0.0
	time = 0.0
	pace = 1.0
	_next = 0
	_shot = -1
	_cues.clear()
	_shots.clear()
	_paths.clear()
	_passed.clear()
	_speeds.clear()
	_ties.clear()
	_was.clear()
	_hands.clear()
	process_mode = Node.PROCESS_MODE_INHERIT
	position = Vector3.ZERO
	rotation = Vector3(0, FightAxis.yaw_of(star.heading), 0)
	visible = true
	_show_place(false)
	reset_physics_interpolation()
	_compose()
	_cues.sort_custom(func(a: Cue, b: Cue) -> bool: return a.at < b.at)
	_shots.sort_custom(func(a: Shot, b: Shot) -> bool: return a.at < b.at)
	for who: Node3D in _paths:
		_paths[who].sort_custom(func(a: Mark, b: Mark) -> bool: return a.at < b.at)
	tick(0.0)


## Whether it goes on.
func tick(delta: float) -> bool:
	delta *= pace
	time += delta
	for who: Node3D in _paths:
		_place(who)
	while _next < _cues.size() and _cues[_next].at <= time:
		_next += 1
		_cues[_next - 1].action.call()
	for who: Fighter3D in [star, victim]:
		who.model.advance(delta * _speeds.get(who, 1.0))
	for entry: Tie in _ties:
		if time >= entry.at and time < entry.until:
			_hang(entry)
	for who: Fighter3D in [star, victim]:
		_was[who] = Transform3D(who.model.basis, who.position + MIDDLE)
		_hands[who] = _between(who, &"LeftGrip", &"RightGrip")
	_act(delta)
	return time < length


func end() -> void:
	star.model.visible = true
	victim.model.visible = true
	victim.suffer(_health - _damage)
	for who: Node3D in _sizes:
		if not who is Fighter3D:
			who.scale = _sizes[who]
	_sizes.clear()
	_paths.clear()
	for extra: Node in _extras.get_children():
		extra.queue_free()
	visible = false
	if away:
		_show_place(false)
		moved.emit(false)
	process_mode = Node.PROCESS_MODE_DISABLED


## A few moments of every shot and pan, to prepare the scene with (Match3D).
func moments() -> PackedFloat32Array:
	var begins: PackedFloat32Array = []
	for entry: Shot in _shots:
		begins.append(entry.at)
		for view: View in entry.path.slice(1):
			begins.append(view.at)
	begins.append(length)
	var out: PackedFloat32Array = []
	for i: int in begins.size() - 1:
		for share: float in [0.03, 0.4, 0.85]:
			out.append(lerpf(begins[i], begins[i + 1], share))
	return out


func skip_to(moment: float) -> void:
	_passed.clear()
	_shot = -1
	pace = 1.0
	tick(maxf(moment - time, 0.0))


## Fills in the camera's place for this tick. True at a cut.
func film(camera: FightCamera3D) -> bool:
	var now: int = 0
	while now + 1 < _shots.size() and _shots[now + 1].at <= time:
		now += 1
	var entry: Shot = _shots[now]
	var until: float = _shots[now + 1].at if now + 1 < _shots.size() else length
	var share: float = clampf((time - entry.at) / maxf(until - entry.at, 0.01), 0.0, 1.0)
	share = lerpf(share, smoothstep(0.0, 1.0, share), 0.5)
	var eye: Vector3 = entry.eyes[0].lerp(entry.eyes[1], share)
	var look: Vector3 = entry.looks[0].lerp(entry.looks[1], share)
	var lens: Vector3 = Vector3(entry.fov, entry.roll, 0.0)
	if not entry.path.is_empty():
		var i: int = 0
		while i + 2 < entry.path.size() and entry.path[i + 1].at <= time:
			i += 1
		var on_way: float = clampf((time - entry.path[i].at) / maxf(entry.path[i + 1].at - entry.path[i].at, 0.001), 0.0, 1.0)
		eye = _glide(entry.path, i, on_way, &"place")
		look = _glide(entry.path, i, on_way, &"look")
		lens = _glide(entry.path, i, on_way, &"lens")
	var from: Vector3 = to_local(entry.follows.global_position) if entry.follows else Vector3.ZERO
	var cut: bool = now != _shot
	_shot = now
	camera.film(to_global(from + eye), to_global(from + look), lens.x, deg_to_rad(lens.y), cut)
	return cut


## Takes something that add() made away again.
func drop(node: Node3D) -> void:
	_paths.erase(node)
	_passed.erase(node)
	_sizes.erase(node)
	if is_instance_valid(node):
		node.queue_free()


func add(scene: PackedScene, place: Vector3, size: float = 1.0, turn: float = 0.0, life: float = 0.0) -> Node3D:
	var node: Node3D = scene.instantiate()
	node.position = place
	node.rotation.y = -deg_to_rad(turn)
	node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_INHERIT
	if node is OneShot3D:
		(node as OneShot3D).strength = size
	else:
		node.scale = Vector3.ONE * size
	_extras.add_child(node)
	if life > 0.0:
		var id: int = node.get_instance_id()
		get_tree().create_timer(life, false, true).timeout.connect(func() -> void:
			if is_instance_id_valid(id):
				drop(instance_from_id(id)))
	return node


## Where effects of this showing belong.
func stage() -> Node3D:
	return _extras


func _folder() -> String:
	return star.data.resource_path.get_file().get_basename() + "/"


func _show_place(on: bool) -> void:
	away = on
	if world:
		world.visible = on
	if props:
		props.visible = not on


func _place(who: Node3D) -> void:
	var keys: Array = _paths[who]
	var i: int = _passed.get(who, -1)
	var cut: bool = i < 0
	while i + 1 < keys.size() and (keys[i + 1] as Mark).at <= time:
		i += 1
		cut = cut or (keys[i] as Mark).cut
	i = maxi(i, 0)
	_passed[who] = i
	var here: Mark = keys[i]
	var place: Vector3 = here.place
	var angles: Vector3 = here.angles
	if i + 1 < keys.size() and not (keys[i + 1] as Mark).cut and time > here.at:
		var there: Mark = keys[i + 1]
		var share: float = (time - here.at) / maxf(there.at - here.at, 0.001)
		place = _glide(keys, i, share, &"place")
		angles = _glide(keys, i, share, &"angles")
	_stand(who, place, angles)
	if cut:
		who.reset_physics_interpolation()


## Passes through every key without stopping, unless it turns back there. The
## first one starts from rest, the last one ends at full speed.
func _glide(keys: Array, i: int, share: float, what: StringName) -> Vector3:
	var a: Mark = keys[i]
	var b: Mark = keys[i + 1]
	var span: float = maxf(b.at - a.at, 0.001)
	var way: Vector3 = ((b.get(what) as Vector3) - (a.get(what) as Vector3)) / span
	var before: Vector3 = Vector3.ZERO
	if i > 0 and not a.cut:
		var last: Mark = keys[i - 1]
		before = _slope(((a.get(what) as Vector3) - (last.get(what) as Vector3)) / maxf(a.at - last.at, 0.001), way)
	var after: Vector3 = way
	if i + 2 < keys.size() and not (keys[i + 2] as Mark).cut:
		var then: Mark = keys[i + 2]
		after = _slope(way, ((then.get(what) as Vector3) - (b.get(what) as Vector3)) / maxf(then.at - b.at, 0.001))
	return (a.get(what) as Vector3).cubic_interpolate(b.get(what), (b.get(what) as Vector3) - 2.0 * before * span, (a.get(what) as Vector3) + 2.0 * after * span, share)


func _slope(one: Vector3, other: Vector3) -> Vector3:
	var out: Vector3 = Vector3.ZERO
	for axis: int in 3:
		if one[axis] * other[axis] > 0.0:
			out[axis] = 2.0 * one[axis] * other[axis] / (one[axis] + other[axis])
	return out


func _hang(entry: Tie) -> void:
	var share: float = smoothstep(0.0, 1.0, (time - entry.at) / maxf(entry.until - entry.at, 0.01))
	var place: Vector3 = entry.places[0].lerp(entry.places[1], share)
	var angles: Vector3 = entry.angles[0].lerp(entry.angles[1], share)
	var tumble: Basis = Basis(Vector3.UP, -deg_to_rad(angles.z)) * Basis(Vector3.BACK, deg_to_rad(angles.y)) * Basis(Vector3.UP, deg_to_rad(90.0 - angles.x))
	var spot: Vector3
	if entry.held:
		tumble = entry.holder.model.global_basis.orthonormalized() * Basis(Vector3.UP, -PI / 2.0) * tumble
		var ankles: Vector3 = _between(entry.who, entry.held[0], entry.held[1])
		# The pose is drawn a tick later than it is read here, so the hands will be further on.
		var hands: Vector3 = _between(entry.holder, &"LeftGrip", &"RightGrip")
		hands = entry.holder.model.global_transform * (2.0 * hands - _hands.get(entry.holder, hands))
		var head: Vector3 = tumble * (_bone_of(entry.who, &"Head").origin - ankles)
		var lowest: float = asin(clampf((global_position.y + HEAD_ROOM - hands.y) / head.length(), -1.0, 1.0))
		var too_low: float = lowest - asin(clampf(head.y / head.length(), -1.0, 1.0))
		if too_low > 0.0:
			tumble = Basis(head.cross(Vector3.UP).normalized(), too_low) * tumble
		spot = hands - tumble * (ankles - MIDDLE)
	elif entry.bone == &"":
		tumble = global_basis * tumble
		spot = to_global(place) + MIDDLE
	else:
		var bone: Transform3D = entry.holder.model.global_transform * _bone_of(entry.holder, entry.bone)
		bone.basis = bone.basis.orthonormalized()
		tumble = bone.basis * Basis(Vector3.UP, -PI / 2.0) * tumble
		# From (forward, up, right) to the bone's own axes, which look along +Z.
		spot = bone * Vector3(-place.z, place.y, place.x)
	if entry.soft > 0.0:
		if not entry.begun:
			entry.begun = true
			entry.before = _was[entry.who]
		var there: float = smoothstep(0.0, 1.0, (time - entry.at) / entry.soft)
		spot = entry.before.origin.lerp(spot, there)
		tumble = Basis(entry.before.basis.get_rotation_quaternion().slerp(tumble.get_rotation_quaternion(), there))
	entry.who.position = spot - MIDDLE
	entry.who.model.transform = Transform3D(tumble, MIDDLE - tumble * MIDDLE)
	if entry.soft <= 0.0 and time - entry.at < 0.02:
		entry.who.reset_physics_interpolation()


func _between(who: Fighter3D, one: StringName, other: StringName) -> Vector3:
	return (_bone_of(who, one).origin + _bone_of(who, other).origin) / 2.0


## As the model itself sees it.
func _bone_of(who: Fighter3D, bone: StringName) -> Transform3D:
	return who.model.skeleton.get_bone_global_pose(who.model.skeleton.find_bone(bone))


func _stand(who: Node3D, place: Vector3, angles: Vector3) -> void:
	var tumble: Basis = Basis(Vector3.UP, -deg_to_rad(angles.z)) * Basis(Vector3.BACK, deg_to_rad(angles.y))
	if who is Fighter3D:
		# Models look along +Z, and turn over around their middle.
		var fighter: Fighter3D = who
		tumble = global_basis * tumble * Basis(Vector3.UP, deg_to_rad(90.0 - angles.x))
		fighter.position = to_global(place)
		fighter.model.transform = Transform3D(tumble, MIDDLE - tumble * MIDDLE)
	else:
		who.position = place
		who.basis = (tumble * Basis(Vector3.UP, -deg_to_rad(angles.x))).scaled_local(_sizes[who])

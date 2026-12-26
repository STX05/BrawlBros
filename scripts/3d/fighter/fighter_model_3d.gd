class_name FighterModel3D
extends Node3D
## Shows a rigged .glb. Like FighterSprite, it counts the steps of
## the shared AnimClips (they drive hit timing), while the AnimationPlayer shows
## the matching skeletal clip. Fighter3D advances both once per physics tick;
## what is drawn glides from tick to tick. Online, ticks that are played again
## (Journal.is_replaying) only count steps; catch_up() then goes on to what is shown now.

const LOOPING: Array[StringName] = [
	&"idle", &"walk", &"walk_back", &"run", &"crouch", &"block", &"block_low",
]
## Clips that walk on from the step the one before has reached. They all begin with
## the left foot in front; walking back is the walk played backwards.
const GAITS: Array[StringName] = [&"walk", &"run", &"walk_back"]
const JUMP_POSES: Array[StringName] = [&"jump_rise", &"jump_apex", &"jump_fall"]
## Seconds until half of the difference to a new clip is gone. Whatever is not
## listed uses SETTLE; attacks and hits have to read at once.
const SETTLE: float = 0.02
const SETTLE_FOR: Dictionary[StringName, float] = {
	&"idle": 0.06, &"walk": 0.055, &"walk_back": 0.055, &"run": 0.05, &"crouch": 0.045, &"land": 0.03, &"victory": 0.09,
	&"jump_rise": 0.03, &"jump_apex": 0.06, &"jump_fall": 0.06, &"block": 0.03, &"block_low": 0.03, &"get_up": 0.05, &"lying": 0.03,
	&"ultimate_pose": 0.06,
}
## A joint keeps at most this much of its speed into a new clip (radians a second).
const MOMENTUM: float = 14.0
## Turned slightly toward the camera instead of a pure side view (degrees),
## when looking to the right and to the left of the screen.
const LEAN_RIGHT: float = -20.0
const LEAN_LEFT: float = 32.0
const TURN_SPEED: float = 26.0
## A hit rocks the spine, on top of whatever the body is doing: how fast it sets off
## (radians a second, bent back and turned), how stiff it swings back and how soon it is still.
const JOLT: float = 11.0
const JOLT_TURN: float = 6.0
const JOLT_PULL: float = 320.0
const JOLT_DRAG: float = 22.0
## The part of the jolt each bone takes. The head is thrown furthest.
const JOLT_BONES: Dictionary[StringName, float] = {&"Spine": 0.55, &"Chest": 0.7, &"UpperChest": 0.75, &"Neck": 0.8, &"Head": 0.9}
## Whoever has nothing more to do goes on breathing: seconds, and degrees for each bone.
const BREATH_TIME: float = 2.4
const BREATH: Dictionary[StringName, float] = {&"Spine": 0.6, &"Chest": 1.0, &"UpperChest": 0.9, &"Neck": -0.8, &"Head": -0.9}
const GLOW: Shader = preload("res://assets/3d/ultimate_glow.gdshader")
const OUTLINE: Shader = preload("res://assets/3d/ultimate_outline.gdshader")
## Clips that every fighter has and strikes with the foot.
const KICKS: Array[StringName] = [&"rising_kick", &"snap_kick", &"side_kick", &"roundhouse"]

## TEMPORARY, for comparing: shows the clips as they were before the recordings of real
## people (tools/rig3d/clips_mocap.py), which are in the model with this ending.
const OLD: String = "_old"
const STATE: Array[StringName] = [&"clip", &"clip_name", &"step", &"finished", &"mark", &"_time", &"_plays", &"_played"]
static var shows_old: bool = false

var clip: AnimClip
var clip_name: StringName
var step: int = 0
var finished: bool = false
## An effect that stays on the chest.
var mark: PackedScene
var journal: Journal = Journal.new()
var skeleton: Skeleton3D
var player: AnimationPlayer

var _look: FighterLook3D
var _body: MeshInstance3D
var _time: float = 0.0
## How many clips have begun so far, and how long ago the last one did.
var _plays: int = 0
var _played: float = 0.0
## The same three as they are on the screen.
var _seen_plays: int = 0
var _seen_name: StringName
var _seen_mark: PackedScene
var _yaw: float = 0.0
var _yaw_speed: float = 0.0
## How far the last hits have the spine bent (x) and turned (y) right now, and how fast that changes.
var _jolt: Vector2 = Vector2.ZERO
var _jolt_speed: Vector2 = Vector2.ZERO
var _jolt_side: float = 1.0
## 0 while a clip runs, 1 once a finished one has begun to breathe.
var _resting: float = 0.0
var _breath: float = 0.0
## The clip on screen: clip_name, or "land" on the way from a jump to idle.
var _shown: StringName
## Clip time after the last tick, the one before, and what is drawn right now.
var _clock: float = 0.0
var _clock_before: float = 0.0
var _drawn: float = 0.0
## For every bone: how it is drawn, how far that is from the clip (a rotation
## vector) and how fast that distance changes. The last entry of the vectors is the hips' place.
var _pose: Array[Quaternion] = []
## What the clip itself says, without anything added.
var _clip_pose: Array[Quaternion] = []
var _clip_hips: Vector3 = Vector3.ZERO
var _off: PackedVector3Array = []
var _off_speed: PackedVector3Array = []
var _spin: PackedVector3Array = []
var _hips: Vector3 = Vector3.ZERO
var _settle: float = SETTLE
var _settling: bool = false
var _hand: BoneAttachment3D
var _left_hand: BoneAttachment3D
var _chest: BoneAttachment3D
## Every item made so far, by the bone that holds it.
var _items: Dictionary[BoneAttachment3D, Dictionary] = {}
var _guard: Node3D
var _effect: Node3D
## Shows that this fighter is slowed.
var _mark: Node3D
## The orange gleam of whoever can use the ultimate.
var _glow: ShaderMaterial
var _glows: bool = false
var _summon: Dragon3D
var _summon_scene: PackedScene
var _trail: StrikeTrail
var _bones: Dictionary[StringName, BoneAttachment3D] = {}


func setup(look: FighterLook3D, tint: Color) -> void:
	_look = look
	var model: Node3D = look.model.instantiate()
	add_child(model)
	skeleton = model.find_children("*", "Skeleton3D", true, false)[0]
	player = model.find_children("*", "AnimationPlayer", true, false)[0]
	model.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF       # drawn in _process
	_body = model.find_children("*", "MeshInstance3D", true, false)[0]
	if tint != Color.WHITE:
		var material: BaseMaterial3D = _body.get_active_material(0).duplicate()
		material.albedo_color = tint
		_body.material_override = material
	_hand = _attach(&"RightGrip")
	_left_hand = _attach(&"LeftGrip")
	_chest = _attach(&"UpperChest")
	_trail = StrikeTrail.new()
	_trail.from = look.trail_from
	_trail.to = look.trail_to
	_trail.color = look.trail_color
	_trail.rig = skeleton
	_trail.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(_trail)
	if look.guard:
		_guard = look.guard.instantiate()
		_guard.visible = false
		add_child(_guard)
	_prepare_player()


func _prepare_player() -> void:
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	player.playback_default_blend_time = 0.0
	for name_key: String in player.get_animation_list():
		player.get_animation(name_key).loop_mode = Animation.LOOP_LINEAR if _loops(name_key) else Animation.LOOP_NONE
	var count: int = skeleton.get_bone_count()
	_pose.resize(count)
	_clip_pose.resize(count)
	_read_clip()
	for bone: int in count:
		_pose[bone] = _clip_pose[bone]
	_hips = _clip_hips
	_off.resize(count + 1)
	_off_speed.resize(count + 1)
	_spin.resize(count + 1)


## In the scenes of ultimates everything the victim does goes round, too. (Godot
## takes "loop" off the names it imports.)
func _loops(wanted: String) -> bool:
	wanted = wanted.trim_suffix(OLD)
	return StringName(wanted) in LOOPING or wanted.begins_with("v_") or wanted.ends_with("_round")


# --- Clips and steps ----------------------------------------------------------

func play_clip(new_clip: AnimClip, new_name: StringName, restart: bool = true) -> void:
	if not restart and clip == new_clip:
		if new_name != clip_name:       # walk <-> walk_back share one AnimClip
			_show(new_name)
		return
	clip = new_clip
	step = 0
	finished = false
	_time = 0.0
	_plays += 1
	_show(new_name)


## The upper or lower version of the running clip, from the same moment on.
func change_version(new_name: StringName) -> void:
	if new_name == clip_name:
		return
	clip_name = new_name
	if journal.is_replaying:
		return
	_draw_until(_clock)
	_seen_name = new_name
	_switch(new_name, player.current_animation_position)


## TEMPORARY: goes on with the other version of the running clip.
func replay() -> void:
	_switch(_shown)


## Used by the jump, whose three poses follow the vertical speed.
func show_step(index: int) -> void:
	step = clampi(index, 0, clip.frames.size() - 1)
	if clip_name in JUMP_POSES and clip_name != JUMP_POSES[step]:
		_show(JUMP_POSES[step])


## Steps played so far, with the part of the running one.
func progress() -> float:
	return step + minf(_time * clip.fps, 1.0)


func advance(delta: float) -> void:
	if not journal.is_replaying:
		_draw_until(_clock)
		_clock_before = _clock
		_clock += delta
	_played += delta
	if finished:
		return
	_time += delta
	if _time < 1.0 / clip.fps:
		return
	_time -= 1.0 / clip.fps
	if step + 1 < clip.frames.size():
		step += 1
	elif clip.loop:
		step = 0
	else:
		finished = true


## Both computers have to count from the same number, however much was prepared.
func forget_plays() -> void:
	_plays = 0
	_seen_plays = 0


## Shows the clip that runs now, from where it is, if the replayed ticks have led to
## another one. The body glides there, as it does between any two clips.
func catch_up() -> void:
	if _seen_plays != _plays or _seen_name != clip_name:
		var length: float = player.get_animation(clip_name).length
		_draw_until(_clock)
		_display(false, fmod(_played, length) if _loops(clip_name) else minf(_played, length))
	elif player.is_playing() and _shown == clip_name and not _loops(clip_name) \
			and absf(player.current_animation_position + _clock - _drawn - _played) > 0.05:
		_draw_until(_clock)
		_switch(clip_name, minf(_played, player.current_animation_length))
	if _seen_mark != mark:
		_put_on(mark)


# --- Drawing -------------------------------------------------------------------

## Ticks come 60 times a second, the screen may be faster: draws the part of the
## last tick that has passed.
func _process(_delta: float) -> void:
	_draw_until(lerpf(_clock_before, _clock, Engine.get_physics_interpolation_fraction()))


func _draw_until(time: float) -> void:
	var delta: float = time - _drawn
	if delta <= 0.00001:
		return
	_drawn = time
	if player.is_playing():
		skeleton.reset_bone_poses()          # clips leave out bones that never move
		player.advance(delta)
		_read_clip()
		_resting = 0.0
	else:
		_resting = move_toward(_resting, 1.0, delta / 0.6)
	if _shown == &"land" and not player.is_playing():
		_switch(clip_name)
	else:
		_blend(delta)
	_add_life(delta)
	_trail.update(delta)


func _read_clip() -> void:
	for bone: int in _clip_pose.size():
		_clip_pose[bone] = skeleton.get_bone_pose_rotation(bone)
	_clip_hips = skeleton.get_bone_pose_position(0)


## Swaps the clip without a jump: the body goes on from the pose and speed it is
## drawn with, and the difference to the new clip dies away.
func _switch(new_shown: StringName, from: float = 0.0) -> void:
	var first: bool = _shown == &""
	var stride: float = _stride()
	_shown = new_shown
	_settle = SETTLE_FOR.get(new_shown, SETTLE)
	skeleton.reset_bone_poses()
	player.stop(true)
	player.play(new_shown + OLD if shows_old and player.has_animation(new_shown + OLD) else String(new_shown))
	if stride >= 0.0 and new_shown in GAITS:
		player.seek((1.0 - stride if new_shown == &"walk_back" else stride) * player.current_animation_length)
	elif from > 0.0:
		player.seek(from)
	player.advance(0.0)
	_read_clip()
	_resting = 0.0
	if first:
		for bone: int in _pose.size():
			_pose[bone] = _clip_pose[bone]
		_hips = _clip_hips
		return
	for bone: int in _pose.size():
		_off[bone] = _turn_between(_clip_pose[bone], _pose[bone])
		_off_speed[bone] = _spin[bone].limit_length(MOMENTUM)
		skeleton.set_bone_pose_rotation(bone, _pose[bone])
	var last: int = _pose.size()
	_off[last] = _hips - _clip_hips
	_off_speed[last] = _spin[last].limit_length(1.5)
	skeleton.set_bone_pose_position(0, _hips)
	_settling = true


## How much of a double step the running walk or run has done (0 to 1), or -1.
func _stride() -> float:
	if not (_shown in GAITS and player.is_playing()):
		return -1.0
	var done: float = fposmod(player.current_animation_position / player.current_animation_length, 1.0)
	return 1.0 - done if _shown == &"walk_back" else done


## Adds what is left of the difference (a critically damped spring) to the clip's pose.
func _blend(delta: float) -> void:
	var last: int = _pose.size()
	if _settling:
		var pull: float = 1.678 / _settle
		var fade: float = exp(-pull * delta)
		var left: float = 0.0
		for i: int in last + 1:
			var push: Vector3 = (_off_speed[i] + _off[i] * pull) * delta
			_off_speed[i] = (_off_speed[i] - push * pull) * fade
			_off[i] = (_off[i] + push) * fade
			left = maxf(left, _off[i].length_squared())
		_settling = left > 0.000001
	for bone: int in last:
		var now: Quaternion = _clip_pose[bone]
		if _settling and _off[bone].length_squared() > 0.0000001:
			now = Quaternion(_off[bone].normalized(), _off[bone].length()) * now
		skeleton.set_bone_pose_rotation(bone, now)
		_spin[bone] = _turn_between(_pose[bone], now) / delta
		_pose[bone] = now
	var hips: Vector3 = _clip_hips
	if _settling:
		hips += _off[last]
	skeleton.set_bone_pose_position(0, hips)
	_spin[last] = (hips - _hips) / delta
	_hips = hips


## What no clip knows of: the jolt of a hit, and breath after a clip has ended.
func _add_life(delta: float) -> void:
	var steps: int = ceili(delta / 0.01)
	for i: int in steps:
		_jolt_speed += (-_jolt * JOLT_PULL - _jolt_speed * JOLT_DRAG) * delta / steps
		_jolt += _jolt_speed * delta / steps
	var jolted: bool = _jolt.length_squared() + _jolt_speed.length_squared() * 0.001 > 0.000001
	if not jolted:
		_jolt = Vector2.ZERO
		_jolt_speed = Vector2.ZERO
	_breath = fmod(_breath + delta, BREATH_TIME) if _resting > 0.0 else 0.0
	if not jolted and _resting <= 0.0:
		return
	var breath: float = smoothstep(0.0, 1.0, _resting) * sin(TAU * _breath / BREATH_TIME)
	for wanted: StringName in JOLT_BONES:
		var bone: int = skeleton.find_bone(wanted)
		var part: float = JOLT_BONES[wanted]
		var turn: Quaternion = Quaternion.from_euler(Vector3(_jolt.x * part - deg_to_rad(BREATH[wanted]) * breath, _jolt.y * part, 0.0))
		skeleton.set_bone_pose_rotation(bone, _pose[bone] * turn)


## The shortest turn from one rotation to another, as axis times angle.
func _turn_between(from: Quaternion, to: Quaternion) -> Vector3:
	var turn: Quaternion = (to * from.inverse()).normalized()
	if turn.w < 0.0:
		turn = -turn
	var angle: float = turn.get_angle()
	return turn.get_axis() * angle if angle > 0.0001 else Vector3.ZERO


# --- Looks --------------------------------------------------------------------

func face(heading: Vector3, facing: int, delta: float) -> void:
	if journal.is_replaying and delta > 0.0:
		return
	var goal: float = atan2(heading.x, heading.z) + deg_to_rad(LEAN_RIGHT if facing > 0 else LEAN_LEFT)
	if delta <= 0.0:
		_yaw = goal
		_yaw_speed = 0.0
	else:                                # a spring without overshoot: sets off and arrives softly
		var off: float = wrapf(_yaw - goal, -PI, PI)
		var push: float = (_yaw_speed + off * TURN_SPEED) * delta
		var fade: float = exp(-TURN_SPEED * delta)
		_yaw_speed = (_yaw_speed - push * TURN_SPEED) * fade
		_yaw = goal + (off + push) * fade
	rotation = Vector3(0.0, _yaw, 0.0)


## A hit from the front. strength 1 is a flinch; a low one folds the body forward instead.
func flinch(height: HitHeight.Kind = HitHeight.Kind.MIDDLE, strength: float = 1.0) -> void:
	_jolt_side = -_jolt_side
	var way: float = -1.0 if height == HitHeight.Kind.UPPER else (0.75 if height == HitHeight.Kind.MIDDLE else 0.6)
	_jolt_speed = (_jolt_speed + Vector2(JOLT * way, JOLT_TURN * _jolt_side) * strength).limit_length(JOLT * 1.5)


func set_guard(on: bool) -> void:
	if _guard and not journal.is_replaying:
		_guard.visible = on


## An effect that stays on the chest whatever happens; null takes it off.
func set_mark(scene: PackedScene) -> void:
	mark = scene
	if not journal.is_replaying:
		_put_on(scene)


func _put_on(scene: PackedScene) -> void:
	_seen_mark = scene
	if _mark:
		_mark.queue_free()
		_mark = null
	if scene:
		_mark = scene.instantiate()
		_attach(&"UpperChest").add_child(_mark)


func set_glow(on: bool) -> void:
	if on == _glows:
		return
	_glows = on
	if _glow == null:
		_glow = ShaderMaterial.new()
		_glow.shader = GLOW
		_glow.next_pass = ShaderMaterial.new()
		(_glow.next_pass as ShaderMaterial).shader = OUTLINE
	_body.material_overlay = _glow if on else null
	if on:
		create_tween().tween_method(_set_glow_strength, 0.0, 1.0, 0.4)


func _set_glow_strength(strength: float) -> void:
	_glow.set_shader_parameter(&"strength", strength)
	(_glow.next_pass as ShaderMaterial).set_shader_parameter(&"strength", strength)


func set_striking(on: bool, height: HitHeight.Kind) -> void:
	_trail.color = HitHeight.TRAIL.get(height, _look.trail_color)
	_trail.emitting = on


## World position of a bone, for effects such as muzzle flashes.
func bone_position(bone: StringName) -> Vector3:
	return skeleton.global_transform * skeleton.get_bone_global_pose(skeleton.find_bone(bone)).origin


## Called when a projectile leaves. Returns the muzzle flash to spawn, if any,
## placed at the "Muzzle" marker of the item in use.
func release_shot() -> Node3D:
	if _summon:
		_summon.breathe()
	var name_key: StringName = HitHeight.base_name(clip_name)
	if name_key in _look.thrown:
		_show_item(_hand, null)
	for item: Node3D in _items.get(_left_hand, {}).values():
		if item.visible and item is Bow3D:
			(item as Bow3D).loose()
	if not _look.muzzle_for.has(name_key):
		return null
	var flash: Node3D = _look.muzzle_for[name_key].instantiate()
	for holder: BoneAttachment3D in _items:
		for item: Node3D in _items[holder].values():
			var muzzle: Node3D = item.get_node_or_null(^"Muzzle")
			if item.visible and muzzle:
				flash.position = muzzle.global_position
	return flash


func has_clip(wanted: StringName) -> bool:
	return player.has_animation(wanted)


func _show(new_name: StringName) -> void:
	var landing: bool = clip_name == &"jump_fall" and new_name == &"idle"
	clip_name = new_name
	_played = 0.0
	assert(player.has_animation(new_name), "Missing 3D clip: " + new_name)
	if not journal.is_replaying:
		_display(landing)


func _display(landing: bool, from: float = 0.0) -> void:
	_seen_name = clip_name
	_seen_plays = _plays
	_switch(&"land" if landing else clip_name, from)
	_drawn = _clock
	_clock_before = _clock
	# Upper and lower versions share the look of the plain clip.
	var key: StringName = HitHeight.base_name(clip_name)
	_show_item(_hand, _look.held_for.get(key, _look.held))
	_show_item(_left_hand, _look.held_left_for.get(key, _look.held_left))
	_show_item(_chest, _look.worn_for.get(key))
	var kicks: bool = key in KICKS
	_trail.from = 0.0 if kicks else _look.trail_from
	_trail.to = 0.12 if kicks else _look.trail_to_for.get(key, _look.trail_to)
	_trail.clear()
	_trail.bone = skeleton.find_bone(_look.strike_bone.get(key, &"RightFoot" if kicks else &"RightGrip"))
	_set_effect(key)
	_set_summon(_look.summon_for.get(key))


func _show_item(holder: BoneAttachment3D, scene: PackedScene) -> void:
	var made: Dictionary = _items.get_or_add(holder, {})
	for item: Node3D in made.values():
		item.visible = false
	if scene == null:
		return
	if not made.has(scene):
		made[scene] = scene.instantiate()
		holder.add_child(made[scene])
	(made[scene] as Node3D).visible = true


func _set_effect(new_name: StringName) -> void:
	if _effect:
		_retire(_effect)
		_effect = null
	if _look.effect_for.has(new_name):
		_effect = _look.effect_for[new_name].instantiate()
		_attach(_look.effect_bone.get(new_name, &"RightHand")).add_child(_effect)


## The same dragon stays from one clip to the next.
func _set_summon(scene: PackedScene) -> void:
	if scene == _summon_scene:
		if _summon:
			_summon.rouse()
		return
	if _summon:
		_summon.leave()
		_summon = null
	_summon_scene = scene
	if scene:
		_summon = scene.instantiate()
		_summon.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(_summon)


## Lets the last particles finish instead of vanishing.
func _retire(effect: Node3D) -> void:
	for node: Node in effect.find_children("*", "", true, false) + [effect]:
		if node is GPUParticles3D:
			(node as GPUParticles3D).emitting = false
		elif node is Light3D or node is MeshInstance3D:
			(node as Node3D).visible = false
	effect.create_tween().tween_callback(effect.queue_free).set_delay(0.6)


func _attach(bone: StringName) -> BoneAttachment3D:
	if not _bones.has(bone):
		var holder: BoneAttachment3D = BoneAttachment3D.new()
		holder.name = "At" + bone
		skeleton.add_child(holder)
		holder.bone_name = bone
		_bones[bone] = holder
	return _bones[bone]
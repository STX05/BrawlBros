class_name FighterModel3D
extends Node3D
## Shows a rigged .glb. Like FighterSprite, it counts the steps of
## the shared AnimClips (they drive hit timing), while the AnimationPlayer shows
## the matching skeletal clip. Fighter3D advances both once per physics tick;
## what is drawn glides from tick to tick.

const LOOPING: Array[StringName] = [
	&"idle", &"walk", &"walk_back", &"run", &"crouch", &"block", &"block_low", &"jump_rise", &"jump_apex", &"jump_fall",
]
const JUMP_POSES: Array[StringName] = [&"jump_rise", &"jump_apex", &"jump_fall"]
## Seconds until half of the difference to a new clip is gone. Whatever is not
## listed uses SETTLE; attacks and hits have to read at once.
const SETTLE: float = 0.02
const SETTLE_FOR: Dictionary[StringName, float] = {
	&"idle": 0.055, &"walk": 0.05, &"walk_back": 0.05, &"run": 0.045, &"crouch": 0.04, &"land": 0.03, &"victory": 0.08,
	&"jump_rise": 0.03, &"jump_apex": 0.06, &"jump_fall": 0.06, &"block": 0.028, &"block_low": 0.028, &"get_up": 0.05, &"lying": 0.03,
}
## A joint keeps at most this much of its speed into a new clip (radians a second).
const MOMENTUM: float = 14.0
## Turned slightly toward the camera instead of a pure side view (degrees),
## when looking to the right and to the left of the screen.
const LEAN_RIGHT: float = -20.0
const LEAN_LEFT: float = 32.0
const TURN_SPEED: float = 16.0
## A hit that does not stun only rocks the body back for a moment (degrees, seconds).
const FLINCH_LEAN: float = 13.0
const FLINCH_TIME: float = 0.2
const GLOW: Shader = preload("res://assets/3d/ultimate_glow.gdshader")
const OUTLINE: Shader = preload("res://assets/3d/ultimate_outline.gdshader")
## Clips that every fighter has and strikes with the foot.
const KICKS: Array[StringName] = [&"rising_kick", &"snap_kick", &"side_kick", &"roundhouse"]

var clip: AnimClip
var clip_name: StringName
var step: int = 0
var finished: bool = false
var skeleton: Skeleton3D
var player: AnimationPlayer

var _look: FighterLook3D
var _body: MeshInstance3D
var _time: float = 0.0
var _yaw: float = 0.0
var _flinch: float = 0.0
## The clip on screen: clip_name, or "land" on the way from a jump to idle.
var _shown: StringName
## Clip time after the last tick, the one before, and what is drawn right now.
var _clock: float = 0.0
var _clock_before: float = 0.0
var _drawn: float = 0.0
## For every bone: how it is drawn, how far that is from the clip (a rotation
## vector) and how fast that distance changes. The last entry of the vectors is the hips' place.
var _pose: Array[Quaternion] = []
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
	for bone: int in count:
		_pose[bone] = skeleton.get_bone_pose_rotation(bone)
	_hips = skeleton.get_bone_pose_position(0)
	_off.resize(count + 1)
	_off_speed.resize(count + 1)
	_spin.resize(count + 1)


## In the scenes of ultimates everything the victim does goes round, too. (Godot
## takes "loop" off the names it imports.)
func _loops(wanted: String) -> bool:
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
	_show(new_name)


## Used by the jump, whose three poses follow the vertical speed.
func show_step(index: int) -> void:
	step = clampi(index, 0, clip.frames.size() - 1)
	if clip_name in JUMP_POSES and clip_name != JUMP_POSES[step]:
		_show(JUMP_POSES[step])


## Steps played so far, with the part of the running one.
func progress() -> float:
	return step + minf(_time * clip.fps, 1.0)


func advance(delta: float) -> void:
	_draw_until(_clock)
	_clock_before = _clock
	_clock += delta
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
	player.advance(delta)
	if _shown == &"land" and not player.is_playing():
		_switch(clip_name)
	else:
		_blend(delta)
	_trail.update(delta)


## Swaps the clip without a jump: the body goes on from the pose and speed it is
## drawn with, and the difference to the new clip dies away.
func _switch(new_shown: StringName) -> void:
	var first: bool = _shown == &""
	_shown = new_shown
	_settle = SETTLE_FOR.get(new_shown, SETTLE)
	skeleton.reset_bone_poses()          # clips leave out bones that never move
	player.stop(true)
	player.play(new_shown)
	player.advance(0.0)
	if first:
		for bone: int in _pose.size():
			_pose[bone] = skeleton.get_bone_pose_rotation(bone)
		_hips = skeleton.get_bone_pose_position(0)
		return
	for bone: int in _pose.size():
		_off[bone] = _turn_between(skeleton.get_bone_pose_rotation(bone), _pose[bone])
		_off_speed[bone] = _spin[bone].limit_length(MOMENTUM)
		skeleton.set_bone_pose_rotation(bone, _pose[bone])
	var last: int = _pose.size()
	_off[last] = _hips - skeleton.get_bone_pose_position(0)
	_off_speed[last] = _spin[last].limit_length(1.5)
	skeleton.set_bone_pose_position(0, _hips)
	_settling = true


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
		var now: Quaternion = skeleton.get_bone_pose_rotation(bone)
		if _settling and _off[bone].length_squared() > 0.0000001:
			now = Quaternion(_off[bone].normalized(), _off[bone].length()) * now
			skeleton.set_bone_pose_rotation(bone, now)
		_spin[bone] = _turn_between(_pose[bone], now) / delta
		_pose[bone] = now
	var hips: Vector3 = skeleton.get_bone_pose_position(0)
	if _settling:
		hips += _off[last]
		skeleton.set_bone_pose_position(0, hips)
	_spin[last] = (hips - _hips) / delta
	_hips = hips


## The shortest turn from one rotation to another, as axis times angle.
func _turn_between(from: Quaternion, to: Quaternion) -> Vector3:
	var turn: Quaternion = (to * from.inverse()).normalized()
	if turn.w < 0.0:
		turn = -turn
	var angle: float = turn.get_angle()
	return turn.get_axis() * angle if angle > 0.0001 else Vector3.ZERO


# --- Looks --------------------------------------------------------------------

func face(heading: Vector3, facing: int, delta: float) -> void:
	var goal: float = atan2(heading.x, heading.z) + deg_to_rad(LEAN_RIGHT if facing > 0 else LEAN_LEFT)
	_yaw = goal if delta <= 0.0 else lerp_angle(_yaw, goal, 1.0 - exp(-TURN_SPEED * delta))
	_flinch = maxf(_flinch - delta, 0.0)
	rotation = Vector3(-deg_to_rad(FLINCH_LEAN) * sin(PI * _flinch / FLINCH_TIME), _yaw, 0.0)


func flinch() -> void:
	_flinch = FLINCH_TIME


func set_guard(on: bool) -> void:
	if _guard:
		_guard.visible = on


## An effect that stays on the chest whatever happens; null takes it off.
func set_mark(scene: PackedScene) -> void:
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
	assert(player.has_animation(new_name), "Missing 3D clip: " + new_name)
	_switch(&"land" if landing else new_name)
	_drawn = _clock
	_clock_before = _clock
	# Upper and lower versions share the look of the plain clip.
	var key: StringName = HitHeight.base_name(new_name)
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
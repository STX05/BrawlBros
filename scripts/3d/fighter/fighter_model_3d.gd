class_name FighterModel3D
extends Node3D
## Shows a rigged .glb. Like FighterSprite, it counts the steps of
## the shared AnimClips (they drive hit timing), while an AnimationTree plays
## the matching skeletal clip. Fighter3D advances it, so hitstop freezes it too.

const LOOPING: Array[StringName] = [
	&"idle", &"walk", &"walk_back", &"run", &"crouch", &"block", &"block_low", &"jump_rise", &"jump_apex", &"jump_fall",
]
const JUMP_POSES: Array[StringName] = [&"jump_rise", &"jump_apex", &"jump_fall"]
const FADE: float = 0.07
## Turned slightly toward the camera instead of a pure side view (degrees),
## when looking to the right and to the left of the screen.
const LEAN_RIGHT: float = -20.0
const LEAN_LEFT: float = 32.0
const TURN_SPEED: float = 16.0
## A hit that does not stun only rocks the body back for a moment (degrees, seconds).
const FLINCH_LEAN: float = 13.0
const FLINCH_TIME: float = 0.2
## Clips that every fighter has and strikes with the foot.
const KICKS: Array[StringName] = [&"rising_kick"]

var clip: AnimClip
var clip_name: StringName
var step: int = 0
var finished: bool = false
var skeleton: Skeleton3D
var player: AnimationPlayer
var tree: AnimationTree

var _look: FighterLook3D
var _body: MeshInstance3D
var _time: float = 0.0
var _yaw: float = 0.0
var _flinch: float = 0.0
var _hand: BoneAttachment3D
var _left_hand: BoneAttachment3D
var _chest: BoneAttachment3D
## Every item made so far, by the bone that holds it.
var _items: Dictionary[BoneAttachment3D, Dictionary] = {}
var _guard: Node3D
var _effect: Node3D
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
	add_child(_trail)
	if look.guard:
		_guard = look.guard.instantiate()
		_guard.visible = false
		add_child(_guard)
	_build_tree(model)


## One AnimationTree transition node holding every clip, with a short cross-fade.
func _build_tree(model: Node3D) -> void:
	var names: PackedStringArray = player.get_animation_list()
	var graph: AnimationNodeBlendTree = AnimationNodeBlendTree.new()
	var switch: AnimationNodeTransition = AnimationNodeTransition.new()
	switch.xfade_time = FADE
	switch.allow_transition_to_self = true
	switch.input_count = names.size()
	graph.add_node(&"switch", switch)
	for i: int in names.size():
		var animation: Animation = player.get_animation(names[i])
		animation.loop_mode = Animation.LOOP_LINEAR if StringName(names[i]) in LOOPING else Animation.LOOP_NONE
		switch.set_input_name(i, names[i])
		switch.set_input_reset(i, true)
		var node: AnimationNodeAnimation = AnimationNodeAnimation.new()
		node.animation = names[i]
		graph.add_node(StringName("clip_" + names[i]), node)
		graph.connect_node(&"switch", i, StringName("clip_" + names[i]))
	graph.connect_node(&"output", 0, &"switch")
	tree = AnimationTree.new()
	tree.tree_root = graph
	tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	model.add_child(tree)
	tree.root_node = tree.get_path_to(player.get_node(player.root_node))
	tree.anim_player = tree.get_path_to(player)
	tree.active = true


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
	tree.advance(delta)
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


func set_striking(on: bool, height: HitHeight.Kind, delta: float) -> void:
	_trail.color = HitHeight.TRAIL.get(height, _look.trail_color)
	_trail.emitting = on
	_trail.update(delta)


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
	clip_name = new_name
	assert(player.has_animation(new_name), "Missing 3D clip: " + new_name)
	tree.set(&"parameters/switch/transition_request", String(new_name))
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


## The same dragon stays from the ultimate's cutscene to its strike.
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
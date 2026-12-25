extends SceneTree
## Photographs 3D fighters and effects, so the character
## select screen can show fighters that only exist as 3D models. Needs a window:
## godot --path . --script tools/bake_sprites.gd -- fx            all effect pictures
## godot --path . --script tools/bake_sprites.gd -- fx=meteor,...  only some
## godot --path . --script tools/bake_sprites.gd -- mo belal      sprite sheets

const FX_FOLDER: String = "res://assets/processed/fx/%s.png"
## Picture size in game pixels, and whether it is pure light (black = clear).
const FX: Dictionary[String, Array] = {
	"shockwave": [130, 90, false], "earthquake": [250, 200, false], "radio_wave": [110, 150, true],
	"mega_wave": [250, 300, true], "firewall": [150, 230, true], "electric_arc": [360, 90, true],
	"chevy_bolt": [500, 200, false], "magic_missile": [90, 56, true], "rune_eruption": [190, 250, true],
	"gravity_well": [180, 180, true], "blink": [200, 260, true], "meteor": [120, 130, true],
	"buckshot": [110, 110, true], "plasma_bolt": [90, 50, true], "strike_drone": [110, 70, false],
	"hyper_beam": [1000, 150, true], "dragon_fire": [90, 80, true], "dragon_breath": [220, 180, true], "iron_ball": [64, 64, false], "rolling_ball": [110, 110, false],
	"data_spike": [180, 60, true], "virus": [110, 110, true], "blue_screen": [240, 170, false], "glitch": [160, 220, true],
	"shadow_clone": [180, 240, false], "rock_ram": [200, 80, false], "ice_patch": [310, 70, false], "geyser": [120, 300, true], "air_ball": [110, 110, true],
	"flash_pop": [160, 160, true], "claymore": [150, 60, false], "airstrike": [120, 240, false], "breach_charge": [40, 40, false],
	"hubcap": [80, 80, false], "tire": [130, 120, false], "binding_rune": [180, 220, true], "serpent_rune": [230, 60, true], "repel_ring": [200, 200, true],
	"sentry_turret": [110, 100, false],
	"glitch_bolt": [120, 70, true], "tracer_dart": [90, 30, true], "tow_chain": [170, 50, false], "ender_puff": [120, 220, true],
	"arrow": [100, 30, false], "multishot": [120, 90, false],
	"penguin": [120, 130, false], "big_penguin": [260, 280, false],
}
## Sprites are drawn at the size of the original sprite sheets.
const PIXELS_PER_METRE: float = 110.0
const CELL: Vector2i = Vector2i(440, 370)
const FOOT_ROW: int = 330
const COLUMNS: int = 9


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	for wanted: String in OS.get_cmdline_user_args():
		if wanted == "fx":
			await _bake_effects(FX.keys())
		elif wanted.begins_with("fx="):
			var some: Array[String] = []
			some.assign(wanted.trim_prefix("fx=").split(","))
			await _bake_effects(some)
		else:
			await _bake_fighter(wanted)
	quit()


func _studio(size: Vector2i, metres_high: float, centre: Vector3, clear: bool) -> SubViewport:
	var view: SubViewport = SubViewport.new()
	view.size = size
	view.own_world_3d = true
	view.transparent_bg = clear
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var world: WorldEnvironment = WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_CLEAR_COLOR if clear else Environment.BG_COLOR
	world.environment.background_color = Color.BLACK
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.9, 0.9, 1)
	world.environment.ambient_light_energy = 0.75
	view.add_child(world)
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-35, 25, 0)
	sun.light_energy = 0.9
	view.add_child(sun)
	var camera: Camera3D = Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = metres_high
	camera.position = centre + Vector3(0, 0, 10)
	view.add_child(camera)
	root.add_child(view)
	return view


func _bake_effects(kinds: Array[String]) -> void:
	var views: Dictionary[String, SubViewport] = {}
	for kind: String in kinds:
		var size: Vector2i = Vector2i(FX[kind][0], FX[kind][1])
		var ground_up: float = size.y * WorldScale.M / 2.0 if kind == "firewall" else 0.0
		var view: SubViewport = _studio(size, size.y * WorldScale.M, Vector3(0, ground_up, 0), not FX[kind][2])
		view.add_child((load("res://scenes/3d/effects/%s.tscn" % kind) as PackedScene).instantiate())
		views[kind] = view
	var blink: Image
	for i: int in 24:
		await create_timer(0.016).timeout
		if i == 5 and views.has("blink"):                                         # the only one-shot fades early
			await RenderingServer.frame_post_draw
			blink = views["blink"].get_texture().get_image()
	await RenderingServer.frame_post_draw
	for kind: String in views:
		var image: Image = blink if kind == "blink" else views[kind].get_texture().get_image()
		image.convert(Image.FORMAT_RGBA8)
		if FX[kind][2]:
			_light_to_alpha(image)
		image.save_png(FX_FOLDER % kind)
		views[kind].queue_free()
	print("effects: ", views.size())


func _light_to_alpha(image: Image) -> void:
	for y: int in image.get_height():
		for x: int in image.get_width():
			var c: Color = image.get_pixel(x, y)
			var glow: float = maxf(c.r, maxf(c.g, c.b))
			image.set_pixel(x, y, Color(c.r / glow, c.g / glow, c.b / glow, glow) if glow > 0.02 else Color(1, 1, 1, 0))


## One sheet per fighter: a cell for every step of every AnimClip.
func _bake_fighter(id: String) -> void:
	var data: FighterData = load("res://assets/fighters/%s.tres" % id)
	var height: float = CELL.y / PIXELS_PER_METRE
	var middle: float = (FOOT_ROW - CELL.y / 2.0) / PIXELS_PER_METRE
	var view: SubViewport = _studio(CELL, height, Vector3(0, middle, 0), true)
	var model: FighterModel3D = FighterModel3D.new()
	view.add_child(model)
	model.setup(FighterLook3D.for_fighter(data), Color.WHITE)
	model.face(Vector3.RIGHT, 1, 0.0)
	model.set_process(false)

	var wanted: Array[AnimClip] = [data.idle, data.walk, data.run, data.crouch, data.jump, data.block, data.block_hit,
		data.hitstun, data.launched, data.lying, data.get_up, data.victory]
	var moves: Array[MoveData] = data.all_moves()
	var poses: Dictionary[AnimClip, StringName] = {}
	for move: MoveData in moves:
		wanted.append(move.clip)
		poses[move.clip] = Fighter3D.clip_name_of(move)

	var cells: Array[Image] = []
	var rows: Dictionary[StringName, Vector2i] = {}      # first cell, count
	for clip: AnimClip in wanted:
		rows[clip.row] = Vector2i(cells.size(), clip.frames.size())
		for step: int in clip.frames.size():
			var pose: StringName = poses.get(clip, clip.row)
			var at: float = (step + 0.5) / clip.fps
			if clip == data.jump:
				pose = FighterModel3D.JUMP_POSES[step]
				at = 0.0
			model.play_clip(clip, pose)
			var player: AnimationPlayer = model.player
			model.skeleton.reset_bone_poses()              # without the carried-over pose of the last clip
			player.play(pose)
			player.seek(minf(at, player.current_animation_length - 0.001), true)
			for sparks: Node in model.find_children("*", "GPUParticles3D", true, false):
				(sparks as GPUParticles3D).local_coords = true     # no trail from the last cell
				(sparks as GPUParticles3D).preprocess = 0.3
				(sparks as GPUParticles3D).restart()
			await process_frame
			await process_frame
			await RenderingServer.frame_post_draw
			var image: Image = view.get_texture().get_image()
			image.convert(Image.FORMAT_RGBA8)
			cells.append(image)
	var sheet: Image = Image.create_empty(CELL.x * COLUMNS, CELL.y * ceili(cells.size() / float(COLUMNS)), false, Image.FORMAT_RGBA8)
	for i: int in cells.size():
		sheet.blit_rect(cells[i], Rect2i(Vector2i.ZERO, CELL), Vector2i(i % COLUMNS, i / COLUMNS) * CELL)
	var folder: String = "res://assets/processed/" + id
	DirAccess.make_dir_recursive_absolute(folder)
	sheet.save_png(folder + "/%s_sheet.png" % id)
	_write_frames(folder + "/%s_frames.tres" % id, folder + "/%s_sheet.png" % id, rows)
	print("%s: %d frames" % [id, cells.size()])
	view.queue_free()


## Written as text because the sheet has not been imported yet.
func _write_frames(path: String, sheet: String, rows: Dictionary[StringName, Vector2i]) -> void:
	var regions: PackedStringArray = []
	var animations: PackedStringArray = []
	for row: StringName in rows:
		var frames: PackedStringArray = []
		for i: int in rows[row].y:
			var cell: int = rows[row].x + i
			regions.append('[sub_resource type="AtlasTexture" id="%s_%d"]\natlas = ExtResource("1")\nregion = Rect2(%d, %d, %d, %d)\n' % [
				row, i, cell % COLUMNS * CELL.x, cell / COLUMNS * CELL.y, CELL.x, CELL.y])
			frames.append('{\n"duration": 1.0,\n"texture": SubResource("%s_%d")\n}' % [row, i])
		animations.append('{\n"frames": [%s],\n"loop": false,\n"name": &"%s",\n"speed": 10.0\n}' % [", ".join(frames), row])
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	file.store_string('[gd_resource type="SpriteFrames" format=3]\n\n[ext_resource type="Texture2D" path="%s" id="1"]\n\n%s\n[resource]\nanimations = [%s]\n' % [
		sheet, "\n".join(regions), ", ".join(animations)])
extends SceneTree
## Exports move timings for the 3D clips. From the project root:
## godot --headless --path . --script tools/rig3d/export_timings.gd -- tools/rig3d/timings.json
func _initialize() -> void:
	var out := {}
	for file in DirAccess.get_files_at("res://assets/fighters"):
		if not file.ends_with(".tres"): continue
		var id := file.get_basename()
		var d: FighterData = load("res://assets/fighters/" + file)
		var f := {"walk": d.walk_speed, "run": d.run_speed, "clips": {}}
		for k in ["idle","walk","run","crouch","jump","block","block_hit","hitstun","launched","lying","get_up","victory"]:
			var c: AnimClip = d.get(k)
			f.clips[k] = {"n": c.frames.size(), "fps": c.fps, "loop": c.loop}
		var moves: Array = d.lights.duplicate()
		moves.append_array([d.heavy,d.skill1,d.skill1_low,d.skill2,d.skill2_low,d.special])
		moves.append_array(FighterLook3D.for_fighter(d).direction_moves())
		for m: MoveData in moves.duplicate():
			if m and m.follow_up: moves.append(m.follow_up)
		moves.append(Fighter3D.RISING_KICK)
		for m: MoveData in moves:
			if m == null: continue
			f.clips[m.display_name.to_lower().replace("& ","").replace(" ","_")] = {"n": m.clip.frames.size(), "fps": m.clip.fps, "loop": false, "active": [m.active_steps.x, m.active_steps.y], "hits": m.hits, "spawn": Array(m.spawn_steps), "lunge": [m.lunge.x,m.lunge.y], "lsteps":[m.lunge_steps.x,m.lunge_steps.y], "rect":[m.hit_rect.position.x,m.hit_rect.position.y,m.hit_rect.size.x,m.hit_rect.size.y], "off": ([m.projectile.spawn_offset.x,m.projectile.spawn_offset.y] if m.projectile else null)}
		out[id] = f
	var fa := FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE)
	fa.store_string(JSON.stringify(out, " "))
	quit()

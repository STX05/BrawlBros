extends Node
## Visual check of the 3D version: plays a scripted match and saves chosen frames as one picture.
## godot --path . --fixed-fps 60 --disable-vsync res://tests/strip_3d.tscn -- \
##   out=C:/tmp/a.png p1=0 p2=1 gap=200 keys=100:p1_light:3,130:p1_heavy:3 shots=104,108,112
## stage=1 fights in the second stage, ultimate=1 lets player 1 use theirs. keys = frame:action:held_frames, counted from the moment "FIGHT!" shows.

var _args: Dictionary[String, String] = {}
var _shots: Array[Image] = []
var _frame: int = -1
var _match: Match3D


func _ready() -> void:
	for arg: String in OS.get_cmdline_user_args():
		var pair: PackedStringArray = arg.split("=")
		_args[pair[0]] = pair[1]
	FighterModel3D.shows_old = _args.has("old")          # TEMPORARY, see there
	get_tree().debug_collisions_hint = _args.has("boxes")
	Game.picks = [int(_args.get("p1", "0")), int(_args.get("p2", "0"))]
	Game.vs_ai = _args.has("ai")
	Game.stage = int(_args.get("stage", "0"))
	_match = load("res://scenes/3d/match_3d.tscn").instantiate()
	add_child(_match)


func _physics_process(_delta: float) -> void:
	if not _match.fighting and _frame < 0:
		return
	_frame += 1
	if _frame == 0:
		var gap: float = float(_args.get("gap", "200"))
		_match.fighters[0].position.x = -gap / 2.0 * WorldScale.M
		_match.fighters[1].position.x = gap / 2.0 * WorldScale.M
		_match.fighters[0].meter = float(_args.get("meter", "0"))
		if _args.has("ultimate"):
			_match.fighters[0].grant_ultimate()
	for entry: String in _args.get("keys", "").split(",", false):
		var parts: PackedStringArray = entry.split(":")
		var start: int = int(parts[0])
		if _frame == start or _frame == start + int(parts[2]):
			_send(parts[1], _frame == start)


func _process(_delta: float) -> void:
	var wanted: PackedStringArray = _args.get("shots", "10").split(",")
	if _shots.size() < wanted.size() and _frame >= int(wanted[_shots.size()]):
		await RenderingServer.frame_post_draw
		var image: Image = get_viewport().get_texture().get_image()
		if _args.has("crop"):       # crop=x,y: 640x360 window at full resolution
			var at: PackedStringArray = _args["crop"].split(",")
			image = image.get_region(Rect2i(int(at[0]), int(at[1]), 640, 360))
		else:
			image.resize(640, 360, Image.INTERPOLATE_BILINEAR)
		_shots.append(image)
		if _shots.size() == wanted.size():
			_save()


## "p1_uj" presses both keys of the pair.
func _send(action: String, pressed: bool) -> void:
	if not InputMap.has_action(action):
		for key: String in action.get_slice("_", 1):
			_send(action.get_slice("_", 0) + "_" + key, pressed)
		return
	var event: InputEvent = InputMap.action_get_events(action)[0].duplicate()
	event.set(&"pressed", pressed)
	event.device = 0
	Input.parse_input_event(event)


func _save() -> void:
	var columns: int = 3
	var rows: int = ceili(_shots.size() / float(columns))
	var sheet: Image = Image.create(640 * columns, 360 * rows, false, _shots[0].get_format())
	for i: int in _shots.size():
		sheet.blit_rect(_shots[i], Rect2i(0, 0, 640, 360), Vector2i(i % columns * 640, i / columns * 360))
	sheet.save_png(_args.get("out", "user://strip.png"))
	get_tree().quit()
extends SceneTree
## Writes what the terminal of Kernel Panic says into a picture. Needs a window:
## godot --path . --script tools/terminal/screen_text.gd
const OUT: String = "res://assets/3d/terminal/screen_text.png"
const SIZE: Vector2i = Vector2i(2048, 704)
const ROWS: int = 16
const GREEN: String = "39ff88"
const TEXT: Array[String] = [
	"[color=#7dffb4]belal@brawl[/color]:[color=#6fb7ff]~[/color]$ sudo systemctl stop arena.service",
	"[[color=#39ff88]  OK  [/color]] Stopped arena.service - Brawl Bros Arena.",
	"[[color=#39ff88]  OK  [/color]] Unmounted /dev/floor.",
	"[color=#7dffb4]belal@brawl[/color]:[color=#6fb7ff]~[/color]$ uname -a",
	"Linux brawl 6.12.0-tux #1 SMP PREEMPT penguin_64 GNU/Linux",
	"[color=#7dffb4]belal@brawl[/color]:[color=#6fb7ff]~[/color]$ sudo modprobe penguins count=7 mood=angry",
	"[    0.000000] penguins: loading out-of-tree module",
	"[    0.042000] penguins: 14 flippers found, belly slide enabled",
	"[color=#7dffb4]belal@brawl[/color]:[color=#6fb7ff]~[/color]$ ./summon --tux --target=opponent --all",
	"penguin[1]: sliding ............ [color=#39ff88]hit[/color]",
	"penguin[2]: sliding ............ [color=#39ff88]hit[/color]",
	"penguin[3]: sliding ............ [color=#39ff88]hit[/color]",
	"penguin[7]: SIGKILL sent to opponent",
	"[color=#ff5566]Kernel panic - not syncing: attempted to hit too hard[/color]",
	"[color=#ff5566]---[ end Kernel panic ]---[/color]",
	"",
]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var view: SubViewport = SubViewport.new()
	view.size = SIZE
	view.transparent_bg = true
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var font: SystemFont = SystemFont.new()
	font.font_names = ["Consolas", "DejaVu Sans Mono", "monospace"]
	font.font_weight = 700
	for i: int in TEXT.size():
		var line: RichTextLabel = RichTextLabel.new()
		line.bbcode_enabled = true
		line.scroll_active = false
		line.size = Vector2(SIZE.x, 60)
		line.position = Vector2(370, i * SIZE.y / float(ROWS) + 1)
		line.add_theme_font_override(&"normal_font", font)
		line.add_theme_font_size_override(&"normal_font_size", 36)
		line.add_theme_color_override(&"default_color", Color("a8ffce"))
		line.text = TEXT[i]
		view.add_child(line)
	root.add_child(view)
	for i: int in 6:
		await process_frame
	await RenderingServer.frame_post_draw
	view.get_texture().get_image().save_png(OUT)
	quit()

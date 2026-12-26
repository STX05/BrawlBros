class_name Hud3D
extends Hud
## The HUD, listening to the fighters, plus the
## title shown during an ultimate.

const READY: Color = Color("ffd75e")

@export var root: Control
## Who plays: "P1", "CPU"...
@export var tags: Array[Label] = []
@export var meter_labels: Array[Label] = []
@export var banner: UltimateBanner

var _fades: Array[Tween] = [null, null]


func bind_3d(player: int, fighter: Fighter3D, tag: String) -> void:
	names[player].text = fighter.data.display_name.to_upper()
	tags[player].text = tag
	fighter.health_changed.connect(_on_health.bind(player))
	fighter.meter_changed.connect(_on_meter.bind(player))
	fighter.combo_taken.connect(_on_combo.bind(1 - player))
	fighter.noticed.connect(_on_noticed.bind(player))


func show_ultimate(fighter: Fighter3D) -> void:
	root.visible = false
	banner.play(fighter.data.display_name, fighter.ultimate.display_name, fighter.data.accent, fighter.facing)


func hide_ultimate() -> void:
	root.visible = true
	banner.finish()


func _on_health(current: float, maximum: float, player: int) -> void:
	var bar: StatBar = health_bars[player]
	# A short green glow when a hit gave some health back.
	if current / maximum > bar.ratio + 0.001 and bar.ratio > 0.0:
		bar.modulate = Color(0.55, 1.5, 0.6)
		create_tween().tween_property(bar, ^"modulate", Color.WHITE, 0.35)
	bar.set_ratio(current / maximum)


## "COUNTER" and "ESCAPED" stand where the hits are counted, until those take over.
func _on_noticed(word: StringName, player: int) -> void:
	var label: Label = combos[player]
	_stop_fade(player)
	label.text = word
	label.modulate.a = 1.0
	_fades[player] = create_tween()
	_fades[player].tween_property(label, ^"modulate:a", 0.0, 0.4).set_delay(0.8)


func _on_combo(count: int, attacker: int) -> void:
	if count >= 2:
		_stop_fade(attacker)
	elif _fades[attacker] and _fades[attacker].is_running():
		return
	super(count, attacker)


func _stop_fade(player: int) -> void:
	if _fades[player]:
		_fades[player].kill()


func _on_meter(current: float, player: int) -> void:
	meter_bars[player].set_ratio(current / Fighter3D.MAX_METER)
	var label: Label = meter_labels[player]
	var ready: bool = current >= Fighter3D.MAX_METER
	label.text = "SPECIAL READY" if ready else "SPECIAL"
	label.modulate = READY if ready else Color.WHITE

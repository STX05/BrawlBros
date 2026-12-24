class_name Hud3D
extends Hud
## The HUD, listening to the fighters, plus the split meter and the
## title shown during an ultimate.

@export var root: Control
## Who plays: "P1", "CPU"...
@export var tags: Array[Label] = []
@export var meter_labels: Array[Label] = []
@export var banner: UltimateBanner


func bind_3d(player: int, fighter: Fighter3D, tag: String) -> void:
	names[player].text = fighter.data.display_name.to_upper()
	tags[player].text = tag
	fighter.health_changed.connect(_on_health.bind(player))
	fighter.meter_changed.connect(_on_meter.bind(player))
	fighter.combo_taken.connect(_on_combo.bind(1 - player))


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


func _on_meter(current: float, player: int) -> void:
	meter_bars[player].set_ratio(current / Fighter3D.MAX_METER)
	var label: Label = meter_labels[player]
	if current >= Fighter3D.MAX_METER:
		label.text = "ULTIMATE READY"
	elif current >= Fighter3D.SPECIAL_COST:
		label.text = "SPECIAL READY"
	else:
		label.text = "SPECIAL"
	label.modulate = SplitMeter.HOT if current >= Fighter3D.MAX_METER else (SplitMeter.READY if current >= Fighter3D.SPECIAL_COST else Color.WHITE)

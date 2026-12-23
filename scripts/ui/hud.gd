class_name Hud
extends CanvasLayer
## Health, special meter, round pips, timer, combo counters and announcements.

@export var health_bars: Array[StatBar] = []
@export var meter_bars: Array[StatBar] = []
@export var pips: Array[RoundPips] = []
@export var names: Array[Label] = []
@export var combos: Array[Label] = []
@export var timer_label: Label
@export var message: Label
@export var sub_message: Label


func bind(player: int, fighter: Fighter, tag: String) -> void:
	names[player].text = "%s   %s" % [tag, fighter.data.display_name.to_upper()]
	if player == 1:
		names[player].text = "%s   %s" % [fighter.data.display_name.to_upper(), tag]
	fighter.health_changed.connect(
		func(current: float, maximum: float) -> void: health_bars[player].set_ratio(current / maximum))
	fighter.meter_changed.connect(
		func(current: float) -> void: meter_bars[player].set_ratio(current / Fighter.MAX_METER))
	# Hits taken by one side are the other side's combo.
	fighter.combo_taken.connect(_on_combo.bind(1 - player))


func set_time(seconds: float) -> void:
	timer_label.text = "%02d" % ceili(maxf(seconds, 0.0))
	timer_label.modulate = Color("ff7a5c") if seconds <= 10.0 else Color.WHITE


func set_rounds(player: int, won: int) -> void:
	pips[player].set_won(won)


func announce(text: String, detail: String = "") -> void:
	message.text = text
	sub_message.text = detail
	message.pivot_offset = message.size / 2.0
	message.scale = Vector2.ONE * 1.5
	create_tween().tween_property(message, ^"scale", Vector2.ONE, 0.18).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)


func _on_combo(count: int, attacker: int) -> void:
	var label: Label = combos[attacker]
	if count >= 2:
		label.text = "%d HITS" % count
		label.modulate.a = 1.0
	elif label.modulate.a >= 1.0:
		create_tween().tween_property(label, ^"modulate:a", 0.0, 0.5).set_delay(0.4)
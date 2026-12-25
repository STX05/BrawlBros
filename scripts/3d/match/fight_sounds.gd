class_name FightSounds
extends Node3D
## Everything heard in a fight. Sounds are found by name, like clips are:
##   moves/<fighter>/<clip name>.ogg        swing or cast
##   moves/<fighter>/<clip name>_shot.ogg   a projectile leaves
##   moves/<fighter>/<clip name>_hit.ogg    it lands; for bombs also on the floor
## tools/sfx mixes them and sets how loud each one is.

## The name of every sound that starts.
signal played(sound: String)

const COMMON: String = "res://assets/audio/common/%s.ogg"
const MOVES: String = "res://assets/audio/moves/%s.ogg"
const DEATH: String = "res://assets/audio/death.mp3"
## The supplied sound is this much quieter than a heavy hit.
const DEATH_DB: float = 12.0
const SHARED: Array[String] = ["block_1", "block_2", "block_3", "block_shield", "guard_break", "fall", "step", "roll", "jump",
	"land", "rising_kick", "rising_kick_hit", "ultimate_start", "round", "fight", "time_up", "win"]
## Moves that several fighters have. Their sounds are in the common folder.
const SHARED_MOVES: String = "res://assets/fighters/shared/"
const BLOCKS: int = 3
const VOICES: int = 24
## The same sound does not start again within this many physics frames: a bomb
## that hits a fighter also bursts.
const REPEAT_AFTER: int = 3
## Repeated sounds are never quite the same.
const PITCH_SPREAD: float = 0.045
## Except for Sami's Chevy: at another pitch it would be another car.
const CAR: Array[String] = ["sami/chevy_bolt", "sami/bolt_", "sami/ultimate_pose"]
## How far to the side a sound is heard. High, as the camera is far away.
const PANNING: float = 2.0
const HURT_STATES: Array[Fighter3D.State] = [Fighter3D.State.HITSTUN, Fighter3D.State.KNOCKDOWN, Fighter3D.State.KO]

var _streams: Dictionary[String, AudioStream] = {}
## Which sound belongs to a move or to its projectile.
var _names: Dictionary[HitData, String] = {}
## Oldest first.
var _voices: Array[AudioStreamPlayer3D] = []
## The referee and the K.O. are heard from everywhere.
var _hall: AudioStreamPlayer
var _sound_of: Dictionary[AudioStreamPlayer3D, String] = {}
var _last_frame: Dictionary[String, int] = {}
## The swing or cast of each fighter's current move, and when it began.
var _swings: Dictionary[Fighter3D, AudioStreamPlayer3D] = {}
var _swing_frames: Dictionary[Fighter3D, int] = {}


func _ready() -> void:
	for i: int in VOICES:
		var voice: AudioStreamPlayer3D = AudioStreamPlayer3D.new()
		voice.bus = Sfx.BUS
		voice.attenuation_model = AudioStreamPlayer3D.ATTENUATION_DISABLED
		voice.attenuation_filter_cutoff_hz = 20500.0
		voice.panning_strength = PANNING
		add_child(voice)
		_voices.append(voice)
	_hall = AudioStreamPlayer.new()
	_hall.bus = Sfx.BUS
	_hall.stream = AudioStreamPolyphonic.new()
	add_child(_hall)
	_hall.play()
	for sound: String in SHARED:
		_streams["common/" + sound] = load(COMMON % sound)
	_streams["death"] = load(DEATH)
	_names[Fighter3D.RISING_KICK] = "common/rising_kick"


## A swing stops when its fighter is knocked out of the move.
func _physics_process(_delta: float) -> void:
	for fighter: Fighter3D in _swings.keys():
		if fighter.state in HURT_STATES:
			_swings[fighter].stop()
			_swings.erase(fighter)


func bind(fighter: Fighter3D) -> void:
	_load_moves(fighter)
	fighter.move_heard.connect(_on_move_heard.bind(fighter))
	fighter.struck.connect(_on_struck.bind(fighter))
	fighter.stirred.connect(_on_stirred.bind(fighter))
	fighter.projectile_fired.connect(_on_projectile_fired)
	fighter.ultimate_started.connect(_on_ultimate_started)
	fighter.knocked_out.connect(announce.bind("death", DEATH_DB))


func has_sound(sound: String) -> bool:
	return _streams.has(sound)


## How many times a sound is being played right now.
func voices_of(sound: String) -> int:
	return _voices.filter(func(voice: AudioStreamPlayer3D) -> bool: return voice.playing and _sound_of.get(voice) == sound).size()


func play(sound: String, at: Vector3, spread: float = PITCH_SPREAD) -> AudioStreamPlayer3D:
	var now: int = Engine.get_physics_frames()
	if not _streams.has(sound) or now - _last_frame.get(sound, -REPEAT_AFTER) < REPEAT_AFTER:
		return null
	_last_frame[sound] = now
	var voice: AudioStreamPlayer3D = _free_voice()
	voice.stop()
	voice.stream = _streams[sound]
	if CAR.any(func(move: String) -> bool: return sound.begins_with(move)):
		spread = 0.0
	voice.pitch_scale = randf_range(1.0 - spread, 1.0 + spread)
	voice.position = at
	voice.play()
	_sound_of[voice] = sound
	played.emit(sound)
	return voice


## For the referee and the K.O.: no variation, not from any side.
func announce(sound: String, db: float = 0.0) -> void:
	(_hall.get_stream_playback() as AudioStreamPlaybackPolyphonic).play_stream(_streams[sound], 0.0, db)
	played.emit(sound)


## A bomb that went off without hitting a fighter.
func burst(data: ProjectileData, at: Vector3) -> void:
	if _names.has(data):
		play(_names[data] + "_hit", at)


func shoot(data: ProjectileData, at: Vector3) -> void:
	play(_names.get(data, "") + "_shot", at)


# --- Fighters ----------------------------------------------------------------

func _load_moves(fighter: Fighter3D) -> void:
	var folder: String = fighter.data.resource_path.get_file().get_basename() + "/"
	for move: MoveData in fighter.data.all_moves() + fighter.look.direction_moves():
		_load_move(move, sound_of(move, folder))
	if fighter.ultimate:
		_load_move(fighter.ultimate, folder + Fighter3D.ULTIMATE)
		_load_sound(folder + "ultimate_pose")
	if fighter.scene:
		for sound: String in fighter.scene.sounds:
			_load_sound(folder + sound)


static func sound_of(move: MoveData, folder: String) -> String:
	return ("common/" if move.resource_path.begins_with(SHARED_MOVES) else folder) + Fighter3D.clip_name_of(move)


func _load_move(move: MoveData, sound: String) -> void:
	_names[move] = sound
	if move.projectile:
		_names[move.projectile] = sound
		if move.projectile.fires:
			_names[move.projectile.fires] = sound
	if move.last_projectile:
		_names[move.last_projectile] = sound
	for ending: String in ["", "_shot", "_hit"]:
		_load_sound(sound + ending)


func _load_sound(sound: String) -> void:
	if sound.begins_with("common/"):
		sound = sound.trim_prefix("common/")
		if not _streams.has("common/" + sound) and ResourceLoader.exists(COMMON % sound):
			_streams["common/" + sound] = load(COMMON % sound)
	elif not _streams.has(sound) and ResourceLoader.exists(MOVES % sound):
		_streams[sound] = load(MOVES % sound)


func _on_move_heard(move: MoveData, fighter: Fighter3D) -> void:
	var now: int = Engine.get_physics_frames()
	# Aiming a moment late starts the move again, and a second key makes it another
	# one: only the new swing is heard.
	if _swings.has(fighter) and now - _swing_frames[fighter] <= ceili(Fighter3D.PAIR_LATE * Engine.physics_ticks_per_second) + 1:
		_swings[fighter].stop()
	var voice: AudioStreamPlayer3D = play(_names.get(move, ""), _chest(fighter))
	if voice:
		_swings[fighter] = voice
		_swing_frames[fighter] = now


func _on_struck(hit: HitData, blocked: bool, fighter: Fighter3D) -> void:
	if not blocked:
		play(_names.get(hit, "") + "_hit", _chest(fighter))
	elif fighter.look.guard:
		play("common/block_shield", _chest(fighter))
	else:
		play("common/block_%d" % randi_range(1, BLOCKS), _chest(fighter))


func _on_stirred(sound: StringName, fighter: Fighter3D) -> void:
	play("common/" + sound, fighter.position)


func _on_projectile_fired(data: ProjectileData, origin: Vector3, _shooter: Fighter3D) -> void:
	play(_names.get(data, "") + "_shot", origin)


func _on_ultimate_started(fighter: Fighter3D) -> void:
	play("common/ultimate_start", _chest(fighter), 0.0)


func _chest(fighter: Fighter3D) -> Vector3:
	return fighter.position + Vector3.UP


## One that is silent, otherwise the one that has played the longest.
func _free_voice() -> AudioStreamPlayer3D:
	var index: int = maxi(_voices.find_custom(func(voice: AudioStreamPlayer3D) -> bool: return not voice.playing), 0)
	var voice: AudioStreamPlayer3D = _voices.pop_at(index)
	_voices.append(voice)
	for fighter: Fighter3D in _swings.keys():
		if _swings[fighter] == voice:
			_swings.erase(fighter)
	return voice

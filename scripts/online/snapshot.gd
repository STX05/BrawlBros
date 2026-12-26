class_name Snapshot
extends RefCounted
## Copies the variables that decide a fight out of an object and back. Every script with
## such variables lists their names in STATE, and all its other ones in NOT_STATE (a test
## compares; FighterModel3D has no such list, as nearly everything in it is only for show).

const NODE: String = "@fighter"
const FILE: String = "@file"


static func read(from: Object, names: Array[StringName]) -> Array:
	var values: Array = []
	for wanted: StringName in names:
		var value: Variant = from.get(wanted)
		values.append(value.duplicate() if value is Array or value is Dictionary else value)
	return values


static func write(to: Object, names: Array[StringName], values: Array) -> void:
	for i: int in names.size():
		var value: Variant = values[i]
		# Into the list that is there: it may be typed, and one that was sent is not.
		if value is Array:
			(to.get(names[i]) as Array).assign(value)
		elif value is Dictionary:
			(to.get(names[i]) as Dictionary).assign(value)
		else:
			to.set(names[i], value)


## Everything a fight refers to (moves, clips, shots, effects), in the same order on both
## computers.
static func book_of(fighters: Array[Fighter3D]) -> Array[Resource]:
	var book: Array[Resource] = []
	_collect(Fighter3D.RISING_KICK, book)
	for fighter: Fighter3D in fighters:
		_collect(fighter.data, book)
		for move: MoveData in fighter.look.direction_moves() + [fighter.ultimate]:
			_collect(move, book)
	return book


static func _collect(from: Resource, book: Array[Resource]) -> void:
	if from == null or from in book:
		return
	book.append(from)
	if not (from is FighterData or from is HitData):
		return
	for property: Dictionary in from.get_property_list():
		if not (property["usage"] as int) & PROPERTY_USAGE_SCRIPT_VARIABLE:
			continue
		var value: Variant = from.get(property["name"])
		if value is Resource and not value is Texture2D and not value is SpriteFrames:
			_collect(value, book)
		elif value is Dictionary:
			for entry: Variant in (value as Dictionary).values():
				if entry is Resource:
					_collect(entry, book)


## All numbers and names in a fighter's data, down to every move, to compare two versions.
## As text, because an exported game keeps some of them as another type.
static func describe(from: Resource, depth: int = 0) -> Array:
	var values: Array = []
	if from is Texture2D or from is PackedScene or from is SpriteFrames or depth > 6:
		return values
	for property: Dictionary in from.get_property_list():
		if not (property["usage"] as int) & PROPERTY_USAGE_SCRIPT_VARIABLE:
			continue
		var value: Variant = from.get(property["name"])
		if value is Resource:
			values.append(describe(value, depth + 1))
		elif value is Dictionary:
			for key: Variant in value:
				values.append([str(key), describe(value[key], depth + 1) if value[key] is Resource else str(value[key])])
		elif not value is Object:
			values.append(str(value))
	return values


## The same with numbers instead of objects, to be sent or compared.
static func pack(value: Variant, book: Array[Resource]) -> Variant:
	if value is Fighter3D:
		return [NODE, 0 if (value as Fighter3D).name == &"Fighter1" else 1]
	if value is Resource:
		return [FILE, book.find(value)]
	if value is Array:
		return (value as Array).map(func(entry: Variant) -> Variant: return pack(entry, book))
	if value is Dictionary:
		var pairs: Dictionary = {}
		for key: Variant in value:
			pairs[pack(key, book)] = pack(value[key], book)
		return pairs
	return null if value is Object else value


static func unpack(value: Variant, book: Array[Resource], fighters: Array[Fighter3D]) -> Variant:
	if value is Array:
		var list: Array = value
		if list.size() == 2 and list[0] is String and list[1] is int:
			var index: int = list[1]
			if list[0] == NODE:
				return fighters[clampi(index, 0, 1)]
			if list[0] == FILE:
				return book[index] if index >= 0 and index < book.size() else null
		return list.map(func(entry: Variant) -> Variant: return unpack(entry, book, fighters))
	if value is Dictionary:
		var pairs: Dictionary = {}
		for key: Variant in value:
			pairs[unpack(key, book, fighters)] = unpack(value[key], book, fighters)
		return pairs
	return value

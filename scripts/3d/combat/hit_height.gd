class_name HitHeight
extends RefCounted
## Every attack is an upper, middle or lower hit, chosen by the direction held.
##   Upper   stopped by holding back, missed by ducking and by lower attacks; 4 frames
##           better for the attacker when blocked
##   Middle  stopped by holding back, missed high in a jump
##   Lower   stopped by ducking, missed by any jump; less damage if it was aimed low,
##           and far behind when blocked

enum Kind { UPPER, MIDDLE, LOWER }

## From this height (2D pixels) a jumper is above middle hits.
const HIGH_JUMP: float = 110.0
## Name endings of the skeletal clips.
const SUFFIX: Dictionary[Kind, String] = { Kind.UPPER: "_upper", Kind.MIDDLE: "", Kind.LOWER: "_lower" }
## Strike trails show the height; middle keeps the fighter's own colour.
const TRAIL: Dictionary[Kind, Color] = { Kind.UPPER: Color(0.45, 0.8, 1, 0.65), Kind.LOWER: Color(1, 0.55, 0.15, 0.65) }
## Where the spark appears, as a share of the victim's height.
const CONTACT: Dictionary[Kind, float] = { Kind.UPPER: 0.88, Kind.MIDDLE: 0.62, Kind.LOWER: 0.22 }


## Vertical reach above the floor in pixels (lowest, highest). It is generous on
## purpose: whether a stance avoids the hit is decided by the rules above.
static func reach(kind: Kind, lowest: float, highest: float) -> Vector2:
	match kind:
		Kind.UPPER:
			return Vector2(minf(lowest, 110.0), maxf(highest, 360.0))
		Kind.LOWER:
			return Vector2(0.0, 110.0)
	return Vector2(minf(lowest, 40.0), maxf(highest, 150.0))


## "jab_upper" -> "jab"
static func base_name(clip: StringName) -> StringName:
	return StringName(String(clip).trim_suffix(SUFFIX[Kind.UPPER]).trim_suffix(SUFFIX[Kind.LOWER]))

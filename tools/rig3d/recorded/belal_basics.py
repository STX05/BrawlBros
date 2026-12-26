"""Belal, from recordings: stance, gaits, single keys and direction moves. See clips_mocap.py."""
import numpy as np

from clip_tools import Clip
from clips_mocap import ANGLES, ARMS, FIST, LEGS, Take, alive, attack, by_hand, gait, guard, guarded, lerp, play, smooth, taken, tilt, waits, window
from pose import DEFAULT

# name: (file, first frame, frame of the strike or None, last frame, what sets the direction), see mocap.py
TAKES = {
    "belal_basics_bounce": ("14_02", 1090, None, 1410, "hips"),        # on his toes, waiting for the other one
    "belal_basics_stride": ("07_12", 100, None, 263, "hips"),           # brisk and upright
    "belal_basics_run": ("16_35", 5, None, 160, "hips"),
    "belal_basics_jab": ("143_23", 180, 229, 268, "LHand"),
    "belal_basics_cross": ("143_23", 262, 317, 362, "RHand"),
    "belal_basics_uppercut": ("14_03", 2425, 2489, 2535, "RHand"),     # from beside the hip, and the elbow stays bent
    "belal_basics_snap": ("144_05", 1185, 1242, 1320, "RFoot"),        # the guard never moves
    "belal_basics_side": ("135_11", 2040, 2126, 2215, "LFoot"),        # mirrored
    "belal_basics_round": ("135_07", 360, 440, 530, "LFoot"),          # mirrored
    "belal_basics_body": ("76_01", 700, 781, 850, "LHand"),            # swung low around someone
    "belal_basics_check": ("15_13", 1540, 1614, 1665, "RHand"),        # the leading hand: mirrored it is a left hook
    "belal_basics_slip": ("13_17", 4185, 4240, 4300, "hips"),          # the head goes back, out of reach
    "belal_basics_long": ("14_03", 1995, 2066, 2120, "RHand"),         # a cross with all his weight
    "belal_basics_leap": ("14_03", 4300, 4374, 4435, "RHand"),
    "belal_basics_point": ("14_24", 850, 942, 1110, "hips"),           # both hands from the chest to the front, "you there"
}


def settled(clip):
    """Lets build.py turn elbows and wrists that would flip more slowly, as in the hand-made clips."""
    clip.real = False
    return clip


def clips(k, st, speed, run, old):
    """k: timings of the moves; st: his stance; speed, run: metres a second; old: the hand-made clips."""
    hand = {name: by_hand(old[name]) for name in ("jab", "cross", "uppercut", "body_hook", "check_hook", "superman_punch", "pull_counter", "victory")}
    calm_arms = lambda base: lambda t: taken(base(t), st, 1, *ARMS)          # they wait in the stance until the recording takes them
    bounce = Take("belal_basics_bounce")

    def hits(limb, left, right, whole=.98, up=0.0, ahead=0.0):
        """The arm that strikes gets quite long; left, right: how far each hand stays in the guard;
        ahead: how much further the hips go."""
        def change(m, since, b=None):
            w = window(since, -.06, -.005, .04, .1)
            v = np.asarray(m[limb]) + np.array([0, up, 0]) * w
            m = {**m, limb: v * (1 + w * max(whole / np.linalg.norm(v) - 1, 0))}
            return guarded({**m, "bend": m["bend"] * .65, "hip": np.asarray(m["hip"]) + [ahead * w, 0, 0]}, st, left, right)     # an outboxer keeps his back straight
        return change

    def rising(m, since, b):
        """The recorded fist stops at the chin: this one goes on through it."""
        w = window(since, -.03, .03, .1, .26)
        back = 1 - smooth((since + .12) / .08)               # behind the hip the elbow points away from the body, or it would turn over
        m = {**m, "RA": np.asarray(m["RA"]) + np.array([-.02, .74, .04]) * w, "RP": np.asarray(m["RP"]) * (1 - back) + np.array([-.6, -.3, .75]) * back, "bend": m["bend"] - 12 * w, "hip": np.asarray(m["hip"]) + [.07 * w, 0, 0]}
        return guarded(m, st, .6, 0)

    def kicked(lower, left, right):
        def change(m, since):
            return guarded(tilt(m, "R", lower), st, left, right)
        return change

    def hooked(m, since, b):
        """Around and through: the arm ends across his own chest."""
        past = window(since, .06, .15, .2, .36)
        m = guarded(m, st, 0, .8)
        return {**m, "LA": np.asarray(m["LA"]) * (1 - past) + np.array([.55, .12, .55]) * past, "yaw": m["yaw"] + 12 * past, "tw": m["tw"] + 8 * past, "hip": np.asarray(m["hip"]) + [.05 * window(since, -.05, 0, .06, .2), 0, 0]}

    def low_hook(m, since, b):
        return guarded({**m, "pitch": m["pitch"] * .6, "hip": np.asarray(m["hip"]) + [.07 * window(since, -.06, 0, .08, .25), 0, 0]}, st, 0, .8)

    # He leans out of reach first, over the legs of the hand-made clip.
    slip = Take("belal_basics_slip")

    def pulled(t):
        b = hand["pull_counter"](t)
        m = {**DEFAULT, **FIST, **slip.at(slip.strike + min(t * 2.2 - .4, .1))}
        m = {**guarded(m, st, .7, .7), "yaw": b["yaw"], "tw": b["tw"], "look": (0, 8), "pitch": -15, "bend": -2}
        m = {**taken(m, b, 1, *LEGS), "hip": np.asarray(b["hip"], float) + [-.1, 0, 0]}
        return lerp(b, m, window(t, 0, .08, .13, .24))

    # He straightens up, points at the one on the floor with both hands, and sees to his tie.
    point, neat = Take("belal_basics_point"), hand["victory"]
    whole = old["victory"].length
    tie = alive(lambda t: neat(whole), .8, take=bounce)
    there = point.at(point.strike)

    def victory(t):
        m = {**DEFAULT, **point.at(point.strike + np.clip(t * 1.25 - .95, -.75, 1.3))}
        for key in ANGLES:
            m[key] -= there[key]
        rest = neat(whole)
        m = {**taken(m, rest, 1, *LEGS), "hip": np.asarray(rest["hip"], float) + (np.asarray(m["hip"]) - there["hip"]) * .5, "yaw": m["yaw"] + 12, "look": (0, 2), "lc": .45, "rc": .45}
        for arm in ("LA", "RA"):
            m[arm] = np.asarray(m[arm]) * [1, .8, .7]
        return lerp(lerp(st, m, smooth(t / .4)), tie(t), smooth((t - 1.75) / .55))

    return {
        **waits(st, old, bounce),
        "idle": guard(st, bounce, 1.15, hands=.8),
        "walk": gait(st, Take("belal_basics_stride"), speed, .06, arms=.3, turn=.55),
        "run": gait(st, Take("belal_basics_run", True), run, .04, lean=6),
        "walk_back": gait(st, Take("walk_back"), -speed * .8, .06, arms=.3, turn=.3),
        "victory": Clip(None, whole, func=victory, real=True),
        "jab": play(k["jab"], st, "light", Take("belal_basics_jab"), .2, .3, change=hits("LA", 0, .6), base=hand["jab"], legs=True, late=.015),
        "cross": play(k["cross"], st, "light", Take("belal_basics_cross"), .26, .33, change=hits("RA", .6, 0), base=hand["cross"], legs=True, late=.015),
        "uppercut": settled(play(k["uppercut"], st, "heavy", Take("belal_basics_uppercut"), .45, .35, change=rising, base=calm_arms(hand["uppercut"]), legs=True, hold=.08)),
        "snap_kick": attack("belal_basics_snap", k["snap_kick"], st, "light", .34, .5, plant="L", late=.03, settle=.8, back=.15, change=kicked(0, .4, .4)),
        "side_kick": attack(Take("belal_basics_side", True), k["side_kick"], st, "light", .34, .5, plant="L", late=.035, settle=.8, back=.15, change=kicked(6, .4, .4)),
        "roundhouse": attack(Take("belal_basics_round", True), k["roundhouse"], st, "heavy", .42, .7, plant="L", back=.15, change=kicked(12, .5, .4)),
        "body_hook": play(k["body_hook"], st, "heavy", Take("belal_basics_body"), .4, .45, change=low_hook, base=hand["body_hook"], legs=True),
        "check_hook": play(k["check_hook"], st, "heavy", Take("belal_basics_check", True), .22, .4, change=hooked, base=calm_arms(hand["check_hook"]), legs=True, late=.02),
        "superman_punch": play(k["superman_punch"], st, "heavy", Take("belal_basics_leap"), .5, .4, change=hits("RA", .4, 0, up=.05), base=hand["superman_punch"], legs=True, hold=.12, going=(-.2, -.08)),
        "pull_counter": play(k["pull_counter"], st, "heavy", Take("belal_basics_long"), .3, .4, change=hits("RA", .6, 0, ahead=.07), base=pulled, legs=True, hold=.08, going=(-.12, -.03)),
    }

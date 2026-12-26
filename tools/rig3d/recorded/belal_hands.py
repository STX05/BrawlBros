"""Belal, from recordings: pairs that strike, shoot or cast with the hands, and the special. See clips_mocap.py."""
import numpy as np
from scipy.interpolate import PchipInterpolator

import mocap
from clip_tools import Clip
from clips_mocap import ANGLES, ARMS, FIST, LEGS, Take, by_hand, chain, lerp, moved, play, shown, smooth, stepping, taken, window
from pose import DEFAULT
from recorded.belal_basics import settled

# name: (file, first frame, frame of the strike or None, last frame, what sets the direction), see mocap.py
TAKES = {
    "belal_hands_thrust": ("02_05", 780, 858, 940, "RHand"),       # upright, the other fist pulled to the hip, and it stays out
    "belal_hands_throw": ("111_33", 735, 817, 880, "RHand"),       # with a step, past the ear
    "belal_hands_stabs": ("144_20", 480, 512, 760, "RHand"),       # the same right again and again: at 0, 67 and 204 frames
    "belal_hands_combo": ("14_02", 1520, 1566, 1660, "RHand"),     # right, left, right at 0, 28 and 52 frames
    "belal_hands_rising": ("14_02", 1755, 1804, 1860, "RHand"),    # from below the hip up to the chin
    "belal_hands_hook": ("15_13", 1730, 1816, 1880, "RHand"),      # the leading hand: mirrored it is a left hook
    "belal_hands_flick": ("111_33", 130, 219, 300, "RHand"),       # as if throwing a dart
    "belal_hands_toss": ("33_01", 225, 307, 360, "RHand"),         # underarm, from behind the hip
    "belal_hands_upbeat": ("120_04", 470, 531, 600, "hips"),       # conductor: the right hand sweeps up
    "belal_hands_crash": ("120_04", 5745, 5838, 6040, "hips"),     # conductor: crouches, throws the arm up, brings all of it down
    "belal_hands_spell": ("120_03", 245, 384, 600, "hips"),        # leans back on one leg and throws himself forward
}
HELD = ("wd", "lwd", "wu", "lwu", "lc", "rc", "lpalm", "rpalm")


def toes(p, foot):
    """Where the front of a foot stands (forward, right): it turns on that, not on the heel."""
    angle = np.radians(p[foot + "Y"])
    return np.asarray(p[foot + "F"], float)[[0, 2]] + .15 * np.array([np.cos(angle), np.sin(angle)])


def cast(info, kind, take, beats, base, change, going, coming, late=0.0, plant=None, sway=.6):
    """A gesture with the laptop on the left palm. The base types, and holds the laptop level all the way.
    beats: (seconds since the shot, seconds of the recording since its strike), so that a gesture can
    pause and hurry where the move needs it. going, coming: the seconds since the shot between which the body
    goes over to the recording and back. plant: the foot that stays where it is; without it the base
    keeps the legs, and the hips move over them, this much of the recorded way (sway)."""
    real, windup, _ = shown(info, kind)
    hit, length = windup + late, info["n"] / info["fps"]
    clock = PchipInterpolator(*zip(*beats))
    there = take.at(take.strike)
    turns = {key: 360 * np.round((float(base(0)[key]) - there[key]) / 360) for key in ANGLES}

    def pose(t):
        since, b = real(t) - hit, base(t)
        m = {**DEFAULT, **FIST, **take.at(take.strike + float(clock(np.clip(since, beats[0][0], beats[-1][0]))))}
        m = {**m, **{key: m[key] + turns[key] for key in ANGLES}, "look": np.asarray(m["look"]) * .35}
        if plant:
            home = toes(base(0), plant)
            m = moved(m, home - toes(m, plant))
            m[plant + "F"] = np.asarray(m[plant + "F"]) * [1, 0, 1]
        else:
            m = {**taken(m, b, 1, *LEGS), "hip": np.asarray(b["hip"], float) + (np.asarray(m["hip"]) - there["hip"]) * sway}
        arm = np.asarray(m["LA"]) - there["LA"]
        m = {**taken(m, b, 1, *HELD, "LP"), "LA": np.asarray(b["LA"], float) + arm * .08}
        m = change(m, since, b) if change else m
        return lerp(b, m, min(smooth((since - going[0]) / (going[1] - going[0])), 1 - smooth((since - coming[0]) / (coming[1] - coming[0]))))
    return Clip(None, length, func=stepping(pose, length, real), real=True)


def lasting(take, at, by):
    """The same recording, but from that many seconds after its strike on, everything lasts longer: the blow stays out."""
    frames = np.arange(len(take.rows["yaw"]))
    turn = (take.strike + at) * mocap.RATE
    spots = np.where(frames < turn, frames, turn + (frames - turn) / by)
    take.rows = {key: np.stack([np.interp(spots, frames, line) for line in v.reshape(len(v), -1).T], -1).reshape(v.shape) for key, v in take.rows.items()}
    return take


def clips(k, st, speed, run, old):
    """k: timings of the moves; st: his stance; speed, run: metres a second; old: the hand-made clips."""
    hand = {name: by_hand(old[name]) for name in ("phone_shock", "data_spike", "overcharge", "password_crack", "lag_step", "brain_hack", "virus", "blue_screen", "firewall", "total_blackout")}
    # Steps, crouches and the phone are made by hand; the arms wait in the stance until the recording takes them.
    steps = {name: (lambda clip: lambda t: taken(clip(t), st, 1, *ARMS))(hand[name]) for name in ("phone_shock", "data_spike", "overcharge", "password_crack")}

    def reaching(limb, whole=.98, up=0.0, late=.04, ahead=0.0):
        """The arm that strikes gets quite long, and lands that much higher, with the hips so far behind it: the recording goes on too soon."""
        def change(m, since, b=None):
            w = window(since, -.06, -.005, late, late + .07)
            v = np.asarray(m[limb]) + np.array([0, up, 0]) * w
            m = {**m, limb: v * (1 + w * max(whole / np.linalg.norm(v) - 1, 0)), "hip": np.asarray(m["hip"]) + [ahead * w, 0, 0]}
            return taken(m, b, 1, *HELD) if b else m
        return change

    def thrust(m, since, b):
        """He keeps his back straight while the phone does the work."""
        return {**taken(m, b, 1, *HELD), "pitch": m["pitch"] - 6, "bend": m["bend"] * .7}

    def upper_body(m, r, b, hits):
        return {**taken(m, b, 1, *LEGS, *HELD), "hip": np.asarray(b["hip"], float) + [.04, 0, 0]}

    def hook(m, since, b):
        """Through the target and past it, the other hand at the chin."""
        past = window(since, .03, .13, .16, .32)
        m = taken(m, st, .7, "RA", "RP")
        return {**m, "LA": np.asarray(m["LA"]) * (1 - past) + np.array([.55, .14, .55]) * past, "yaw": m["yaw"] + 14 * past, "tw": m["tw"] + 8 * past}

    def slammed(m, since, b):
        """What falls on the opponent is pushed down in front of him, not beside his own knee."""
        return taken(m, b, .6 * smooth((since - .06) / .1), "RA", "RP")

    def upright(m, since, b):
        """The recorded sorcerer lies flat over his knee: here the face stays to be seen."""
        flat = smooth((since + .1) / .1)
        high = window(since, -.3, -.18, -.14, -.05)
        return {**m, "pitch": m["pitch"] * (1 - .45 * flat), "bend": m["bend"] * (1 - .3 * flat), "RA": np.asarray(m["RA"]) + np.array([0, .3, 0]) * high}

    stab, combo = "belal_hands_stabs", Take("belal_hands_combo")
    rising = lasting(Take("belal_hands_rising"), .02, 3)
    return {
        "phone_shock": play(k["phone_shock"], st, "shot", Take("belal_hands_thrust"), .45, .5, change=thrust, base=steps["phone_shock"], legs=True, late=0, hold=.2),
        "data_spike": play(k["data_spike"], st, "shot", Take("belal_hands_throw"), .36, .4, change=reaching("RA", up=.2, late=.08, ahead=.07), base=steps["data_spike"], legs=True, late=0, hold=.09, at=-.02, going=(-.24, -.05)),
        "overcharge": chain(k["overcharge"], st, "pair", [(Take(stab), reaching("RA", up=.12), 0), (Take(stab), reaching("RA", up=.12), .558), (lasting(Take(stab), 1.71, 4), reaching("RA", up=.2, late=.08), 1.7)], rate=1.8, base=steps["overcharge"], change=upper_body),
        "password_crack": chain(k["password_crack"], st, "pair", [(combo, reaching("RA"), 0), (combo, reaching("LA"), .233), (rising, reaching("RA", .9, up=.45, late=.1), .02)], rate=2.2, base=steps["password_crack"], change=upper_body),
        "lag_step": settled(play(k["lag_step"], st, "pair", Take("belal_hands_hook", True), .4, .4, change=hook, base=hand["lag_step"], legs=True, going=(-.2, -.08))),
        "brain_hack": cast(k["brain_hack"], "shot", Take("belal_hands_flick"), [(-.24, -.3), (-.08, -.14), (0, .02), (.12, .06), (.4, .5)], hand["brain_hack"], reaching("RA", .95, up=-.12, late=.12), (-.16, -.07), (.14, .33)),
        "virus": cast(k["virus"], "shot", Take("belal_hands_toss"), [(-.24, -.44), (-.11, -.27), (0, 0), (.1, .03), (.45, .35)], hand["virus"], reaching("RA", .92, late=.1), (-.23, -.13), (.14, .4)),
        "blue_screen": cast(k["blue_screen"], "shot", Take("belal_hands_crash"), [(-.24, -.45), (0, 0), (.06, .5), (.2, 1.1), (.5, 1.25)], hand["blue_screen"], slammed, (-.2, -.08), (.3, .48)),
        "firewall": cast(k["firewall"], "shot", Take("belal_hands_upbeat"), [(-.24, -.36), (-.11, -.24), (0, 0), (.12, .06), (.3, .3)], hand["firewall"], None, (-.2, -.11), (.1, .25)),
        "total_blackout": cast(k["total_blackout"], "free", Take("belal_hands_spell", True), [(-.34, -.9), (-.18, -.45), (0, 0), (.4, .7), (.66, 1.5)], hand["total_blackout"], upright, (-.3, -.15), (.42, .64), plant="R"),
    }

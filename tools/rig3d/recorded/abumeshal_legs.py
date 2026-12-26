"""Abu Meshal, from recordings: pairs that kick or leap, grabs and what follows them. See clips_mocap.py."""
import numpy as np
from scipy.spatial.transform import Rotation as R

from clip_tools import Clip, P
from clips_mocap import LEGS, Take, alive, by_hand, chain, guarded, moved, play, smooth, spring, taken, tilt, window
from pose import hips_turn, vec
from recorded.abumeshal_basics import TRUNK, grown

# name: (file, first frame, frame of the strike or None, last frame, what sets the direction), see mocap.py
TAKES = {
    "abumeshal_legs_front": ("144_06", 160, 235, 290, "RFoot"),        # upright, the guard stays where it is
    "abumeshal_legs_front_high": ("144_05", 290, 361, 420, "RFoot"),
    "abumeshal_legs_side": ("135_11", 290, 346, 420, "RFoot"),
    "abumeshal_legs_side_deep": ("135_11", 2030, 2130, 2220, "LFoot"),  # out of a deep crouch and back into it: mirrored
    "abumeshal_legs_swing_up": ("144_06", 860, 922, 1000, "RFoot"),    # the leg goes up as high as the head
    "abumeshal_legs_jump": ("91_39", 90, 228, 330, "hips"),            # a long jump, and how hard it lands
    "abumeshal_legs_rising": ("113_13", 140, 214, 290, "RHand"),       # from the hip, forwards and up
    "abumeshal_legs_lunge": ("135_09", 690, 763, 850, "RHand"),        # karate: the fist waits at the hip and goes out with a step
    "abumeshal_legs_reach": ("139_25", 440, 508, 600, "RHand"),
    "abumeshal_legs_chop": ("80_71", 580, 626, 690, "hips"),           # an axe, up over the head and down
    "abumeshal_legs_throw": ("120_03", 960, 1083, 1200, "hips"),       # leans far back and throws both hands forwards
}

HELD = ("wd", "wu", "lwd", "lwu", "lc", "rc", "lpalm", "rpalm", "g2", "g2w")
SWORD = ("RA", "RP", *HELD)


ARM = .49                                                              # metres from his shoulder to his wrist


def shoulder(p):
    """Where his right shoulder is, as in pose.Solver (forward, up, right)."""
    turn, spot = hips_turn(p), vec(p["hip"])
    third = R.from_euler("YXZ", [-p["tw"] / 3, p["bend"] / 3, -p["side"] / 3], degrees=True)
    for bone in ((0, .11, -.006), (0, .126, -.005), (0, .135, -.043), (-.166, .072, .037)):
        spot, turn = spot + turn.apply(bone), turn * third
    return np.array([spot[2], spot[1], -spot[0]])


def calm(clip):
    """Arms that are partly those of the hand-made clip get their elbows settled like these."""
    clip.real = False
    return clip


def clips(k, st, speed, run, old):
    """k: timings of the moves; st: his stance; speed, run: metres a second; old: the hand-made clips."""
    hand = {name: by_hand(clip) for name, clip in old.items() if name in k}
    take = lambda name, mirror=False: Take("abumeshal_legs_" + name, mirror)

    def on_foot(m, spot):
        """The standing foot is there and stays there."""
        return moved(m, (np.asarray(spot, float) - m["LF"])[[0, 2]])

    def servo(lower, spot=(.12, 0, -.06)):
        return lambda m, since: on_foot(tilt(m, "R", lower), spot)

    def armed(m, r, b, hits):
        return taken(guarded(m, st, .6, 0), b, 1, *SWORD)

    def jet(m, since, b):
        w = window(since, -.1, .02, .14, .4)
        m = {**m, "hip": np.asarray(m["hip"]) + [.08 * w, 0, 0]}
        return taken(guarded(tilt(m, "R", 10 * w), st, .3, 0), b, 1, *SWORD)

    def landed(m):
        """The leap itself is in the move data: here the body stays at its height."""
        up = max(float(m["hip"][1]) - .04, 0)
        return {**m, **{part: np.asarray(m[part]) - [0, up, 0] for part in ("hip", "LF", "RF")}}

    def boots(m, since, b):
        return taken(m, b, 1, *HELD)

    def axe(m, since, b):
        """In the recording the knee folds again: here the leg stays long and comes down with the whole body."""
        m = taken(landed(m), b, 1, "Lb", "LL", "LK", "LH", *SWORD)
        down = smooth((since + .05) / .16)
        a = np.radians(66 - 92 * down)
        w = window(since, -.17, -.06, .2, .34)
        m = taken(m, dict(RL=(np.cos(a) * .96, np.sin(a) * .96, .03), RK=(-np.sin(a), np.cos(a), .05), Rb=1, RH=-8), w, "RL", "RK", "Rb", "RH")
        return {**m, "pitch": m["pitch"] * .6 - 12 * (1 - down) * w + 14 * down * w, "bend": m["bend"] + 16 * down * w}

    def rising(m, since, b):
        """The recorded punch goes on upwards, as far as the arm is long."""
        m = taken(m, b, 1, *HELD)
        return taken(m, b, smooth((since - .0) / .08), "RA", "RP", "look")

    def piston(m, since, b):
        """Drawn far back, held until everything is loaded, and out at once."""
        loads = window(since, -.2, -.09, -.05, 0)
        m = taken(taken(m, b, 1, *HELD), b, .6 + .4 * window(since, -.08, -.01, .25, .4), "RA", "RP", "yaw", "tw")
        return {**m, "hip": np.asarray(m["hip"]) + [-.05 * loads + .06 * window(since, -.08, -.01, .15, .35), -.05 * loads, 0], "tw": m["tw"] + 10 * loads}

    def grab(m, since, b):
        """The magnet pulls: he braces, and leans back as soon as it has something."""
        pulls = window(since, .02, .12, .2, .4)
        m = taken(taken(m, b, 1, *HELD), b, .8, "RA", "RP", "bend", "pitch", "yaw", "tw")
        return {**taken(m, b, .5, "LA", "LP"), "pitch": m["pitch"] - 6 * pulls, "hip": np.asarray(m["hip"]) + [-.05 * pulls, -.03 * pulls, 0]}

    def slam(m, since, b):
        """The opponent hangs on this hand, so it goes the way of the hand-made clip. Trunk and hips heave like someone with an axe."""
        lifts, falls = window(since, -.42, -.27, -.2, -.08), window(since, -.1, 0, .05, .14)
        p = {**taken(b, m, .8, *TRUNK, "LA", "LP"), "hip": np.asarray(b["hip"], float) + [-.07 * lifts, .07 * lifts - .05 * falls, 0], "RH": b["RH"] + 24 * lifts}
        p["pitch"], p["bend"] = p["pitch"] - 12 * lifts + 8 * falls, p["bend"] - 6 * lifts + 24 * falls
        p["yaw"] = b["yaw"] + (m["yaw"] - b["yaw"]) * .3
        way = np.asarray(b["RA"], float) + (shoulder(b) - shoulder(p)) / ARM
        return {**p, "RA": way * min(1, .97 / np.linalg.norm(way))}

    def burst(m, since, b):
        """Chest out and arms apart, as if the shield flew to pieces."""
        m = taken(taken(m, b, 1, *HELD), b, .75, "LA", "LP", "RA", "RP", "yaw", "tw")
        return taken(m, b, .7, "bend", "pitch")

    # Behind the shield: he drops into it, stands against it and sways, ready for the blow.
    shield, wall = k["energy_shield"], alive(hand["energy_shield"], 1.1, take="guard_loose", until=old["energy_shield"].length)
    whole = shield["n"] / shield["fps"]
    times = np.linspace(0, whole, 121)
    drop = spring(times, -1.5, 160, 13, delay=.03)

    def energy_shield(t):
        p, down = wall(t), float(np.interp(t, times, drop)) * window(t, 0, .05, whole - .2, whole)
        return P(p, hip=np.asarray(p["hip"], float) + [.3 * down, down, 0], bend=p["bend"] - 70 * down, LA=np.asarray(p["LA"], float) + [-.6 * down, .3 * down, 0], RA=np.asarray(p["RA"], float) + [-.6 * down, .3 * down, 0])

    return {
        "servo_kicks": calm(chain(k["servo_kicks"], st, "pair", [(take("front"), servo(16), 0), (take("front_high"), servo(6), 0), (take("side"), servo(-4), 0)],
                             rate=2.4, mix=.045, hold=.03, base=hand["servo_kicks"], change=armed)),
        "jet_kick": calm(play(k["jet_kick"], st, "pair", take("side_deep", True), .36, .5, change=jet, base=lambda t: P(hand["jet_kick"](t), **{n: st[n] for n in ("yaw", "hip", "roll", *LEGS)}), plant="L", hold=.12)),
        "gravity_boots": calm(play(k["gravity_boots"], st, "pair", take("jump"), .5, .7, change=boots, base=hand["gravity_boots"], legs=True, late=.03)),
        "rocket_axe_kick": calm(play(k["rocket_axe_kick"], st, "pair", take("swing_up"), .3, .3, change=axe, base=hand["rocket_axe_kick"], late=.03, coming=(.24, .5), roam=.1)),
        "power_gauntlet": calm(play(k["power_gauntlet"], st, "pair", take("rising"), .34, .4, change=rising, base=hand["power_gauntlet"], legs=True, hold=.1)),
        "piston_punch": calm(play(k["piston_punch"], st, "pair", take("lunge"), .4, .3, change=piston, base=hand["piston_punch"], legs=True, hold=.1)),
        "magnet_grab": calm(play(k["magnet_grab"], st, "pair", take("reach"), .3, .4, change=grab, base=hand["magnet_grab"], legs=True, hold=.1)),
        "magnet_slam": calm(play(k["magnet_slam"], st, "free", grown(take("chop"), 1.4), .4, .25, change=slam, base=hand["magnet_slam"], legs=True, late=.01)),
        "energy_shield": calm(Clip(None, whole, func=energy_shield)),
        "shield_burst": calm(play(k["shield_burst"], st, "free", take("throw"), .2, .5, change=burst, base=hand["shield_burst"], legs=True, hold=.1)),
    }

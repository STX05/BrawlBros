"""Belal, from recordings: pairs that kick or leap, grabs and what follows them. See clips_mocap.py."""
import numpy as np

from clips_mocap import ARMS, Take, alive, attack, by_hand, chain, guarded, moved, play, taken, tilt, window
from recorded.belal_basics import settled

# name: (file, first frame, frame of the strike or None, last frame, what sets the direction), see mocap.py
TAKES = {
    "belal_legs_right": ("144_06", 1105, 1166, 1240, "RFoot"),         # a snap out of the hip, the guard stays
    "belal_legs_left": ("144_09", 1105, 1172, 1240, "LFoot"),
    "belal_legs_push": ("86_01", 3275, 3350, 3440, "RFoot"),           # level, from a high knee
    "belal_legs_jump": ("75_16", 185, 250, 325, "RFoot"),              # a jumping kick
    "belal_legs_bat": ("124_07", 280, 346, 425, "RHand"),              # the swing of a bat
    "belal_legs_shove": ("120_03", 300, 374, 470, "hips"),             # leans back and throws himself forward: mirrored
    "belal_legs_lunge": ("144_17", 150, 232, 330, "hips"),             # mirrored: the left foot steps far in
}
HELD = ("wd", "lwd", "wu", "lwu", "lc", "rc", "lpalm", "rpalm")


def clips(k, st, speed, run, old):
    """k: timings of the moves; st: his stance; speed, run: metres a second; old: the hand-made clips."""
    hand = {name: by_hand(old[name]) for name in ("reboot_kick", "cable_trip", "clinch_shock", "clinch_discharge")}

    def low(leg, by):
        """A little lower, and the leg gets quite straight."""
        def change(m, since):
            w, limb = window(since, -.07, -.01, .04, .1), leg + "L"
            stands = "RF" if leg == "L" else "LF"
            m = {**m, limb: np.asarray(m[limb]) * (1 + w * max(.98 / np.linalg.norm(m[limb]) - 1, 0)), stands: np.asarray(m[stands]) * [1, 0, 1]}
            return moved(guarded(tilt(m, leg, by), st, .6, .6), (.08, 0))
        return change

    def in_turn(m, r, b, hits):
        """One foot has to be down before the other one leaves the floor."""
        return {**m, "Lb": max(m["Lb"] - m["Rb"], 0), "Rb": max(m["Rb"] - m["Lb"], 0)}

    def push(m, since):
        """The hips go after the foot: this one moves people."""
        w = window(since, -.1, .02, .14, .4)
        return guarded({**m, "hip": np.asarray(m["hip"]) + [.1 * w, 0, 0], "pitch": m["pitch"] - 18 * w, "bend": m["bend"] - 6 * w}, st, .4, .2)

    def from_above(m, since, b):
        """The jump is in the move data and the legs are made by hand; arms and trunk are those of a jumping kick."""
        return {**m, "yaw": m["yaw"] * .5 + b["yaw"] * .5}

    def whip(m, since, b):
        """The body swings a bat. Arms and cable are made by hand, down to the ankles."""
        return taken(taken(m, b, 1, *HELD, *ARMS, "bend", "pitch", "side", "roll"), b, .5, "yaw", "tw")

    def grip(m, since, b):
        """The hands hold where the hand-made clip has them, the body steps in after them."""
        return {**taken(m, b, 1, *HELD, *ARMS), "hip": np.array([m["hip"][0], b["hip"][1], m["hip"][2]])}

    def shove(m, since, b):
        """The recorded sorcerer lies flat over his knee; this is a push from the hips."""
        return {**taken(m, b, 1, *HELD, *ARMS), "pitch": m["pitch"] * .3, "bend": m["bend"] * .5, "yaw": m["yaw"] * .5 + b["yaw"] * .5}

    lunge = Take("belal_legs_lunge", True)
    # Two hits, each with the time that a leg needs.
    shuffle = {**k["shuffle_kicks"], "hits": 1.3}
    return {
        "shuffle_kicks": chain(shuffle, st, "pair", [(Take("belal_legs_right"), low("R", 5), .02), (Take("belal_legs_left"), low("L", 3), .02)], rate=2.2, mix=.05, hold=.02, change=in_turn),
        "disconnect": settled(attack("belal_legs_push", k["disconnect"], st, "pair", .4, .55, change=push, plant="L", hold=.12, late=.02, back=.1)),
        "reboot_kick": play(k["reboot_kick"], st, "pair", Take("belal_legs_jump"), .25, .3, change=from_above, base=lambda t: taken(hand["reboot_kick"](t), st, .6, *ARMS), legs=True, hold=.12, going=(-.12, -.04), coming=(.14, .24)),
        "cable_trip": settled(play(k["cable_trip"], st, "pair", Take("belal_legs_bat"), .36, .4, change=whip, base=hand["cable_trip"], legs=True, late=.02, at=.08)),
        "clinch_shock": play(k["clinch_shock"], st, "pair", lunge, .4, .5, change=grip, base=hand["clinch_shock"], plant="R"),
        "clinch_discharge": play(k["clinch_discharge"], st, "free", Take("belal_legs_shove", True), .3, .2, change=shove, base=alive(hand["clinch_discharge"], .8, until=old["clinch_discharge"].length), legs=True, going=(-.16, -.05)),
    }

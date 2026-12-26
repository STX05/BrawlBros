"""Rabaa, from recordings: pairs that kick or leap, grabs and what follows them. See clips_mocap.py."""
import numpy as np
from scipy.interpolate import PchipInterpolator

from clip_tools import Clip
from clips_mocap import LEGS, Take, by_hand, chain, guarded, lerp, play, smooth, taken, tilt, window
from pose import DEFAULT

# name: (file, first frame, frame of the strike or None, last frame, what sets the direction), see mocap.py
TAKES = {
    "rabaa_legs_low": ("144_05", 290, 360, 430, "RFoot"),
    "rabaa_legs_side": ("135_11", 285, 346, 400, "RFoot"),
    "rabaa_legs_high": ("144_06", 855, 918, 985, "RFoot"),
    "rabaa_legs_push": ("144_06", 1110, 1172, 1235, "RFoot"),
    "rabaa_legs_whirl": ("88_06", 22, 74, 200, "RFoot"),         # both legs fly round in the air, the right one first
    "rabaa_legs_ride": ("144_17", 190, 256, 335, "hips"),
    "rabaa_legs_throw": ("120_03", 680, 766, 865, "hips"),      # someone who plays a sorcerer throws both hands forward
    "rabaa_legs_open": ("120_04", 2375, 2440, 2475, "hips"),    # a conductor: arms crossed, then flung open
    "rabaa_legs_raise": ("120_04", 3950, 4070, 4300, "hips"),   # arms spread, up over the head, and pressed down
}
OPEN = dict(lc=.08, rc=.08, lpalm=0, rpalm=0)


def arms_of(m, take, t, share=1.0):
    """The arms of another recording, turned with this chest."""
    a = take.at(t)
    turn = np.radians(m["yaw"] + m["tw"] - a["yaw"] - a["tw"])
    c, s = np.cos(turn), np.sin(turn)
    around = lambda v: np.array([v[0] * c - v[2] * s, v[1], v[0] * s + v[2] * c])
    return taken(m, {key: around(a[key]) for key in ("LA", "RA", "LP", "RP")}, share, "LA", "RA", "LP", "RP")


def clips(k, st, speed, run, old):
    """k: timings of the moves; st: his stance; speed, run: metres a second; old: the hand-made clips."""
    raised, flung = Take("rabaa_legs_raise"), Take("rabaa_legs_open")
    drop_by_hand = by_hand(old["levitate_drop"])

    def kick(lower):
        return lambda m, since: tilt(m, "R", lower)

    def dancing(m, r, b, hits):
        """The arms open and rise with the kicks, like those of a dancer."""
        t = np.interp(r, [0, hits[0], hits[2], hits[2] + .3], [.15, .3, .85, 1.0])
        return {**arms_of(m, raised, t), **OPEN}

    def repelled(m, since, b):
        """The foot pushes, and the arms fly open with the ring."""
        w = window(since, -.12, .03, .14, .4)
        m = {**m, "pitch": m["pitch"] - 8 * w, "hip": np.asarray(m["hip"]) + [.08 * w, 0, 0]}
        m = tilt(guarded(m, st, .8, .8), "R", -7 * w)
        return {**arms_of(m, flung, flung.strike + .08 + np.clip(since, 0, .15), smooth((since + .16) / .14)), **OPEN}

    def aloft(m, since, b):
        """The jump itself is in the move data: here the body stays at its height."""
        up = max(float(m["hip"][1]) - .06, 0)
        if m["roll"] > 340:                                     # the somersault is over: the same as none
            m = {**m, "roll": m["roll"] - 360}
        m = {**m, **{key: np.asarray(m[key]) - [0, up, 0] for key in ("hip", "LF", "RF")}, **OPEN}
        return taken(m, DEFAULT, window(since, .22, .34, .6, .7), "LA", "RA", "LP", "RP")      # and hang while he turns to the front

    def riding(m, since, b):
        """The hand leads, the body lies in the air behind it."""
        w = window(since, -.1, 0, .24, .4)
        m = taken(m, b, .7 + .3 * w, "pitch", "yaw", "tw")
        m = taken(m, dict(RA=(.99, .1, -.04)), w, "RA")
        return {**m, **OPEN, "rpalm": .8 * w}

    def reaching(m, since, b):
        """He stays upright: the actor threw himself flat after his hands."""
        w = window(since, -.06, .02, .14, .3)
        m = {**m, **{arm: np.asarray(m[arm]) * (1 + w * (.99 / np.linalg.norm(m[arm]) - 1)) + [0, .1 * w, 0] for arm in ("LA", "RA")}}
        return {**m, "bend": m["bend"] * .5, "pitch": m["pitch"] * .5, **OPEN, "lpalm": .6, "rpalm": .6}

    whirl = Take("rabaa_legs_whirl")
    for turning in ("yaw", "roll"):                             # numbers that run on instead of starting again after half a turn
        whirl.rows[turning] = np.unwrap(whirl.rows[turning], period=360)

    ride = by_hand(old["dragon_ride"])
    length = old["dragon_ride"].length
    lasting = PchipInterpolator([0, .16, .36, .46, length], [0, .16, .21, .36, length])      # he flies as long as he can hit

    slam = play(k["levitate_slam"], st, "pair", Take("rabaa_legs_throw", True), .4, .3, change=reaching)
    grabbed = slam.func(2 / k["levitate_slam"]["fps"])

    drop = k["levitate_drop"]
    fps, whole = drop["fps"], drop["n"] / drop["fps"]
    clock = PchipInterpolator(np.array([0, 2.2, 4.4, 5.7, 7.1, 8.4, 10]) / fps, [.4, .72, 1.0, 1.35, 2.65, 2.75, 2.85])

    def lifted(t):
        """The hands lead the opponent, who hangs in the air, up and down again (see `carry` in rabaa.tres)."""
        b = drop_by_hand(t)
        m = {**DEFAULT, **raised.at(float(clock(t)))}
        m = {**taken(m, b, 1, *LEGS), "hip": np.asarray(b["hip"], float), **OPEN}
        m = lerp(grabbed, m, smooth(t * fps / 2))
        return lerp(m, st, smooth((t * fps - 7.9) / 2.1))

    return {
        "dancing_sparks": chain(k["dancing_sparks"], st, "pair", [(Take("rabaa_legs_low"), kick(38), 0), (Take("rabaa_legs_side"), kick(8), 0), (Take("rabaa_legs_high"), kick(4), 0)], rate=3, mix=.03, before=.16, after=.16, change=dancing),
        "repel": play(k["repel"], st, "pair", Take("rabaa_legs_push"), .4, .4, change=repelled, plant="L", hold=.1),
        "dragon_tail": play(k["dragon_tail"], st, "pair", whirl, .32, .85, change=aloft, spin=-1, roam=.1, late=.05, hold=.1, going=(-.24, -.12), coming=(.34, .5)),
        "dragon_ride": play(k["dragon_ride"], st, "pair", Take("rabaa_legs_ride"), .45, .4, change=riding, base=lambda t: ride(float(lasting(t))), legs=True, hold=.2),
        "levitate_slam": slam,
        "levitate_drop": Clip(None, whole, func=lifted, real=True),
    }

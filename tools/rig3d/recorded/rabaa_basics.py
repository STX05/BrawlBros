"""Rabaa, from recordings: stance, gaits, single keys and direction moves. See clips_mocap.py."""
import numpy as np

from clip_tools import Clip, P
from clips_mocap import ANGLES, LEGS, Take, alive, by_hand, gait, guarded, lerp, moved, play, ring, smooth, stepping, taken, tilt, turned, waits, window
from pose import DEFAULT

# name: (file, first frame, frame of the strike or None, last frame, what sets the direction), see mocap.py
TAKES = {
    "rabaa_basics_breath": ("12_04", 1000, None, 2300, "hips"),     # tai chi: both hands float up and sink again
    "rabaa_basics_sway": ("12_04", 3400, None, 3990, "hips"),       # and the weight goes slowly from foot to foot
    "rabaa_basics_walk": ("07_05", 1, None, 400, "hips"),            # slow and calm
    "rabaa_basics_run": ("16_35", 1, None, 162, "hips"),
    "rabaa_basics_back": ("111_01", 1, None, 400, "hips"),
    "rabaa_basics_palm": ("12_04", 10620, 10975, 11150, "RHand"),
    "rabaa_basics_swipe": ("12_04", 5330, 5560, 5760, "LHand"),
    "rabaa_basics_lance": ("120_04", 3020, 3131, 3200, "RHand"),    # a conductor stabs with his baton
    "rabaa_basics_lunge": ("135_09", 470, 540, 640, "LHand"),
    "rabaa_basics_burst": ("120_04", 2370, 2440, 2520, "hips"),
    "rabaa_basics_cast": ("120_03", 640, 748, 800, "RHand"),        # leans far back and throws a spell
    "rabaa_basics_snap": ("144_05", 300, 359, 450, "RFoot"),
    "rabaa_basics_side": ("135_11", 1500, 1575, 1650, "LFoot"),
    "rabaa_basics_round": ("135_07", 360, 441, 520, "LFoot"),
    "rabaa_basics_flying": ("75_16", 170, 244, 330, "RFoot"),
    "rabaa_basics_sky": ("120_04", 5760, None, 5930, "hips"),       # one arm shoots up out of a crouch
    "rabaa_basics_arms": ("05_12", 1070, None, 1354, "hips"),       # a dancer opens both arms
}
HELD = ("wd", "lwd", "wu", "lwu", "lc", "rc", "lpalm", "rpalm")


def open_hands(clip, st):
    """The recorded people, and the springs of a hit, close their fists: his hands stay open."""
    inner = clip.func
    clip.func = lambda t: taken(inner(t), st, 1, *HELD)
    return clip


def floating(st, breath, sway, length=4.6):
    """How he waits: the hands rise and sink with the breath, the body sways a little."""
    breath, sway = Take(breath), Take(sway)
    rows = ring({k: v - np.linspace(0, 1, len(v)).reshape(-1, *[1] * (v.ndim - 1)) * (v[-1] - v[0]) for k, v in breath.rows.items()}, breath.length - .8, .8)
    share = dict(LA=.2, RA=.2, bend=.9, pitch=.8, look=.3)
    off = {k: (rows[k] - rows[k].mean(0)) * by for k, by in share.items()}
    n = len(off["bend"])

    def pose(t):
        def at(late):                                          # the right hand follows the left one
            x = ((t / length - late) % 1) * n
            i = int(x) % n
            return lambda k: off[k][i] * (1 - x % 1) + off[k][(i + 1) % n] * (x % 1)
        first, second = at(0), at(.11)
        return P(st, LA=np.asarray(st["LA"], float) + first("LA"), RA=np.asarray(st["RA"], float) + second("RA") * [1, 1, .6], bend=st["bend"] + first("bend"), pitch=st["pitch"] + first("pitch"),
                 look=np.asarray(st["look"], float) + first("look"))
    return Clip(None, length, True, func=alive(pose, 1.3, length, take=sway), real=True)


def clips(k, st, speed, run, old):
    """k: timings of the moves; st: his stance; speed, run: metres a second; old: the hand-made clips."""
    hand = {name: by_hand(clip) for name, clip in old.items() if name in k or name == "victory"}

    def open_handed(m, b):
        return taken(m, b, 1, *HELD)

    def long(m, limb, since, whole=.98, start=-.05, end=.2):
        """The arm that strikes gets quite straight."""
        w = window(since, start, 0, end * .5, end)
        return {**m, limb: np.asarray(m[limb]) * (1 + w * max(whole / np.linalg.norm(m[limb]) - 1, 0))}

    def palm(m, since, b):
        w = window(since, -.08, 0, .1, .2)
        m = {**taken(m, b, .8 * w, "yaw", "tw"), "RA": np.asarray(m["RA"]) - [0, .1, 0]}
        return long(guarded(open_handed(m, b), b, .5, 0), "RA", since, 1.0)

    def swipe(m, since, b):
        """In tai chi the hand sweeps past at the hip: here it goes to the face and on to the side."""
        m = taken(m, b, .8 * window(since, -.08, 0, .1, .2), "yaw", "tw")
        return long(guarded(open_handed(m, b), b, .6, .4), "LA", since, 1.0)

    def lance(m, since, b):
        m = {**m, "RA": np.asarray(m["RA"]) + [0, .07, 0]}
        return long(guarded(open_handed(m, b), b, .3, 0), "RA", since, end=.3)

    def reach(m, since, b):
        """The shoulder goes after the hand."""
        far = window(since, -.1, 0, .2, .35)
        m = {**m, "yaw": m["yaw"] * (1 - .7 * far) + b["yaw"] * .7 * far}
        return long(guarded(open_handed(m, b), b, 0, .3), "LA", since, 1.0, end=.4)

    def burst(m, since, b):
        """Both palms open to the front as well, where the opponent is."""
        return guarded(open_handed(m, b), b, .45, .45)

    def cast(m, since, b):
        """The actor throws himself flat after his hands. This one stays upright, and only the right hand shoots."""
        m = {**m, "bend": m["bend"] * .3, "pitch": m["pitch"] * .35, "RA": np.asarray(m["RA"]) + [0, .26 * window(since, -.06, 0, .2, .4), 0]}
        return long(guarded(open_handed(m, b), b, .7, 0), "RA", since, end=.3)

    def kick(lower, left, right):
        def change(m, since, b):
            return guarded(tilt(open_handed(m, b), "R", lower), st, left, right)
        return change

    def dancing(m, since, b):
        """The arms make one long line with the leg."""
        w = window(since, -.16, 0, .14, .42)
        m = kick(10, .2, .2)(m, since, b)
        m = taken(m, dict(LA=(-.62, .3, -.5), RA=(.62, .34, .3), LP=(-.3, -1, -.2), RP=(0, -1, .4)), w, "LA", "RA", "LP", "RP")
        return {**m, "LA": np.asarray(m["LA"]) - [0, 0, 2.4 * w * (1 - w)]}      # it comes back around the shoulder, not through it

    def flying(m, since, b):
        """The right arm stays behind until he jumps, and the hips follow the foot."""
        m = moved(m, (.08 * window(since, -.12, .02, .2, .4), 0))
        return taken(open_handed(m, b), b, 1 - smooth((since + .18) / .12), "RA", "RP")

    # One arm shoots up to the sky, then both open like those of a dancer who thanks the crowd.
    sky, arms, proud, whole = Take("rabaa_basics_sky"), Take("rabaa_basics_arms"), hand["victory"], old["victory"].length
    resting = alive(lambda t: proud(whole), take=Take("rabaa_basics_sway"), length=4.6)

    def shows(take, at, since):
        m, there = {**DEFAULT, **take.at(at + since)}, take.at(at)
        for key in ANGLES:
            m[key] -= 360 * np.round(there[key] / 360)
        return turned({**moved(m, -there["hip"][[0, 2]]), "look": np.asarray(m["look"]) * .5, "lc": .1, "rc": .1}, 45)

    def victory(t):
        end = proud(whole)
        m = lerp(shows(sky, .1, min(t, 1.2)), shows(arms, 1.1, max(t - 1.3, 0) * .9), smooth((t - 1.3) / .5))
        m = {**taken(m, end, 1, *LEGS), "hip": np.asarray(end["hip"], float) + [0, min(float(m["hip"][1]), 0), 0]}
        return lerp(lerp(st, m, smooth(t / .3)), resting(t), smooth((t - 2.5) / .8))

    calm = Take("rabaa_basics_sway")                           # twice as fast, for loops of two seconds
    calm.rows, calm.length = {key: v[::2] for key, v in calm.rows.items()}, calm.length / 2
    on_hand = lambda name, *a, **o: play(k[name], st, *a, base=hand[name], **o)
    return {
        **{name: open_hands(clip, clip.func(0) if name.startswith(("block", "crouch")) else st) for name, clip in waits(st, old, calm).items()},
        "idle": floating(st, "rabaa_basics_breath", "rabaa_basics_sway"),
        "walk": open_hands(gait(st, Take("rabaa_basics_walk"), speed, .075, arms=.45, turn=.6), st),
        "walk_back": open_hands(gait(st, Take("rabaa_basics_back"), -speed * .8, .04, arms=.4, turn=.5, lean=-7), st),
        "run": open_hands(gait(st, Take("rabaa_basics_run", True), run, .04, arms=.7, lean=6), st),
        "spark_palm": on_hand("spark_palm", "light", Take("rabaa_basics_palm"), 1.6, 1.2, change=palm, legs=True),
        "rune_swipe": on_hand("rune_swipe", "light", Take("rabaa_basics_swipe"), 1.2, 1.4, change=swipe, legs=True),
        "arcane_lance": on_hand("arcane_lance", "heavy", Take("rabaa_basics_lance"), .5, .5, change=lance, legs=True),
        "rune_jab": on_hand("rune_jab", "heavy", Take("rabaa_basics_lunge"), .4, .5, change=reach, legs=True),
        "warding_pulse": on_hand("warding_pulse", "heavy", Take("rabaa_basics_burst"), .5, .4, change=burst, legs=True, at=.11),
        "parting_spark": on_hand("parting_spark", "heavy_shot", Take("rabaa_basics_cast"), .5, .4, change=cast, legs=True),
        "snap_kick": on_hand("snap_kick", "light", Take("rabaa_basics_snap"), .3, .36, change=kick(14, .5, .5), plant="L"),
        "side_kick": on_hand("side_kick", "light", Take("rabaa_basics_side", True), .3, .4, change=kick(5, .4, .4), plant="L"),
        "roundhouse": on_hand("roundhouse", "heavy", Take("rabaa_basics_round", True), .42, .6, change=dancing, plant="L"),
        "comet_kick": on_hand("comet_kick", "heavy", Take("rabaa_basics_flying"), .4, .5, change=flying, hold=.17),
        "victory": Clip(None, old["victory"].length, func=stepping(victory, whole, lambda t: t), real=True),
    }

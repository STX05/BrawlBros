"""Abu Meshal, from recordings: how he stands and walks, single punches and kicks, and the moves with a direction. See clips_mocap.py."""
import numpy as np
from scipy.interpolate import PchipInterpolator

from clip_tools import Clip, P
from clips_mocap import ANGLES, FIST, LEGS, Take, attack, by_hand, chain, gait, guard, guarded, lerp, moved, play, shown, smooth, taken, tilt, waits, walk, window
from clips_crew import CARRY
from pose import DEFAULT

# name: (file, first frame, frame of the strike or None, last frame, what sets the direction), see mocap.py
TAKES = {
    "abumeshal_basics_ready": ("77_03", 480, None, 900, "hips"),       # stands firm and waits, hardly moves
    "abumeshal_basics_walk": ("07_04", 20, None, 440, "hips"),         # upright and sure, the shoulders swing
    "abumeshal_basics_back": ("76_11", 150, None, 400, "hips"),        # large steps backwards
    "abumeshal_basics_run": ("16_35", 1, None, 162, "hips"),           # mirrored: two whole steps are only in it that way round
    "abumeshal_basics_cut": ("111_33", 745, 809, 850, "RHand"),        # thrown over the front foot with the whole body
    "abumeshal_basics_uncoil": ("135_02", 690, 740, 790, "hips"),      # karate: the arm goes out to the right, the hips before it
    "abumeshal_basics_back_cut": ("02_08", 900, 965, 1020, "hips"),    # a sword, from the left back to the right
    "abumeshal_basics_down": ("02_07", 330, 420, 500, "hips"),         # from over the head down to the knees
    "abumeshal_basics_thrust": ("135_09", 225, 303, 390, "RHand"),    # karate: a whole step behind the fist
    "abumeshal_basics_front": ("144_06", 1090, 1165, 1250, "RFoot"),
    "abumeshal_basics_side": ("135_11", 1230, 1304, 1400, "LFoot"),    # mirrored
    "abumeshal_basics_round": ("135_07", 350, 440, 540, "LFoot"),      # mirrored
    "abumeshal_basics_raise": ("14_24", 1333, 1428, 1620, "hips"),     # the right arm goes up as high as it can
}

HELD = ("wd", "wu", "lwd", "lwu", "lc", "rc", "lpalm", "rpalm", "g2", "g2w")


def calm(clip):
    """Arms that are partly those of the hand-made clip get their elbows settled like these."""
    clip.real = False
    return clip


TRUNK = ("yaw", "pitch", "roll", "bend", "tw", "side")


def grown(take, by):
    """The same movements of the trunk, that much larger."""
    for part in TRUNK:
        middle = take.rows[part].mean()
        take.rows[part] = middle + (take.rows[part] - middle) * by
    return take


def bladed(clip, info, kind, *keys):
    """The body of a clip with a sword arm of its own. keys: (seconds after the strike begins to count,
    hand from the shoulder, blade); before and after them it is that of the clip."""
    seen, lands, ends = shown(info, kind)
    body, whole = clip.func, info["n"] / info["fps"]
    first, last = body(0), body(whole)
    times = [0, *(lands + at for at, _, _ in keys), ends]
    hand = PchipInterpolator(times, np.array([first["RA"], *(at for _, at, _ in keys), last["RA"]], float))
    blade = PchipInterpolator(times, np.array([first["wd"], *(way for _, _, way in keys), last["wd"]], float))
    return calm(Clip(None, whole, func=lambda t: P(body(t), RA=hand(seen(t)), wd=blade(seen(t)))))


def clips(k, st, speed, run, old):
    """k: timings of the moves; st: his stance; speed, run: metres a second; old: the hand-made clips."""
    hand = {name: by_hand(clip) for name, clip in old.items() if name in k or name == "victory"}
    take = lambda name, mirror=False: Take("abumeshal_basics_" + name, mirror)

    def over_the_foot(m, since, b):
        """All of his weight goes onto the front foot. He walked on after it: here the rear foot is only dragged along."""
        w = window(since, -.12, .02, .1, .3)
        m = {**taken(m, b, 1, *HELD, "RY", "RK"), "Rb": 0, "RF": np.asarray(st["RF"]) + [.12 * w, 0, 0], "RH": st["RH"] + 34 * w}
        return {**m, "hip": np.asarray(m["hip"]) - [.04, .09, 0], "bend": m["bend"] + 26 * w}

    def uncoiled(m, since, b):
        """Down on the left side, and up out of the knees."""
        rises = smooth((since + .1) / .14)
        return {**taken(m, b, 1, *HELD), "hip": np.asarray(b["hip"], float) + [.02, -.1 * (1 - rises), 0]}

    def thrust(m, since, b):
        """The rear foot steps through behind the point, and back again."""
        w = window(since, -.14, 0, .14, .32)
        m = moved(taken(m, b, 1, *HELD), (-.12, 0))
        return {**m, "hip": np.asarray(m["hip"]) + [.03 * w, -.07 * w, 0], "pitch": m["pitch"] + 9 * w}

    # Down across them from the right, and up again the same way back.
    cross = k["cross_cut"]
    seen, lands, ends = shown(cross, "heavy")
    keys = [0, lands * .62, lands + .02, lands + .075, lands + .143, lands + .21, lands + .3, ends]
    way = lambda *points: PchipInterpolator(keys, np.array(points, float))
    sword = dict(RA=way(st["RA"], (.05, .6, .3), (.86, .1, -.1), (.5, -.42, -.58), (.84, .05, -.05), (.5, .55, .5), (.4, .3, .4), st["RA"]),
                 wd=way(st["wd"], (-.3, .9, .3), (.9, .2, -.4), (.35, -.4, -.85), (.95, .1, .1), (.2, .85, .5), (.4, .85, .3), st["wd"]))

    def crossed(m, r, b, hits):
        return {**taken(m, b, 1, *LEGS, *HELD, "LA", "LP"), "hip": np.asarray(b["hip"], float)}

    def cross_cut():
        made = chain(cross, st, "heavy", [(take("down"), None, .05), (take("back_cut"), None, .02)], rate=1.8, base=hand["cross_cut"], change=crossed)
        body = made.func
        return Clip(None, made.length, func=lambda t: P(body(t), **{part: path(seen(t)) for part, path in sword.items()}))

    def knee(m, since, b):
        """The jump itself is in the move data. The knee is the weapon: the leg that would kick on stays folded."""
        up = max(float(m["hip"][1]) - .06, 0)
        m = {**m, **{part: np.asarray(m[part]) - [0, up, 0] for part in ("hip", "LF", "RF")}}
        w = window(since, -.08, 0, .2, .36)
        m = taken({**m, "Rb": max(m["Rb"], w), "RH": 25}, {**b, "RL": (.42, -.12, .05), "RK": (1, .7, .05)}, w, "RL", "RK", "Lb", "LL", "LK")
        m["hip"] = np.array([m["hip"][0], max(m["hip"][1], b["hip"][1]), m["hip"][2]])
        return taken(m, b, 1, "RA", "RP", *HELD)

    def kick(name, lower, back, mirror=False, **more):
        """The sword stays behind him, out of the way of the leg."""
        base = hand[name]
        real = shown(k[name], more["kind"])[0]
        times = np.linspace(0, k[name]["n"] / k[name]["fps"], 121)
        seen = [real(t) for t in times]
        hit = shown(k[name], more["kind"])[1] + .035

        def change(m, since):
            b = base(float(np.interp(since + hit, seen, times)))
            return taken(guarded(tilt(m, "R", lower), st, .5, 0), b, 1, "RA", "RP", *HELD)
        return calm(attack(take(more.pop("take"), mirror), k[name], st, more.pop("kind"), plant="L", late=.035, settle=.8, back=back, change=change, **more))

    def gone(clip, sword, down=0.0):
        """The same gait with the sword where it belongs, and so much closer to the floor."""
        def pose(t):
            p = sword(clip.func(t))
            low = {foot: np.maximum(np.asarray(p[foot]) - [0, down, 0], [-9, 0, -9]) for foot in ("LF", "RF")}
            return P(p, hip=np.asarray(p["hip"]) - [0, down, 0], **low)
        return Clip(None, clip.length, True, func=pose, real=True)

    def ready(p):
        return P(p, wd=st["wd"])

    def carried(p):
        return P(p, RA=np.asarray(CARRY["abumeshal"]["RA"]) + [0, .25 * p["hip"][1], 0], wd=CARRY["abumeshal"]["wd"], RP=st["RP"], LA=np.asarray(p["LA"]) * [1, .9, 1])

    # The sword goes up at once and stays there; then it comes to rest on his shoulder.
    raised, rest, whole = take("raise"), hand["victory"], old["victory"].length
    turns = {part: 360 * np.round(float(raised.at(raised.strike)[part]) / 360) for part in ANGLES}

    def victory(t):
        b = rest(t)
        m = {**DEFAULT, **FIST, **raised.at(raised.strike + np.interp(t, (0, .6, 2.6), (-.7, .05, 1.0)))}
        m = {**taken({**m, **{part: m[part] - turns[part] for part in ANGLES}}, b, 1, *LEGS), "hip": np.asarray(b["hip"], float)}
        up = smooth((t - .2) / .4)
        m["RA"] = np.asarray(m["RA"]) * (1 - up) + np.array([.16, .96, .16]) * up
        m = {**m, "RP": np.array([-.2, -.4, 1]), "wd": np.asarray(st["wd"]) * (1 - up) + np.array([.18, .98, .05]) * up, "look": (0, 14 * up), "bend": m["bend"] - 6 * up,
             "LA": np.asarray(rest(whole)["LA"], float), "LP": rest(whole)["LP"], "yaw": m["yaw"] * .4 + b["yaw"] * .6}
        return lerp(lerp(st, m, smooth(t / .3)), rest(t), smooth((t - 2.3) / .8))

    still = take("ready")
    return {
        **waits(st, old, still),
        "idle": guard(st, still, 1.4, hands=.6),
        "walk": gone(walk(st, speed, .5, "abumeshal_basics_walk"), ready, .02),
        "walk_back": gone(gait(st, take("back"), -speed * .8, .05, arms=.4, turn=.45), ready),
        "run": gone(gait(st, take("run", True), run, .05, lean=10), carried),
        "victory": calm(Clip(None, whole, func=victory)),
        "diamond_slash": bladed(play(k["diamond_slash"], st, "light", grown(take("cut"), 1.1), .42, .08, change=over_the_foot, base=hand["diamond_slash"], plant="L"), k["diamond_slash"], "light",
            (-.085, (-.12, .5, .48), (-.4, .82, .35)), (-.02, (.45, .55, .3), (.5, .85, .1)), (.015, (.92, .12, -.05), (.95, .1, -.3)), (.055, (.62, -.42, -.5), (.65, -.3, -.68)), (.1, (.3, -.55, -.62), (.15, -.3, -.92)), (.17, (.28, -.55, -.52), (.3, -.22, -.9))),
        "back_slash": bladed(play(k["back_slash"], st, "light", grown(take("uncoil"), 1.4), .3, .2, change=uncoiled, base=hand["back_slash"], legs=True), k["back_slash"], "light",
            (-.085, (.2, -.62, -.62), (-.2, -.35, -.9)), (-.02, (.7, -.3, -.35), (.75, -.1, -.6)), (.015, (.93, .1, .1), (.95, .25, .15)), (.055, (.6, .5, .6), (.5, .7, .6)), (.1, (.25, .68, .68), (-.2, .85, .55)), (.17, (.22, .6, .62), (-.1, .9, .45))),
        "diamond_lunge": bladed(play(k["diamond_lunge"], st, "heavy", take("thrust"), .45, .25, change=thrust, base=hand["diamond_lunge"], plant="L", hold=.1), k["diamond_lunge"], "heavy",
            (-.1, (-.35, -.1, .25), (1, .08, 0)), (-.05, (-.1, -.05, .2), (1, .06, 0)), (.015, (.98, .02, -.05), (1, .04, 0)), (.12, (.97, .02, -.05), (1, .04, 0)), (.24, (.6, -.2, .0), (.95, .25, .05))),
        "cross_cut": cross_cut(),
        "jet_knee": calm(play(k["jet_knee"], st, "heavy", Take("jump_knee"), .4, .5, change=knee, base=hand["jet_knee"], roam=.1, coming=(.2, .4))),
        "snap_kick": kick("snap_kick", 4, .1, take="front", kind="light", before=.3, after=.4),
        "side_kick": kick("side_kick", 2, .1, True, take="side", kind="light", before=.34, after=.42),
        "roundhouse": kick("roundhouse", 12, .15, True, take="round", kind="heavy", before=.42, after=.7),
    }

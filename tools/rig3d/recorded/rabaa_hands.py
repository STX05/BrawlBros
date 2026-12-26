"""Rabaa, from recordings: pairs that strike, shoot or cast with the hands, and the special. See clips_mocap.py."""
import numpy as np

from clip_tools import Clip
from clips_mocap import LEGS, Take, alive, by_hand, chain, guarded, lerp, moved, play, smooth, taken, turned, window
from pose import DEFAULT

# name: (file, first frame, frame of the strike or None, last frame, what sets the direction), see mocap.py
TAKES = {
    "rabaa_hands_clap": ("120_04", 3850, 3890, 3975, "hips"),       # a conductor: arms wide open, then together
    "rabaa_hands_throw": ("111_33", 700, 806, 900, "RHand"),
    "rabaa_hands_rise": ("120_04", 1340, 1440, 1530, "hips"),
    "rabaa_hands_sweep": ("120_04", 4985, 5072, 5170, "hips"),      # an arm swings from above the head down to the front
    "rabaa_hands_push": ("120_03", 600, 760, 940, "hips"),          # someone who plays a sorcerer throws both hands forward
    "rabaa_hands_palm": ("135_09", 230, 307, 400, "RHand"),         # karate: the other hand is pulled back to the hip
    "rabaa_hands_open": ("120_04", 2345, 2450, 2500, "hips"),
    "rabaa_hands_star": ("05_12", 1090, 1262, 1354, "hips"),        # a dancer reaches for the sky
    "rabaa_hands_storm": ("120_04", 5960, 6095, 6290, "hips"),
    "rabaa_hands_turn": ("05_02", 580, None, 740, "hips"),          # a dancer's pirouette
}
FINGERS = ("lc", "rc", "lpalm", "rpalm")


def clips(k, st, speed, run, old):
    """k: timings of the moves; st: his stance; speed, run: metres a second; old: the hand-made clips."""
    mine = ("binding_rune", "little_dragon", "rune_eruption", "serpent_rune", "gravity_well", "seal_breaker", "soul_swap", "falling_star", "meteor_storm", "blink")
    hand = {name: by_hand(old[name]) for name in mine}
    take = lambda name, mirror=False: Take("rabaa_hands_" + name, mirror)

    def open_hands(m, since, b):
        return taken(m, b, 1, *FINGERS)

    def shut(m, since, b):
        """The hands close around the opponent, not before his own face."""
        near = smooth((since + .1) / .1)
        return guarded(open_hands(m, since, b), b, .8 * near, .8 * near)

    def flick(up, out):
        """One little dragon leaves the hand: up and out say where it is sent."""
        def own(m, since):
            w = window(since, -.06, 0, .05, .14)
            return {**taken(m, dict(RA=(.94, up, out)), .85 * w, "RA"), "bend": m["bend"] * .5, "pitch": m["pitch"] * .4}
        return own

    def trunk_only(m, r, b, hits):
        m = guarded(m, b, .5, 0)
        return {**taken(m, b, 1, *LEGS, *FINGERS), "hip": np.asarray(b["hip"], float)}

    def raised(m, since, b):
        return guarded(open_hands(m, since, b), b, .4, .4)

    def snake(m, since, b):
        """The arm swings on down to the floor and lets the snake go there."""
        low = smooth((since + .12) / .12)
        m = guarded(open_hands(m, since, b), b, .5, .9 * low)
        return {**m, "bend": m["bend"] * (1 - .6 * low) + b["bend"] * .6 * low, "pitch": m["pitch"] * .4, "side": m["side"] * .5}

    def pushed(m, since, b):
        """The hands turn around the ball and push it. The actor threw himself flat after them."""
        near = smooth((since + .16) / .12)
        m = guarded(open_hands(m, since, b), b, .8 - .4 * near, .8 - .4 * near)
        return {**m, "bend": m["bend"] * .35, "pitch": m["pitch"] * .4}

    def broken(m, since, b):
        """The whole body goes into the palm."""
        w = window(since, -.05, 0, .14, .3)
        m = taken(open_hands(m, since, b), b, .9 * w, "yaw", "tw", "pitch")
        return {**m, "RA": np.asarray(m["RA"]) * (1 + w * max(1 / np.linalg.norm(m["RA"]) - 1, 0))}

    def crossed(m, since, b):
        """The elbows hang until the arms fly open."""
        return taken(open_hands(m, since, b), b, 1 - smooth((since + .16) / .12), "LP", "RP")

    def pulled(m, since, b):
        """The left hand has the star and pulls it down."""
        return guarded(open_hands(m, since, b), b, smooth((since - .03) / .13), 0)

    def strained(m, since, b):
        """The sky is heavy: the raised arm shakes."""
        shake = .012 * window(since, 0, .15, .5, .6) * np.array([np.sin(since * 57), np.sin(since * 71 + 1), np.sin(since * 63 + 2)])
        return {**open_hands(m, since, b), "LA": np.asarray(m["LA"]) + shake}

    # He turns once around himself, as evenly as the time allows.
    whirl, whole = take("turn"), old["blink"].length
    way = np.unwrap(whirl.rows["yaw"], period=360)
    whirl.rows["yaw"] = way
    way = np.minimum.accumulate(way) - np.arange(len(way)) * 1e-3      # so that every angle has one moment

    def blink(t):
        share = smooth(t / whole)
        x = np.interp(share, (way[0] - way) / (way[0] - way[-1]), np.arange(len(way))) / 120
        m = {**DEFAULT, **whirl.at(x), "look": (0, 0)}
        m = turned(moved(m, -m["hip"][[0, 2]]), st["yaw"] - 360 * share - m["yaw"])
        b = turned(hand["blink"](t), -360 * share)
        return lerp(b, open_hands(m, 0, b), .7 * window(t, 0, .35 * whole, .6 * whole, whole))

    swaying = alive(hand["soul_swap"], until=old["soul_swap"].length)

    def around(t):
        """The right hand crosses in front of the shoulder, not through it."""
        b = swaying(t)
        return {**b, "RA": np.asarray(b["RA"]) + [.32 * window(t, 0, .06, .08, .2), 0, 0]}

    dragon = k["little_dragon"]
    return {
        "binding_rune": play(k["binding_rune"], st, "shot", take("clap"), .3, .5, change=shut, base=hand["binding_rune"], legs=True, late=0),
        "little_dragon": chain({**dragon, "hits": 2}, st, "shot", [(take("throw"), flick(.06, -.04), 0), (take("throw"), flick(.3, .12), 0), (take("throw"), flick(-.12, -.2), 0)], rate=2.2, before=.26, after=.1,
                               base=hand["little_dragon"], change=trunk_only),
        "rune_eruption": play(k["rune_eruption"], st, "shot", take("rise"), .62, .6, change=raised, base=hand["rune_eruption"], legs=True, late=0, going=(-.13, -.04)),
        "serpent_rune": play(k["serpent_rune"], st, "shot", take("sweep"), .55, .7, change=snake, base=hand["serpent_rune"], legs=True, late=0),
        "gravity_well": play(k["gravity_well"], st, "shot", take("push", True), .6, .5, change=pushed, base=hand["gravity_well"], legs=True, late=0),
        "seal_breaker": play(k["seal_breaker"], st, "pair", take("palm"), .5, .5, change=broken, base=hand["seal_breaker"], legs=True),
        "soul_swap": play(k["soul_swap"], st, "free", take("open"), .7, .3, change=crossed, base=around, legs=True, late=-.2, going=(-.36, -.14), coming=(.15, .4)),
        "falling_star": play(k["falling_star"], st, "shot", take("star"), .9, .7, change=pulled, base=hand["falling_star"], legs=True, late=0),
        "meteor_storm": play(k["meteor_storm"], st, "free", take("storm"), .6, 1.4, change=strained, base=hand["meteor_storm"], legs=True, late=0, coming=(.52, .73)),
        "blink": Clip(None, whole, func=blink, real=True),
    }

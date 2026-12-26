"""Abu Meshal, from recordings: pairs that strike, shoot or cast with the hands, and the special. See clips_mocap.py."""
import numpy as np

from clip_tools import Clip, P
from clips_mocap import Take, alive, by_hand, play, shown, smooth, spring, taken, window
from recorded.abumeshal_basics import bladed, grown

# name: (file, first frame, frame of the strike or None, last frame, what sets the direction), see mocap.py
TAKES = {
    "abumeshal_hands_bow": ("79_86", 292, 392, 560, "LHand"),          # the right hand takes the string and pulls it to the cheek
    "abumeshal_hands_flick": ("02_08", 770, 826, 920, "RHand"),        # a short cut out of the knees
    "abumeshal_hands_wide": ("124_07", 270, 345, 440, "RHand"),        # a bat, swung with a whole step
    "abumeshal_hands_round": ("135_02", 2890, 2925, 2990, "hips"),     # karate: low from the right to the left, the hips turn all the way; mirrored it is the way back
    "abumeshal_hands_send": ("113_24", 290, 358, 440, "RHand"),        # lets something fly out of the hand
    "abumeshal_hands_down": ("86_08", 1340, 1441, 1560, "hips"),       # goes down with both arms in front, and up again
}


HELD = ("wd", "wu", "lwd", "lwu", "lc", "rc", "lpalm", "rpalm", "g2", "g2w")


def calm(made):
    """Arms that are partly those of the hand-made clips get their elbows settled like these."""
    for clip in made.values():
        clip.real = False
    return made


def clips(k, st, speed, run, old):
    """k: timings of the moves; st: his stance; speed, run: metres a second; old: the hand-made clips."""
    hand = {name: by_hand(clip) for name, clip in old.items() if name in k}
    take = lambda name: Take("abumeshal_hands_" + name)

    def shot(name, kind, strong=1.0):
        """Both hands stay on bow and string as the hand-made clip has them; the recorded archer opens his
        chest and leans back into the draw. strong: how much the bow kicks and tips over when an arrow leaves."""
        info = k[name]
        real = shown(info, kind)[0]
        leaves = [real(s / info["fps"]) for s in info["spawn"]]
        times = np.linspace(0, real(info["n"] / info["fps"]), 121)
        kick = sum(spring(times, 1.0, 420, 26, delay=at) for at in leaves) * 32 * strong

        def change(m, since, b):
            now = float(np.interp(since + leaves[0], times, kick))
            lifts = window(since, -leaves[0], -leaves[0] * .7, -leaves[0] * .65, -leaves[0] * .2) * (len(leaves) == 1)      # a single arrow: the bow comes up from lower down
            drawn = window(since, -leaves[0] * .7, -.02, 0, .12)
            tips = window(since - leaves[-1] + leaves[0], .06, .2, .24, .5) * strong
            m = {**taken(m, b, 1, *HELD, "LA", "RA", "LP", "RP", "look"), "yaw": m["yaw"] + b["yaw"] - 46, "tw": (m["tw"] + b["tw"]) * .5}
            if len(leaves) > 1:                               # several arrows: the bow stays out there, only the right hand goes back and forth
                still = window(since, -leaves[0] * .8, -.07, leaves[-1] - leaves[0], leaves[-1] - leaves[0] + .03)
                m = taken(m, dict(g2=.8 - .55 * float(m["RA"][0]), g2w=1), still, "g2", "g2w")
            down = np.array([-.04, -.3, 0]) * lifts
            return {**m, "LA": np.asarray(m["LA"]) + [-.05 * now, .1 * now - .06 * tips, 0], "RA": np.asarray(m["RA"]) + down, "bend": m["bend"] - 5 * now + 8 * lifts,
                    "wd": np.asarray(m["wd"]) + [0, .1 * now - .4 * tips - .15 * lifts, 0], "hip": np.asarray(m["hip"]) + [-.05 * drawn + .03 * tips, -.03 * drawn, 0]}
        return play(info, st, kind, take("bow"), .75, .3, change=change, base=hand[name], legs=True, late=0, going=(-1, -leaves[0] * .75), coming=(.22, .5))

    def rap(m, since, b):
        """Off the shoulder and straight at them, and the arm gets long."""
        m = taken(taken(m, b, 1, *HELD), b, .8 + .2 * window(since, -.09, -.01, .1, .25), "RA", "RP")
        far = np.exp(-((since + .1) / .05) ** 2)
        m = {**m, "RA": np.asarray(m["RA"]) + np.array([-.28, .3, .1]) * far, "wd": np.asarray(m["wd"]) + np.array([-.3, .5, 0]) * far}
        return {**taken(m, b, .6, "LA", "LP"), "side": m["side"] * .4, "tw": m["tw"] - 4, "pitch": m["pitch"] + 6}

    def stepped(m, since, b):
        """The batter leans over sideways: a swordsman stays upright."""
        return {**taken(m, b, 1, *HELD), "side": m["side"] * .4, "bend": m["bend"] + 20 * window(since, -.15, 0, .1, .3), "hip": np.asarray(m["hip"]) - [0, .1, 0]}

    def unwound(m, since, b):
        return {**taken(m, b, 1, *HELD), "hip": np.asarray(b["hip"], float) + [0, -.05 + .1 * smooth((since + .1) / .2), 0]}

    def low_cut(m, since, b):
        """The same turn as low as he can, bent over the cutter."""
        w = window(since, -.2, -.05, .15, .35)
        return {**taken(m, b, 1, *HELD), "bend": m["bend"] + 24 * w, "pitch": m["pitch"] + 8 * w, "hip": np.asarray(b["hip"], float) + [.08 * w, -.05 * w, 0]}

    # The second cut comes back out of the turn of the first one.
    wide, apart = k["sweeping_edge"], 2 * .8 / k["sweeping_edge"]["fps"]
    second = play(wide, st, "pair", grown(Take("abumeshal_hands_round", True), 1.1), .2, .25, change=unwound, base=hand["sweeping_edge"], legs=True, late=.02 + apart, going=(-.13, -.06))
    first = play(wide, st, "pair", take("wide"), .55, .12, change=stepped, base=second.func, plant="R", late=.02, at=.03, coming=(.03, .1))

    def sent(m, since, b):
        m = taken(m, b, 1, *HELD)
        return {**taken(m, b, .8 * window(since, -.06, .0, .2, .4), "RA", "RP"), "bend": m["bend"] * .6}

    def put_down(m, since, b):
        return {**taken(m, b, 1, *HELD), "yaw": m["yaw"] + b["yaw"], "look": (0, -8 * window(since, -.2, 0, .1, .3))}

    # He heaves the cannon up out of the knees, and then it pushes him back for as long as it fires.
    beam, rising = k["hyper_beam"], take("down")
    fires, over, whole = beam["spawn"][0] / beam["fps"], beam["spawn"][0] / beam["fps"] + .62, beam["n"] / beam["fps"]
    times = np.linspace(0, whole, 121)
    recoil = spring(times, -9, 300, 18, delay=fires) + spring(times, 5, 200, 16, delay=over)
    upright = rising.at(rising.strike + .95)
    shaken = lambda by: alive(lambda t: hand["hyper_beam"](min(t / 3, fires + .02) if t / 3 < over else t / 3), by, length=3.0, take="guard_loose")

    def hyper_beam(t):
        firing = window(t, fires - .02, fires + .08, over - .05, over + .08)
        p = shaken((.3 + .5 * firing) * smooth(t / .1) * smooth((whole - t) / .1))(t * 3)
        low = rising.at(rising.strike + .36 + .59 * smooth(t / (fires * .8)))
        begins = smooth(t / .12)
        lean = {part: (low[part] - upright[part]) * .55 * begins for part in ("pitch", "bend", "hip")}
        ends = 1 - smooth((t - over) / (whole - over))
        kick, pushed = float(np.interp(t, times, recoil)) * ends, smooth((t - fires) / (over - fires)) * ends
        return P(p, pitch=p["pitch"] + lean["pitch"] + 9 * firing + 40 * kick, bend=p["bend"] + lean["bend"] + 5 * firing + 45 * kick, tw=p["tw"] - 40 * kick, look=(0, -2 - 4 * firing),
                 hip=np.asarray(p["hip"], float) + [lean["hip"][0] * .5 + .45 * kick - .06 * pushed, lean["hip"][1] - .04 * firing, 0], RA=np.asarray(p["RA"], float) + [.5 * kick, -.2 * kick, 0],
                 wd=np.asarray(p["wd"], float) + [0, -.5 * kick, 0], RH=p["RH"] + 10 * firing)

    return calm({
        "multishot": shot("multishot", "heavy_shot"),
        "arrow_volley": shot("arrow_volley", "shot", .25),
        "quick_draw": shot("quick_draw", "heavy_shot"),
        "stun_baton": play(k["stun_baton"], st, "pair", take("flick"), .4, .3, change=rap, base=hand["stun_baton"], legs=True),
        "sweeping_edge": bladed(first, wide, "pair",
            (-.12, (-.55, .15, .6), (-.85, .25, .4)), (-.03, (.35, .2, .85), (.3, .15, .95)), (.02, (.95, .02, .0), (.98, .05, -.15)), (.055, (.6, -.12, -.72), (.25, -.05, -.97)), (.085, (.45, -.2, -.8), (-.1, -.1, -1)),
            (.02 + apart - .025, (.72, -.05, -.55), (.65, .1, -.75)), (.02 + apart, (.94, .15, .08), (.95, .25, .2)), (.06 + apart, (.55, .4, .75), (.3, .5, .85)), (.13 + apart, (.0, .6, .8), (-.55, .75, .5))),
        "laser_sweep": bladed(play(k["laser_sweep"], st, "pair", grown(take("round"), 1.15), .28, .3, change=low_cut, base=hand["laser_sweep"], legs=True, late=.06), k["laser_sweep"], "pair",
            (-.09, (-.1, -.4, .85), (-.35, -.2, .92)), (-.01, (.45, -.5, .7), (.55, -.33, .76)), (.055, (.87, -.43, .03), (.93, -.34, .1)), (.12, (.55, -.45, -.65), (.45, -.33, -.83)), (.17, (.35, -.4, -.8), (.1, -.25, -.96))),
        "strike_drone": play(k["strike_drone"], st, "shot", take("send"), .45, .3, change=sent, base=hand["strike_drone"], legs=True, late=0, hold=.1),
        "sentry_turret": play(k["sentry_turret"], st, "shot", take("down"), .7, .6, change=put_down, base=hand["sentry_turret"], legs=True, late=.01, at=.1),
        "hyper_beam": Clip(None, whole, func=hyper_beam),
    })

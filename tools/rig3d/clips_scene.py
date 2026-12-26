"""Clips for the scenes of the ultimates (scripts/3d/ultimates). Times are seconds. Everyone has
the clips of a victim ("v_..."), which are upright: the scene itself turns bodies over."""
import numpy as np

from clip_tools import TAU, Clip, P, loop_clip

FISTS = dict(lc=1, rc=1)
OPEN = dict(lc=.1, rc=.1)
SQUAT = dict(LK=(1, 0, -.4), RK=(1, 0, .5))


def film(length, *keys, weapon="default"):
    """keys: (seconds, pose[, ease])."""
    return Clip([(k[0], k[1], k[2] if len(k) > 2 else "s") for k in keys], length, weapon=weapon)


def victim(st):
    base = P(st, yaw=0, pitch=0, roll=0, bend=0, tw=0, side=0, hip=(0, 0, 0), g2w=0, look=(0, 0), lpalm=0, rpalm=0, LY=-8, RY=8, LH=0, RH=0, **OPEN)
    free = P(base, bf=1, Lb=1, Rb=1, wd=(.3, .5, .8))
    s = lambda t, length, late=0.0: np.sin(TAU * (t / length - late))
    c = {}
    c["v_struggle"] = loop_clip(.6, lambda t: P(free, bend=10 + 6 * s(t, .6), LA=(.34, -.62 + .08 * s(t, .3), .12), RA=(.34, -.62 - .08 * s(t, .3), -.12), LP=(-.2, .1, -1), RP=(-.2, .1, 1),
        LL=(.2 + .28 * s(t, .6), -.8, -.12), RL=(.2 - .28 * s(t, .6), -.8, .12), LK=(1, .3, -.1), RK=(1, .3, .1), look=(14 * s(t, .6, .2), -4)))
    c["v_limp"] = loop_clip(1.6, lambda t: P(free, bend=-14 + 4 * s(t, 1.6), side=3 * s(t, 1.6, .3), LA=(-.5 + .1 * s(t, 1.6, .12), .3 + .06 * s(t, 1.6, .2), -.6), RA=(-.5 + .1 * s(t, 1.6, .2), .3 + .06 * s(t, 1.6, .28), .6),
        LL=(-.12 + .07 * s(t, 1.6, .1), -.9, -.12), RL=(.06 + .07 * s(t, 1.6, .22), -.92, .12), look=(8 + 6 * s(t, 1.6, .25), 24 + 3 * s(t, 1.6, .15)), LH=20, RH=20))
    # Held by both ankles: stretched out, the arms trail behind the head.
    c["v_swung"] = loop_clip(.8, lambda t: P(free, bend=-8 + 3 * s(t, .8), side=3 * s(t, .8, .3), LA=(-.12 + .05 * s(t, .8, .1), .9, -.3 + .06 * s(t, .8, .2)), RA=(-.12 + .05 * s(t, .8, .25), .9, .3 + .06 * s(t, .8, .35)),
        LL=(0, -.97, -.03), RL=(0, -.97, .03), LK=(1, 0, -.1), RK=(1, 0, .1), look=(8 * s(t, .8, .2), 20), LH=20, RH=20))
    c["v_tied"] = loop_clip(1.2, lambda t: P(base, hip=(.05 + .03 * s(t, .6), -.09, .02 * s(t, 1.2)), pitch=6, bend=10 + 6 * s(t, .6, .1), side=5 * s(t, 1.2), LA=(-.06, .5, -.78), RA=(-.06, .5, .78), LP=(-.1, -1, -.3), RP=(-.1, -1, .3),
        LF=(-.02, 0, -.13), RF=(-.05, 0, .13), look=(26 * s(t, 1.2, .15), -4 + 8 * s(t, .6)), lc=1, rc=1))
    c["v_scared"] = loop_clip(2.0, lambda t: P(base, hip=(-.03, -.14 + .012 * s(t, .5), 0), bend=14, yaw=16 * s(t, 2.0), tw=10 * s(t, 2.0, .06), LA=(.44, .02 + .02 * s(t, .5), -.16), RA=(.44, -.02 - .02 * s(t, .5), .16), LP=(-.2, -1, -.4), RP=(-.2, -1, .4),
        LF=(.16, 0, -.15), RF=(-.18, 0, .16), RH=16, look=(58 * s(t, 2.0, .04), 6)))
    c["v_cower"] = loop_clip(.5, lambda t: P(base, hip=(-.03 + .006 * s(t, .25), -.45 + .01 * s(t, .5), 0), pitch=20, bend=48 + 1.5 * s(t, .5, .1), LA=(.36, .38 + .014 * s(t, .25), .2), RA=(.36, .4 - .014 * s(t, .25, .1), -.2), LP=(.4, .1, -1), RP=(.4, .1, 1),
        LF=(.18, 0, -.17), RF=(-.26, 0, .17), LH=16, RH=46, look=(6 * s(t, .5), -34), lc=.4, rc=.4, LK=(1, .2, -.4), RK=(1, -.1, .5)))
    c["v_flail"] = loop_clip(.7, lambda t: P(free, bend=6 + 8 * s(t, .7), LA=(.55 + .3 * s(t, .7), .4 + .35 * s(t, .7, .25), -.5), RA=(.55 - .3 * s(t, .7), .4 - .35 * s(t, .7, .25), .5),
        LL=(.42 + .3 * s(t, .7, .3), -.62, -.18), RL=(.42 - .3 * s(t, .7, .3), -.62, .18), LK=(1, .4, -.2), RK=(1, .4, .2), look=(16 * s(t, .7), 10)))
    c["v_sink"] = loop_clip(1.0, lambda t: P(free, bend=-6 + 5 * s(t, 1.0), side=7 * s(t, 1.0, .1), LA=(.16 + .12 * s(t, .5), .9, -.3), RA=(.16 - .12 * s(t, .5), .9, .3), LP=(.2, .2, -1), RP=(.2, .2, 1),
        LL=(.1 + .2 * s(t, 1.0), -.88, -.1), RL=(.1 - .2 * s(t, 1.0), -.88, .1), look=(14 * s(t, 1.0), 26)))
    c["v_dazed"] = loop_clip(1.4, lambda t: P(base, hip=(.03 * s(t, 1.4), -.1 + .02 * s(t, .7), .04 * s(t, 1.4, .25)), pitch=5 * s(t, 1.4), roll=4 * s(t, 1.4, .25), bend=16 + 6 * s(t, 1.4, .1), LA=(.12, -.86, -.2), RA=(.12, -.86, .2),
        LF=(.12, 0, -.15), RF=(-.14, 0, .15), look=(20 * s(t, 1.4, .2), -20 + 10 * s(t, 1.4, .45)), **SQUAT))
    return c


def mo(st):
    wide = dict(LF=(.14, 0, -.2), RF=(-.1, 0, .2), LP=(-.2, -.4, -1), RP=(-.2, -.4, 1), lc=.9, rc=.9)
    # Both arms around the waist from behind, then all the way over. He falls back with his
    # knees bent, onto the shoulders, and hauls the other one up again without letting go:
    # the clip ends as it begins.
    hug = P(st, yaw=0, hip=(.02, -.2, 0), pitch=8, bend=14, LA=(.6, -.34, .3), RA=(.6, -.3, -.3), look=(24, 0), **wide)
    low = P(hug, hip=(.0, -.38, 0), bend=22, LK=(1, 0, -.4), RK=(1, 0, .5))
    bent = dict(LK=(1, .3, -.35), RK=(1, .3, .35))
    over = P(st, bf=1, yaw=0, hip=(-.38, -.48, 0), pitch=-108, bend=-12, LA=(.56, -.2, .3), RA=(.56, -.16, -.3), look=(0, -10), **bent, **wide)
    haul = P(over, hip=(-.36, -.5, 0), pitch=-52, bend=16)
    c = {"mo_suplex": film(1.95, (0, hug), (.3, low, "o"), (.52, P(hug, hip=(.1, -.06, 0), pitch=-24, bend=-14, bf=.6, LH=14, RH=14), "l"),
        (.74, P(over, pitch=-66, hip=(-.16, -.24, 0)), "l"), (.95, over, "i"), (1.32, P(over, hip=(-.38, -.5, 0))), (1.6, haul, "s"), (1.95, hug, "s"))}
    # Lets go, gets up while he turns round, and takes both ankles.
    ankles = dict(LP=(-.1, -1, -.5), RP=(-.1, -1, .5))
    reach = P(st, yaw=0, hip=(-.14, -.52, 0), pitch=32, bend=54, LA=(.62, -.78, .13), RA=(.62, -.78, -.13), LF=(.12, 0, -.22), RF=(-.14, 0, .22), RH=14, look=(0, -26), lc=.2, rc=.2, **ankles, **SQUAT)
    lean = P(st, yaw=0, hip=(-.12, -.22, 0), pitch=-20, bend=-4, LA=(.93, -.1, .15), RA=(.93, -.1, -.15), look=(0, 6), LP=(-.1, -1, -.4), RP=(-.1, -1, .4), lc=1, rc=1)
    c["mo_take_legs"] = film(1.6, (0, over), (.12, P(over, LA=(.3, -.3, -.6), RA=(.3, -.3, .6), lc=.2, rc=.2)), (.42, P(haul, bf=.5, LA=(.4, -.5, -.4), RA=(.4, -.5, .4), lc=.2, rc=.2), "s"),
        (.62, P(st, yaw=0, hip=(-.04, -.3, 0), pitch=14, bend=24, LA=(.3, -.7, -.3), RA=(.3, -.7, .3), LF=(.16, .06, -.2), RF=(-.16, 0, .2), look=(0, -10), lc=.2, rc=.2, **SQUAT), "s"),
        (1.0, reach, "s"), (1.14, P(reach, lc=1, rc=1)), (1.6, lean, "s"))
    # Round and round, leaning against the weight at the end of the arms.
    c["mo_swing_round"] = loop_clip(.5, lambda t: P(lean, hip=(-.12, -.22 + .015 * np.sin(TAU * t / .25), 0), LF=(.12 * np.sin(TAU * t / .5), max(0, .1 * np.sin(TAU * t / .5)), -.18), RF=(-.12 * np.sin(TAU * t / .5), max(0, -.1 * np.sin(TAU * t / .5)), .18)))
    # Still by the ankles: up over his head, and flat onto the floor in front of him.
    lifted = P(st, yaw=0, hip=(-.04, -.05, 0), pitch=-6, bend=-14, LA=(.3, .86, .14), RA=(.3, .86, -.14), LF=(.12, 0, -.2), RF=(-.14, 0, .2), look=(0, 22), lc=1, rc=1, LP=(-.3, -.4, -1), RP=(-.3, -.4, 1))
    c["mo_hammer"] = film(1.0, (0, lean), (.36, lifted, "s"), (.44, P(lifted, hip=(-.05, -.04, 0))), (.66, P(reach, lc=1, rc=1, pitch=30, look=(0, -10)), "i"), (1.0, P(reach, lc=1, rc=1, hip=(-.14, -.54, 0), look=(0, -14))))
    # Pulls the other one in, up over his head, and down through the floor.
    grab = dict(LP=(.2, -.6, -1), RP=(.2, -.6, 1), lc=.9, rc=.9)
    under = P(st, yaw=0, hip=(.0, -.46, 0), bend=30, pitch=10, LA=(.56, -.1, -.06), RA=(.56, -.1, .06), LF=(.24, 0, -.22), RF=(-.18, 0, .22), RH=34, **grab, **SQUAT)
    high = P(st, yaw=0, hip=(.0, -.04, 0), bend=-8, LA=(.12, .95, -.12), RA=(.12, .95, .12), LF=(.12, 0, -.2), RF=(-.12, 0, .2), look=(0, 16), **grab)
    air = P(high, Lb=1, Rb=1, LL=(.2, -.62, -.16), RL=(-.12, -.66, .16), LK=(1, .3, -.2), RK=(1, .3, .2), bend=-20, LH=30, RH=30)
    down = P(st, yaw=0, hip=(.1, -.5, 0), pitch=34, bend=52, LA=(.66, -.4, -.1), RA=(.66, -.4, .1), LF=(.3, 0, -.24), RF=(-.24, 0, .24), RH=46, look=(0, 0), **grab, **SQUAT)
    c["mo_powerbomb"] = film(2.4, (0, P(reach, lc=1, rc=1)), (.18, P(under, hip=(.0, -.5, 0)), "s"), (.5, high, "o"), (.66, P(high, hip=(.0, -.26, 0), bend=6, **SQUAT)), (.82, air, "o"), (1.24, P(air, bend=-28)), (1.52, down, "i"), (1.9, P(down, hip=(.1, -.53, 0))), (2.4, P(down, hip=(.1, -.5, 0), bend=46, look=(0, 14))))
    return c


def abumeshal(st):
    grip = dict(LP=(-.2, -.8, -1), RP=(-.2, -.8, 1), lc=.95, rc=.95, g2w=0)
    hold = P(st, yaw=0, hip=(.0, -.12, 0), bend=-4, pitch=-4, LA=(.8, .16, .14), RA=(.8, .14, -.14), LF=(.24, 0, -.17), RF=(-.24, 0, .18), RH=16, look=(0, 8), **grip)
    c = {"abu_hold": film(1.6, *[(i * .1, P(hold, hip=(.0, -.12 + .008 * (i % 2), 0), LA=(.8, .16 + .03 * (i % 2), .14), RA=(.8, .14 - .03 * (i % 2), -.14))) for i in range(17)], weapon=None)}
    c["abu_throw"] = film(.8, (0, hold), (.12, P(hold, yaw=-24, tw=-14, hip=(.14, -.18, 0), pitch=10, LA=(.92, .3, -.2), RA=(.98, .26, .1), lc=.1, rc=.1, LF=(.44, 0, -.16), RH=40), "l"),
        (.8, P(hold, yaw=-10, hip=(.12, -.16, 0), pitch=6, LA=(.8, .1, -.3), RA=(.85, .05, .2), lc=.1, rc=.1, LF=(.44, 0, -.16), RH=30)), weapon=None)
    # Dusts his hands off.
    proud = P(st, yaw=20, hip=(0, -.03, 0), bend=-4, LF=(.1, 0, -.15), RF=(-.06, 0, .16), RH=0, RY=16, LA=(.46, -.16, .3), RA=(.46, -.12, -.3), g2w=0, lc=0, rc=0, lpalm=.4, rpalm=.4, look=(0, 2))
    clap = [(.1 + .16 * i, P(proud, LA=(.46, -.16 + .1 * (i % 2), .33), RA=(.46, -.06 - .1 * (i % 2), -.33)), "s") for i in range(5)]
    c["abu_dust"] = film(1.6, (0, proud), *clap, (1.15, P(proud, LA=(.05, -.7, -.45), RA=(.05, -.7, .45), look=(0, 8)), "s"), (1.6, P(proud, LA=(.05, -.7, -.45), RA=(.05, -.7, .45), look=(0, 9))), weapon=None)
    return c


def belal(st):
    desk = P(st, yaw=20, hip=(-.02, -.06, 0), bend=8, LA=(.5, -.26, .2), RA=(.56, -.14, -.24), lwd=(1, 0, .05), LP=(-.4, -1, -.5), RP=(-.3, -.8, .9), lc=.05, rc=.35, look=(0, -18))
    c = {"belal_type_round": Clip(None, .4, True, weapon="laptop", func=lambda t: P(desk, hip=(-.02, -.06 + .006 * np.sin(TAU * t / .2), 0), RA=(.56 + .05 * np.sin(TAU * t / .4), -.16 - .05 * np.sin(TAU * t / .1), -.24 + .06 * np.sin(TAU * t / .4 + 1))))}
    enter = P(desk, hip=(-.06, .0, 0), bend=-8, RA=(.2, .86, .1), RP=(.2, -.4, 1), rc=.2, look=(0, 14))
    slam = P(desk, hip=(.04, -.24, 0), bend=22, RA=(.6, -.2, -.2), rc=.1, look=(0, -14), LF=(.34, 0, -.14), RH=20)
    c["belal_enter"] = film(1.4, (0, desk), (.38, enter, "o"), (.52, P(enter, RA=(.18, .88, .1))), (.62, slam, "i"), (.95, slam), (1.4, P(desk, look=(0, 2), bend=2)), weapon="laptop")
    return c


def sami(st):
    proud = P(st, yaw=24, hip=(0, -.05, 0), bend=0, LF=(.14, 0, -.18), RF=(-.12, 0, .18), look=(0, 6), g2w=0)
    point = P(proud, yaw=-8, hip=(.03, -.07, 0), RA=(.98, .08, -.02), LA=(-.1, -.5, -.42), rc=.35, look=(0, 2))
    thumb = P(proud, yaw=30, RA=(.12, .42, .5), RP=(-.2, -.6, 1), LA=(.0, -.6, -.4), look=(0, 8), rc=.9)
    return {"sami_point": film(1.4, (0, P(proud, LA=(.0, -.6, -.4), RA=(.0, -.6, .4))), (.3, point, "o"), (.75, P(point, RA=(.97, .1, -.02))), (1.05, thumb, "o"), (1.4, P(thumb, RA=(.08, .46, .52))))}


def rabaa(st):
    float_ = P(st, yaw=6, Lb=1, Rb=1, hip=(0, .2, 0), LL=(.1, -.94, -.1), RL=(-.16, -.74, .12), LH=38, RH=38, bend=-14, LA=(.12, .62, -.76), RA=(.12, .62, .76), lpalm=.3, rpalm=.3, look=(0, -8), **OPEN)
    c = {"rabaa_command_round": loop_clip(1.6, lambda t: P(float_, hip=(0, .2 + .03 * np.sin(TAU * t / 1.6), 0), LA=(.12, .62 + .06 * np.sin(TAU * t / 1.6), -.76), RA=(.12, .62 + .06 * np.sin(TAU * t / 1.6), .76)))}
    fists = P(float_, bend=12, LA=(.62, .1, .2), RA=(.62, .1, -.2), lpalm=0, rpalm=0, lc=1, rc=1, look=(0, -16))
    c["rabaa_crush"] = film(1.0, (0, float_), (.4, P(float_, bend=-20, LA=(-.05, .9, -.42), RA=(-.05, .9, .42)), "o"), (.62, fists, "i"), (1.0, P(fists, LA=(.6, .06, .18), RA=(.6, .06, -.18))))
    return c


def ninja(st):
    one = dict(g2w=0)
    ready = P(st, yaw=52, tw=10, hip=(-.02, -.26, 0), bend=20, RA=(.1, -.62, -.5), RP=(-.6, .1, 1), wd=(-.86, -.2, -.3), LA=(.14, -.72, .1), lc=.9, rc=.9, RH=26, look=(0, -4), LF=(.32, 0, -.12), RF=(-.32, 0, .14), **SQUAT, **one)
    c = {"ninja_wait": film(1.2, (0, ready), (.8, P(ready, hip=(-.03, -.29, 0), bend=23)), (1.2, P(ready, hip=(-.05, -.32, 0), bend=26)))}
    dash = P(st, pitch=22, hip=(.12, -.28, 0), LF=(.54, 0, -.1), RF=(-.54, 0, .12), RH=48, look=(0, 6), LA=(-.3, -.5, .0), **one)
    c["ninja_cut"] = film(.4, (0, P(dash, yaw=40, tw=16, RA=(.1, .1, .7), wd=(-.1, .3, .95))), (.12, P(dash, yaw=0, tw=-22, RA=(.92, .0, -.1), wd=(.96, .0, -.2)), "l"), (.26, P(dash, yaw=-20, tw=-34, RA=(.3, -.1, -.85), wd=(-.4, .0, -.95)), "o"), (.4, P(dash, yaw=-20, tw=-34, RA=(.3, -.1, -.85), wd=(-.4, .0, -.95))))
    # Down on one knee, the blade goes home slowly.
    knee = P(st, yaw=8, hip=(.0, -.44, 0), bend=10, LF=(.34, 0, -.14), RF=(-.36, 0, .14), RH=58, LK=(1, .1, -.2), RK=(1, -.5, .2), look=(0, -14), LA=(.1, -.8, .02), lc=.9, **one)
    out = P(knee, RA=(.72, .1, .5), wd=(.5, .2, .84))
    across = P(knee, yaw=20, RA=(.52, -.2, -.34), RP=(.0, .1, 1), wd=(-.6, .1, -.5))
    c["ninja_sheathe"] = film(2.4, (0, P(knee, RA=(.4, .0, .9), wd=(.1, -.1, 1))), (.3, out, "s"), (.62, across, "s"), (1.35, P(across, RA=(.3, -.42, -.3), wd=(-.88, -.12, -.24))), (1.5, P(across, RA=(.3, -.42, -.3), wd=(-.88, -.12, -.24))), (1.58, P(across, RA=(.12, -.56, -.24), wd=(-.93, -.16, -.2)), "l"), (2.4, P(across, RA=(.12, -.56, -.24), wd=(-.93, -.16, -.2), look=(0, -18))))
    return c


def wrestler(st):
    grab = dict(LP=(.1, -.5, -1), RP=(.1, -.5, 1), lc=.8, rc=.8)
    under = P(st, yaw=0, hip=(.0, -.44, 0), bend=26, pitch=12, LA=(.6, -.2, .06), RA=(.6, -.2, -.06), LF=(.24, 0, -.24), RF=(-.18, 0, .24), RH=30, **grab, **SQUAT)
    high = P(st, yaw=0, hip=(.0, -.05, 0), bend=-9, LA=(.1, .94, -.14), RA=(.1, .94, .14), LF=(.1, 0, -.22), RF=(-.1, 0, .22), look=(0, 14), **grab)
    air = P(high, Lb=1, Rb=1, LL=(.14, -.9, -.14), RL=(-.14, -.82, .14), LH=40, RH=40, bend=-12)
    c = {"wrestler_press": film(2.4, (0, under), (.18, P(under, hip=(.0, -.48, 0))), (.6, high, "o"), (1.4, P(high, bend=-12)), (1.55, P(high, hip=(.0, -.34, 0), bend=8, **SQUAT), "s"), (1.72, air, "l"), (2.4, P(air, bend=-16)))}
    hug = P(air, LA=(.52, -.02, .3), RA=(.52, -.1, -.3), bend=6, look=(0, -4))
    c["wrestler_hold"] = film(1.6, (0, air), (.5, P(air, LL=(.1, -.92, -.14), RL=(-.1, -.88, .14))), (1.15, hug, "s"), (1.6, P(hug, bend=10)))
    sit = P(hug, bend=18, LL=(.74, -.42, -.2), RL=(.74, -.42, .2), LK=(1, .7, -.2), RK=(1, .7, .2), LH=0, RH=0, look=(0, -10))
    c["wrestler_dive"] = film(1.0, (0, hug), (.25, sit, "o"), (1.0, P(sit, bend=22)))
    down = P(st, yaw=0, hip=(-.1, -.66, 0), bend=30, Lb=1, Rb=1, LL=(.86, -.18, -.24), RL=(.86, -.18, .24), LK=(1, .8, -.2), RK=(1, .8, .2), LA=(.5, .0, .3), RA=(.5, -.06, -.3), look=(0, -12), **grab)
    c["wrestler_land"] = film(1.0, (0, down), (.08, P(down, hip=(-.1, -.7, 0), bend=40), "o"), (.35, P(down, bend=32)), (1.0, P(down, LA=(.4, -.3, -.4), RA=(.4, -.3, .4), bend=14, look=(0, 6))))
    coil = P(st, yaw=10, hip=(.0, -.3, 0), bend=34, LA=(.35, -.5, -.3), RA=(.35, -.5, .3), look=(0, -16), **FISTS, **SQUAT)
    roar = P(st, yaw=10, hip=(0, -.08, 0), bend=-18, LA=(.1, .44, -.72), RA=(.1, .44, .72), LP=(-.2, .0, -1), RP=(-.2, .0, 1), look=(0, 22), LF=(.16, 0, -.22), RF=(-.14, 0, .22), **FISTS)
    c["wrestler_roar"] = film(1.7, (0, coil), (.3, roar, "o"), *[(.38 + .08 * i, P(roar, hip=(0, -.08 - .015 * (i % 2), 0), LA=(.1, .44 + .02 * (i % 2), -.72), RA=(.1, .44 + .02 * (i % 2), .72))) for i in range(12)], (1.7, roar))
    return c


def element(st):
    rise = P(st, yaw=8, Lb=1, Rb=1, hip=(0, .2, 0), LL=(.12, -.9, -.12), RL=(-.18, -.7, .14), LH=35, RH=35, bend=-10, LA=(.3, .55, -.6), RA=(.3, .55, .6), lpalm=.4, rpalm=.4, look=(0, -8), **OPEN)
    c = {"element_command_round": loop_clip(1.2, lambda t: P(rise, hip=(0, .2 + .03 * np.sin(TAU * t / 1.2), 0), LA=(.3 + .3 * np.sin(TAU * t / 1.2), .55, -.6 + .3 * np.sin(TAU * t / 1.2 + .6)), RA=(.3 - .3 * np.sin(TAU * t / 1.2), .55, .6 - .3 * np.sin(TAU * t / 1.2 + .6))))}
    up = P(rise, bend=-16, LA=(.06, .95, -.2), RA=(.06, .95, .2), look=(0, 14))
    c["element_unite"] = film(1.6, (0, P(rise, LA=(.1, .2, -.95), RA=(.1, .2, .95))), (.4, up, "o"), (.68, P(up, LA=(-.12, .94, -.14), RA=(-.12, .94, .14), bend=-22)), (.86, P(rise, bend=14, pitch=8, LA=(.94, .1, .12), RA=(.94, .1, -.12), lpalm=1, rpalm=1, look=(0, 0)), "i"), (1.6, P(rise, bend=12, pitch=8, LA=(.92, .1, .12), RA=(.92, .1, -.12), lpalm=1, rpalm=1, look=(0, 0))))
    return c


def soldier(st):
    tube = P(st, yaw=40, bend=4, RA=(.3, .14, -.05), wd=(1, 0, 0), RP=(.1, -.9, .6), g2=.24, look=(0, 0), hip=(-.02, -.4, 0), LF=(.32, 0, -.14), RF=(-.32, 0, .16), RH=58, RK=(1, -.4, .4))
    kick = P(tube, hip=(-.16, -.36, 0), pitch=-14, wd=(1, .28, 0), RA=(.2, .2, -.05))
    return {"soldier_fire": film(1.4, (0, tube), (.34, P(tube, hip=(.0, -.41, 0))), (.42, kick, "o"), (.75, P(tube, wd=(1, .05, 0))), (1.4, tube), weapon="gun")}


MAKERS = {"mo": mo, "abumeshal": abumeshal, "belal": belal, "sami": sami, "rabaa": rabaa, "ninja": ninja, "wrestler": wrestler, "element": element, "soldier": soldier}


def all_clips(name, st):
    return {**victim(st), **(MAKERS[name](st) if name in MAKERS else {})}

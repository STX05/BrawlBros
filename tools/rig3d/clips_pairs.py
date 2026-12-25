"""The attacks on the kick keys and on two keys pressed together. Same rules as
clips.py: keys are timed in steps of the shared move, directions are (forward, up, right)."""
from clip_tools import P, steps

FIST = dict(lc=1, rc=1)


def kicks(k, st):
    """The three plain kicks, for everyone who has no own ones."""
    c = {}
    arms = {} if st["g2w"] > 0 else dict(LA=(.42, .08, -.12), RA=(-.05, -.45, .5))
    if "snap_kick" in k:
        c["snap_kick"] = steps(k["snap_kick"], (0, st),
            (.6, P(st, yaw=8, hip=(.05, -.05, 0), bend=12, Rb=1, RL=(.38, -.42, .04), RK=(1, .4, 0), LF=(.1, 0, -.06), LY=-20, **arms), "o"),
            (1.2, P(st, yaw=-12, hip=(.15, -.03, 0), pitch=-13, bend=4, Rb=1, RL=(.97, .04, .02), LF=(.1, 0, -.06), LY=-28, RH=-12, **arms), "l"),
            (2.2, P(st, yaw=-10, hip=(.14, -.04, 0), pitch=-10, bend=5, Rb=1, RL=(.9, -.02, .02), LF=(.1, 0, -.06), LY=-28, RH=-12, **arms)), (4, st))
    if "side_kick" in k:
        c["side_kick"] = steps(k["side_kick"], (0, st),
            (1.2, P(st, yaw=-40, hip=(.05, -.05, 0), roll=-8, Rb=1, RL=(.34, -.34, .16), RK=(.7, .5, .4), LF=(.1, 0, -.02), LY=-70, look=(0, 0), **arms), "o"),
            (2.15, P(st, yaw=-78, hip=(.18, -.04, 0), roll=-27, bend=0, Rb=1, RL=(.98, .12, .03), LF=(.1, 0, -.02), LY=-105, RH=-14, **arms), "l"),
            (3.3, P(st, yaw=-76, hip=(.17, -.05, 0), roll=-24, bend=0, Rb=1, RL=(.93, .07, .04), LF=(.1, 0, -.02), LY=-105, RH=-14, **arms)), (5, st))
    if "roundhouse" in k:
        c["roundhouse"] = steps(k["roundhouse"], (0, st),
            (1.3, P(st, yaw=46, tw=10, hip=(.03, -.09, 0), bend=10, Rb=1, RL=(-.1, -.55, .62), RK=(.4, .1, 1), LF=(.12, 0, -.06), LY=-15, **arms), "o"),
            (2.2, P(st, yaw=-46, tw=-16, hip=(.17, -.0, 0), roll=-15, bend=-2, Rb=1, RL=(.87, .42, .1), RK=(.6, .2, .8), LF=(.12, 0, -.06), LY=-70, LH=18, **arms), "l"),
            (3.4, P(st, yaw=-80, tw=-18, hip=(.16, -.03, 0), roll=-12, bend=0, Rb=1, RL=(.68, .26, -.52), RK=(.6, .2, .5), LF=(.12, 0, -.06), LY=-90, LH=14, **arms), "o"),
            (6, st))
    return c


def belal(k, st):
    c = {}
    step = dict(LF=(.42, 0, -.13), RH=32)
    desk = P(st, yaw=22, hip=(-.02, -.08, 0), bend=10, LA=(.5, -.3, .2), RA=(.56, -.16, -.24), lwd=(1, 0, .05), LP=(-.4, -1, -.5), RP=(-.3, -.8, .9), lc=.05, rc=.35, look=(0, -18))

    def typing(start, until, speed):
        out, t, i = [], start, 0
        while t < until:
            out.append((t, P(desk, RA=(.56 + .05 * (i % 3 - 1), -.12 - .08 * (i % 2), -.24 + .05 * (i % 2))), "s"))
            t, i = t + speed, i + 1
        return out

    c["data_spike"] = steps(k["data_spike"], (0, st),
        (1.2, P(st, yaw=64, tw=16, hip=(-.06, -.18, 0), bend=14, RA=(-.32, .02, .3), RP=(-.4, -.6, .8), LA=(.72, .1, .12), rc=.2, lc=.2), "o"),
        (2.05, P(st, yaw=-16, tw=-20, hip=(.17, -.18, 0), pitch=6, RA=(.98, .08, -.08), LA=(-.1, -.35, -.2), rc=0, rpalm=.9, **step), "l"),
        (3.4, P(st, yaw=-18, tw=-20, hip=(.16, -.18, 0), pitch=5, RA=(.96, .06, -.06), LA=(-.1, -.35, -.2), rc=0, rpalm=.9, **step)), (6, st))

    low = P(st, hip=(.02, -.4, 0), bend=24, LF=(.36, 0, -.18), RF=(-.32, 0, .22), RH=34, LK=(1, 0, -.4), RK=(1, 0, .5), LA=(.3, -.2, -.35), look=(0, -6))
    c["cable_trip"] = steps(k["cable_trip"], (0, P(st, wd=(.4, -.7, .5))),
        (1.7, P(low, yaw=62, tw=22, RA=(.1, -.25, .85), wd=(-.35, -.08, .95)), "o"),
        (3.3, P(low, yaw=6, tw=-8, hip=(.12, -.44, 0), RA=(.84, -.42, .0), wd=(.95, -.32, .05)), "l"),
        (4.6, P(low, yaw=-24, tw=-22, hip=(.12, -.42, 0), RA=(.5, -.4, -.6), wd=(.35, -.2, -.92)), "o"),
        (5.4, P(low, yaw=-18, tw=-16, hip=(.06, -.34, 0), RA=(.3, -.4, -.5), wd=(.2, -.5, -.8))), (7, P(st, wd=(.4, -.7, .5))), weapon="blade")

    load = P(st, yaw=2, tw=-18, hip=(.0, -.28, 0), bend=18, LA=(.12, -.14, -.6), LP=(.1, -.2, -1))
    c["lag_step"] = steps(k["lag_step"], (0, st), (.8, P(st, hip=(.04, -.3, 0), pitch=12, bend=20, LA=(.3, -.2, .1), RA=(.2, -.2, -.1), RH=40), "o"),
        (2.9, load, "s"), (3.4, load),
        (4.25, P(st, yaw=62, tw=18, hip=(.15, -.16, 0), LA=(.82, .16, .26), LP=(.3, .1, -1), LF=(.38, 0, -.12), LH=16, LY=30), "l"),
        (5.6, P(st, yaw=78, tw=24, hip=(.14, -.16, 0), LA=(.52, .16, .66), LP=(.5, .1, -1), LF=(.38, 0, -.12), LH=20, LY=36), "o"), (8, st))

    phone = dict(wd=(.8, .5, -.2))
    c["clinch_shock"] = steps(k["clinch_shock"], (0, P(st, wd=(.4, .9, 0))),
        (.7, P(st, yaw=24, hip=(.02, -.2, 0), bend=18, LA=(.55, .2, -.4), RA=(.45, -.05, .35), lc=.1, **phone, LF=(.3, 0, -.13)), "o"),
        (1.5, P(st, yaw=10, hip=(.18, -.17, 0), bend=14, LA=(.86, .24, .0), RA=(.78, -.12, .1), lc=.4, **phone, **step), "l"),
        (3, P(st, yaw=10, hip=(.18, -.17, 0), bend=16, LA=(.7, .22, .16), RA=(.62, -.2, .0), lc=.8, **phone, **step)), (5, P(st, wd=(.4, .9, 0))), weapon="gun")
    hold = P(st, yaw=26, tw=6, hip=(.14, -.17, 0), bend=14, LA=(.62, .26, .24), LP=(.2, .1, -1), RA=(.52, -.3, -.02), lc=.9, wd=(.95, .15, -.2), look=(8, 0), **step)
    buzz = [(1.4 + i * .5, P(hold, hip=(.14 + .018 * (i % 2), -.17 - .01 * (i % 2), 0), RA=(.52 + .07 * (i % 2), -.3 + .04 * (i % 2), -.02), yaw=26 - 4 * (i % 2)), "s") for i in range(10)]
    push = P(st, yaw=-4, tw=-8, hip=(.24, -.2, 0), pitch=8, bend=12, LA=(.95, .0, .02), RA=(.94, -.06, -.02), lc=.1, lpalm=.8, wd=(1, .1, 0), LF=(.52, 0, -.13), RH=40)
    c["clinch_discharge"] = steps(k["clinch_discharge"], (0, P(hold, LA=(.72, .24, .14), RA=(.62, -.2, .0))), (.9, hold, "o"), *buzz,
        (7.1, P(hold, yaw=34, hip=(.03, -.24, 0), LA=(.42, .1, .2), RA=(.32, -.2, .0)), "s"), (8.05, push, "l"), (8.9, push), (10, P(st, wd=(.4, .9, 0))), weapon="gun")

    ready = P(desk, look=(0, 4), RA=(.4, .55, .1), rc=.7, bend=0)
    burst = P(desk, yaw=8, hip=(.14, -.2, 0), bend=14, LA=(.88, .06, .2), RA=(.86, .1, -.16), lwd=(1, .2, .05), rc=.1, rpalm=.6, LF=(.46, 0, -.16), RF=(-.36, 0, .18), RH=20, look=(0, 0))
    c["total_blackout"] = steps(k["total_blackout"], (0, desk), *typing(.3, 1.2, .24), (1.9, ready, "o"), (2.8, P(ready, hip=(-.08, -.1, 0), RA=(.3, .7, .1)), "s"), (4, burst, "i"),
        *[(4.4 + i * .5, P(burst, hip=(.14 - .03 * (i % 2), -.2, 0)), "s") for i in range(10)], (12, st), weapon="laptop")

    cross = P(st, yaw=-12, tw=-16, hip=(.14, -.15, 0), RA=(.98, .08, -.1), LA=(.34, .14, .2), **step)
    jab = P(st, yaw=50, tw=10, hip=(.16, -.15, 0), LA=(.98, .1, .12), RA=(.34, .1, -.16), **step)
    c["password_crack"] = steps(k["password_crack"], (0, st), (1.2, P(st, yaw=50, tw=12, hip=(-.02, -.15, 0), RA=(.14, .02, .0), LA=(.5, .08, .14)), "o"),
        (2.15, cross, "l"), (3.45, jab, "l"),
        (4.1, P(st, yaw=60, tw=18, hip=(.1, -.27, 0), bend=20, RA=(.05, -.55, .16), LA=(.5, .1, .16), **step), "o"),
        (4.85, P(st, yaw=-20, tw=-22, hip=(.24, -.12, 0), bend=2, RA=(.84, .4, -.1), RP=(.2, -.9, .3), LA=(.24, -.02, .16), LF=(.5, 0, -.13), RH=44), "l"),
        (6.2, P(st, yaw=-24, tw=-24, hip=(.23, -.1, 0), bend=-4, RA=(.6, .7, -.12), RP=(.4, -.7, .3), LA=(.24, -.02, .16), LF=(.5, 0, -.13), RH=46), "o"), (9, st))

    send = P(desk, yaw=8, hip=(.12, -.16, 0), bend=8, LA=(.6, -.2, .24), RA=(.92, .1, -.1), rc=0, rpalm=.9, LF=(.4, 0, -.13), RH=28, look=(0, -2))
    c["virus"] = steps(k["virus"], (0, st), *typing(.6, 1.9, .3), (2.35, P(desk, yaw=40, tw=8, RA=(.2, .02, .1), rc=.1, rpalm=.5, look=(0, -4)), "o"), (3.05, send, "l"),
        (5.6, P(send, hip=(.11, -.16, 0))), (8, st), weapon="laptop")
    c["blue_screen"] = steps(k["blue_screen"], (0, st), *typing(.5, 1.1, .3), (1.9, P(desk, hip=(-.04, -.03, 0), bend=-4, RA=(.4, .86, .06), RP=(.1, -.4, 1), rc=.05, look=(0, 16)), "o"), (2.6, P(desk, hip=(-.04, -.03, 0), bend=-4, RA=(.38, .88, .06), RP=(.1, -.4, 1), rc=.05, look=(0, 16))),
        (3.7, P(desk, hip=(.1, -.3, 0), bend=24, RA=(.8, -.34, -.1), rc=.0, rpalm=.4, LF=(.4, 0, -.14), RH=26, look=(0, -8)), "i"),
        (5.6, P(desk, hip=(.09, -.29, 0), bend=23, RA=(.79, -.33, -.1), rc=.0, rpalm=.4, LF=(.4, 0, -.14), RH=26, look=(0, -8))), (8, st), weapon="laptop")

    box = dict(LA=(.5, .08, .12), RA=(.36, .04, -.18))
    c["shuffle_kicks"] = steps(k["shuffle_kicks"], (0, st), (.45, P(st, yaw=22, hip=(.04, -.08, 0), Rb=1, RL=(.24, -.62, .2), LF=(.12, 0, -.06), LY=-20, **box), "o"),
        (1.15, P(st, yaw=-24, tw=-6, hip=(.13, -.08, 0), pitch=-6, Rb=1, RL=(.88, -.38, .04), LF=(.12, 0, -.06), LY=-40, **box), "l"),
        (2.05, P(st, yaw=-8, hip=(.16, -.06, 0), RF=(.16, 0, .1), RY=20, RH=0, Lb=1, LL=(.26, -.6, -.2), **box), "s"),
        (2.75, P(st, yaw=44, tw=10, hip=(.2, -.08, 0), pitch=-6, RF=(.16, 0, .1), RY=50, RH=0, Lb=1, LL=(.9, -.3, -.04), **box), "l"),
        (3.8, P(st, yaw=42, tw=8, hip=(.19, -.08, 0), pitch=-4, RF=(.16, 0, .1), RY=50, RH=0, Lb=1, LL=(.8, -.4, -.04), **box)), (7, st))

    c["disconnect"] = steps(k["disconnect"], (0, st),
        (1.25, P(st, yaw=-20, hip=(.0, -.1, 0), bend=22, Rb=1, RL=(.34, -.18, .1), RK=(1, .7, .1), LF=(.12, 0, -.05), LY=-45, LA=(.4, .1, -.1), RA=(.1, -.2, .3)), "o"),
        (2.15, P(st, yaw=-56, hip=(.22, -.02, 0), roll=-20, pitch=-10, bend=-4, Rb=1, RL=(.98, .16, .02), LF=(.12, 0, -.05), LY=-85, LH=12, RH=-16, LA=(.2, .3, -.6), RA=(-.5, -.3, .5)), "l"),
        (3.7, P(st, yaw=-54, hip=(.21, -.03, 0), roll=-18, pitch=-9, bend=-3, Rb=1, RL=(.95, .12, .02), LF=(.12, 0, -.05), LY=-85, LH=10, RH=-16, LA=(.2, .25, -.6), RA=(-.5, -.3, .5))), (7, st))

    dive = P(st, yaw=-10, Lb=1, Rb=1, hip=(.0, .1, 0), pitch=-16, bend=14, LL=(.3, -.36, -.12), LK=(1, .5, 0), RL=(.72, -.66, .02), RH=-14, LH=30, LA=(.3, .34, -.55), RA=(-.25, .3, .6))
    c["reboot_kick"] = steps(k["reboot_kick"], (0, st), (1.6, P(st, hip=(.0, -.4, 0), bend=30, RH=30, LK=(1, 0, -.3), RK=(1, 0, .4), LA=(-.3, -.6, -.2), RA=(-.3, -.6, .2)), "o"),
        (4.6, P(dive, RL=(.3, -.3, .1), hip=(.0, .16, 0)), "s"), (5.5, dive, "l"), (7.6, dive),
        (8.5, P(st, hip=(.04, -.42, 0), bend=30, LF=(.32, 0, -.16), RF=(-.24, 0, .18), RH=30, LK=(1, 0, -.4), RK=(1, 0, .4), LA=(.4, -.3, -.4), RA=(.2, -.5, .4)), "o"), (12, st))
    return c


# --- Building blocks for the others ------------------------------------------

STEP = dict(LF=(.42, 0, -.13), RH=32)
SQUAT = dict(LK=(1, 0, -.4), RK=(1, 0, .5))
COIL = dict(yaw=62, tw=14)           # wound up before a spin to the left


def when(info):
    """First and last step at which the move strikes or fires."""
    return info["active"] if info["active"][0] >= 0 else (info["spawn"][0], info["spawn"][-1])


def strike(info, st, wind, hit, after=None, hold=1.3, **kw):
    """Winds up, strikes on the first live step, follows through and comes back."""
    a, b = when(info)
    n = info["n"]
    late = min(b + hold, n - 1.2)
    middle = [(max(a - .9, .5), wind, "o")] if a >= 1.4 else [(max(a - .45, .3), wind, "o")]
    end = [(late, after or hit, "o" if after else "s")]
    return steps(info, (0, st), *middle, (a + .15, hit, "l"), *end, (n, st), **kw)


def flurry(info, st, *hits, **kw):
    """One pose for every hit, spread the way Hitbox3D times them."""
    a, b = info["active"]
    n, every = info["n"], (b - a + 1) / max(info["hits"], 1) * .8
    keys = [(0, st)]
    for i, (load, hit) in enumerate(hits):
        at = a + every * i + .15
        keys += [(max(at - every * .5, .35), load, "o"), (at, hit, "l")]
    return steps(info, *keys, (min(keys[-1][0] + 1.1, n - 1), hits[-1][1]), (n, st), **kw)


def hold_arms(st):
    """Arms during a kick: a weapon in both hands stays where it is."""
    return {} if st["g2w"] > 0 else dict(LA=(.42, .08, -.12), RA=(-.05, -.42, .48), wd=(-.3, .3, .9))


def lift(st, **over):
    """The right knee comes up."""
    return P(st, **{**dict(yaw=4, hip=(.04, -.06, 0), bend=14, Rb=1, RL=(.36, -.34, .06), RK=(1, .5, 0), LF=(.1, 0, -.06), LY=-24), **hold_arms(st), **over})


def front(st, high=.04, **over):
    """A straight kick with the right leg."""
    return P(st, **{**dict(yaw=-14, hip=(.16, -.03, 0), pitch=-14, bend=4, Rb=1, RL=(.96, high, .02), LF=(.1, 0, -.06), LY=-30, RH=-12), **hold_arms(st), **over})


def side(st, high=.14, **over):
    """The body turns sideways and leans away from the kick."""
    return P(st, **{**dict(yaw=-76, hip=(.2, -.03, 0), roll=-25, bend=0, Rb=1, RL=(.98, high, .03), LF=(.1, 0, -.02), LY=-104, RH=-14), **hold_arms(st), **over})


def backward(st, **over):
    """Turned away, the right heel goes straight back into the opponent."""
    return P(st, **{**dict(yaw=-205, hip=(.2, -.04, 0), pitch=38, bend=10, Rb=1, RL=(.97, .1, .04), RK=(.2, -1, 0), LF=(.12, 0, 0), LY=-190, RH=-10, look=(-150, -10)), **hold_arms(st), **over})


def other(st, high=-.05, **over):
    """A kick with the left leg, the right one stands."""
    return P(st, **{**dict(yaw=46, tw=10, hip=(.19, -.06, 0), pitch=-7, RF=(.14, 0, .1), RY=52, RH=0, Lb=1, LL=(.92, high, -.03)), **hold_arms(st), **over})


def other_lift(st, **over):
    return P(st, **{**dict(yaw=4, hip=(.15, -.06, 0), RF=(.14, 0, .1), RY=25, RH=0, Lb=1, LL=(.3, -.5, -.16), LK=(1, .5, 0)), **hold_arms(st), **over})


def air(st, **over):
    """Off the ground, knees drawn up. The jump itself is in the move data."""
    return P(st, **{**dict(Lb=1, Rb=1, hip=(.04, .08, 0), bend=16, LL=(.34, -.5, -.12), RL=(.16, -.52, .14), LK=(1, .4, 0), RK=(1, .4, 0), LH=25, RH=25), **hold_arms(st), **over})


def tucked(st, **over):
    """In the middle of a turn in the air: the knees stay with the body, whichever way it faces."""
    return air(st, **{**dict(bf=1, LL=(.4, -.46, -.12), RL=(.32, -.46, .15), look=(0, -8)), **over})


def low(st, **over):
    return P(st, **{**dict(hip=(.04, -.4, 0), bend=28, LF=(.34, 0, -.17), RF=(-.28, 0, .2), RH=32, **SQUAT), **over})


def leap(info, st, *way, land=None, load=None, **kw):
    """Crouches, jumps, strikes in the air and lands. way: poses from the jump to the strike,
    load: how the crouch differs, such as a turn the other way before a spin."""
    a, b = info["active"]
    n = info["n"]
    start = info["lsteps"][0]
    keys = [(0, st), (max(start - .8, .4), low(st, **{**dict(hip=(.0, -.3, 0)), **(load or {})}), "o")]
    span = a + .4 - keys[1][0]
    for i, p in enumerate(way):
        keys.append((keys[1][0] + span * (i + 1) / len(way), p, "l" if i == len(way) - 1 else "s"))
    on = {part: way[-1][part] + (14 if way[-1][part] > 0 else -14) for part in ("yaw", "pitch") if abs(way[-1][part]) > 180}
    return steps(info, *keys, (b + .8, P(way[-1], **on), "o"), (min(b + 2.2, n - 1.4), land or low(st), "o"), (n, st), **kw)


def drop(info, st, up, down, **kw):
    """Hops up and comes down on whoever lies there."""
    a, b = info["active"]
    n = info["n"]
    return steps(info, (0, st), (.8, low(st, hip=(.0, -.24, 0)), "o"), (a - .7, up, "o"), (a + .25, down, "i"), (min(b + 1.6, n - 1.5), down), (n, st), **kw)


def ninja(k, st):
    c = {}
    one = dict(g2w=0)
    left, right = dict(RA=(.3, .2, -.72), wd=(-.35, .6, -.72)), dict(RA=(.1, .15, .82), wd=(-.45, .5, .75))
    c["twin_draw"] = flurry(k["twin_draw"], st,
        (P(st, yaw=62, tw=16, hip=(-.02, -.18, 0), LA=(.4, -.2, .1), **right, **one), P(st, yaw=2, tw=-16, hip=(.15, -.18, 0), RA=(.86, .0, -.22), wd=(.8, -.2, -.56), LA=(.1, -.4, -.3), **STEP, **one)),
        (P(st, yaw=-14, tw=-26, hip=(.14, -.18, 0), LA=(.1, -.4, -.3), **left, **STEP, **one), P(st, yaw=48, tw=14, hip=(.17, -.18, 0), RA=(.84, .06, .3), wd=(.78, .1, .6), LA=(.1, -.4, -.3), **STEP, **one)))
    c["moon_splitter"] = strike(k["moon_splitter"], st,
        air(st, pitch=-8, bend=-16, RA=(.0, .9, .05), wd=(-.75, .6, 0), look=(0, 8)),
        P(st, yaw=8, hip=(.2, -.36, 0), pitch=14, bend=30, RA=(.78, -.5, -.08), wd=(.86, -.5, 0), LF=(.52, 0, -.14), RF=(-.3, 0, .16), RH=40, **SQUAT))
    c["shadow_sweep"] = strike(k["shadow_sweep"], st,
        low(st, yaw=80, tw=24, RA=(-.1, -.5, .8), wd=(-.5, -.15, .85), LA=(.5, -.3, .1), **one),
        low(st, yaw=0, tw=-10, hip=(.1, -.46, 0), RA=(.8, -.5, .0), wd=(.97, -.22, .05), LA=(-.2, -.4, -.4), **one),
        low(st, yaw=-46, tw=-24, hip=(.1, -.44, 0), RA=(.3, -.5, -.76), wd=(-.1, -.2, -.97), LA=(-.3, -.4, -.3), **one))
    c["flash_step"] = steps(k["flash_step"], (0, st), (.8, low(st, yaw=60, tw=16, pitch=8, RA=(-.3, -.4, .3), wd=(-.9, .0, .4), LA=(.5, -.1, .1), **one), "o"),
        (2.9, P(st, yaw=70, tw=22, hip=(.0, -.26, 0), RA=(.0, .0, .85), wd=(-.5, .3, .8), LA=(.3, -.3, .1), **one)), (3.3, P(st, yaw=70, tw=22, hip=(.0, -.26, 0), RA=(.0, .0, .85), wd=(-.5, .3, .8), LA=(.3, -.3, .1), **one)),
        (4.2, P(st, yaw=-6, tw=-14, hip=(.2, -.28, 0), RA=(.88, .0, -.1), wd=(.95, -.05, -.25), LA=(-.3, -.4, -.3), LF=(.52, 0, -.12), RH=40, **one), "l"),
        (6.2, P(st, yaw=-40, tw=-24, hip=(.2, -.28, 0), RA=(.3, -.1, -.85), wd=(-.2, .1, -.95), LA=(-.3, -.4, -.3), LF=(.52, 0, -.12), RH=40, **one), "o"), (9, st))
    grab = P(st, yaw=20, hip=(.16, -.16, 0), LA=(.84, .1, .05), RA=(-.3, -.5, .4), wd=(-.8, -.2, .5), lc=.6, **STEP, **one)
    c["shadow_throw"] = strike(k["shadow_throw"], st, P(st, yaw=36, hip=(-.02, -.22, 0), LA=(.3, -.1, -.1), RA=(-.3, -.5, .4), wd=(-.8, -.2, .5), lc=.1, **one), grab)
    c["shadow_drop"] = steps(k["shadow_drop"], (0, grab), (1.2, low(st, yaw=60, pitch=12, LA=(.5, .3, .1), RA=(-.3, -.4, .4), wd=(-.8, -.2, .5), **one), "o"),
        (3.2, P(st, yaw=150, hip=(.02, -.16, 0), bend=10, LA=(.2, .8, .2), RA=(-.3, -.4, .4), wd=(-.8, -.2, .5), LY=60, RY=110, look=(60, 0), **one)),
        (6.8, low(st, yaw=230, tw=10, LA=(.0, -.6, .3), RA=(-.3, -.4, .4), wd=(-.8, -.2, .5), LY=120, RY=160, look=(70, 0), **one), "i"), (7.8, low(st, yaw=230, LA=(.0, -.6, .3), RA=(-.3, -.4, .4), wd=(-.8, -.2, .5), LY=120, RY=160, look=(70, 0), **one)), (9, P(st, yaw=360 + st["yaw"], LY=360, RY=408)))
    c["hilt_breaker"] = strike(k["hilt_breaker"], st, P(st, yaw=60, tw=18, hip=(-.06, -.2, 0), RA=(-.1, .1, .3), wd=(-.95, .2, .1), g2w=1),
        P(st, yaw=-6, tw=-14, hip=(.22, -.2, 0), pitch=8, RA=(.86, .1, -.04), wd=(-.92, .3, .1), g2w=1, LF=(.5, 0, -.13), RH=38))
    seal = P(st, yaw=10, hip=(0, -.2, 0), bend=10, LA=(.42, .1, .22), RA=(.4, .02, -.16), wd=(.1, 1, 0), lc=.4, **one)
    c["shadow_clone"] = strike(k["shadow_clone"], st, seal, P(st, yaw=30, hip=(.06, -.2, 0), LA=(.95, .1, .1), RA=(-.3, -.4, .4), wd=(-.8, -.2, .5), lc=0, lpalm=.8, **STEP, **one), hold=3)
    c["falling_point"] = drop(k["falling_point"], st, air(st, bend=8, RA=(.42, .5, .0), wd=(.15, -.98, 0), LA=(.4, .5, .0), hip=(.05, .14, 0)),
        low(st, hip=(.12, -.44, 0), bend=36, RA=(.62, -.5, .0), wd=(.25, -.96, 0)))
    c["swallow_kicks"] = flurry(k["swallow_kicks"], st, (lift(st), front(st, -.5)), (lift(st, hip=(.08, -.04, 0)), front(st, .02)), (lift(st, RL=(.4, .0, .06), hip=(.1, -.02, 0)), front(st, .42, pitch=-24)))
    c["wall_kick"] = steps(k["wall_kick"], (0, st), (1.3, lift(st, RL=(.4, -.1, .06)), "o"), (2.15, front(st, .1), "l"), (3.6, front(st, .06, hip=(.1, .02, 0))),
        (5, tucked(st, pitch=-120, hip=(-.05, .1, 0), bend=36), "s"), (6.2, tucked(st, pitch=-270, hip=(-.05, .06, 0), bend=36), "l"), (7.4, low(st, pitch=-360), "o"), (9, P(st, pitch=-360)))
    c["crescent_kick"] = leap(k["crescent_kick"], st, tucked(st, yaw=-70, tw=-8), tucked(st, yaw=-190, tw=-10, RL=(.34, -.32, .42), RK=(.6, .3, .8)), air(st, yaw=-300, roll=-14, RL=(.86, .3, .1), RK=(.5, .4, .6), LL=(.1, -.6, -.1)),
        load=COIL, land=low(st, yaw=-330, LY=-360, RY=-310))
    c["crescent_kick"].keys[-1] = (c["crescent_kick"].keys[-1][0], P(st, yaw=st["yaw"] - 360, LY=-360, RY=st["RY"] - 360), "s")
    return c


def wrestler(k, st):
    c = {}
    c["forearm_smash"] = strike(k["forearm_smash"], st, P(st, yaw=60, tw=18, hip=(-.05, -.18, 0), RA=(-.3, .3, .4), LA=(.6, .1, .1), rc=1),
        P(st, yaw=-22, tw=-22, hip=(.2, -.17, 0), RA=(.5, .16, -.4), RP=(1, .1, .3), LA=(.1, -.4, -.2), rc=1, LF=(.46, 0, -.14), RH=36))
    wide = P(st, hip=(-.02, -.14, 0), bend=-2, LA=(.3, .3, -.9), RA=(.3, .3, .9), lc=0, rc=0)
    c["thunder_clap"] = strike(k["thunder_clap"], st, wide, P(st, yaw=14, hip=(.16, -.14, 0), bend=10, LA=(.8, .34, .16), RA=(.8, .34, -.16), LP=(.2, -.4, -1), RP=(.2, -.4, 1), lc=0, rc=0, **STEP))
    c["ground_stomp"] = strike(k["ground_stomp"], st, lift(st, RL=(.36, .0, .1), hip=(-.02, .02, 0), LA=(-.1, .5, -.6), RA=(-.1, .5, .6)),
        low(st, hip=(.1, -.36, 0), RF=(.34, 0, .2), LF=(-.2, 0, -.18), RH=0, LA=(.3, -.4, -.7), RA=(.3, -.4, .7)), hold=2.4)
    grab = P(st, yaw=12, pitch=14, hip=(.18, -.26, 0), bend=22, LA=(.8, -.2, -.1), RA=(.8, -.2, .1), lc=.5, rc=.5, **STEP)
    c["powerbomb"] = strike(k["powerbomb"], st, P(st, hip=(-.02, -.22, 0), LA=(.4, .1, -.5), RA=(.4, .1, .5), lc=.1, rc=.1), grab)
    high = P(st, yaw=4, hip=(.0, -.02, 0), bend=-14, LA=(.26, .92, -.16), RA=(.26, .92, .16), lc=.6, rc=.6, LF=(.2, 0, -.2), RF=(-.2, 0, .22), look=(0, 20))
    slam = low(st, yaw=4, hip=(.14, -.38, 0), bend=44, LA=(.7, -.66, -.14), RA=(.7, -.66, .14), LF=(.36, 0, -.22), look=(0, -10))
    c["powerbomb_slam"] = steps(k["powerbomb_slam"], (0, grab), (1.3, low(st, yaw=8, bend=34, LA=(.6, -.3, -.12), RA=(.6, -.3, .12))), (3.4, high, "o"), (5.2, P(high, bend=-18, LH=10, RH=16)), (7.05, slam, "i"), (8.6, slam), (10, st))
    c["chop_block"] = strike(k["chop_block"], st, low(st, yaw=20, pitch=10, RA=(.1, -.5, .3), LA=(.4, -.3, .1)),
        P(st, yaw=-30, pitch=48, hip=(.3, -.5, 0), bend=26, LA=(.4, -.5, .3), RA=(.2, -.7, .2), LF=(.5, 0, -.16), RF=(-.56, 0, .16), RH=55, look=(20, 20), **SQUAT))
    both = dict(LP=(.2, -.6, -1), RP=(.2, -.6, 1), lc=1, rc=1)
    c["double_axe_handle"] = strike(k["double_axe_handle"], st, P(st, hip=(-.04, .0, 0), bend=-18, LA=(.06, .92, .16), RA=(.06, .92, -.16), RH=20, look=(0, 12), **both),
        P(st, hip=(.2, -.28, 0), bend=36, LA=(.84, -.16, .16), RA=(.84, -.16, -.16), LF=(.46, 0, -.15), RH=36, **both))
    flex = P(st, yaw=12, hip=(0, -.12, 0), bend=-6, LA=(.1, .5, -.72), RA=(.1, .5, .72), LP=(0, -1, -.6), RP=(0, -1, .6), lc=1, rc=1)
    c["iron_body"] = steps(k["iron_body"], (0, st), (1.6, low(st, bend=34, LA=(.4, -.4, .3), RA=(.4, -.4, -.3), lc=1, rc=1), "o"), (3.4, flex, "o"), (5.6, P(flex, LA=(.14, .46, -.66), RA=(.14, .46, .66), bend=-9)), (8, st))
    c["elbow_drop"] = drop(k["elbow_drop"], st, air(st, bend=-8, RA=(.1, .8, .3), LA=(.4, .3, -.4), hip=(.05, .2, 0)),
        P(st, yaw=-46, pitch=40, hip=(.2, -.56, 0), bend=20, RA=(.3, -.34, -.1), RP=(.4, -1, .1), LA=(-.2, .2, -.8), LF=(.3, 0, -.3), RF=(-.5, 0, .1), RH=40, rc=1, LK=(1, .2, -.5), RK=(.6, -.2, .6)))
    c["stomp_combo"] = flurry(k["stomp_combo"], st, (lift(st), front(st, -.62)), (lift(st), front(st, -.5)), (lift(st, hip=(.1, -.02, 0)), lift(st, yaw=-20, hip=(.24, .04, 0), pitch=-12, RL=(.6, -.1, .02), LA=(.5, .1, -.3), RA=(.5, .1, .3))))
    c["mule_kick"] = strike(k["mule_kick"], st, lift(st, yaw=-120, pitch=20, LY=-120, look=(-100, 0)), backward(st))
    c["flying_heel_kick"] = leap(k["flying_heel_kick"], st, tucked(st, yaw=-55), tucked(st, yaw=-160, RL=(.34, -.3, .36), RK=(.6, .3, .8)), air(st, yaw=-255, roll=-30, RL=(.9, .22, .0), RK=(.4, .2, .8), LL=(.3, -.5, -.1), look=(-60, 0)),
        load=COIL, land=low(st, yaw=-330, LY=-360, RY=-320))
    c["flying_heel_kick"].keys[-1] = (c["flying_heel_kick"].keys[-1][0], P(st, yaw=st["yaw"] - 360, LY=-360, RY=st["RY"] - 360), "s")
    return c


def element(k, st):
    c = {}
    apart = P(st, hip=(-.04, -.18, 0), LA=(.2, .0, -.7), RA=(.2, .0, .7), lpalm=.6, rpalm=.6)
    both = P(st, yaw=8, hip=(.16, -.18, 0), LA=(.9, .06, .1), RA=(.9, .06, -.1), lpalm=1, rpalm=1, lc=0, rc=0, **STEP)
    c["steam_burst"] = strike(k["steam_burst"], st, apart, both)
    c["magma_fist"] = strike(k["magma_fist"], st, P(st, yaw=66, tw=20, hip=(-.06, -.36, 0), bend=26, RA=(-.1, -.7, .3), LA=(.6, .1, .1), rc=1, **SQUAT),
        P(st, yaw=-14, tw=-18, hip=(.22, -.14, 0), bend=0, RA=(.86, .34, -.08), LA=(-.1, -.4, -.3), rc=1, rpalm=0, LF=(.5, 0, -.13), RH=40),
        P(st, yaw=-22, tw=-22, hip=(.22, -.06, 0), bend=-8, RA=(.56, .78, -.1), LA=(-.1, -.4, -.3), rc=1, rpalm=0, LF=(.5, 0, -.13), RH=44))
    c["flame_dash"] = strike(k["flame_dash"], st, low(st, yaw=30, pitch=12, LA=(-.5, -.4, -.3), RA=(-.5, -.4, .3)),
        P(st, yaw=-44, pitch=26, hip=(.2, -.24, 0), bend=14, LA=(-.6, -.3, -.4), RA=(-.1, -.5, .2), LF=(.44, 0, -.14), RF=(-.5, 0, .14), RH=50, look=(24, 14)))
    pull = P(st, yaw=20, hip=(.12, -.18, 0), LA=(.94, .1, .06), RA=(.5, -.1, -.1), lpalm=.9, lc=.1, **STEP)
    c["undertow"] = strike(k["undertow"], st, P(st, yaw=40, hip=(-.05, -.2, 0), LA=(.2, .0, -.1), RA=(.1, -.3, .4)), pull)
    c["undertow_flip"] = steps(k["undertow_flip"], (0, pull), (1.6, P(st, yaw=60, tw=16, hip=(-.04, -.26, 0), LA=(.3, -.2, .1), RA=(.2, -.3, .4)), "o"),
        (3.6, P(st, yaw=70, tw=20, hip=(.0, -.1, 0), bend=-10, LA=(.0, .95, .0), RA=(-.1, .8, .4), look=(0, 14)), "s"),
        (6.9, P(st, yaw=100, tw=30, hip=(-.1, -.34, 0), bend=20, LA=(-.6, -.3, .4), RA=(-.7, -.3, .5), look=(30, 0), **SQUAT), "i"), (7.9, P(st, yaw=100, tw=30, hip=(-.1, -.32, 0), bend=20, LA=(-.6, -.3, .4), RA=(-.7, -.3, .5), look=(30, 0), **SQUAT)), (9, st))
    c["rock_ram"] = strike(k["rock_ram"], st, P(st, yaw=56, tw=14, hip=(-.05, -.34, 0), bend=20, LA=(.5, -.5, .1), RA=(.1, -.6, .3), lc=1, rc=1, lpalm=0, rpalm=0, **SQUAT),
        P(st, yaw=-10, tw=-14, hip=(.2, -.28, 0), RA=(.94, .06, -.06), LA=(.1, -.3, -.2), rc=1, lc=1, lpalm=0, rpalm=0, LF=(.5, 0, -.14), RH=36))
    c["ice_patch"] = strike(k["ice_patch"], st, P(st, hip=(-.04, -.04, 0), bend=-8, LA=(.3, .6, -.2), RA=(.3, .6, .2)),
        low(st, yaw=10, LA=(.66, -.5, .02), RA=(.66, -.5, .0), lpalm=0, rpalm=0, lc=0, rc=0), hold=2.6)
    c["geyser"] = strike(k["geyser"], st, low(st, LA=(.4, -.7, .0), RA=(.4, -.7, .0), lpalm=0, rpalm=0),
        P(st, hip=(.0, .0, 0), bend=-10, LA=(.4, .82, -.1), RA=(.4, .82, .1), lpalm=.4, rpalm=.4, lc=0, rc=0, RH=16, look=(0, 8)), hold=2.6)
    c["ember_steps"] = flurry(k["ember_steps"], st, (lift(st), front(st, -.4)), (other_lift(st), other(st, .0)), (lift(st, hip=(.14, -.02, 0)), front(st, .3, hip=(.24, -.02, 0), pitch=-20)))
    c["air_cannon"] = strike(k["air_cannon"], st, lift(st, yaw=30, RL=(-.3, -.6, .2), RK=(1, -.2, .2)), front(st, .16, pitch=-18), hold=2)
    c["phoenix_kick"] = leap(k["phoenix_kick"], st, tucked(st, yaw=-70, LA=(-.2, .3, -.8), RA=(-.2, .3, .8)), tucked(st, yaw=-190, RL=(.34, -.28, .42), RK=(.6, .3, .8), LA=(-.1, .2, -.7), RA=(-.1, .2, .7)), air(st, yaw=-300, roll=-12, RL=(.92, .14, .06), RK=(.5, .3, .7), LL=(.0, -.7, -.1), LA=(-.3, .3, -.8), RA=(-.3, .3, .8)),
        load=COIL, land=low(st, yaw=-330, LY=-360, RY=-310))
    c["phoenix_kick"].keys[-1] = (c["phoenix_kick"].keys[-1][0], P(st, yaw=st["yaw"] - 360, LY=-360, RY=st["RY"] - 360), "s")
    return c


def soldier(k, st):
    c = {}
    bare = P(st, g2w=0, LA=(.5, .02, .06), RA=(.36, -.06, -.14), rc=1, lc=1, wd=(1, 0, 0))
    toss = P(bare, yaw=56, tw=14, RA=(-.2, .3, .3), LA=(.7, .1, .1))
    c["flash_pop"] = steps(k["flash_pop"], (0, bare), (.5, P(bare, yaw=48, tw=10, hip=(-.02, -.12, 0), RA=(.1, .2, .1), look=(0, -8)), "o"), (1.1, P(bare, yaw=-6, tw=-12, hip=(.13, -.12, 0), RA=(.86, .2, -.04), LA=(.1, .5, .3), rc=.1, look=(-30, -14), **STEP), "l"),
        (3.2, P(bare, yaw=-6, tw=-12, hip=(.12, -.12, 0), RA=(.8, .16, -.04), LA=(.1, .5, .3), rc=.1, look=(-30, -14), **STEP)), (6, bare))
    c["rifle_sweep"] = strike(k["rifle_sweep"], st, low(st, yaw=80, tw=22, g2w=0, RA=(-.2, -.4, .7), wd=(-.5, -.2, .85), LA=(.4, -.3, .1)),
        low(st, yaw=-4, tw=-12, hip=(.12, -.46, 0), g2w=0, RA=(.74, -.52, .02), wd=(.95, -.3, .0), LA=(.1, -.5, -.4)),
        low(st, yaw=-44, tw=-22, hip=(.12, -.44, 0), g2w=0, RA=(.3, -.5, -.7), wd=(.1, -.2, -.97), LA=(-.2, -.5, -.3)))
    grab = P(bare, yaw=14, hip=(.17, -.15, 0), bend=12, LA=(.84, .12, .0), RA=(.8, .04, .05), lc=.6, rc=.6, **STEP)
    c["combat_throw"] = strike(k["combat_throw"], bare, P(bare, hip=(-.02, -.18, 0), LA=(.4, .1, -.3), RA=(.3, .0, .2), lc=.1, rc=.1), grab)
    c["combat_slam"] = steps(k["combat_slam"], (0, grab), (1.2, lift(grab, LA=(.6, .1, .1), RA=(.6, .0, .0)), "o"), (1.8, lift(grab, yaw=-14, hip=(.24, .0, 0), RL=(.56, -.08, .0), LA=(.56, .1, .1), RA=(.56, .0, .0)), "l"),
        (3.8, P(bare, yaw=-120, hip=(.08, -.26, 0), bend=34, LA=(.4, .3, .4), RA=(.3, .4, .5), LY=-90, RY=-60, lc=.8, rc=.8, look=(-60, 0)), "s"),
        (6.9, low(bare, yaw=-190, hip=(.1, -.36, 0), bend=46, LA=(.6, -.6, .1), RA=(.6, -.6, -.1), LY=-150, RY=-120, look=(-70, 0)), "i"), (7.8, low(bare, yaw=-190, bend=44, LA=(.6, -.6, .1), RA=(.6, -.6, -.1), LY=-150, RY=-120, look=(-70, 0))), (9, P(bare, yaw=bare["yaw"] - 360, LY=-360, RY=bare["RY"] - 360)), weapon=None)
    c["claymore"] = steps(k["claymore"], (0, bare), (1.7, low(bare, yaw=10, hip=(.08, -.5, 0), bend=46, RA=(.56, -.8, .0), LA=(.3, -.6, -.1), look=(0, -10)), "o"), (2.4, low(bare, yaw=10, hip=(.06, -.48, 0), bend=44, RA=(.5, -.78, .0), rc=.1, LA=(.3, -.6, -.1))),
        (3.8, air(bare, pitch=-10, LA=(.5, .2, -.4), RA=(.5, .1, .4)), "o"), (5.6, low(bare, hip=(-.02, -.3, 0)), "o"), (8, bare))
    c["breaching_charge"] = strike(k["breaching_charge"], bare, P(bare, yaw=52, tw=14, hip=(-.04, -.16, 0), RA=(.05, .0, .2)), P(bare, yaw=-10, tw=-14, hip=(.2, -.16, 0), RA=(.95, .08, -.06), rc=0, rpalm=1, LF=(.48, 0, -.13), RH=36),
        P(bare, yaw=30, hip=(-.06, -.2, 0), bend=20, RA=(.3, .3, -.3), LA=(.4, .3, .3), look=(-20, -14)), hold=2)
    c["airstrike"] = strike(k["airstrike"], bare, toss, P(bare, yaw=-12, tw=-16, hip=(.16, -.12, 0), RA=(.9, .3, -.05), LA=(.2, -.3, -.1), rc=.1, **STEP), P(bare, yaw=30, hip=(.0, -.08, 0), LA=(.14, .4, .2), RA=(.9, .1, .1), look=(-10, 4)), hold=3)
    c["boot_stomp"] = strike(k["boot_stomp"], st, lift(st, RL=(.42, .02, .06), hip=(.04, .0, 0)), front(st, -.8, hip=(.22, -.1, 0), pitch=-2, RL=(.6, -.8, .02)), hold=1.6)
    c["drill_kicks"] = flurry(k["drill_kicks"], st, (lift(st), front(st, -.55)), (other_lift(st), other(st, -.45)), (lift(st, hip=(.12, -.04, 0)), lift(st, yaw=-18, hip=(.26, .03, 0), pitch=-10, RL=(.62, -.08, .02))))
    c["door_kick"] = strike(k["door_kick"], st, lift(st, RL=(.3, .04, .08), hip=(-.02, -.08, 0), pitch=-8, bend=18), front(st, .1, hip=(.26, -.03, 0), pitch=-20))
    c["paratrooper_drop"] = leap(k["paratrooper_drop"], st, air(st, hip=(.02, .14, 0)), air(st, pitch=-24, hip=(.04, .14, 0), LL=(.8, -.44, -.1), RL=(.8, -.44, .1), bend=26))
    return c


def mo(k, st):
    c = {}
    collar = dict(LA=(.72, .34, .16), LP=(.3, .0, -1), lc=.8)
    dig = P(st, yaw=52, tw=14, hip=(.12, -.24, 0), bend=20, RA=(.1, -.6, .1), **collar, **STEP)
    rip = P(st, yaw=8, tw=-10, hip=(.2, -.14, 0), bend=12, RA=(.68, .16, -.14), RP=(.1, -1, .2), **collar, **STEP)
    c["dirty_boxing"] = flurry(k["dirty_boxing"], st, (P(dig, hip=(.06, -.2, 0)), rip), (dig, P(rip, RA=(.66, .34, -.12), hip=(.21, -.1, 0))))
    c["teep_kick"] = strike(k["teep_kick"], st, lift(st, pitch=-6, RL=(.34, -.12, .06)), front(st, .02, hip=(.28, .0, 0), pitch=-24, LH=16))
    c["spinning_hammerfist"] = strike(k["spinning_hammerfist"], st, P(st, yaw=170, hip=(.04, -.24, 0), RA=(.2, .3, .5), LA=(.3, -.1, .1), LY=60, RY=150, look=(60, 0)),
        P(st, yaw=330, tw=-16, hip=(.2, -.2, 0), bend=22, RA=(.84, .14, -.1), LA=(-.1, -.4, -.3), LF=(.44, 0, -.14), LY=330, RY=390, RH=34, look=(0, 0)), P(st, yaw=326, tw=-20, hip=(.2, -.3, 0), bend=32, RA=(.74, -.4, -.1), LA=(-.1, -.4, -.3), LF=(.44, 0, -.14), LY=330, RY=390, RH=34))
    c["spinning_hammerfist"].keys[-1] = (c["spinning_hammerfist"].keys[-1][0], P(st, yaw=360 + st["yaw"], LY=360, RY=360 + st["RY"]), "s")
    # The stance: down on his toes with both hands in front, rocking until a key comes.
    crab = P(st, yaw=14, pitch=16, hip=(.0, -.5, 0), bend=34, LA=(.62, -.14, -.12), RA=(.5, -.22, .12), LP=(-.2, -.6, -1), RP=(-.2, -.6, 1), LF=(.3, 0, -.24), RF=(-.3, 0, .24), LH=12, RH=40, look=(0, 6), lc=.25, rc=.25, **SQUAT)
    rock = [(1.4 + i * 1.5, P(crab, hip=(.0, -.5 + .018 * (i % 2), .03 * (1 if i % 4 < 2 else -1)), LA=(.62, -.14 + .05 * (i % 2), -.12), RA=(.5, -.17 - .05 * (i % 2), .12)), "s") for i in range(9)]
    c["sprawl_stance"] = steps(k["sprawl_stance"], (0, st), (.9, P(crab, hip=(.0, -.54, 0)), "o"), *rock, (15, crab), (17, st))
    ducked = dict(LF=(.36, 0, -.22), RF=(-.32, 0, .22), LH=6, RH=44)
    c["low_jab"] = steps(k["low_jab"], (0, crab), (.55, P(crab, yaw=20, LA=(.34, .0, -.06)), "o"),
        (1.15, P(crab, yaw=48, tw=12, hip=(.1, -.5, 0), LA=(.96, -.22, .06), LP=(-.1, -.5, -1), RA=(.32, .12, -.1), lc=1, rc=1, **ducked), "l"), (2.2, P(crab, yaw=46, tw=12, hip=(.1, -.5, 0), LA=(.94, -.22, .06), RA=(.32, .12, -.1), lc=1, rc=1, **ducked)), (4, st))
    c["low_cross"] = steps(k["low_cross"], (0, crab), (.6, P(crab, yaw=56, tw=16, hip=(-.02, -.5, 0), RA=(.1, -.1, .2), LA=(.5, .1, .1), rc=1), "o"),
        (1.2, P(crab, yaw=-16, tw=-20, hip=(.2, -.49, 0), pitch=20, RA=(.98, -.24, -.06), RP=(-.1, -.4, 1), LA=(.26, .16, .16), lc=1, rc=1, **ducked), "l"), (2.8, P(crab, yaw=-16, tw=-20, hip=(.2, -.49, 0), pitch=20, RA=(.96, -.24, -.06), RP=(-.1, -.4, 1), LA=(.26, .16, .16), lc=1, rc=1, **ducked)), (5, st))
    c["low_hammerfist"] = strike(k["low_hammerfist"], crab, P(crab, yaw=66, tw=24, hip=(-.04, -.38, 0), pitch=2, bend=6, RA=(-.05, .86, .4), RP=(-.4, .2, 1), LA=(.6, .1, .0), rc=1),
        P(crab, yaw=-18, tw=-22, hip=(.24, -.52, 0), pitch=22, bend=44, RA=(.74, -.56, -.04), RP=(.0, .1, 1), LA=(.1, -.3, -.3), rc=1, LF=(.46, 0, -.2), RF=(-.34, 0, .2), RH=52))
    c["low_hammerfist"].keys[-1] = (c["low_hammerfist"].keys[-1][0], st, "s")
    prop = dict(LF=(.1, 0, -.1), LY=-46, LH=0, Rb=1, LK=(1, .1, -.5))
    c["ankle_kick"] = steps(k["ankle_kick"], (0, crab), (.6, P(crab, yaw=30, RL=(.05, -.56, .3), RK=(.6, .1, .9), **prop), "o"),
        (1.15, P(crab, yaw=-34, hip=(.06, -.44, 0), pitch=-8, bend=30, RL=(.94, -.52, .06), RH=-8, LA=(.4, -.1, -.2), RA=(-.2, -.5, .5), **prop), "l"), (2.7, P(crab, yaw=-40, hip=(.06, -.44, 0), pitch=-8, bend=30, RL=(.88, -.5, -.1), RH=-8, LA=(.4, -.1, -.2), RA=(-.2, -.5, .5), **prop)), (5, st))
    c["low_sweep"] = steps(k["low_sweep"], (0, crab), (1.3, P(crab, yaw=70, tw=14, hip=(-.02, -.5, 0), RL=(-.3, -.6, .62), RK=(.3, .2, 1), LA=(.4, -.7, -.1), RA=(-.2, .1, .5), **prop), "o"),
        (2.2, P(crab, yaw=-20, hip=(.04, -.5, 0), pitch=-6, bend=36, RL=(.97, -.44, .14), RK=(.5, .6, .6), RH=-6, LA=(.1, -.8, -.4), RA=(-.3, -.1, .6), **prop), "l"),
        (3.6, P(crab, yaw=-78, hip=(.04, -.48, 0), pitch=-4, bend=34, RL=(.66, -.46, -.62), RK=(.5, .6, .4), RH=-6, LA=(.1, -.8, -.4), RA=(-.3, -.1, .6), **{**prop, "LY": -90}), "o"), (5, P(crab, yaw=0, RL=(.2, -.5, .2), **prop)), (7, st))
    c["rising_high_kick"] = steps(k["rising_high_kick"], (0, crab), (1.4, P(crab, yaw=40, tw=10, hip=(.02, -.52, 0), LA=(.5, .0, .1)), "o"),
        (2.4, P(st, yaw=20, hip=(.08, -.2, 0), bend=6, RL=(.1, -.3, .56), RK=(.6, .5, .8), LF=(.16, 0, -.08), LY=-20, Rb=1, LA=(.4, .2, .1), RA=(-.3, -.4, .5)), "s"),
        (3.25, P(st, yaw=-52, tw=-14, hip=(.2, .02, 0), roll=-24, bend=-4, RL=(.8, .74, .06), RK=(.6, .3, .7), LF=(.16, 0, -.08), LY=-80, LH=24, Rb=1, LA=(.2, .1, -.5), RA=(-.5, -.3, .5)), "l"),
        (4.7, P(st, yaw=-84, tw=-16, hip=(.18, .0, 0), roll=-20, bend=-2, RL=(.6, .58, -.5), RK=(.6, .3, .5), LF=(.16, 0, -.08), LY=-98, LH=18, Rb=1, LA=(.2, .1, -.5), RA=(-.5, -.3, .5)), "o"),
        (6.2, P(st, yaw=0, hip=(.06, -.14, 0), RL=(.2, -.6, .2), LF=(.16, 0, -.08), LY=-20, Rb=1)), (8, st))
    c["guard_splitter"] = strike(k["guard_splitter"], st, P(st, yaw=58, tw=16, hip=(-.02, -.4, 0), bend=30, RA=(.0, -.76, .06), **SQUAT),
        P(st, yaw=-6, tw=-14, hip=(.2, -.14, 0), bend=2, RA=(.7, .34, -.16), RP=(.1, -1, .1), LA=(.3, -.05, .1), LF=(.46, 0, -.15), RH=38), P(st, yaw=-14, tw=-18, hip=(.2, -.04, 0), bend=-10, RA=(.4, .86, -.14), RP=(.4, -.7, .2), LA=(.3, -.05, .1), LF=(.46, 0, -.15), RH=44))
    shot = low(st, yaw=10, pitch=26, hip=(.12, -.46, 0), bend=24, LA=(.7, -.4, -.2), RA=(.7, -.4, .2), lc=.2, rc=.2)
    c["fake_shot"] = steps(k["fake_shot"], (0, st), (1.6, shot, "o"), (3.0, shot), (4.2, P(st, yaw=-6, tw=-22, hip=(.08, -.36, 0), bend=22, LA=(.05, -.4, -.6), LP=(-.1, -.3, -1), RA=(.36, .2, -.2)), "s"),
        (5.15, P(st, yaw=66, tw=20, hip=(.22, -.12, 0), LA=(.82, .3, .24), LP=(.3, .0, -1), RA=(.36, .1, -.2), LF=(.46, 0, -.15), LH=20, LY=30), "l"), (7, P(st, yaw=84, tw=26, hip=(.2, -.1, 0), LA=(.44, .36, .66), LP=(.4, .0, -1), RA=(.36, .1, -.2), LF=(.46, 0, -.15), LH=24, LY=36), "o"), (10, st))
    kneel = P(st, yaw=20, hip=(.16, -.56, 0), bend=44, LA=(.4, -.3, .1), RA=(.1, .4, .2), LF=(.3, 0, -.22), RF=(-.3, 0, .16), RH=50, LK=(1, .3, -.5), RK=(.8, -.5, .3), look=(0, -16))
    c["ground_and_pound"] = flurry(k["ground_and_pound"], st, (kneel, P(kneel, yaw=-14, tw=-16, RA=(.62, -.76, -.04), LA=(.1, .3, .1))), (P(kneel, yaw=-14, tw=-16, LA=(.1, .5, -.1), RA=(.3, -.5, .0)), P(kneel, yaw=46, tw=16, LA=(.62, -.76, .04), RA=(.1, .3, .2))))
    c["switch_kicks"] = flurry(k["switch_kicks"], st, (lift(st, RL=(.0, -.5, .5), RK=(.5, .1, 1)), side(st, .02, yaw=-46, roll=-12)), (other_lift(st), other(st, .05)), (lift(st, hip=(.12, -.05, 0), RL=(.0, -.4, .5), RK=(.5, .1, 1)), side(st, .2, yaw=-50, roll=-16, hip=(.26, -.03, 0))))
    c["spinning_back_kick"] = strike(k["spinning_back_kick"], st, lift(st, yaw=-130, pitch=22, LY=-130, look=(-100, 0)), backward(st, RL=(.97, .04, .04)))
    c["flying_switch_knee"] = leap(k["flying_switch_knee"], st, air(st, LL=(.56, -.2, -.05), RL=(-.2, -.8, .1)), air(st, yaw=-18, pitch=-8, hip=(.16, .16, 0), LL=(-.42, -.8, -.08), RL=(.58, -.1, .04), RK=(1, .6, 0), LA=(.3, .2, -.3), RA=(-.4, -.4, .4)))
    return c


def sami(k, st):
    c = {}
    right = P(st, yaw=-10, tw=-16, hip=(.14, -.17, 0), RA=(.92, .1, -.1), LA=(.4, .06, .14), **STEP)
    left = P(st, yaw=54, tw=14, hip=(.15, -.17, 0), LA=(.92, .1, .12), RA=(.4, .04, -.12), **STEP)
    c["brass_flurry"] = flurry(k["brass_flurry"], st, (P(st, yaw=50, tw=12, RA=(.1, .0, .1)), right), (P(right, LA=(.2, .0, .0)), left), (P(st, yaw=66, tw=20, hip=(.06, -.24, 0), RA=(-.1, -.1, .4)), P(right, yaw=-24, hip=(.22, -.18, 0), RA=(.9, .24, -.2), LF=(.48, 0, -.15))))
    c["hubcap_roll"] = strike(k["hubcap_roll"], st, low(st, yaw=60, tw=14, RA=(-.5, -.5, .3), LA=(.4, -.2, .1), rc=.4), low(st, yaw=-10, tw=-14, hip=(.14, -.46, 0), bend=36, RA=(.76, -.6, -.04), LA=(.0, -.4, -.4), rc=0), hold=2)
    sit = P(st, yaw=-30, pitch=-34, hip=(.1, -.3, 0), bend=20, Lb=1, Rb=1, LL=(.66, -.3, -.12), RL=(.96, -.02, .06), LK=(1, .7, 0), LA=(-.4, -.5, -.4), RA=(-.5, -.5, .4), RH=-10, LH=0)
    c["hood_slide"] = strike(k["hood_slide"], st, low(st, yaw=20, pitch=8, LA=(.3, -.3, -.2), RA=(-.2, -.4, .3)), sit, low(st), hold=1.6)
    grab = P(st, yaw=16, hip=(.17, -.15, 0), bend=10, LA=(.84, .14, .04), RA=(.8, .1, .0), **STEP)
    c["collar_crusher"] = strike(k["collar_crusher"], st, P(st, hip=(-.02, -.16, 0), LA=(.36, .1, -.3), RA=(.3, .1, .3)), grab)
    c["collar_headbutt"] = steps(k["collar_headbutt"], (0, grab), (1.2, P(grab, bend=-20, hip=(.08, -.1, 0), LA=(.9, .06, .04), RA=(.88, .02, .0), look=(0, 20)), "o"), (2.1, P(grab, bend=30, hip=(.24, -.14, 0), pitch=12, LA=(.52, .1, .1), RA=(.5, .06, -.06), look=(0, -20)), "l"),
        (3.4, P(grab, bend=-14, hip=(.1, -.1, 0), LA=(.86, .06, .04), RA=(.84, .02, .0), look=(0, 14)), "s"), (4.3, P(grab, bend=32, hip=(.24, -.14, 0), pitch=12, LA=(.52, .1, .1), RA=(.5, .06, -.06), look=(0, -20)), "l"),
        (5.9, P(st, yaw=50, tw=14, hip=(.0, -.2, 0), LA=(.4, .1, .2), RA=(.3, .0, .0))), (7.05, P(st, yaw=-10, hip=(.26, -.2, 0), pitch=10, LA=(.94, .0, .05), RA=(.92, -.05, -.05), LF=(.54, 0, -.15), RH=42), "l"), (8, P(st, yaw=-10, hip=(.25, -.2, 0), pitch=9, LA=(.92, .0, .05), RA=(.9, -.05, -.05), LF=(.54, 0, -.15), RH=42)), (9, st))
    bar = P(st, wd=(.5, .85, 0))
    c["crowbar"] = strike(k["crowbar"], bar, P(st, yaw=54, tw=16, hip=(-.04, -.12, 0), RA=(-.1, .7, .4), wd=(-.8, .5, .2), LA=(.6, .1, .1)), P(st, yaw=-10, tw=-14, hip=(.2, -.22, 0), bend=22, RA=(.8, .0, -.1), wd=(.9, -.4, 0), LA=(.0, -.4, -.3), LF=(.46, 0, -.15), RH=36),
        P(st, yaw=40, tw=16, hip=(.12, -.2, 0), bend=10, RA=(.6, .1, .4), wd=(.6, .3, .74), LA=(.0, -.4, -.3), LF=(.46, 0, -.15), RH=30), weapon="blade")
    c["nitro"] = steps(k["nitro"], (0, st), (1.6, low(st, LA=(.3, -.3, .2), RA=(.3, -.3, -.2)), "o"), (3.2, P(st, hip=(.0, -.06, 0), bend=-14, LA=(-.2, -.5, -.6), RA=(-.2, -.5, .6), look=(0, 16)), "o"), (4.8, P(st, hip=(.02, -.08, 0), bend=-12, LA=(-.2, -.46, -.62), RA=(-.2, -.46, .62), look=(0, 14))), (7, st))
    c["tire_drop"] = strike(k["tire_drop"], st, low(st, LA=(.4, -.5, -.3), RA=(.4, -.5, .3), lc=.3, rc=.3), P(st, hip=(.02, .0, 0), bend=-12, LA=(.4, .86, -.2), RA=(.4, .86, .2), lc=.2, rc=.2, RH=20, look=(0, 14)), low(st, hip=(.08, -.26, 0), LA=(.7, -.3, -.1), RA=(.7, -.3, .1)), hold=2.2)
    c["street_kicks"] = flurry(k["street_kicks"], st, (lift(st), front(st, -.55)), (other_lift(st), other(st, -.4)), (lift(st, hip=(.12, -.04, 0)), lift(st, yaw=-18, hip=(.26, .03, 0), pitch=-10, RL=(.62, -.08, .02), LA=(.5, .2, .1), RA=(.5, .2, -.1))))
    c["exhaust_kick"] = strike(k["exhaust_kick"], st, lift(st, yaw=-30, RL=(.3, -.1, .14), LY=-50), side(st, .1))
    c["burnout"] = leap(k["burnout"], st, tucked(st, yaw=-70), tucked(st, yaw=-190, RL=(.34, -.3, .42), RK=(.6, .3, .8)), air(st, yaw=-296, roll=-16, RL=(.9, .12, .06), RK=(.5, .3, .7), LL=(.2, -.5, -.1)), load=COIL, land=low(st, yaw=-330, LY=-360, RY=-316))
    c["burnout"].keys[-1] = (c["burnout"].keys[-1][0], P(st, yaw=st["yaw"] - 360, LY=-360, RY=st["RY"] - 360), "s")
    return c


def rabaa(k, st):
    c = {}
    cast = P(st, yaw=-8, tw=-12, hip=(.14, -.12, 0), RA=(.94, .1, -.06), LA=(.1, -.3, .2), rpalm=1, rc=0, lpalm=.2, **STEP)
    back = P(st, yaw=62, tw=14, hip=(-.05, -.14, 0), RA=(-.1, .1, .4), LA=(.76, .1, .1), rc=.5)
    c["binding_rune"] = steps(k["binding_rune"], (0, st), (.5, P(st, LA=(.6, .1, -.4), RA=(.5, .1, .4)), "o"), (1.1, P(st, yaw=10, hip=(.12, -.12, 0), LA=(.86, .1, .1), RA=(.86, .06, -.1), rpalm=.4, lpalm=.4, lc=.8, rc=.8, **STEP), "l"), (3.4, P(st, yaw=10, hip=(.11, -.12, 0), LA=(.8, .1, .12), RA=(.8, .06, -.12), lc=1, rc=1, **STEP)), (6, st))
    c["serpent_rune"] = strike(k["serpent_rune"], st, P(back, hip=(-.05, -.2, 0), RA=(-.3, -.4, .4)), low(st, yaw=-6, tw=-12, hip=(.12, -.42, 0), RA=(.8, -.56, -.04), LA=(.0, -.3, -.4), rc=0, rpalm=.2), hold=2.2)
    c["dragon_ride"] = strike(k["dragon_ride"], st, low(st, yaw=30, pitch=8, RA=(.1, -.3, .3), LA=(.5, .0, .1)), P(st, yaw=-26, tw=-14, pitch=20, hip=(.2, .04, 0), Lb=1, Rb=1, RA=(.95, .1, -.04), LA=(-.4, .1, -.6), LL=(.1, -.7, -.12), RL=(-.6, -.6, .14), rc=0, rpalm=.8), low(st), hold=1.6)
    lifted = P(st, yaw=16, hip=(.02, -.06, 0), bend=-8, RA=(.7, .62, -.05), LA=(.4, .3, .1), rpalm=.6, lpalm=.5, rc=.3, look=(0, 14))
    c["levitate_slam"] = strike(k["levitate_slam"], st, back, P(cast, rc=.4))
    c["levitate_drop"] = steps(k["levitate_drop"], (0, P(cast, rc=.4)), (2.4, lifted, "s"), (4.8, P(lifted, RA=(.6, .8, -.05), bend=-12)), (5.6, P(lifted, RA=(.56, .82, -.05), bend=-13)), (7.0, low(st, yaw=-4, hip=(.1, -.34, 0), bend=34, RA=(.72, -.6, -.05), LA=(.1, -.3, -.4), rc=.1), "i"), (8.4, low(st, yaw=-4, hip=(.1, -.33, 0), bend=33, RA=(.72, -.58, -.05), LA=(.1, -.3, -.4), rc=.1)), (10, st))
    c["seal_breaker"] = strike(k["seal_breaker"], st, back, P(cast, hip=(.24, -.16, 0), pitch=6, LF=(.52, 0, -.12), RH=40))
    cross = P(st, yaw=10, hip=(0, -.12, 0), bend=12, LA=(.4, .16, .4), RA=(.4, .1, -.4), lpalm=.3, rpalm=.3)
    # It is exhausting, which is the opponent's chance.
    spent = P(st, yaw=24, hip=(-.04, -.22, 0), bend=30, LA=(.3, -.62, -.1), RA=(.3, -.62, .1), RH=26, look=(0, -22), lc=.5, rc=.5)
    c["soul_swap"] = steps(k["soul_swap"], (0, st), (3.2, cross, "s"), (4.2, P(st, yaw=20, hip=(0, -.04, 0), bend=-10, LA=(.2, .3, -.86), RA=(.2, .3, .86), lpalm=.8, rpalm=.8, lc=0, rc=0), "o"), (5.4, P(st, yaw=20, hip=(0, -.05, 0), bend=-8, LA=(.2, .26, -.84), RA=(.2, .26, .84), lpalm=.8, rpalm=.8, lc=0, rc=0)),
        (7.2, spent, "s"), (9.0, P(spent, bend=36, hip=(-.04, -.26, 0))), (10.8, spent), (14, st))
    c["falling_star"] = strike(k["falling_star"], st, P(st, hip=(-.02, -.04, 0), bend=-12, LA=(.3, .92, -.06), RA=(.2, -.3, .3), look=(0, 16)), P(st, hip=(.0, -.02, 0), bend=-12, LA=(.34, .92, -.06), RA=(.2, -.3, .3), look=(0, 16)), P(st, yaw=50, hip=(.12, -.26, 0), bend=22, LA=(.78, -.36, .1), RA=(.1, -.3, .3), **STEP), hold=2.2)
    c["dancing_sparks"] = flurry(k["dancing_sparks"], st, (lift(st), front(st, -.35)), (lift(st, yaw=-20), side(st, .1, yaw=-54, roll=-14)), (lift(st, hip=(.12, -.03, 0), RL=(.36, .0, .06)), front(st, .4, pitch=-22, hip=(.22, -.02, 0))))
    c["repel"] = strike(k["repel"], st, lift(st, RL=(.3, -.05, .08)), front(st, .1, hip=(.22, -.02, 0), pitch=-18, LA=(-.2, .3, -.7), RA=(-.3, .2, .7)))
    c["dragon_tail"] = leap(k["dragon_tail"], st, tucked(st, pitch=95, bend=44, look=(0, -30)), tucked(st, pitch=215, bend=46, look=(0, -30)), air(st, pitch=330, bend=8, RL=(.92, .2, .02), LL=(.3, -.4, -.1), RH=-10), load=dict(pitch=14, bend=38), land=low(st, pitch=360))
    c["dragon_tail"].keys[-1] = (c["dragon_tail"].keys[-1][0], P(st, pitch=360), "s")
    return c


def abumeshal(k, st):
    c = {}
    c["stun_baton"] = strike(k["stun_baton"], st, P(st, yaw=56, tw=14, hip=(-.02, -.14, 0), RA=(.1, .0, .3), wd=(.6, .7, .3)), P(st, yaw=-10, tw=-16, hip=(.17, -.15, 0), RA=(.9, .08, -.06), wd=(.99, .08, 0), LA=(.0, -.3, -.2), **STEP))
    c["laser_sweep"] = strike(k["laser_sweep"], st, low(st, yaw=70, tw=20, RA=(.0, -.3, .75), wd=(-.1, -.2, .97), LA=(.4, -.3, .1)), low(st, yaw=4, tw=-8, hip=(.08, -.42, 0), RA=(.78, -.36, .0), wd=(.95, -.3, .05), LA=(.1, -.4, -.4)),
        low(st, yaw=-36, tw=-20, hip=(.08, -.4, 0), RA=(.4, -.34, -.66), wd=(.25, -.26, -.93), LA=(-.1, -.4, -.4)))
    pull = P(st, yaw=-4, tw=-10, hip=(.12, -.13, 0), RA=(.92, .1, -.04), wd=(1, .1, 0), LA=(.3, .0, .2), rc=.1, **STEP)
    c["magnet_grab"] = strike(k["magnet_grab"], st, P(st, yaw=50, tw=12, hip=(-.05, -.14, 0), RA=(.1, .1, .2), wd=(1, .2, 0), LA=(.6, .1, .1)), pull, weapon="gun")
    held = P(st, yaw=14, hip=(.02, -.1, 0), bend=-6, RA=(.6, .7, -.06), wd=(.6, .8, 0), LA=(.3, .1, .2), look=(0, 12))
    c["magnet_slam"] = steps(k["magnet_slam"], (0, pull), (1.4, P(st, yaw=40, hip=(-.04, -.18, 0), RA=(.5, .1, .1), wd=(1, .2, 0), LA=(.4, .0, .2)), "o"), (3.6, held, "o"), (4.6, P(held, bend=-10)), (6.9, low(st, yaw=-6, hip=(.14, -.38, 0), bend=40, RA=(.7, -.64, -.04), wd=(.7, -.7, 0), LA=(.0, -.4, -.4)), "i"), (7.9, low(st, yaw=-6, hip=(.13, -.37, 0), bend=38, RA=(.7, -.62, -.04), wd=(.7, -.7, 0), LA=(.0, -.4, -.4))), (9, st), weapon="gun")
    wall = P(st, yaw=20, hip=(-.04, -.2, 0), bend=14, LA=(.6, .16, .1), RA=(.56, .1, -.16), lpalm=1, rpalm=1, lc=0, rc=0, wd=(1, 0, 0))
    c["energy_shield"] = steps(k["energy_shield"], (0, st), (.9, wall, "o"), (6.6, P(wall, hip=(-.05, -.21, 0))), (9, st), weapon=None)
    c["shield_burst"] = strike(k["shield_burst"], wall, P(wall, hip=(-.06, -.28, 0), bend=26, LA=(.3, .1, .2), RA=(.3, .1, -.2)), P(st, yaw=10, hip=(.1, -.1, 0), bend=-8, LA=(.7, .2, -.6), RA=(.7, .2, .6), lpalm=1, rpalm=1, lc=0, rc=0, **STEP), weapon=None)
    c["piston_punch"] = strike(k["piston_punch"], st, P(st, yaw=66, tw=20, hip=(-.08, -.2, 0), RA=(-.3, .0, .3), wd=(1, 0, 0), LA=(.7, .1, .1)), P(st, yaw=-16, tw=-20, hip=(.24, -.18, 0), pitch=6, RA=(.99, .08, -.08), wd=(1, .05, 0), LA=(-.1, -.4, -.2), LF=(.52, 0, -.13), RH=40), weapon="gun")
    c["sentry_turret"] = strike(k["sentry_turret"], st, P(st, yaw=30, RA=(.2, -.5, .3), LA=(.3, -.4, .0)), low(st, yaw=10, hip=(.1, -.48, 0), bend=40, RA=(.6, -.66, .0), LA=(.6, -.6, .0), lc=.3, rc=.3, look=(0, -8)), low(st, yaw=20, hip=(.0, -.3, 0), RA=(.4, -.2, .1), LA=(.7, .2, .1), look=(0, 0)), hold=2.4, weapon=None)
    c["gravity_boots"] = drop(k["gravity_boots"], st, air(st, hip=(.05, .2, 0), LL=(.3, -.3, -.12), RL=(.3, -.3, .12)), P(st, hip=(.2, -.3, 0), bend=26, LF=(.36, 0, -.12), RF=(.26, 0, .14), LH=0, RH=0, LA=(.3, -.2, -.7), RA=(.2, -.3, .7), wd=(.3, -.2, .9), **SQUAT))
    c["servo_kicks"] = flurry(k["servo_kicks"], st, (lift(st), front(st, -.45)), (lift(st), front(st, .0)), (lift(st, yaw=-20, hip=(.1, -.03, 0)), side(st, .25, hip=(.24, -.02, 0))))
    c["jet_kick"] = strike(k["jet_kick"], st, lift(st, yaw=-20, RL=(.26, -.04, .1), LY=-40), side(st, .08, hip=(.26, -.02, 0)))
    c["rocket_axe_kick"] = leap(k["rocket_axe_kick"], st, air(st, hip=(.0, .14, 0), pitch=-14, RL=(.5, .3, .05)), air(st, hip=(.04, .18, 0), pitch=-30, bend=14, RL=(.4, .86, .02), RK=(1, 0, 0)), air(st, hip=(.1, .1, 0), pitch=-4, RL=(.94, -.06, .02), RK=(1, .2, 0), LL=(.1, -.7, -.1), RH=-10))
    return c


MAKERS = {"ninja": ninja, "wrestler": wrestler, "element": element, "soldier": soldier, "mo": mo, "belal": belal, "sami": sami, "rabaa": rabaa, "abumeshal": abumeshal}

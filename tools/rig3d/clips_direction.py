"""The four direction moves of every fighter: light or heavy while holding toward or
away, out of a run and out of a backdash. Same rules as clips.py: keys are timed in
steps of the shared move, directions are (forward, up, right)."""
from clip_tools import P, steps

FIST = dict(lc=1, rc=1)
SQUAT = dict(LK=(1, 0, -.4), RK=(1, 0, .5))


def jab(info, st, wind, hit, **kw):
    """Holding toward: a step in, the strike on step 2."""
    return steps(info, (0, st), (1.2, wind, "o"), (2.1, hit, "l"), (3.2, hit), (5, st), **kw)


def check(info, st, wind, hit, after=None, **kw):
    """Holding away: quick, on step 1."""
    return steps(info, (0, st), (.55, wind, "o"), (1.15, hit, "l"), (2.7, after or hit, "o"), (5, st), **kw)


def rush(info, st, wind, hit, land, **kw):
    """Out of a run: live from step 2 to 4, then a long recovery."""
    n = info["n"]
    return steps(info, (0, wind), (1.1, wind), (2.05, hit, "l"), (4.5, hit), (5.6, land, "s"), (n - 1.2, land), (n, st), **kw)


def back_in(info, st, away, hit, after=None, **kw):
    """Out of a backdash: weight goes back, then the strike on step 2."""
    n = info["n"]
    return steps(info, (0, P(st, hip=(-.06, -.2, 0), bend=st["bend"] + 6)), (1.1, away, "o"), (2.1, hit, "l"), (3.8, after or hit, "o"), (n, st), **kw)


def knee(st, **over):
    """A flying knee: the right knee leads, the left leg trails."""
    return P(st, **{**dict(Lb=1, Rb=1, yaw=-18, hip=(.16, .16, 0), pitch=-6, bend=6, LL=(-.42, -.8, -.08), RL=(.56, -.16, .04), RK=(1, .5, 0), LH=40, RH=30), **over})


def kick(st, yaw, leg, **over):
    """A kick with the right leg from the planted left one."""
    return P(st, **{**dict(yaw=yaw, hip=(.16, -.02, 0), pitch=-20, Rb=1, RL=leg, LF=(.12, 0, -.05), LY=-35, RH=-10), **over})


def ninja(k, st):
    c = {}
    step = dict(LF=(.6, 0, -.1), RF=(-.36, 0, .13), RH=42)
    c["piercing_lunge"] = jab(k["piercing_lunge"], st,
        P(st, yaw=62, tw=14, hip=(-.05, -.2, 0), RA=(-.25, -.12, .1), wd=(1, .02, 0), g2w=0, LA=(.7, .05, .1), lc=.3),
        P(st, yaw=-8, tw=-22, hip=(.27, -.3, 0), pitch=8, RA=(.99, .0, -.2), wd=(1, .02, 0), g2w=0, LA=(-.5, -.1, -.3), **step))
    c["retreating_slash"] = check(k["retreating_slash"], st,
        P(st, yaw=4, tw=-24, hip=(-.02, -.18, 0), RA=(.3, -.1, -.66), wd=(-.35, .2, -.92), g2w=0, LA=(.2, -.4, .0)),
        P(st, yaw=36, tw=8, hip=(-.1, -.2, 0), RA=(.92, .06, .06), wd=(.95, .1, .2), g2w=0, LA=(.1, -.4, -.3), RF=(-.4, 0, .16)),
        P(st, yaw=60, tw=20, hip=(-.14, -.2, 0), RA=(.35, .1, .85), wd=(-.1, .3, .95), g2w=0, LA=(.3, -.4, -.1), RF=(-.4, 0, .16)))
    c["flying_knee"] = rush(k["flying_knee"], st,
        P(st, yaw=30, pitch=14, hip=(.0, -.26, 0), bend=16, g2w=0, RA=(-.4, -.5, .35), wd=(-.85, -.1, .4), LA=(.4, -.2, .1), LF=(.3, 0, -.1), RF=(-.36, 0, .14), RH=45),
        knee(st, g2w=0, RA=(-.45, -.45, .4), wd=(-.9, .1, .4), LA=(.45, .25, -.2)),
        P(st, yaw=20, hip=(.06, -.3, 0), bend=20, g2w=0, RA=(-.2, -.6, .4), wd=(-.7, -.2, .6), LA=(.4, -.3, -.2), RH=20))
    c["returning_draw"] = back_in(k["returning_draw"], st,
        P(st, yaw=66, tw=18, hip=(-.1, -.36, 0), bend=22, RA=(-.05, -.62, -.3), wd=(-.75, -.25, .5), g2w=0, LA=(.12, -.6, .1), RH=24, **SQUAT),
        P(st, yaw=-4, tw=-18, hip=(.24, -.28, 0), pitch=8, RA=(.95, .02, .0), wd=(.96, .04, .2), g2w=0, LA=(-.2, -.5, -.3), **step),
        P(st, yaw=22, tw=6, hip=(.24, -.26, 0), RA=(.45, .3, .8), wd=(.0, .5, .87), g2w=0, LA=(-.2, -.5, -.3), **step))
    return c


def wrestler(k, st):
    c = {}
    grab = dict(LA=(.62, .1, .2), RA=(.62, .1, -.2), LP=(0, -.6, -1), RP=(0, -.6, 1), **FIST)
    c["headbutt"] = jab(k["headbutt"], st,
        P(st, yaw=8, hip=(-.05, -.14, 0), pitch=-10, bend=-16, look=(0, 22), **grab),
        P(st, yaw=4, hip=(.3, -.2, 0), pitch=22, bend=34, look=(0, -20), LF=(.46, 0, -.16), RH=36, **{**grab, "LA": (.4, -.2, .3), "RA": (.4, -.2, -.3)}))
    c["elbow_check"] = check(k["elbow_check"], st,
        P(st, yaw=48, tw=14, hip=(-.03, -.2, 0), RA=(.1, .0, -.1), RP=(-.4, .1, 1), LA=(.4, .1, .1), **FIST),
        P(st, yaw=-30, tw=-18, hip=(.16, -.2, 0), RA=(.3, .14, -.44), RP=(1, .2, .35), LA=(.3, .1, .2), LF=(.36, 0, -.14), RH=24, **FIST))
    c["running_lariat"] = rush(k["running_lariat"], st,
        P(st, yaw=48, tw=12, pitch=14, hip=(.0, -.2, 0), RA=(-.1, .1, .95), RP=(-.5, -.3, .8), LA=(.4, -.1, -.1), RH=40, **FIST),
        P(st, yaw=6, tw=-8, pitch=10, hip=(.18, -.14, 0), RA=(.66, .16, .72), RP=(-.2, -.6, .8), LA=(-.3, -.3, -.5), LF=(.48, 0, -.15), RF=(-.4, 0, .16), RH=46, **FIST),
        P(st, yaw=-46, tw=-30, pitch=8, hip=(.2, -.22, 0), bend=24, RA=(.5, -.1, -.8), LA=(-.3, -.3, -.5), LF=(.48, 0, -.15), RH=48, **FIST))
    drop = P(st, bf=1, Lb=1, Rb=1, yaw=0, pitch=-66, bend=16, hip=(.1, -.08, 0), LL=(.1, -.98, -.1), RL=(.1, -.98, .1), LK=(1, 0, 0), RK=(1, 0, 0),
             LA=(-.3, .3, -.7), RA=(-.3, .3, .7), LH=-25, RH=-25, look=(0, -20))
    c["rebound_dropkick"] = steps(k["rebound_dropkick"], (0, P(st, hip=(-.06, -.28, 0), bend=26)), (1.1, P(st, hip=(-.06, -.4, 0), bend=36, LA=(-.4, -.6, -.2), RA=(-.4, -.6, .2), RH=30, **SQUAT), "o"),
        (2.1, drop, "l"), (4.4, P(drop, hip=(.1, -.2, 0))), (5.4, P(st, yaw=10, hip=(-.02, -.52, 0), bend=32, LA=(.3, -.8, -.3), RA=(.3, -.8, .3), RH=40, **SQUAT)), (7, st))
    return c


def element(k, st):
    c = {}
    c["stone_fist"] = jab(k["stone_fist"], st,
        P(st, yaw=62, tw=16, hip=(-.04, -.32, 0), bend=14, RA=(-.25, -.45, .2), LA=(.65, .05, .1), rpalm=0, rc=1),
        P(st, yaw=-14, tw=-18, hip=(.24, -.32, 0), bend=10, RA=(.99, -.04, -.12), LA=(-.2, -.35, -.1), lpalm=0, rpalm=0, LF=(.56, 0, -.13), RH=36, **FIST))
    low = dict(LA=(.5, .1, -.4), RA=(-.2, -.1, .7), lpalm=.2, rpalm=0)
    c["frost_sweep"] = check(k["frost_sweep"], st,
        P(st, yaw=40, hip=(-.02, -.34, 0), bend=20, Rb=1, RL=(-.1, -.62, .6), **low, **SQUAT),
        P(st, yaw=-20, hip=(.0, -.34, 0), bend=14, pitch=-10, Rb=1, RL=(.93, -.3, .12), LF=(.06, 0, -.06), LY=-30, LA=(.4, .1, -.5), RA=(-.3, -.1, .7), lpalm=.2, rpalm=0),
        P(st, yaw=-52, hip=(.0, -.34, 0), bend=14, pitch=-8, Rb=1, RL=(.6, -.36, -.6), LF=(.06, 0, -.06), LY=-50, LA=(.3, .1, -.6), RA=(-.1, -.1, .8), lpalm=.2, rpalm=0))
    c["blazing_knee"] = rush(k["blazing_knee"], st,
        P(st, yaw=34, pitch=14, hip=(.0, -.3, 0), bend=16, LA=(.5, .0, .1), RA=(-.3, -.5, .2), rpalm=0, RH=42),
        knee(st, LA=(.3, .55, -.3), RA=(-.2, -.6, .3), lpalm=0, rpalm=0, lc=.8, rc=.8),
        P(st, yaw=20, hip=(.06, -.34, 0), bend=18, LA=(.5, -.2, -.1), RA=(.1, -.5, .3), lpalm=.4, rpalm=0, RH=20))
    c["gale_kick"] = back_in(k["gale_kick"], st,
        P(st, yaw=40, hip=(-.08, -.1, 0), pitch=-6, Rb=1, RL=(.35, -.35, .2), LF=(-.02, 0, -.06), LA=(.5, .1, .1), RA=(-.1, -.2, .5), rpalm=0),
        kick(st, -34, (.98, .08, .0), LA=(.3, .2, -.5), RA=(-.3, -.1, .6), rpalm=0, lpalm=.2),
        kick(st, -44, (.88, .06, -.4), LA=(.2, .2, -.6), RA=(-.2, -.1, .7), rpalm=0, lpalm=.2))
    return c


def soldier(k, st):
    c = {}
    c["bayonet_thrust"] = jab(k["bayonet_thrust"], st,
        P(st, yaw=58, tw=10, hip=(-.06, -.16, 0), RA=(-.22, -.3, .1), wd=(1, .02, 0)),
        P(st, yaw=16, tw=-10, hip=(.24, -.24, 0), pitch=10, RA=(.62, -.16, -.24), wd=(1, .06, 0), LF=(.56, 0, -.11), RH=38))
    c["stock_shove"] = check(k["stock_shove"], st,
        P(st, yaw=30, hip=(-.05, -.18, 0), RA=(.12, -.14, .1), wd=(.3, .6, -.75)),
        P(st, yaw=4, hip=(.14, -.17, 0), pitch=8, RA=(.7, .0, .1), wd=(.05, .45, -.9), LF=(.36, 0, -.13), RH=28))
    slide = P(st, yaw=20, pitch=-46, hip=(.0, -.62, 0), bend=26, Lb=1, Rb=1, RL=(.9, -.36, .02), LL=(.42, -.38, -.2), LK=(1, .9, -.4), RK=(1, .6, 0), RH=-10,
              RA=(.12, -.3, -.1), wd=(.6, .7, -.3), look=(0, -20))
    c["sliding_tackle"] = steps(k["sliding_tackle"], (0, P(st, pitch=12, hip=(0, -.26, 0), RH=40)), (1, P(st, yaw=26, pitch=-10, hip=(.0, -.42, 0), bend=20, Rb=1, RL=(.56, -.44, .06), RK=(1, .5, .1), RA=(.12, -.3, -.1), wd=(.6, .7, -.3), LF=(.36, 0, -.12), RH=30)),
        (2.05, slide, "l"), (5.4, slide), (6.8, P(st, yaw=24, hip=(-.04, -.44, 0), bend=28, RH=50, **SQUAT)), (9, st))
    aim = P(st, yaw=44, hip=(-.06, -.2, 0), bend=4, RA=(.3, -.06, -.16), wd=(1, 0, 0), RP=(-.2, -.7, .8), RF=(-.36, 0, .16))
    c["retreat_shot"] = steps(k["retreat_shot"], (0, P(st, hip=(-.06, -.2, 0))), (1.4, aim, "o"), (2, aim), (2.35, P(aim, hip=(-.12, -.2, 0), RA=(.22, -.02, -.16), wd=(1, .1, 0), pitch=-6), "o"), (4, aim), (6, st))
    return c


def mo(k, st):
    c = {}
    step = dict(LF=(.5, 0, -.16), RH=40)
    c["lunging_uppercut"] = jab(k["lunging_uppercut"], st,
        P(st, yaw=58, tw=18, hip=(-.02, -.42, 0), bend=30, RA=(-.05, -.8, .15), LA=(.5, .06, .1), RH=24, **SQUAT),
        P(st, yaw=-10, tw=-18, hip=(.24, -.08, 0), bend=-8, RA=(.66, .62, -.12), RP=(.4, -.8, .4), LA=(.3, .02, .16), look=(0, 10), **step))
    c["stiff_arm"] = check(k["stiff_arm"], st,
        P(st, yaw=26, hip=(-.05, -.2, 0), LA=(.3, .06, .1), lc=.1),
        P(st, yaw=52, tw=14, hip=(.08, -.19, 0), pitch=4, LA=(.98, .16, .12), RA=(.32, .1, -.2), lpalm=1, lc=0, LF=(.4, 0, -.17), RH=22))
    c["blitz_hook"] = rush(k["blitz_hook"], st,
        P(st, yaw=-2, tw=-22, pitch=14, hip=(.0, -.24, 0), bend=16, LA=(-.1, .05, -.75), LP=(-.4, -.2, -1), RA=(.4, .14, -.1), RH=40),
        P(st, yaw=58, tw=22, hip=(.26, -.2, 0), pitch=12, LA=(.86, .16, .2), LP=(.2, .2, -1), RA=(.3, .16, -.16), LF=(.5, 0, -.18), RF=(-.42, 0, .2), LH=10, RH=48),
        P(st, yaw=84, tw=34, hip=(.24, -.3, 0), bend=24, LA=(.4, -.05, .8), LP=(.5, .1, -1), RA=(.3, .16, -.16), LF=(.5, 0, -.18), LH=24, RH=44))
    # A full turn over the right shoulder; the arms and legs turn with the body.
    whirl = P(st, bf=1, Lb=1, Rb=1, hip=(.02, -.09, 0), bend=10, LL=(.16, -.92, -.2), RL=(-.12, -.92, .24), LH=14, RH=14, LA=(.35, .0, .1), RA=(.3, .0, -.1))
    c["spinning_backfist"] = steps(k["spinning_backfist"], (0, P(st, hip=(-.06, -.22, 0), bend=24)),
        (1, P(st, yaw=74, tw=16, hip=(-.06, -.24, 0), RA=(.3, .0, -.2), LA=(.4, .0, .2)), "o"),
        (2.2, P(whirl, yaw=196), "l"), (3.05, P(whirl, yaw=296, tw=14, RA=(.16, .1, .97), RP=(-1, -.3, .2), LA=(.1, -.2, -.5)), "l"),
        (4.6, P(whirl, yaw=336, tw=18, RA=(.05, .06, .95), RP=(-1, -.3, .2), LA=(.1, -.2, -.5)), "o"), (7, P(st, yaw=st["yaw"] + 360)))
    return c


def belal(k, st):
    c = {}
    step = dict(LF=(.44, 0, -.13), RH=30)
    c["body_hook"] = jab(k["body_hook"], st,
        P(st, yaw=2, tw=-18, side=-8, hip=(.02, -.32, 0), bend=22, LA=(.05, -.5, -.5), LP=(-.2, -.3, -1)),
        P(st, yaw=58, tw=18, hip=(.2, -.3, 0), bend=20, LA=(.8, -.22, .2), LP=(.2, -.2, -1), RA=(.36, .2, -.18), **step))
    c["check_hook"] = check(k["check_hook"], st,
        P(st, yaw=8, tw=-14, hip=(-.02, -.14, 0), LA=(.2, .05, -.6), LP=(.1, -.2, -1)),
        P(st, yaw=62, tw=16, hip=(.12, -.14, 0), LA=(.9, .16, .14), LP=(.3, .1, -1), RF=(-.36, 0, .2), LH=20),
        P(st, yaw=86, tw=22, hip=(-.1, -.14, 0), LA=(.5, .14, .66), LP=(.5, .1, -1), RF=(-.36, 0, .24), LH=24))
    c["superman_punch"] = rush(k["superman_punch"], st,
        P(st, yaw=44, tw=12, pitch=10, hip=(.0, -.2, 0), bend=14, RA=(.0, .0, .1), Rb=1, RL=(.4, -.45, .1), LF=(.06, 0, -.08)),
        P(st, yaw=-18, tw=-18, hip=(.26, .14, 0), pitch=14, Lb=1, Rb=1, RA=(.99, .06, -.06), LA=(.3, .1, .2), LL=(.3, -.62, -.1), RL=(-.62, -.62, .1), LH=20, RH=50),
        P(st, yaw=-6, tw=-10, hip=(.14, -.3, 0), bend=22, RA=(.5, -.1, -.2), LF=(.42, 0, -.13), RH=36))
    c["pull_counter"] = back_in(k["pull_counter"], st,
        P(st, yaw=62, tw=14, hip=(-.16, -.16, 0), pitch=-14, bend=-4, RA=(.12, .08, .0), LA=(.5, .1, .15), RF=(-.34, 0, .16), look=(0, 8)),
        P(st, yaw=-18, tw=-20, hip=(.24, -.18, 0), pitch=6, RA=(.99, .08, -.1), LA=(.34, .14, .2), LF=(.52, 0, -.12), RH=42))
    return c


def sami(k, st):
    c = {}
    c["gut_punch"] = jab(k["gut_punch"], st,
        P(st, yaw=60, tw=18, hip=(-.03, -.36, 0), bend=26, RA=(-.2, -.6, .25), **SQUAT),
        P(st, yaw=-10, tw=-16, hip=(.24, -.32, 0), bend=18, RA=(.92, -.2, -.1), RP=(-.1, -1, .3), LA=(.36, .1, .2), LF=(.52, 0, -.15), RH=40))
    c["backhand"] = check(k["backhand"], st,
        P(st, yaw=70, tw=16, hip=(-.03, -.18, 0), LA=(.25, .05, .6), LP=(.6, -.2, -1)),
        P(st, yaw=22, tw=-10, hip=(.08, -.17, 0), LA=(.94, .12, -.1), LP=(0, -.4, -1), RA=(.4, -.1, .1), LF=(.36, 0, -.16)),
        P(st, yaw=4, tw=-24, hip=(.08, -.17, 0), LA=(.6, .14, -.74), LP=(-.2, -.4, -1), RA=(.4, -.1, .1), LF=(.36, 0, -.16)))
    c["running_haymaker"] = rush(k["running_haymaker"], st,
        P(st, yaw=76, tw=26, pitch=10, hip=(-.04, -.22, 0), RA=(-.55, .25, .6), RP=(-.3, -.2, 1), LA=(.6, .1, .1), RH=40),
        P(st, yaw=-16, tw=-20, hip=(.28, -.18, 0), pitch=14, bend=16, RA=(.94, .14, .12), RP=(0, .2, 1), LA=(-.2, -.4, -.2), LF=(.56, 0, -.15), RF=(-.42, 0, .18), RH=50),
        P(st, yaw=-46, tw=-34, hip=(.28, -.28, 0), bend=32, RA=(.4, -.3, -.8), RP=(.4, .2, 1), LA=(-.2, -.4, -.2), LF=(.56, 0, -.15), RH=50))
    c["dagger_throw"] = steps(k["dagger_throw"], (0, P(st, hip=(-.06, -.22, 0), wd=(.5, .8, 0))),
        (1.2, P(st, yaw=64, tw=20, hip=(-.1, -.2, 0), RA=(-.35, .5, .3), wd=(-.2, 1, 0), LA=(.7, .1, .1)), "o"),
        (2.05, P(st, yaw=-10, tw=-16, hip=(.1, -.18, 0), RA=(.96, .12, -.04), wd=(1, 0, 0), LA=(.0, -.3, -.2), LF=(.38, 0, -.15), RH=34, rc=.2), "l"),
        (3.6, P(st, yaw=-22, tw=-24, hip=(.12, -.22, 0), bend=22, RA=(.7, -.3, -.4), wd=(1, -.3, 0), LA=(.0, -.3, -.2), LF=(.38, 0, -.15), RH=38, rc=.2), "o"), (6, st), weapon="blade")
    return c


def rabaa(k, st):
    c = {}
    flat = dict(lc=0, rc=0)
    c["rune_jab"] = jab(k["rune_jab"], st,
        P(st, yaw=20, hip=(-.04, -.15, 0), LA=(.3, -.1, .1), RA=(.1, -.3, .3), lpalm=.6, **flat),
        P(st, yaw=56, tw=10, hip=(.2, -.18, 0), LA=(.99, .06, .1), RA=(-.3, -.2, .4), lpalm=1, LF=(.5, 0, -.12), RH=32, **flat))
    c["warding_pulse"] = check(k["warding_pulse"], st,
        P(st, yaw=26, hip=(-.04, -.22, 0), bend=16, LA=(.4, -.1, .35), RA=(.4, -.1, -.35), lpalm=0, rpalm=0, **FIST),
        P(st, yaw=16, hip=(-.02, -.08, 0), bend=-8, LA=(.72, .28, -.45), RA=(.72, .28, .45), lpalm=1, rpalm=1, look=(0, 6), **flat))
    c["comet_kick"] = rush(k["comet_kick"], st,
        P(st, yaw=30, pitch=12, hip=(.0, -.26, 0), bend=14, LA=(.3, .1, -.4), RA=(-.2, -.2, .5), RH=40, lpalm=.2),
        P(st, yaw=-24, pitch=-30, hip=(.14, .12, 0), Lb=1, Rb=1, RL=(.98, -.12, .0), LL=(.12, -.52, -.14), LK=(1, .3, -.3), RH=-14, LH=30, LA=(.1, .35, -.6), RA=(-.3, .1, .65), lpalm=.2, rpalm=.2, look=(0, -8), **flat),
        P(st, yaw=16, hip=(.08, -.32, 0), bend=20, LA=(.4, -.2, -.4), RA=(.1, -.3, .5), RH=24, lpalm=.2))
    c["parting_spark"] = steps(k["parting_spark"], (0, P(st, hip=(-.06, -.2, 0))),
        (1.2, P(st, yaw=58, tw=14, hip=(-.08, -.16, 0), RA=(-.05, .1, .2), LA=(.6, .0, .1), rpalm=.3, **flat), "o"),
        (2.05, P(st, yaw=-8, tw=-14, hip=(.02, -.14, 0), RA=(.97, .1, -.06), LA=(.0, -.3, -.4), rpalm=.9, lpalm=.2, RH=22, **flat), "l"),
        (3.8, P(st, yaw=-8, tw=-14, hip=(.0, -.14, 0), RA=(.95, .14, -.06), LA=(.0, -.3, -.4), rpalm=.9, lpalm=.2, RH=22, **flat)), (6, st))
    return c


def abumeshal(k, st):
    c = {}
    step = dict(LF=(.54, 0, -.12), RH=38)
    c["diamond_lunge"] = jab(k["diamond_lunge"], st,
        P(st, yaw=60, tw=16, hip=(-.05, -.2, 0), RA=(-.25, -.05, .2), wd=(1, .1, 0), LA=(.6, .1, .1)),
        P(st, yaw=-10, tw=-20, hip=(.24, -.24, 0), pitch=8, RA=(.98, .02, -.12), wd=(1, .04, 0), LA=(-.3, -.3, -.3), **step))
    c["cross_cut"] = check(k["cross_cut"], st,
        P(st, yaw=46, tw=16, hip=(-.03, -.12, 0), RA=(.05, .6, .3), wd=(-.3, .9, .3), LA=(.5, .0, .1)),
        P(st, yaw=8, tw=-14, hip=(.07, -.18, 0), RA=(.84, .1, -.14), wd=(.9, .2, -.4), LA=(.2, -.3, .1), LF=(.36, 0, -.13), RH=20),
        P(st, yaw=-6, tw=-28, hip=(.07, -.2, 0), RA=(.4, -.45, -.64), wd=(.2, -.6, -.78), LA=(.1, -.3, .0), LF=(.36, 0, -.13), RH=20))
    c["jet_knee"] = rush(k["jet_knee"], st,
        P(st, yaw=32, pitch=18, hip=(.0, -.3, 0), bend=16, RA=(-.5, -.5, .3), wd=(-.9, -.1, .3), LA=(.45, -.1, .1), RH=46),
        knee(st, pitch=4, yaw=-24, RA=(-.6, -.4, .4), wd=(-.9, .2, .3), LA=(-.4, -.4, -.4)),
        P(st, yaw=20, hip=(.08, -.32, 0), bend=22, RA=(-.1, -.6, .4), wd=(-.5, .6, .5), LA=(.4, -.4, -.2), RH=24))
    nock = P(st, yaw=62, hip=(-.1, -.2, 0), bend=4, RA=(.5, .1, -.3), RP=(-.8, .1, .8), LP=(-.1, -.6, -1), wd=(1, 0, 0), g2=.27, g2w=1, lc=1, rc=.7, look=(0, 0), LF=(.32, 0, -.1), RF=(-.4, 0, .17), RY=62)
    draw = P(nock, yaw=76, hip=(-.13, -.22, 0), bend=-2, RA=(.12, .16, -.34), RP=(-1, .2, .5), g2=.74)
    gone = P(draw, RA=(-.24, .12, -.02), RP=(-1, .0, .4), LA=(.99, .1, .06), g2w=0, rc=.1)
    c["quick_draw"] = steps(k["quick_draw"], (0, nock), (1.8, draw, "o"), (2, draw), (2.3, gone, "o"), (4, gone), (6, st), weapon="bow")
    return c


MAKERS = {"ninja": ninja, "wrestler": wrestler, "element": element, "soldier": soldier, "mo": mo, "belal": belal, "sami": sami, "rabaa": rabaa, "abumeshal": abumeshal}

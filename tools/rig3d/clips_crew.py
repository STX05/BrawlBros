"""3D clips for Mo, Belal, Sami, Rabaa and AbuMeshal. Same rules as clips.py:
attack keys are timed in steps of the shared move, directions are (forward, up, right)."""
import numpy as np

from clip_tools import Clip, P, steps
from pose import DEFAULT

FIST = dict(lc=1, rc=1)

STANCE = {
    "mo": P(DEFAULT, yaw=32, hip=(0, -.17, 0), bend=18, LF=(.3, 0, -.17), RF=(-.26, 0, .2), LY=0, RY=42, RH=8,
            LA=(.6, .02, .06), RA=(.42, .0, -.2), LP=(-.1, -1, -.4), RP=(-.1, -1, .4), **FIST),
    "belal": P(DEFAULT, yaw=36, hip=(0, -.1, 0), bend=11, LF=(.24, 0, -.12), RF=(-.25, 0, .15), LY=0, RY=46, RH=12,
               LA=(.62, .06, .14), RA=(.4, .04, -.2), LP=(-.1, -1, -.3), RP=(-.1, -1, .35), **FIST),
    "sami": P(DEFAULT, yaw=34, hip=(0, -.14, 0), bend=15, LF=(.27, 0, -.15), RF=(-.26, 0, .18), LY=0, RY=44, RH=8,
              LA=(.62, -.06, .1), RA=(.46, -.1, -.12), LP=(-.1, -1, -.5), RP=(-.1, -1, .5), **FIST),
    "rabaa": P(DEFAULT, yaw=40, hip=(0, -.09, 0), bend=3, LF=(.24, 0, -.11), RF=(-.22, 0, .14), LY=0, RY=50, RH=4,
               LA=(.7, .04, .1), RA=(.22, .0, .3), LP=(-.1, -1, -.3), RP=(-.4, -1, .4), lc=.1, rc=.35, lpalm=.75, rpalm=.2),
    "abumeshal": P(DEFAULT, yaw=36, hip=(0, -.11, 0), bend=9, LF=(.26, 0, -.12), RF=(-.26, 0, .15), LY=0, RY=46, RH=7,
                   RA=(.42, -.48, .0), wd=(.85, .5, .05), LA=(.5, -.12, .16), lc=.85, rc=1),
}
WEAPON = {"mo": None, "belal": None, "sami": "fist", "rabaa": None, "abumeshal": "blade"}
# Right arm on the run, for those with a weapon out.
CARRY = {
    "abumeshal": dict(RA=(-.5, -.66, .3), wd=(-.9, -.05, .35)),
}


def guards():
    st = STANCE
    high = dict(LP=(.1, -1, -.1), RP=(.1, -1, .1), look=(0, -8), **FIST)
    return {
        "mo": P(st["mo"], LA=(.44, .26, .3), RA=(.42, .3, -.32), hip=(-.05, -.22, 0), bend=22, **high),
        "belal": P(st["belal"], LA=(.42, .3, .28), RA=(.4, .26, -.3), hip=(-.05, -.17, 0), bend=19, **high),
        "sami": P(st["sami"], LA=(.44, .2, .4), RA=(.46, .3, -.38), hip=(-.05, -.19, 0), bend=20, **high),
        "rabaa": P(st["rabaa"], LA=(.72, .16, .14), RA=(.66, .06, -.2), lpalm=1, rpalm=1, rc=.1, hip=(-.06, -.16, 0)),
        "abumeshal": P(st["abumeshal"], RA=(.55, .08, -.36), wd=(.1, .78, -.6), LA=(.46, .14, .26), hip=(-.05, -.17, 0), bend=8),
    }


def mo(k):
    """MMA and wrestling: boxing for light and heavy, an elbow out of the air, shots at the legs."""
    st = STANCE["mo"]
    step = dict(LF=(.42, 0, -.16), RH=26)
    deep = dict(LK=(1, 0, -.4), RK=(1, 0, .5))
    c = {}
    c["power_jab"] = steps(k["power_jab"], (0, st),
        (.65, P(st, yaw=24, hip=(-.02, -.18, 0), LA=(.38, .02, .12)), "o"),
        (1.15, P(st, yaw=54, tw=12, hip=(.13, -.18, 0), LA=(.99, .08, .12), RA=(.36, .14, -.22), **step), "l"),
        (1.9, P(st, yaw=54, tw=12, hip=(.13, -.18, 0), LA=(.98, .08, .12), RA=(.36, .14, -.22), **step)), (3, st))
    c["straight_cross"] = steps(k["straight_cross"], (0, P(st, yaw=48, tw=8, LA=(.7, .06, .1))),
        (.6, P(st, yaw=54, tw=14, hip=(-.02, -.19, 0), RA=(.16, .04, .0)), "o"),
        (1.15, P(st, yaw=-18, tw=-20, hip=(.18, -.19, 0), RA=(.99, .07, -.1), LA=(.34, .16, .2), LF=(.42, 0, -.16), RH=40), "l"),
        (1.9, P(st, yaw=-18, tw=-20, hip=(.18, -.19, 0), RA=(.98, .07, -.1), LA=(.34, .16, .2), LF=(.42, 0, -.16), RH=40)), (3, st))
    c["liver_hook"] = steps(k["liver_hook"], (0, P(st, yaw=4, tw=-10)),
        (.65, P(st, yaw=-6, tw=-22, side=-12, hip=(.05, -.34, 0), bend=26, LA=(.08, -.5, -.5), LP=(-.3, -.3, -1), **deep), "o"),
        (1.25, P(st, yaw=60, tw=20, side=-6, hip=(.17, -.3, 0), bend=20, LA=(.8, -.24, .22), LP=(.2, -.3, -1), RA=(.36, .22, -.18), LF=(.44, 0, -.16), LH=18, RH=20), "l"),
        (2.6, P(st, yaw=70, tw=24, hip=(.17, -.26, 0), bend=16, LA=(.62, -.1, .55), LP=(.4, -.2, -1), RA=(.36, .22, -.18), LF=(.44, 0, -.16), LH=22, RH=20), "o"), (4, st))
    c["overhand_right"] = steps(k["overhand_right"], (0, st),
        (1.4, P(st, yaw=66, tw=22, hip=(-.05, -.26, 0), bend=12, RA=(-.35, .3, .5), RP=(-.4, -.1, 1), LA=(.66, .06, .1), RH=14), "o"),
        (1.8, P(st, yaw=40, tw=8, hip=(.08, -.18, 0), bend=10, RA=(.2, .72, .4), RP=(-.1, .5, 1), LA=(.5, .0, .1), LF=(.46, .04, -.17), RH=26), "l"),
        (2.3, P(st, yaw=-18, tw=-22, hip=(.24, -.24, 0), pitch=8, bend=24, RA=(.92, .2, -.1), RP=(.1, .5, 1), LA=(.3, .1, .22), LF=(.52, 0, -.17), RH=44), "l"),
        (3.2, P(st, yaw=-40, tw=-32, hip=(.26, -.3, 0), pitch=8, bend=34, RA=(.6, -.34, -.55), RP=(.4, .3, 1), LA=(.3, .1, .22), LF=(.52, 0, -.17), RH=48), "o"),
        (4.4, P(st, yaw=-36, tw=-28, hip=(.24, -.3, 0), pitch=6, bend=32, RA=(.55, -.34, -.5), RP=(.4, .3, 1), LA=(.3, .1, .22), LF=(.52, 0, -.17), RH=46)), (6, st))

    # The hand stays at the ear, so the point of the elbow leads.
    rise = P(st, yaw=52, tw=16, Lb=1, Rb=1, hip=(0, .0, 0), bend=-12, RA=(-.05, .42, .2), RP=(.3, 1, .7), LA=(.7, .1, .05), LL=(.2, -.86, -.1), RL=(.36, -.5, .12), LH=40, RH=30)
    drop = P(st, yaw=-26, tw=-20, Lb=1, Rb=1, hip=(.12, .0, 0), pitch=20, bend=34, RA=(.34, -.1, -.4), RP=(1, -.6, .2), LA=(.1, -.3, -.3),
             LL=(.1, -.8, -.12), RL=(-.42, -.7, .14), LH=20, RH=45, look=(0, -14))
    c["flying_elbow"] = steps(k["flying_elbow"], (0, st),
        (.9, P(st, yaw=46, hip=(-.03, -.42, 0), bend=32, RA=(-.1, -.3, .3), LA=(.4, -.3, .0), RH=34, **deep), "o"),
        (2.7, rise, "o"), (3.5, P(rise, bend=-16, RA=(-.08, .46, .2))), (4.15, drop, "l"), (5.8, P(drop, bend=42, pitch=24)),
        (6.8, P(st, yaw=-10, tw=-12, hip=(.1, -.42, 0), bend=38, RA=(.4, -.2, -.4), RP=(1, .1, .3), LA=(.1, -.5, -.3), LF=(.36, 0, -.18), RH=40, **deep), "o"), (9, st))
    chop = dict(LF=(.14, 0, -.08), LY=-40, LA=(.44, .2, .1), RA=(-.25, -.4, .5), Rb=1)
    c["calf_kick"] = steps(k["calf_kick"], (0, st),
        (1.4, P(st, yaw=42, tw=8, hip=(.02, -.2, 0), RL=(-.2, -.72, .4), **{**chop, "RA": (.35, .1, -.1)}), "o"),
        (2.1, P(st, yaw=-26, hip=(.1, -.24, 0), pitch=-10, bend=14, RL=(.88, -.46, .06), RH=-10, **chop), "l"),
        (3.8, P(st, yaw=-46, tw=-6, hip=(.1, -.24, 0), pitch=-8, bend=16, RL=(.78, -.44, -.36), RH=-10, **chop), "o"),
        (5.2, P(st, yaw=10, hip=(.04, -.18, 0), RL=(.2, -.66, .16), **chop)), (7, st))

    def shoot(i, a):                                         # sprinting under the guard, arms open for the legs
        return P(st, yaw=8 * np.cos(a), pitch=38, bend=16, hip=(.06, -.3 + .02 * np.cos(2 * a), 0), look=(0, 14), LY=0, RY=6, LH=25, RH=25,
                 LA=(.72, -.2, -.42), RA=(.72, -.2, .42), LP=(-.2, -.6, -1), RP=(-.2, -.6, 1), lc=.15, rc=.15,
                 LF=(.5 * np.cos(a), max(0, .24 * np.sin(-a)), -.09), RF=(-.5 * np.cos(a), max(0, .24 * np.sin(a)), .09))
    c["double_leg_takedown"] = steps(k["double_leg_takedown"], (0, st),
        (1.0, P(st, yaw=20, hip=(-.04, -.42, 0), bend=34, LA=(.45, -.45, -.2), RA=(.4, -.45, .2), RH=30, lc=.3, rc=.3, **deep), "o"),
        *[(1.6 + i * .5, shoot(i, i * np.pi / 5), "l") for i in range(13)],
        (8.8, P(st, yaw=10, pitch=30, hip=(.12, -.5, 0), bend=40, LA=(.7, -.6, -.1), RA=(.7, -.6, .1), LF=(.5, 0, -.18), RF=(-.4, 0, .18), RH=50, **deep), "o"),
        (10.6, P(st, yaw=14, hip=(.04, -.42, 0), bend=32, LA=(.5, -.5, -.1), RA=(.5, -.5, .1), RH=36, **deep)), (13, st))
    # The other one is carried along FighterData's path: hug the legs, lift, slam, stay on top.
    hug = dict(LP=(-.1, -.5, -1), RP=(-.1, -.5, 1), lc=.8, rc=.8)
    high = P(st, yaw=6, hip=(.02, -.03, 0), bend=-16, LA=(.62, .42, -.2), RA=(.62, .42, .2), LF=(.3, 0, -.19), RF=(-.24, 0, .2), RH=16, look=(0, 14), **hug)
    pin = P(st, yaw=4, pitch=26, hip=(.24, -.5, 0), bend=42, LA=(.74, -.62, -.16), RA=(.74, -.62, .16), LF=(.54, 0, -.24), RF=(-.36, 0, .2), RH=56, look=(0, 6), LK=(1, .2, -.5), RK=(1, -.4, .4), **hug)
    c["takedown_slam"] = steps(k["takedown_slam"], (0, P(st, yaw=6, pitch=36, hip=(.12, -.34, 0), bend=22, LA=(.8, -.3, -.2), RA=(.8, -.3, .2), LF=(.42, 0, -.18), RF=(-.36, 0, .2), RH=40, look=(12, 14), **hug)),
        (1, P(st, yaw=6, pitch=24, hip=(.12, -.4, 0), bend=22, LA=(.66, -.36, -.2), RA=(.66, -.36, .2), LF=(.38, 0, -.19), RH=30, look=(12, 14), **hug), "o"),
        (2.2, P(st, yaw=6, pitch=4, hip=(.08, -.16, 0), bend=0, LA=(.68, .06, -.2), RA=(.68, .06, .2), LF=(.34, 0, -.19), RH=20, **hug)),
        (3.2, high, "o"), (4.1, P(high, bend=-20, hip=(.0, .0, 0), LH=12, RH=24)), (5, pin, "i"), (7.4, P(pin, hip=(.24, -.48, 0))),
        (8.6, P(st, yaw=20, hip=(.08, -.36, 0), bend=26, LF=(.42, 0, -.18), RH=30)), (10, st))
    c["ankle_pick"] = steps(k["ankle_pick"], (0, st),
        (1.6, P(st, yaw=30, hip=(.0, -.44, 0), bend=36, LA=(.5, -.5, .0), RA=(.3, -.5, .1), RH=34, lc=.3, rc=.3, **deep), "o"),
        (3, P(st, yaw=-8, pitch=30, hip=(.2, -.52, 0), bend=36, RA=(.84, -.52, .0), RP=(.0, -.2, 1), LA=(.62, .2, -.1), LF=(.52, 0, -.2), RF=(-.46, 0, .2), RH=56, lc=.2, rc=.1, look=(0, 14), **deep), "l"),
        (4.6, P(st, yaw=4, pitch=26, hip=(.18, -.5, 0), bend=36, RA=(.66, -.6, .0), RP=(-.2, -.1, 1), LA=(.86, .0, -.05), LF=(.52, 0, -.2), RF=(-.4, 0, .2), RH=54, lc=.1, rc=1, look=(0, 14), **deep)),
        (6, P(st, yaw=40, tw=10, hip=(.0, -.26, 0), bend=14, RA=(.3, -.2, .5), RP=(-.4, -.2, 1), LA=(.8, .06, .1), LF=(.42, 0, -.18), RH=24, rc=1), "o"), (9, st))

    # Five punches, one for each hit of the move.
    c["cage_blitz"] = steps(k["cage_blitz"], (0, st),
        (1.4, P(st, yaw=22, hip=(-.04, -.24, 0), bend=22, LA=(.34, .02, .1), RH=20), "o"),
        (2.1, P(st, yaw=56, tw=14, hip=(.16, -.18, 0), LA=(.99, .1, .12), RA=(.26, .1, -.1), **step), "l"),
        (3.5, P(st, yaw=-18, tw=-20, hip=(.2, -.19, 0), RA=(.99, .1, -.1), LA=(.26, .08, -.1), LF=(.46, 0, -.16), RH=42), "i"),
        (4.95, P(st, yaw=62, tw=20, hip=(.2, -.2, 0), LA=(.82, .16, .24), LP=(.2, .1, -1), RA=(.2, .08, .1), RP=(-.4, -.4, 1), LF=(.46, 0, -.16), LH=16, RH=24), "i"),
        (6.35, P(st, yaw=-26, tw=-22, side=8, hip=(.2, -.28, 0), bend=22, RA=(.82, -.16, -.2), RP=(.2, -.2, 1), LA=(.1, -.5, -.3), LF=(.46, 0, -.16), RH=44), "i"),
        (7.1, P(st, yaw=-12, tw=-20, side=-8, hip=(.16, -.4, 0), bend=30, LA=(.16, -.8, -.1), RA=(.36, .16, -.2), LF=(.46, 0, -.16), RH=36, **deep), "o"),
        (7.85, P(st, yaw=56, tw=16, hip=(.22, -.02, 0), bend=-12, LA=(.6, .72, .14), LP=(.4, -.7, -.4), RA=(.34, .1, -.2), LF=(.46, 0, -.16), LH=24, RH=40, look=(0, 12)), "l"),
        (10.4, P(st, yaw=60, tw=18, hip=(.22, .0, 0), bend=-14, LA=(.48, .82, .14), LP=(.4, -.7, -.4), RA=(.34, .1, -.2), LF=(.46, 0, -.16), LH=28, RH=40, look=(0, 14))),
        (12.4, P(st, hip=(.06, -.22, 0), bend=22)), (14, st))
    proud = P(st, yaw=22, hip=(0, -.04, 0), bend=-8, LF=(.14, 0, -.19), RF=(-.1, 0, .2), look=(0, 12))
    belt = P(proud, LA=(.2, -.42, .42), RA=(.2, -.42, -.42), LP=(-.1, -.3, -1), RP=(-.1, -.3, 1), bend=-4, look=(0, 6))
    c["victory"] = Clip([(0, st, "s"), (.45, P(proud, LA=(.05, .92, -.32), RA=(.05, .92, .32)), "o"), (.8, P(proud, hip=(0, -.08, 0), LA=(.05, .82, -.4), RA=(.05, .82, .4)), "s"),
        (1.1, P(proud, LA=(.05, .92, -.32), RA=(.05, .92, .32)), "s"), (1.6, belt, "s"), (1.95, P(belt, bend=-6, look=(0, 9)), "s")], 2.0)
    return c


def belal(k):
    st = STANCE["belal"]
    c = {}
    c["jab"] = steps(k["jab"], (0, st),
        (.7, P(st, yaw=28, LA=(.4, .05, .15), hip=(-.02, -.11, 0)), "o"),
        (1.12, P(st, yaw=52, tw=10, hip=(.1, -.12, 0), LA=(.99, .08, .12), LF=(.36, 0, -.12)), "l"),
        (1.8, P(st, yaw=52, tw=10, hip=(.1, -.12, 0), LA=(.98, .08, .12), LF=(.36, 0, -.12))), (3, st))
    c["cross"] = steps(k["cross"], (0, st),
        (.7, P(st, yaw=50, tw=10, RA=(.18, .04, -.05), hip=(-.03, -.12, 0)), "o"),
        (1.15, P(st, yaw=-14, tw=-18, hip=(.15, -.14, 0), RA=(.99, .06, -.1), LA=(.36, .14, .2), LF=(.36, 0, -.12), RH=36), "l"),
        (1.9, P(st, yaw=-14, tw=-18, hip=(.15, -.14, 0), RA=(.98, .06, -.1), LA=(.36, .14, .2), LF=(.36, 0, -.12), RH=36)), (3, st))
    c["hook"] = steps(k["hook"], (0, st),
        (.8, P(st, yaw=4, tw=-14, hip=(.02, -.18, 0), LA=(.2, -.08, -.55), LP=(.1, -.2, -1)), "o"),
        (1.4, P(st, yaw=62, tw=16, hip=(.14, -.15, 0), LA=(.78, .14, .3), LP=(.3, .1, -1), LF=(.38, 0, -.12), LH=16, LY=30), "l"),
        (2.6, P(st, yaw=70, tw=22, hip=(.14, -.15, 0), LA=(.6, .14, .6), LP=(.5, .1, -1), LF=(.38, 0, -.12), LH=20, LY=36), "o"), (4, st))
    c["uppercut"] = steps(k["uppercut"], (0, st),
        (1.4, P(st, yaw=58, tw=16, hip=(-.02, -.32, 0), bend=26, RA=(.0, -.72, .1), LK=(1, 0, -.3), RK=(1, 0, .4)), "o"),
        (2.1, P(st, yaw=0, tw=-12, hip=(.16, -.14, 0), bend=4, RA=(.74, .12, -.16), RP=(.1, -1, .2), LF=(.4, 0, -.12), RH=34), "l"),
        (2.8, P(st, yaw=-14, tw=-20, hip=(.17, .0, 0), bend=-12, RA=(.46, .84, -.12), RP=(.5, -.6, .4), LA=(.3, -.05, .15), LF=(.4, 0, -.12), RH=48, look=(0, 12)), "o"),
        (3.9, P(st, yaw=-12, tw=-18, hip=(.16, -.02, 0), bend=-10, RA=(.42, .84, -.12), RP=(.5, -.6, .4), LA=(.3, -.05, .15), LF=(.4, 0, -.12), RH=42, look=(0, 10))), (5, st))

    # Laptop on the left palm, right hand on the keys.
    desk = P(st, yaw=22, hip=(-.02, -.08, 0), bend=10, LA=(.5, -.3, .2), RA=(.56, -.16, -.24), lwd=(1, 0, .05), LP=(-.4, -1, -.5), RP=(-.3, -.8, .9), lc=.05, rc=.35, look=(0, -18))

    def typing(until, speed=.5):
        out, t, i = [], .9, 0
        while t < until:
            out.append((t, P(desk, RA=(.56 + .05 * (i % 3 - 1), -.12 - .07 * (i % 2), -.24 + .05 * (i % 2))), "s"))
            t, i = t + speed, i + 1
        return out
    send = P(desk, yaw=14, hip=(.1, -.14, 0), bend=8, LA=(.82, -.14, .16), RA=(.86, .02, -.12), rc=.6, LF=(.38, 0, -.12), RH=24, look=(0, -4))
    c["brain_hack"] = steps(k["brain_hack"], (0, st), *typing(2.6), (3.05, send, "o"), (5.4, P(send, hip=(.11, -.15, 0))), (7, st), weapon="laptop")
    c["firewall"] = steps(k["firewall"], (0, st), *typing(1.3, .4),
        (2.1, P(desk, hip=(-.05, -.12, 0), RA=(.8, .55, .0), rc=0, rpalm=.6, look=(0, 4)), "o"), (3.6, P(desk, hip=(-.05, -.12, 0), RA=(.8, .5, .0), rc=0, rpalm=.6, look=(0, 2))), (5, st), weapon="laptop")
    aim = P(st, yaw=-4, tw=-14, hip=(.12, -.13, 0), RA=(.96, .08, -.06), LA=(.12, -.3, .1), wd=(1, 0, 0), LF=(.38, 0, -.12), RH=26)
    c["phone_shock"] = steps(k["phone_shock"], (0, P(st, wd=(.4, .9, 0))),
        (1.2, P(st, yaw=48, tw=10, RA=(.22, .1, .0), wd=(.6, .8, 0), look=(0, -10)), "o"), (1.95, aim, "o"),
        (2.4, P(aim, hip=(.09, -.13, 0), pitch=-4)), (2.9, P(aim, RA=(.97, .1, -.05))), (3.4, P(aim, hip=(.1, -.13, 0), pitch=-3)), (4.8, aim), (6, st), weapon="gun")
    stab = P(aim, hip=(.24, -.2, 0), RA=(.97, -.04, -.06), LF=(.54, 0, -.12), RH=38, pitch=6)
    c["overcharge"] = steps(k["overcharge"], (0, P(st, wd=(.4, .9, 0))), (1.3, P(st, yaw=56, tw=16, hip=(-.05, -.2, 0), RA=(-.12, -.1, .1), wd=(.9, .4, 0)), "o"),
        (2, stab, "l"), (2.5, P(stab, RA=(.94, .02, -.02))), (3, P(stab, RA=(.97, -.06, -.1))), (3.5, P(stab, RA=(.94, .02, -.02))), (4.4, stab), (6, st), weapon="gun")
    blast = P(desk, yaw=8, hip=(.12, -.2, 0), bend=14, LA=(.86, .06, .2), RA=(.84, .1, -.16), lwd=(1, .2, .05), rc=.1, rpalm=.5, LF=(.44, 0, -.16), RF=(-.36, 0, .18), RH=20, look=(0, 0))
    shake = [(4.6 + i * .5, P(blast, hip=(.12 - .025 * (i % 2), -.2, 0), LA=(.86, .06 + .03 * (i % 2), .2)), "s") for i in range(9)]
    c["system_crash"] = steps(k["system_crash"], (0, st), *typing(3.4, .3), (4.05, blast, "o"), *shake, (11, st), weapon="laptop")
    tidy = P(st, yaw=16, hip=(0, -.01, 0), bend=-2, LF=(.05, 0, -.13), RF=(-.04, 0, .13), RY=14, RH=0, LA=(.02, -.93, -.22), RA=(.36, -.1, -.3), RP=(.1, -.8, .9), lc=.4, rc=.7, look=(0, 6))
    c["victory"] = Clip([(0, st, "s"), (.55, P(tidy, LA=(.36, -.42, .2), RA=(.36, -.42, -.2), look=(0, -8)), "s"), (1.0, tidy, "s"),
        (1.3, P(tidy, RA=(.38, -.06, -.34), look=(6, 8)), "s"), (1.9, P(tidy, look=(-6, 8)), "s")], 2.0)
    return c


def sami(k):
    st = STANCE["sami"]
    c = {}
    c["knuckle_jab"] = steps(k["knuckle_jab"], (0, st),
        (.7, P(st, yaw=24, LA=(.35, -.02, .1)), "o"),
        (1.12, P(st, yaw=54, tw=12, hip=(.12, -.16, 0), LA=(.99, .04, .12), LF=(.38, 0, -.15)), "l"),
        (1.8, P(st, yaw=54, tw=12, hip=(.12, -.16, 0), LA=(.98, .04, .12), LF=(.38, 0, -.15))), (3, st))
    c["body_blow"] = steps(k["body_blow"], (0, st),
        (.7, P(st, yaw=54, tw=14, hip=(-.02, -.28, 0), bend=24, RA=(.02, -.5, .2)), "o"),
        (1.15, P(st, yaw=-16, tw=-18, hip=(.18, -.32, 0), bend=26, RA=(.94, -.12, -.1), LA=(.36, .1, .2), LF=(.44, 0, -.15), RH=38), "l"),
        (2, P(st, yaw=-16, tw=-18, hip=(.18, -.32, 0), bend=26, RA=(.94, -.13, -.1), LA=(.36, .1, .2), LF=(.44, 0, -.15), RH=38)), (3, st))
    c["knuckle_hook"] = steps(k["knuckle_hook"], (0, st),
        (.8, P(st, yaw=8, tw=-16, hip=(.0, -.2, 0), LA=(.12, -.05, -.65), LP=(.1, -.2, -1)), "o"),
        (1.4, P(st, yaw=62, tw=18, hip=(.16, -.17, 0), LA=(.82, .12, .25), LP=(.3, .1, -1), LF=(.42, 0, -.15), LH=18, LY=30), "l"),
        (2.7, P(st, yaw=72, tw=24, hip=(.16, -.17, 0), LA=(.6, .1, .62), LP=(.5, .1, -1), LF=(.42, 0, -.15), LH=22, LY=36), "o"), (4, st))
    c["iron_haymaker"] = steps(k["iron_haymaker"], (0, st),
        (1.5, P(st, yaw=76, tw=28, hip=(-.1, -.18, 0), RA=(-.5, .3, .62), RP=(-.3, -.2, 1), LA=(.7, .1, .1), RF=(-.32, 0, .18)), "o"),
        (2.2, P(st, yaw=-14, tw=-18, hip=(.22, -.2, 0), bend=20, RA=(.95, .12, .1), RP=(0, .2, 1), LA=(.1, -.3, .0), LF=(.52, 0, -.15), RH=40), "l"),
        (3, P(st, yaw=-32, tw=-32, hip=(.24, -.24, 0), bend=26, RA=(.6, -.2, -.7), RP=(.4, .2, 1), LA=(.0, -.3, -.1), LF=(.52, 0, -.15), RH=44), "o"),
        (4.2, P(st, yaw=-32, tw=-32, hip=(.24, -.24, 0), bend=26, RA=(.6, -.22, -.7), RP=(.4, .2, 1), LA=(.0, -.3, -.1), LF=(.52, 0, -.15), RH=44)), (5, st))

    # Steps out of the lane while the car goes past, then hops back in.
    def aside(base, z, **over):
        lf, rf, hip = base["LF"], base["RF"], base["hip"]
        return P(base, **{**dict(hip=(hip[0], hip[1], z), LF=(lf[0], lf[1], lf[2] + z), RF=(rf[0], rf[1], rf[2] + z)), **over})
    lane = -1.12
    call = P(st, yaw=30, hip=(0, -.06, 0), bend=-4, RA=(.2, .95, .1), LA=(.2, -.3, -.1), rc=.25, look=(0, 10))
    point = P(st, yaw=10, hip=(.04, -.12, 0), bend=6, RA=(.98, .06, .0), LA=(.05, -.5, -.2), rc=.3, LF=(.3, 0, -.15))
    hop = dict(Lb=1, Rb=1, LL=(.15, -.78, -.12), RL=(-.1, -.8, .12))
    c["chevy_bolt"] = steps(k["chevy_bolt"], (0, st), (1.1, call, "o"), (2, point, "o"), (2.9, aside(point, lane * .5, hip=(0, .12, lane * .5), **hop), "o"),
        (3.7, aside(point, lane), "i"), (6.4, aside(point, lane)), (7.2, aside(st, lane * .5, hip=(0, .08, lane * .5), **hop), "o"), (8, st, "i"))
    slam = P(st, yaw=6, hip=(.08, -.36, 0), bend=30, RA=(.62, -.7, .0), LA=(.2, -.5, -.1), LF=(.36, 0, -.17), RH=30, LK=(1, 0, -.3), RK=(1, 0, .4))
    c["bolt_drop"] = steps(k["bolt_drop"], (0, st), (1.6, call, "o"), (2.4, P(call, RA=(.3, .94, .05))), (3.6, slam, "i"), (5.4, slam), (7, st))
    knife = dict(wd=(1, .1, 0), lwd=(1, .1, 0))
    back = dict(LF=(.5, 0, -.14), RH=36, bend=16)
    right = P(st, yaw=-12, tw=-18, hip=(.2, -.22, 0), RA=(.97, .03, -.1), LA=(.1, -.02, -.2), **knife, **back)
    left = P(st, yaw=54, tw=18, hip=(.2, -.22, 0), RA=(.05, -.05, .2), LA=(.97, .03, .1), **knife, **back)
    stabs = []
    for i in range(4):                                       # one stab for each hit
        stabs.append((1.35 + i * 1.5, right if i % 2 == 0 else left, "o"))
        stabs.append((1.35 + i * 1.5 + .6, P(right if i % 2 == 0 else left, hip=(.19, -.22, 0)), "s"))
    c["dagger_rush"] = steps(k["dagger_rush"], (0, P(st, RA=(.35, -.3, .1), LA=(.5, -.2, .0), wd=(.7, .7, 0), lwd=(.7, .7, 0))),
        (.8, P(st, yaw=56, tw=14, RA=(-.05, -.1, .25), LA=(.6, .0, .1), **knife), "o"), *stabs, (8, P(st, wd=(.7, .7, 0), lwd=(.7, .7, 0))), weapon="dual")
    c["twin_fang"] = steps(k["twin_fang"], (0, P(st, wd=(.7, .7, 0), lwd=(.7, .7, 0))),
        (1.3, P(st, yaw=10, hip=(.0, -.4, 0), bend=32, RA=(.05, -.75, .4), LA=(.05, -.75, -.4), wd=(.3, -.6, .7), lwd=(.3, -.6, -.7), RH=34, LK=(1, 0, -.4), RK=(1, 0, .5)), "o"),
        (2.15, P(st, yaw=6, hip=(.16, -.16, 0), bend=2, RA=(.86, .15, -.05), LA=(.86, .15, .05), wd=(.8, .6, -.2), lwd=(.8, .6, .2), LF=(.42, 0, -.15), RH=34), "l"),
        (3, P(st, yaw=6, hip=(.17, .02, 0), bend=-14, RA=(.4, .82, .3), LA=(.4, .82, -.3), wd=(.1, 1, .35), lwd=(.1, 1, -.35), LF=(.42, 0, -.15), RH=50, look=(0, 14)), "o"),
        (4.4, P(st, yaw=6, hip=(.16, -.02, 0), bend=-10, RA=(.4, .8, .34), LA=(.4, .8, -.34), wd=(.0, 1, .4), lwd=(.0, 1, -.4), LF=(.42, 0, -.15), RH=42, look=(0, 10))),
        (6, P(st, wd=(.7, .7, 0), lwd=(.7, .7, 0))), weapon="dual")
    wave = [(5.2 + i * .9, aside(P(point, RA=(.95, .1, .0) if i % 2 == 0 else (.55, .7, .1)), lane), "s") for i in range(6)]
    c["bolt_rampage"] = steps(k["bolt_rampage"], (0, st), (1.4, P(call, LA=(.2, .95, -.1), lc=.25), "o"), (2.6, P(call, LA=(.25, .9, -.1), lc=.25)),
        (3.2, point, "o"), (4, aside(point, lane * .5, hip=(0, .12, lane * .5), **hop), "o"), (4.7, aside(point, lane), "i"), *wave,
        (11.2, aside(st, lane * .5, hip=(0, .08, lane * .5), **hop), "o"), (12, st, "i"))
    proud = P(st, yaw=22, hip=(0, -.03, 0), bend=-4, LF=(.1, 0, -.17), RF=(-.08, 0, .17), RY=20, RH=0, look=(0, 8))
    c["victory"] = Clip([(0, st, "s"), (.35, P(proud, LA=(.4, -.1, -.4), RA=(.4, -.1, .4)), "o"), (.6, P(proud, LA=(.52, -.1, .2), RA=(.52, -.1, -.2)), "i"),
        (.85, P(proud, LA=(.4, -.1, -.3), RA=(.4, -.1, .3)), "o"), (1.1, P(proud, LA=(.52, -.1, .2), RA=(.52, -.1, -.2)), "i"),
        (1.6, P(proud, RA=(.3, .9, .15), LA=(.0, -.66, -.42)), "o"), (1.95, P(proud, RA=(.3, .88, .15), LA=(.0, -.66, -.42)), "s")], 2.0)
    return c


def rabaa(k):
    st = STANCE["rabaa"]
    open_ = dict(lc=0, rc=0)
    c = {}
    c["spark_palm"] = steps(k["spark_palm"], (0, st),
        (.8, P(st, yaw=56, tw=12, RA=(.1, .02, .1), LA=(.6, .1, .1), rpalm=.6, rc=0), "o"),
        (1.2, P(st, yaw=-10, tw=-14, hip=(.13, -.13, 0), RA=(.98, .08, -.08), LA=(.1, -.2, -.1), rpalm=1, lpalm=.2, rc=0, LF=(.36, 0, -.12), RH=26), "l"),
        (2.7, P(st, yaw=-10, tw=-14, hip=(.13, -.13, 0), RA=(.98, .08, -.08), LA=(.1, -.2, -.1), rpalm=1, lpalm=.2, rc=0, LF=(.36, 0, -.12), RH=26)), (4, st))
    c["rune_swipe"] = steps(k["rune_swipe"], (0, st),
        (.8, P(st, yaw=0, tw=-16, LA=(.15, -.35, .65), RA=(.1, -.1, .3), lpalm=0), "o"),
        (1.4, P(st, yaw=40, tw=4, hip=(.13, -.13, 0), LA=(.95, .14, .0), RA=(.0, -.2, .35), lpalm=.2, LF=(.38, 0, -.12), RH=20), "l"),
        (2.7, P(st, yaw=58, tw=18, hip=(.13, -.13, 0), LA=(.6, .5, -.55), RA=(.0, -.2, .35), lpalm=.1, LF=(.38, 0, -.12), RH=20), "o"), (4, st))
    both = P(st, yaw=4, hip=(.18, -.18, 0), pitch=6, LA=(.95, .06, .14), RA=(.95, .06, -.14), lpalm=1, rpalm=1, LF=(.46, 0, -.13), RH=32, **open_)
    c["arcane_burst"] = steps(k["arcane_burst"], (0, st),
        (.85, P(st, yaw=30, hip=(-.06, -.16, 0), LA=(.3, -.12, .3), RA=(.3, -.12, -.3), lpalm=.4, rpalm=.4, **open_), "o"),
        (1.2, both, "l"), (2.8, P(both, hip=(.19, -.19, 0))), (4, st))
    c["arcane_lance"] = steps(k["arcane_lance"], (0, P(st, wd=(1, .3, 0))),
        (1.6, P(st, yaw=66, tw=18, hip=(-.07, -.14, 0), RA=(-.35, .22, .35), wd=(1, .05, -.05), LA=(.8, .1, .1), rpalm=0, rc=1), "o"),
        (2.15, P(st, yaw=-10, tw=-16, hip=(.22, -.2, 0), RA=(.97, .02, -.1), wd=(1, -.02, 0), LA=(.0, -.2, -.2), lpalm=0, rpalm=0, rc=1, LF=(.5, 0, -.12), RH=38), "l"),
        (4.2, P(st, yaw=-10, tw=-16, hip=(.23, -.2, 0), RA=(.97, .02, -.1), wd=(1, -.02, 0), LA=(.0, -.2, -.2), lpalm=0, rpalm=0, rc=1, LF=(.5, 0, -.12), RH=38)), (6, P(st, wd=(1, .3, 0))), weapon="gun")
    # Calls the little dragon up between the hands, then points it at the opponent.
    cup = P(st, yaw=26, hip=(0, -.16, 0), bend=12, LA=(.5, -.42, .2), RA=(.5, -.42, -.2), lpalm=0, rpalm=0, look=(0, -10), **open_)
    raise_ = P(st, yaw=20, hip=(0, -.05, 0), bend=-5, LA=(.45, .12, -.35), RA=(.45, .12, .35), lpalm=.2, rpalm=.2, look=(0, 8), **open_)
    order = P(st, yaw=-4, tw=-8, hip=(.08, -.13, 0), LA=(.2, -.2, -.4), RA=(.96, .02, -.1), lpalm=.2, rpalm=.3, rc=.3, LF=(.32, 0, -.12), RH=20)
    c["little_dragon"] = steps(k["little_dragon"], (0, cup), (1.4, raise_, "o"), (2.8, order, "o"),
        *[(3 + i + d, P(order, hip=(.08 - .02 * (d > 0), -.13, 0)), "s") for i in (0, 2, 4) for d in (0, .4)], (8, order), (9, st))
    c["rune_eruption"] = steps(k["rune_eruption"], (0, st),
        (1.8, P(st, yaw=8, hip=(.04, -.44, 0), bend=36, LA=(.5, -.8, .1), RA=(.5, -.82, -.1), LF=(.32, 0, -.2), RF=(-.2, 0, .2), RH=35, LK=(1, 0, -.4), RK=(1, 0, .4), lpalm=0, rpalm=0, **open_), "o"),
        (2.4, P(st, yaw=8, hip=(.04, -.43, 0), bend=36, LA=(.5, -.8, .1), RA=(.5, -.82, -.1), LF=(.32, 0, -.2), RF=(-.2, 0, .2), RH=35, LK=(1, 0, -.4), RK=(1, 0, .4), lpalm=0, rpalm=0, **open_)),
        (3.15, P(st, yaw=4, hip=(.06, -.08, 0), bend=-8, LA=(.7, .62, -.05), RA=(.7, .62, .05), LF=(.32, 0, -.2), RF=(-.2, 0, .2), lpalm=.2, rpalm=.2, **open_), "o"),
        (4.6, P(st, yaw=4, hip=(.06, -.08, 0), bend=-8, LA=(.7, .56, -.05), RA=(.7, .56, .05), LF=(.32, 0, -.2), RF=(-.2, 0, .2), lpalm=.2, rpalm=.2, **open_)), (6, st))
    c["gravity_well"] = steps(k["gravity_well"], (0, st),
        (1.2, P(st, yaw=34, LA=(.55, .35, .1), RA=(.5, -.35, -.1), lpalm=.2, rpalm=.2, **open_), "s"),
        (2.3, P(st, yaw=34, hip=(-.06, -.18, 0), LA=(.4, -.3, .3), RA=(.36, .2, -.3), lpalm=.2, rpalm=.2, **open_), "s"),
        (3.05, both, "o"), (4.6, P(both, LA=(.9, .14, .02), RA=(.9, .0, -.02))), (6, st))
    c["blink"] = steps(k["blink"], (0, P(st, hip=(0, -.24, 0), bend=22, LA=(.4, .1, .45), RA=(.4, .1, -.45), RH=20, lpalm=0, rpalm=0)),
        (.9, P(st, yaw=20, hip=(0, .0, 0), bend=-4, LA=(.2, .1, -.7), RA=(.2, .1, .7), lpalm=.4, rpalm=.4, **open_), "o"), (2, st))
    float_ = P(st, yaw=16, Lb=1, Rb=1, hip=(0, .16, 0), LL=(.1, -.92, -.1), RL=(-.15, -.72, .12), LH=35, RH=35, bend=-12, LA=(.25, .88, -.25), RA=(.25, .88, .25), lpalm=.3, rpalm=.3, look=(0, 14), **open_)
    pull = P(float_, hip=(.02, .12, 0), bend=6, LA=(.75, -.05, -.15), RA=(.75, -.05, .15), lpalm=.8, rpalm=.8, look=(0, -2))
    c["meteor_storm"] = steps(k["meteor_storm"], (0, st), (.8, P(st, hip=(0, -.3, 0), bend=20, LA=(.3, -.6, -.2), RA=(.3, -.6, .2)), "o"), (2.4, float_, "o"),
        (3.2, pull, "o"), (5.6, P(pull, hip=(.0, .17, 0))), (8.6, P(pull, hip=(.02, .13, 0))), (10, P(st, hip=(0, -.2, 0), bend=14)), (11, st))
    calm = P(st, yaw=22, hip=(0, -.01, 0), bend=-4, LF=(.06, 0, -.12), RF=(-.05, 0, .13), RY=18, RH=0, LA=(.5, .1, -.35), RA=(.5, .1, .35), lpalm=0, rpalm=0, look=(0, 6), **open_)
    c["victory"] = Clip([(0, st, "s"), (.5, P(calm, LA=(.5, -.35, .15), RA=(.5, -.35, -.15), look=(0, -10)), "s"), (1.0, P(calm, LA=(.2, .85, -.4), RA=(.2, .85, .4), look=(0, 14)), "o"),
        (1.5, calm, "s"), (1.95, P(calm, hip=(0, .0, 0)), "s")], 2.0)
    return c


def abumeshal(k):
    st = STANCE["abumeshal"]
    free = dict(g2w=0)
    c = {}
    step = dict(LF=(.4, 0, -.12), RH=26)
    c["machete_slash"] = steps(k["machete_slash"], (0, st),
        (.7, P(st, yaw=54, tw=20, RA=(.0, .35, .3), wd=(-.4, .85, .35)), "o"),
        (1.2, P(st, yaw=4, tw=-18, hip=(.12, -.15, 0), RA=(.9, .08, -.1), wd=(.95, .15, -.2), LA=(.1, -.2, .0), **step), "l"),
        (2, P(st, yaw=-8, tw=-30, hip=(.12, -.15, 0), RA=(.55, -.4, -.6), wd=(.35, -.5, -.8), LA=(.0, -.3, -.1), **step), "o"), (3, st))
    c["back_slash"] = steps(k["back_slash"], (0, P(st, yaw=4, tw=-20, RA=(.4, -.35, -.55), wd=(.1, -.2, -.97), LA=(.2, -.3, .0))),
        (.65, P(st, yaw=2, tw=-26, RA=(.3, -.2, -.66), wd=(-.4, .1, -.9), LA=(.2, -.3, .0)), "o"),
        (1.2, P(st, yaw=30, tw=4, hip=(.14, -.15, 0), RA=(.92, .1, .05), wd=(.95, .15, .15), LA=(.2, -.35, -.1), **step), "l"),
        (2, P(st, yaw=50, tw=16, hip=(.14, -.15, 0), RA=(.5, .3, .7), wd=(.1, .5, .86), LA=(.4, -.3, .0), **step), "o"), (3, st))
    side = P(st, yaw=2, tw=-6, hip=(.03, -.1, 0), bend=4, RA=(.96, .1, -.08), wd=(1, 0, 0), LA=(.05, -.5, -.25), look=(0, 0), **free)
    c["pistol_shot"] = steps(k["pistol_shot"], (0, P(st, RA=(.4, -.3, .0), wd=(.9, -.3, 0))), (.85, side, "o"), (1.05, side),
        (1.5, P(side, RA=(.86, .24, -.08), wd=(.95, .32, 0), hip=(.0, -.1, 0)), "o"), (2.4, side), (4, P(st, RA=(.4, -.3, .0), wd=(.9, -.3, 0))), weapon="gun")
    aim = P(st, yaw=46, hip=(0, -.13, 0), bend=7, RA=(.32, -.08, -.14), wd=(1, 0, 0), RP=(-.2, -.7, .8), g2=.32, g2w=1, lc=.8, look=(0, 0))
    c["shotgun_blast"] = steps(k["shotgun_blast"], (0, P(aim, wd=(.8, -.5, 0), RA=(.3, -.3, -.1))), (1.3, aim, "o"), (2, aim),
        (2.4, P(aim, hip=(-.13, -.14, 0), pitch=-8, RA=(.18, .02, -.14), wd=(1, .3, 0), RF=(-.34, 0, .16)), "o"), (3.6, P(aim, g2=.2)), (4.2, P(aim, g2=.32)), (6, P(aim, wd=(.9, -.3, 0))), weapon="gun")
    kick = P(aim, hip=(-.03, -.13, 0), RA=(.26, -.06, -.14), wd=(1, .05, 0))
    burst = [(0, P(aim, wd=(1, -.3, 0)))]
    for s in (1, 2, 3):
        burst += [(s, aim, "s"), (s + .3, kick, "o")]
    c["plasma_rifle"] = steps(k["plasma_rifle"], *burst, (4.4, aim), (6, P(aim, wd=(1, -.3, 0))), weapon="gun")
    c["strike_drone"] = steps(k["strike_drone"], (0, P(st, RA=(.4, -.4, .0), wd=(1, 0, 0), **free)),
        (1.2, P(st, yaw=50, tw=14, hip=(-.04, -.2, 0), RA=(-.1, -.3, .3), wd=(1, 0, 0), LA=(.6, .1, .1), **free), "o"),
        (2, P(st, yaw=0, tw=-8, hip=(.12, -.09, 0), RA=(.62, .72, .0), wd=(1, .2, 0), LA=(.1, -.3, -.1), rc=.1, LF=(.38, 0, -.12), RH=28, look=(0, 10), **free), "l"),
        (3.6, P(st, yaw=6, tw=-6, hip=(.08, -.09, 0), RA=(.8, .3, .0), LA=(.55, -.02, .3), rc=.2, LF=(.38, 0, -.12), RH=20, look=(0, 6), **free)), (6, st), weapon=None)
    lunge = dict(LF=(.54, 0, -.12), RH=38)
    c["energy_blade"] = steps(k["energy_blade"], (0, P(st, wd=(.3, 1, .1))),
        (1.4, P(st, yaw=70, tw=24, hip=(-.06, -.2, 0), RA=(-.3, .1, .5), wd=(-.75, .4, .5)), "o"),
        (2.4, P(st, yaw=0, tw=-18, hip=(.22, -.24, 0), RA=(.92, .0, -.1), wd=(.97, -.05, -.2), LA=(.0, -.3, -.2), **lunge), "l"),
        (3.1, P(st, yaw=-22, tw=-34, hip=(.23, -.24, 0), RA=(.45, -.2, -.75), wd=(-.1, -.1, -1), LA=(-.1, -.4, -.4), **lunge), "o"),
        (4.4, P(st, yaw=22, tw=0, hip=(.24, -.16, 0), RA=(.86, .3, .15), wd=(.85, .5, .2), LA=(.1, -.4, -.3), **lunge), "l"),
        (5.2, P(st, yaw=46, tw=14, hip=(.22, -.1, 0), RA=(.35, .75, .5), wd=(-.2, .9, .4), LA=(.3, -.4, -.1), **lunge), "o"), (7, P(st, wd=(.3, 1, .1))))
    c["power_gauntlet"] = steps(k["power_gauntlet"], (0, P(st, rc=1)),
        (1.4, P(st, yaw=64, tw=20, hip=(-.03, -.36, 0), bend=26, RA=(-.15, -.72, .2), LA=(.5, .05, .1), rc=1, LK=(1, 0, -.3), RK=(1, 0, .4)), "o"),
        (2.1, P(st, yaw=-2, tw=-14, hip=(.18, -.15, 0), bend=4, RA=(.82, .14, -.12), RP=(.1, -1, .3), LA=(.2, -.2, .0), rc=1, LF=(.44, 0, -.12), RH=38), "l"),
        (2.8, P(st, yaw=-14, tw=-22, hip=(.2, .04, 0), bend=-14, RA=(.46, .86, -.1), RP=(.5, -.5, .5), LA=(.0, -.4, -.2), rc=1, LF=(.44, 0, -.12), RH=54, look=(0, 14)), "o"),
        (4.4, P(st, yaw=-12, tw=-20, hip=(.18, .0, 0), bend=-12, RA=(.44, .85, -.1), RP=(.5, -.5, .5), LA=(.0, -.4, -.2), rc=1, LF=(.44, 0, -.12), RH=46, look=(0, 12))), (6, st), weapon="fist")
    hold = P(st, yaw=42, hip=(0, -.2, 0), bend=10, RA=(.1, -.7, .05), wd=(1, .02, -.03), g2=.36, g2w=1, lc=.8, look=(0, -2), LF=(.34, 0, -.15), RF=(-.36, 0, .18))
    fire = []
    for i in range(12):                                      # braced against the beam
        fire.append((5.3 + i * .5, P(hold, hip=(-.12 - .02 * (i % 2), -.22, 0), RA=(.03, -.68 + .02 * (i % 2), .05), wd=(1, .03, -.03), pitch=-3, RF=(-.42, 0, .18)), "s"))
    c["hyper_beam"] = steps(k["hyper_beam"], (0, P(hold, wd=(.9, -.4, -.03))), (1.4, hold, "o"), (4.2, P(hold, hip=(-.05, -.26, 0), bend=14)), (5, P(hold, hip=(.02, -.22, 0)), "o"),
        *fire, (13, P(hold, wd=(.9, -.4, -.03))), weapon="gun")
    rest = P(st, yaw=24, hip=(0, -.02, 0), bend=-3, RA=(.22, -.3, .28), wd=(-.45, .88, .1), LA=(.1, -.55, -.35), LF=(.1, 0, -.14), RF=(-.08, 0, .15), RY=20, RH=0, look=(0, 7))
    c["victory"] = Clip([(0, st, "s"), (.4, P(rest, RA=(.7, .1, .1), wd=(1, .1, 0)), "o"), (.7, P(rest, RA=(.5, .4, .3), wd=(.1, 1, .2)), "s"), (1.1, rest, "o"),
        (1.9, P(rest, bend=-5, look=(0, 11)), "s")], 2.0)
    return c


MOVES = {"mo": mo, "belal": belal, "sami": sami, "rabaa": rabaa, "abumeshal": abumeshal}

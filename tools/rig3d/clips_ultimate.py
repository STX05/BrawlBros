"""Two clips per fighter for the ultimate: "ultimate" (the strike that starts it, keys in steps)
and "ultimate_pose" (the title of the scene that follows when it lands, keys in seconds). The
rest of the scenes is in clips_scene.py."""
import numpy as np

from clip_tools import Clip, P, steps

POSE = 1.5
STRIKE = dict(n=12, fps=12)                      # every FighterLook3D.ultimate uses this timing
FIST = dict(lc=1, rc=1)
OPEN = dict(lc=0, rc=0)
CROUCH = dict(LK=(1, 0, -.4), RK=(1, 0, .5))


def pose(*keys, weapon="default"):
    return Clip([(k[0], k[1], k[2] if len(k) > 2 else "s") for k in keys], POSE, weapon=weapon)


def shaking(at, until, base, gap=.07, **by):
    """The same pose trembling with power."""
    out, i = [], 0
    while at < until:
        over = {part: np.asarray(base[part], float) + (np.asarray(move, float) if i % 2 else 0) for part, move in by.items()}
        out.append((at, P(base, **over), "l"))
        at, i = at + gap, i + 1
    return out


def ninja(st):
    low = P(st, yaw=48, hip=(-.02, -.3, 0), bend=22, RA=(.12, -.66, -.42), wd=(-.75, -.2, .55), g2w=0, LA=(.3, -.55, .1), lc=.8, RH=24, look=(0, -14), **CROUCH)
    eyes = P(st, yaw=30, hip=(0, -.12, 0), bend=2, RA=(.5, .1, .1), wd=(.12, .06, -1), g2w=0, LA=(.5, .16, .35), lc=.1, lpalm=.3, look=(0, 0))
    dash = P(st, pitch=24, hip=(.16, -.28, 0), LF=(.56, 0, -.1), RF=(-.54, 0, .12), RH=48, look=(0, 6), g2w=0, LA=(-.2, -.5, .0))
    c = {"ultimate_pose": pose((0, st), (.3, low, "o"), (.7, P(low, hip=(-.02, -.33, 0))), (1.0, eyes, "o"), (1.5, P(eyes, look=(0, 3), hip=(.02, -.13, 0))))}
    c["ultimate"] = steps(STRIKE, (0, P(low, look=(0, 0))), (2.6, P(low, hip=(-.08, -.36, 0), yaw=58), "o"),
        (3.2, P(dash, yaw=30, tw=10, RA=(.2, -.1, .7), wd=(.3, .1, .95)), "l"), (4, P(dash, yaw=0, tw=-22, RA=(.95, .0, -.1), wd=(.95, .05, -.2)), "o"),
        (6.6, P(dash, yaw=-16, tw=-34, RA=(.35, -.1, -.85), wd=(-.35, .0, -.95)), "o"),
        (8.4, P(st, yaw=20, hip=(0, -.05, 0), bend=0, RA=(.3, -.75, .35), wd=(.7, -.65, .3), g2w=0, LA=(.05, -.7, -.35), look=(0, -8)), "s"),
        (10.4, P(st, yaw=20, hip=(0, -.05, 0), RA=(.3, -.75, .35), wd=(.7, -.65, .3), g2w=0, LA=(.05, -.7, -.35), look=(0, -8))), (12, st))
    return c


def wrestler(st):
    coil = P(st, hip=(-.02, -.34, 0), bend=36, LA=(.35, -.55, -.3), RA=(.35, -.55, .3), look=(0, -18), **FIST, **CROUCH)
    roar = P(st, yaw=20, hip=(0, -.1, 0), bend=-18, LA=(.12, .42, -.72), RA=(.12, .42, .72), LP=(-.2, .0, -1), RP=(-.2, .0, 1), look=(0, 22), LF=(.2, 0, -.2), RF=(-.16, 0, .22), **FIST)
    c = {"ultimate_pose": pose((0, st), (.45, coil, "o"), (.75, roar, "o"), *shaking(.8, 1.45, roar, hip=(0, -.018, 0), RA=(0, .03, .02), LA=(0, .03, -.02)))}
    charge = P(st, yaw=4, pitch=26, hip=(.1, -.24, 0), bend=14, LA=(.74, .3, -.62), RA=(.74, .3, .62), LP=(-.2, -.4, -1), RP=(-.2, -.4, 1), lc=.1, rc=.1, LF=(.44, 0, -.16), RF=(-.44, 0, .16), LH=10, RH=46, look=(0, 10))
    c["ultimate"] = steps(STRIKE, (0, st), (1.7, P(coil, bend=24), "o"), (3.0, charge, "l"), (4.4, P(charge, LF=(-.3, .1, -.16), RF=(.4, 0, .16), LH=30, RH=0), "s"), (5.8, charge, "s"),
        (7.4, P(charge, pitch=14, LA=(.68, .1, .12), RA=(.68, .1, -.12), lc=.9, rc=.9), "o"), (9, P(charge, pitch=8, hip=(.08, -.26, 0), LA=(.62, .06, .14), RA=(.62, .06, -.14), lc=.9, rc=.9)), (12, st))
    return c


def element(st):
    gather = P(st, yaw=60, tw=14, hip=(0, -.28, 0), LA=(.3, -.5, .6), RA=(.1, -.6, -.1), lpalm=0, rpalm=0, bend=16, look=(0, -10), **OPEN)
    rise = P(st, yaw=14, Lb=1, Rb=1, hip=(0, .2, 0), LL=(.12, -.9, -.12), RL=(-.18, -.7, .14), LH=35, RH=35, bend=-14, LA=(.1, .75, -.6), RA=(.1, .75, .6), lpalm=.4, rpalm=.4, look=(0, 14), **OPEN)
    push = P(st, yaw=2, hip=(.24, -.24, 0), pitch=8, LA=(.95, .06, .14), RA=(.95, .06, -.14), lpalm=1, rpalm=1, LF=(.54, 0, -.14), RH=38, **OPEN)
    c = {"ultimate_pose": pose((0, st), (.35, gather, "o"), (.85, rise, "o"), (1.2, P(rise, hip=(0, .25, 0), LA=(.15, .95, -.25), RA=(.15, .95, .25))), (1.5, P(rise, hip=(0, .24, 0), LA=(.15, .95, -.2), RA=(.15, .95, .2))))}
    c["ultimate"] = steps(STRIKE, (0, P(rise, LA=(.15, .95, -.2), RA=(.15, .95, .2))), (2.8, P(st, yaw=30, hip=(-.1, -.2, 0), bend=-8, LA=(.1, .85, .1), RA=(.1, .85, -.1), lpalm=.5, rpalm=.5, **OPEN), "s"),
        (4, push, "i"), (9, P(push, hip=(.26, -.26, 0))), (12, st))
    return c


def soldier(st):
    tube = P(st, yaw=40, hip=(0, -.14, 0), bend=4, RA=(.3, .14, -.05), wd=(1, 0, 0), RP=(.1, -.9, .6), g2=.24, look=(0, 0))
    rest = P(st, yaw=24, hip=(0, -.02, 0), bend=-3, RA=(.3, -.3, .2), wd=(.1, 1, .1), g2w=0, LA=(.05, -.6, -.35), LF=(.12, 0, -.14), RF=(-.1, 0, .15), look=(0, 8))
    kneel = P(tube, hip=(-.02, -.4, 0), LF=(.32, 0, -.14), RF=(-.32, 0, .16), RH=58, RK=(1, -.4, .4))
    c = {"ultimate_pose": pose((0, rest), (.45, P(rest, look=(14, 4)), "s"), (.85, P(tube, wd=(.75, .66, 0)), "o"), (1.15, kneel, "o"), (1.5, P(kneel, look=(0, -3))), weapon="gun")}
    aim = P(st, yaw=44, hip=(0, -.16, 0), bend=6, RA=(.3, -.1, -.14), wd=(1, 0, 0), RP=(-.2, -.7, .8), look=(0, 0))
    c["ultimate"] = steps(STRIKE, (0, st), (2.2, aim, "o"), (3.9, P(aim, hip=(.02, -.17, 0))), (4.4, P(aim, hip=(-.12, -.15, 0), pitch=-7, RA=(.18, .0, -.14), wd=(1, .22, 0)), "o"), (6.4, aim), (9, aim), (12, st), weapon="gun")
    return c


def mo(st):
    wide = dict(LF=(.2, 0, -.2), RF=(-.16, 0, .22))
    apart = P(st, yaw=20, hip=(0, -.1, 0), bend=6, LA=(.42, -.1, -.45), RA=(.42, -.1, .45), LP=(-.2, -.5, -1), RP=(-.2, -.5, 1), look=(0, -6), **wide)
    clash = P(apart, LA=(.52, -.06, .22), RA=(.52, -.06, -.22), bend=12)
    roar = P(st, yaw=20, hip=(0, -.12, 0), bend=-18, LA=(.12, .4, -.7), RA=(.12, .4, .7), LP=(-.2, .0, -1), RP=(-.2, .0, 1), look=(0, 20), **wide)
    c = {"ultimate_pose": pose((0, st), (.25, apart, "o"), (.38, clash, "i"), (.6, P(clash, look=(0, -12))), (.85, roar, "o"),
        *shaking(.9, 1.45, roar, hip=(0, -.018, 0), RA=(0, .03, .02), LA=(0, .03, -.02)))}
    shoot = P(st, yaw=6, pitch=34, bend=16, hip=(.1, -.3, 0), look=(0, 12), LA=(.72, .0, -.5), RA=(.72, .0, .5), LP=(-.2, -.6, -1), RP=(-.2, -.6, 1), lc=.1, rc=.1, LF=(.46, 0, -.15), RF=(-.46, 0, .15), LH=10, RH=50)
    c["ultimate"] = steps(STRIKE, (0, st), (1.7, P(st, yaw=20, hip=(-.05, -.42, 0), bend=34, LA=(.3, -.5, -.3), RA=(.3, -.5, .3), RH=34, **CROUCH), "o"),
        (3.0, shoot, "l"), (4.4, P(shoot, LF=(-.3, .1, -.15), RF=(.4, 0, .15), LH=30, RH=0), "s"), (5.8, shoot, "s"), (7.4, P(shoot, pitch=22, LA=(.66, -.05, .1), RA=(.66, -.05, -.1), lc=.8, rc=.8), "o"), (9, P(shoot, pitch=14, hip=(.08, -.3, 0), LA=(.6, -.1, .12), RA=(.6, -.1, -.12), lc=.8, rc=.8)), (12, st))
    return c


def belal(st):
    desk = P(st, yaw=20, hip=(-.02, -.06, 0), bend=8, LA=(.5, -.26, .2), RA=(.56, -.14, -.24), lwd=(1, 0, .05), LP=(-.4, -1, -.5), RP=(-.3, -.8, .9), lc=.05, rc=.35, look=(0, -18))
    typing = [(.2 + i * .09, P(desk, RA=(.56 + .05 * (i % 3 - 1), -.12 - .07 * (i % 2), -.24 + .05 * (i % 2))), "l") for i in range(8)]
    ready = P(desk, look=(0, 4), RA=(.4, .55, .1), rc=.7, bend=0)
    send = P(desk, yaw=8, hip=(.14, -.2, 0), bend=14, LA=(.88, .06, .2), RA=(.86, .1, -.16), lwd=(1, .2, .05), rc=.1, rpalm=.6, LF=(.46, 0, -.16), RF=(-.36, 0, .18), RH=20, look=(0, 0))
    c = {"ultimate_pose": pose((0, desk), *typing, (1.12, ready, "o"), (1.5, P(ready, RA=(.42, .6, .1)), "s"), weapon="laptop")}
    c["ultimate"] = steps(STRIKE, (0, st), (1.4, P(desk, hip=(-.05, -.12, 0), RA=(.5, -.1, -.2)), "o"), (2.8, P(ready, yaw=44, tw=12, hip=(-.08, -.14, 0), RA=(.0, .3, .4), rc=.4), "s"),
        (4, P(send, RA=(.98, .08, -.06), LA=(.4, -.26, .24), lwd=(1, 0, .05)), "i"), (7.5, P(send, hip=(.15, -.2, 0), RA=(.96, .08, -.06), LA=(.4, -.26, .24), lwd=(1, 0, .05))), (12, st), weapon="laptop")
    return c


def sami(st):
    proud = P(st, yaw=24, hip=(0, -.06, 0), bend=0, LF=(.16, 0, -.18), RF=(-.14, 0, .18), look=(0, 6))
    apart, clash = P(proud, LA=(.4, -.05, -.4), RA=(.4, -.05, .4)), P(proud, LA=(.52, -.05, .2), RA=(.52, -.05, -.2))
    thumb = P(proud, yaw=34, RA=(.12, .42, .5), RP=(-.2, -.6, 1), LA=(.1, -.55, -.35), look=(0, 8))
    c = {"ultimate_pose": pose((0, st), (.22, apart, "o"), (.36, clash, "i"), (.56, apart, "o"), (.7, clash, "i"), (1.0, thumb, "o"), (1.5, P(thumb, RA=(.08, .46, .52))))}
    whirl = P(st, yaw=50, tw=16, hip=(-.05, -.18, 0), RA=(-.1, .85, .4), RP=(-.3, .2, 1), LA=(.6, .1, .1), look=(0, 4))
    hurl = P(st, yaw=-14, tw=-20, hip=(.2, -.2, 0), pitch=6, RA=(.97, .1, -.06), LA=(-.1, -.4, -.3), rc=.1, LF=(.5, 0, -.15), RH=40)
    c["ultimate"] = steps(STRIKE, (0, st), (1.3, whirl, "o"), (2.0, P(whirl, RA=(.3, .85, .1))), (2.8, P(whirl, RA=(-.4, .5, .5)), "s"), (4, hurl, "i"), (7.5, P(hurl, RA=(.9, .0, -.1))), (12, st))
    return c


def rabaa(st):
    join = P(st, yaw=22, hip=(0, -.08, 0), bend=4, LA=(.55, -.02, .26), RA=(.55, -.02, -.26), lpalm=.2, rpalm=.2, look=(0, -16), **OPEN)
    float_ = P(st, yaw=14, Lb=1, Rb=1, hip=(0, .2, 0), LL=(.1, -.94, -.1), RL=(-.16, -.74, .12), LH=38, RH=38, bend=-14, LA=(.12, .5, -.82), RA=(.12, .5, .82), lpalm=.2, rpalm=.2, look=(0, 12), **OPEN)
    c = {"ultimate_pose": pose((0, st), (.4, join, "o"), (.6, P(join, look=(0, -20))), (1.0, float_, "o"), (1.5, P(float_, hip=(0, .25, 0))))}
    call = P(st, yaw=30, hip=(-.02, -.12, 0), bend=-6, LA=(.1, .8, -.3), RA=(.1, .8, .3), lpalm=.3, rpalm=.3, look=(0, 10), **OPEN)
    c["ultimate"] = steps(STRIKE, (0, st), (2.4, call, "o"), (3.1, P(call, hip=(-.04, -.1, 0))), (4, P(st, yaw=2, hip=(.16, -.18, 0), bend=8, LA=(.9, .12, .1), RA=(.94, .1, -.08), lpalm=1, rpalm=1, LF=(.44, 0, -.14), RH=30, **OPEN), "i"), (7.5, P(st, yaw=2, hip=(.15, -.18, 0), bend=8, LA=(.88, .1, .1), RA=(.92, .08, -.08), lpalm=1, rpalm=1, LF=(.44, 0, -.14), RH=30, **OPEN)), (12, st))
    return c


def abumeshal(st):
    low = P(st, yaw=40, hip=(-.02, -.26, 0), bend=18, RA=(-.2, -.5, .4), wd=(-.8, -.3, .4), LA=(.5, .0, .1), look=(0, -8), LF=(.32, 0, -.15), RF=(-.32, 0, .18), RH=20)
    high = P(st, yaw=22, hip=(0, -.05, 0), bend=-8, RA=(.12, .96, .12), wd=(.1, 1, .05), LA=(.05, -.6, -.4), look=(0, 12), LF=(.14, 0, -.17), RF=(-.12, 0, .18))
    c = {"ultimate_pose": pose((0, low), (.3, P(low, hip=(-.02, -.3, 0))), (.6, high, "o"), *shaking(.7, 1.45, high, gap=.08, hip=(0, -.01, 0), RA=(0, .015, .01)))}
    # An ender pearl: gone, there, and a hand on the collar.
    reach = P(st, yaw=0, hip=(.16, -.16, 0), bend=8, LA=(.9, .16, .1), RA=(.88, .14, -.08), lc=.2, rc=.2, LF=(.42, 0, -.14), RH=26)
    c["ultimate"] = steps(STRIKE, (0, st), (1.6, P(st, yaw=56, tw=14, hip=(-.05, -.2, 0), RA=(-.2, .5, .5), LA=(.6, .1, .1)), "o"), (3.6, P(reach, hip=(-.02, -.2, 0), LA=(.4, .1, -.2), RA=(.4, .1, .2))), (4.4, reach, "l"),
        (6.4, P(reach, lc=.9, rc=.9)), (8, P(reach, lc=.9, rc=.9, hip=(.1, -.16, 0))), (12, st), weapon=None)
    return c


MAKERS = {"ninja": ninja, "wrestler": wrestler, "element": element, "soldier": soldier, "mo": mo,
          "belal": belal, "sami": sami, "rabaa": rabaa, "abumeshal": abumeshal}

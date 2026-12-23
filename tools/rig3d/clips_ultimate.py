"""Two clips per fighter for the ultimate: "ultimate_pose" (the 1.5 s cutscene, keys in
seconds) and "ultimate" (the strike, keys in steps; the hit lands from step 4 on)."""
import numpy as np

from clip_tools import Clip, P, steps

POSE = 1.5                                       # Fighter3D.POSE_TIME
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
    fly = P(st, Lb=1, Rb=1, yaw=8, hip=(0, .05, 0), bend=-24, LA=(.05, .92, .12), RA=(.05, .92, -.12), LL=(.3, -.6, -.18), RL=(-.25, -.66, .18), LH=35, RH=45, look=(0, -10), **FIST)
    slam = P(st, yaw=4, hip=(.16, -.42, 0), bend=48, LA=(.72, -.62, .1), RA=(.72, -.62, -.1), LF=(.42, 0, -.22), RF=(-.2, 0, .22), RH=30, look=(0, 10), **FIST, **CROUCH)
    c = {"ultimate_pose": pose((0, st), (.45, coil, "o"), (.75, roar, "o"), *shaking(.8, 1.45, roar, hip=(0, -.018, 0), RA=(0, .03, .02), LA=(0, .03, -.02)))}
    c["ultimate"] = steps(STRIKE, (0, P(coil, bend=30)), (1.9, coil, "o"), (3, fly, "o"), (6.2, P(fly, bend=-28)), (7.6, slam, "i"), (10, P(slam, hip=(.16, -.4, 0))), (12, st))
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
    c["ultimate"] = steps(STRIKE, (0, kneel), (3.9, P(kneel, hip=(.0, -.41, 0))), (4.3, P(kneel, hip=(-.16, -.36, 0), pitch=-14, wd=(1, .28, 0), RA=(.2, .2, -.05)), "o"), (6.5, P(kneel, wd=(1, .05, 0))), (10, kneel), (12, P(tube, wd=(.8, .5, 0))), weapon="gun")
    return c


def mo(st):
    wide = dict(LF=(.2, 0, -.2), RF=(-.16, 0, .22))
    apart = P(st, yaw=20, hip=(0, -.1, 0), bend=6, LA=(.42, -.1, -.45), RA=(.42, -.1, .45), LP=(-.2, -.5, -1), RP=(-.2, -.5, 1), look=(0, -6), **wide)
    clash = P(apart, LA=(.52, -.06, .22), RA=(.52, -.06, -.22), bend=12)
    roar = P(st, yaw=20, hip=(0, -.12, 0), bend=-18, LA=(.12, .4, -.7), RA=(.12, .4, .7), LP=(-.2, .0, -1), RP=(-.2, .0, 1), look=(0, 20), **wide)
    lift = P(st, yaw=16, hip=(-.04, -.04, 0), bend=-20, LA=(-.02, .95, .2), RA=(-.02, .95, -.2), LP=(.2, .2, -1), RP=(.2, .2, 1), LF=(.34, .05, -.18), look=(0, 6))
    slam = P(st, yaw=4, hip=(.24, -.52, 0), pitch=12, bend=48, LA=(.66, -.7, .16), RA=(.66, -.7, -.16), LP=(0, .1, -1), RP=(0, .1, 1), LF=(.52, 0, -.2), RF=(-.3, 0, .2), RH=48, look=(0, 10), **CROUCH)
    c = {"ultimate_pose": pose((0, st), (.25, apart, "o"), (.38, clash, "i"), (.6, P(clash, look=(0, -12))), (.85, roar, "o"),
        *shaking(.9, 1.45, roar, hip=(0, -.018, 0), RA=(0, .03, .02), LA=(0, .03, -.02)))}
    c["ultimate"] = steps(STRIKE, (0, roar), (1.4, P(st, hip=(-.04, -.36, 0), bend=34, LA=(.1, -.7, -.1), RA=(.1, -.7, .1), RH=24, **CROUCH), "o"),
        (3.2, lift, "o"), (4.4, P(lift, bend=-25)), (5.05, slam, "i"), (5.6, P(slam, hip=(.24, -.55, 0), bend=52), "o"), (9.6, P(slam, hip=(.24, -.52, 0))), (12, st))
    return c


def belal(st):
    desk = P(st, yaw=20, hip=(-.02, -.06, 0), bend=8, LA=(.5, -.26, .2), RA=(.56, -.14, -.24), lwd=(1, 0, .05), LP=(-.4, -1, -.5), RP=(-.3, -.8, .9), lc=.05, rc=.35, look=(0, -18))
    typing = [(.2 + i * .09, P(desk, RA=(.56 + .05 * (i % 3 - 1), -.12 - .07 * (i % 2), -.24 + .05 * (i % 2))), "l") for i in range(8)]
    ready = P(desk, look=(0, 4), RA=(.4, .55, .1), rc=.7, bend=0)
    send = P(desk, yaw=8, hip=(.14, -.2, 0), bend=14, LA=(.88, .06, .2), RA=(.86, .1, -.16), lwd=(1, .2, .05), rc=.1, rpalm=.6, LF=(.46, 0, -.16), RF=(-.36, 0, .18), RH=20, look=(0, 0))
    shake = [(4.4 + i * .5, P(send, hip=(.14 - .03 * (i % 2), -.2, 0)), "s") for i in range(10)]
    c = {"ultimate_pose": pose((0, desk), *typing, (1.12, ready, "o"), (1.5, P(ready, RA=(.42, .6, .1)), "s"), weapon="laptop")}
    c["ultimate"] = steps(STRIKE, (0, ready), (2.6, P(ready, hip=(-.08, -.1, 0), RA=(.3, .7, .1)), "s"), (4, send, "i"), *shake, (12, st), weapon="laptop")
    return c


def sami(st):
    proud = P(st, yaw=24, hip=(0, -.06, 0), bend=0, LF=(.16, 0, -.18), RF=(-.14, 0, .18), look=(0, 6))
    apart, clash = P(proud, LA=(.4, -.05, -.4), RA=(.4, -.05, .4)), P(proud, LA=(.52, -.05, .2), RA=(.52, -.05, -.2))
    thumb = P(proud, yaw=34, RA=(.12, .42, .5), RP=(-.2, -.6, 1), LA=(.1, -.55, -.35), look=(0, 8))
    point = P(st, yaw=10, hip=(.04, -.12, 0), bend=6, RA=(.98, .06, .0), LA=(.05, -.5, -.2), rc=.3, LF=(.3, 0, -.15))

    def aside(base, z, **over):
        lf, rf, hip = base["LF"], base["RF"], base["hip"]
        return P(base, **{**dict(hip=(hip[0], hip[1], z), LF=(lf[0], lf[1], lf[2] + z), RF=(rf[0], rf[1], rf[2] + z)), **over})
    hop = dict(Lb=1, Rb=1, LL=(.15, -.78, -.12), RL=(-.1, -.8, .12))
    c = {"ultimate_pose": pose((0, st), (.22, apart, "o"), (.36, clash, "i"), (.56, apart, "o"), (.7, clash, "i"), (1.0, thumb, "o"), (1.5, P(thumb, RA=(.08, .46, .52))))}
    c["ultimate"] = steps(STRIKE, (0, thumb), (1.6, point, "o"), (2.4, aside(point, -.56, hip=(0, .12, -.56), **hop), "o"), (3.3, aside(point, -1.15), "i"), (9.4, aside(P(point, RA=(.55, .75, .1)), -1.15)),
        (10.6, aside(st, -.56, hip=(0, .08, -.56), **hop), "o"), (12, st, "i"))
    return c


def rabaa(st):
    join = P(st, yaw=22, hip=(0, -.08, 0), bend=4, LA=(.55, -.02, .26), RA=(.55, -.02, -.26), lpalm=.2, rpalm=.2, look=(0, -16), **OPEN)
    float_ = P(st, yaw=14, Lb=1, Rb=1, hip=(0, .2, 0), LL=(.1, -.94, -.1), RL=(-.16, -.74, .12), LH=38, RH=38, bend=-14, LA=(.12, .5, -.82), RA=(.12, .5, .82), lpalm=.2, rpalm=.2, look=(0, 12), **OPEN)
    crush = P(st, yaw=14, Lb=1, Rb=1, hip=(.02, .14, 0), LL=(.2, -.86, -.12), RL=(-.2, -.76, .14), LH=30, RH=35, bend=4, LA=(.92, .1, .1), RA=(.92, .1, -.1), lpalm=1, rpalm=1, look=(0, 0), **OPEN)
    c = {"ultimate_pose": pose((0, st), (.4, join, "o"), (.6, P(join, look=(0, -20))), (1.0, float_, "o"), (1.5, P(float_, hip=(0, .25, 0))))}
    c["ultimate"] = steps(STRIKE, (0, float_), (2.8, P(float_, LA=(-.1, .85, -.4), RA=(-.1, .85, .4), bend=-18), "s"), (4, crush, "i"), (9, P(crush, hip=(.04, .16, 0))), (12, st))
    return c


def abumeshal(st):
    hold = P(st, yaw=42, hip=(0, -.2, 0), bend=10, RA=(.1, -.7, .05), wd=(1, .02, -.03), g2=.36, g2w=1, lc=.8, look=(0, -2), LF=(.34, 0, -.15), RF=(-.36, 0, .18))
    high = P(hold, hip=(0, -.06, 0), bend=0, RA=(.25, -.4, .1), wd=(.45, .88, .0), look=(0, 10))
    fire = [(4.3 + i * .5, P(hold, hip=(-.14 - .03 * (i % 2), -.24, 0), RA=(.03, -.68 + .03 * (i % 2), .05), wd=(1, .03, -.03), pitch=-5, RF=(-.44, 0, .18)), "s") for i in range(11)]
    c = {"ultimate_pose": pose((0, P(hold, wd=(.8, -.6, 0))), (.45, high, "o"), (.75, P(high, look=(0, 14))), (1.05, hold, "o"), *shaking(1.1, 1.45, hold, hip=(0, -.012, 0), wd=(0, .015, 0)), weapon="gun")}
    c["ultimate"] = steps(STRIKE, (0, hold), (3.6, P(hold, hip=(-.05, -.27, 0), bend=14)), (4, P(hold, hip=(.02, -.22, 0)), "o"), *fire, (12, P(hold, wd=(.9, -.4, -.03))), weapon="gun")
    return c


MAKERS = {"ninja": ninja, "wrestler": wrestler, "element": element, "soldier": soldier, "mo": mo,
          "belal": belal, "sami": sami, "rabaa": rabaa, "abumeshal": abumeshal}

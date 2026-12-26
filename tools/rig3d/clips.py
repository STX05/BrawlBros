"""Every 3D animation clip. Attack keys are timed in steps of the 2D move, so a
strike lands exactly when the shared MoveData says the hitbox is live."""
import numpy as np

import clips_crew
import clips_direction
import clips_mocap
import clips_pairs
import clips_scene
import clips_ultimate
from clip_tools import TAU, Clip, P, between, loop_clip, steps, swung
from pose import DEFAULT


STANCE = {
    "ninja": P(DEFAULT, yaw=38, hip=(0, -.11, 0), bend=8, LF=(.27, 0, -.1), RF=(-.27, 0, .14), LY=0, RY=48, RH=8,
               RA=(.42, -.62, -.38), wd=(.8, .6, -.05), g2=-.15, g2w=1, lc=1, rc=1),
    "wrestler": P(DEFAULT, yaw=32, hip=(0, -.14, 0), bend=16, LF=(.26, 0, -.14), RF=(-.26, 0, .17), LY=0, RY=42, RH=8,
                  LA=(.62, -.12, .02), RA=(.52, -.2, -.12), lc=.55, rc=.55),
    "element": P(DEFAULT, yaw=42, hip=(0, -.15, 0), bend=5, LF=(.3, 0, -.12), RF=(-.28, 0, .15), LY=0, RY=52, RH=5,
                 LA=(.72, -.02, .12), RA=(.36, -.3, -.2), lc=.1, rc=.1, lpalm=.55, rpalm=.4),
    "soldier": P(DEFAULT, yaw=40, hip=(0, -.08, 0), bend=8, LF=(.24, 0, -.11), RF=(-.24, 0, .14), LY=0, RY=46, RH=5,
                 RA=(.24, -.52, -.22), wd=(.88, -.42, -.22), g2=.33, g2w=1, lc=.8, rc=1),
    **clips_crew.STANCE,
}
# How each fighter holds things: "blade" = weapon leaves the thumb side of the
# fist, "gun" = weapon points where the knuckles point.
WEAPON = {"ninja": "blade", "wrestler": None, "element": None, "soldier": "gun", **clips_crew.WEAPON}


# --- Movement shared by everyone --------------------------------------------

def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def gait(st, speed, period, grounded, lift, body, arms, heel=(38, -9), whip=1.0, width=.09):
    """A walk or run whose feet move back exactly as fast as the body moves on. A foot
    leaves the floor and meets it again at that same speed, so it never jerks.
    heel: how far it is up when the toes push off, and the toes when it lands."""
    reach = speed * period * grounded / 2
    off, land = heel

    def foot(phase):
        phase %= 1
        if phase < grounded:
            s = phase / grounded
            return reach - 2 * reach * s, 0.0, land * (1 - smooth(s / .22)) + off * smooth((s - .52) / .48) ** 1.4
        t = (phase - grounded) / (1 - grounded)
        away = -2 * reach / grounded * (1 - grounded) * whip
        x = (2 * t ** 3 - 3 * t ** 2 + 1) * -reach + (t ** 3 - 2 * t ** 2 + t) * away + (3 * t ** 2 - 2 * t ** 3) * reach + (t ** 3 - t ** 2) * away
        return x, lift * 12.2 * t ** 2 * (1 - t) ** 2 * (1.6 - .6 * t), off * (1 - smooth(t / .75)) + land * smooth((t - .55) / .45)

    def pose(t):
        ph = t / period
        lf, lu, lh = foot(ph)
        rf, ru, rh = foot(ph + .5)
        # The arms trail the hips a little; the body is highest over the standing leg.
        swing, late = np.cos(TAU * ph), np.cos(TAU * (ph - .045))
        rise = np.cos(TAU * 2 * (ph - grounded / 2))
        p = P(st, LF=(lf, lu, -width), RF=(rf, ru, width), LH=lh, RH=rh, LY=0, RY=8, **body(swing, rise, np.sin(TAU * ph)))
        p.update(arms(late))
        return p
    return pose


# How everyone carries themselves: breath and sway while standing (metres), knee bounce
# of a boxer, and roll of the hips and rise of the body in a walk (degrees, metres).
MANNER = {
    "ninja": dict(breath=.009, sway=.012, bounce=0, hips=3.0, rise=.010),
    "wrestler": dict(breath=.016, sway=.026, bounce=0, hips=5.5, rise=.018),
    "element": dict(breath=.013, sway=.020, bounce=0, hips=3.5, rise=.012),
    "soldier": dict(breath=.010, sway=.010, bounce=0, hips=2.5, rise=.011),
    "mo": dict(breath=.012, sway=.020, bounce=.010, hips=4.5, rise=.016),
    "belal": dict(breath=.009, sway=.016, bounce=.016, hips=3.0, rise=.015),
    "sami": dict(breath=.013, sway=.022, bounce=.006, hips=5.0, rise=.017),
    "rabaa": dict(breath=.013, sway=.018, bounce=0, hips=3.5, rise=.011),
    "abumeshal": dict(breath=.011, sway=.014, bounce=0, hips=3.5, rise=.014),
}


def common(name, info):
    st = STANCE[name]
    c = {}
    wave = lambda t, n: np.sin(TAU * t / n)

    own = MANNER[name]

    def idle(t):
        """Weight wanders from foot to foot while the chest, then the hands, follow the breath."""
        b, chest, hands = wave(t, 2.0), wave(t - .16, 2.0), wave(t - .34, 2.0)
        lean, turn = wave(t, 4.0), wave(t - .5, 4.0)
        hop = own["bounce"] * (wave(t, .5) * (.75 + .25 * lean))
        ra, la = np.array(st["RA"]), np.array(st["LA"])
        return P(st, hip=np.array(st["hip"]) + (own["sway"] * lean, 1.2 * own["breath"] * b + hop - own["bounce"], own["sway"] * .7 * turn),
                 yaw=st["yaw"] + 2.6 * turn, roll=-1.8 * turn, bend=st["bend"] + 2.3 * chest, tw=-2.2 * wave(t - .75, 4.0), RH=st["RH"] + 3 * lean + 60 * hop,
                 RA=ra + (.016 * lean, .030 * hands + .5 * hop, .010 * turn), LA=la + (.020 * wave(t + .3, 2.0), .034 * wave(t - .26, 2.0) + .7 * hop, .010 * lean),
                 wd=np.array(st["wd"]) + (0, .03 * hands, .012 * turn), look=(-1.5 * turn, 1.2 * chest))
    c["idle"] = loop_clip(4.0, idle)

    m = .0075
    ra, la = np.array(st["RA"]), np.array(st["LA"])
    def stroll(s, up, side):
        return dict(yaw=st["yaw"] * .55 + 7 * s, tw=-11 * s, roll=own["hips"] * .7 * side, side=-own["hips"] * .6 * side, bend=st["bend"] + 1.2 * up,
                    hip=(0, -.078 + own["rise"] * up, -.016 * side))

    def swing_arms(s):
        return dict(RA=ra + (.07 * s, .016 * s * s, 0), LA=la + (-.07 * s, .016 * s * s, 0), wd=np.array(st["wd"]) + (0, .04 * s, 0))
    walk = gait(st, info["walk"] * m, .72, .6, .1, stroll, swing_arms)
    c["walk"] = loop_clip(.72, walk)
    # Walking back is slower (Fighter3D), so the steps are shorter too.
    back = gait(st, info["walk"] * m * .8, .72, .6, .085, stroll, swing_arms, heel=(26, -4))
    c["walk_back"] = loop_clip(.72, lambda t: back(.72 - t))

    pump = lambda s: dict(RA=(.18 + .42 * s, -.42 + .2 * s, -.12), LA=(.18 - .42 * s, -.42 - .2 * s, .12), lc=1, rc=1, lpalm=0, rpalm=0)
    if name == "ninja":
        pump = lambda s: dict(RA=(-.55, -.62 + .03 * s, .3), wd=(-.93, -.12, .3), g2w=0, LA=(.25 - .3 * s, -.5, .1), lc=1)
    if name == "soldier":
        pump = lambda s: dict(RA=(.22 + .03 * s, -.42, -.3), wd=(.72, .3, -.62))
    if name in clips_crew.CARRY:                            # weapon carried on the run
        pump = lambda s: dict(LA=(.18 - .42 * s, -.42 - .2 * s, .12), lc=1, **clips_crew.CARRY[name])
    run = gait(st, info["run"] * m, .46, .34, .22,
               lambda s, up, side: dict(yaw=11 * s, tw=-21 * s, roll=3 * side, side=-3 * side, pitch=20 - 2 * up, bend=6 + 2 * up, look=(0, -4),
                                        hip=(0, -.09 - .034 * up, -.012 * side)), pump, heel=(48, -4), whip=.55)
    c["run"] = loop_clip(.46, run)

    low = P(st, hip=(-.04, -.4, 0), bend=22, pitch=8, LF=(.24, 0, -.14), RF=(-.2, 0, .16), RH=38, LK=(1, 0, -.4), RK=(1, 0, .5))
    c["crouch"] = loop_clip(2.0, lambda t: P(low, hip=(-.04 + .008 * wave(t - .2, 2.0), -.4 + .014 * wave(t, 2.0), 0), bend=low["bend"] + 2.2 * wave(t - .16, 2.0), tw=1.5 * wave(t - .5, 2.0),
                                             RA=ra + (0, .032 * wave(t - .34, 2.0), 0), LA=la + (.01 * wave(t, 2.0), .032 * wave(t - .28, 2.0), 0)))

    # Off the toes with the legs still long, knees up at the top, then the feet reach for the floor.
    # The game shows each part for as long as it lasts, so they are longer than needed.
    air = P(st, Lb=1, Rb=1, bend=10, LH=25, RH=30)
    both = name in ("ninja", "soldier")                     # a weapon in both hands
    def arms(p, fore, high, wide):
        return swung(p, 0, high * .12) if both else P(p, LA=(fore, high, -wide), RA=(fore - .1, high - .05, wide + .05))
    c["jump_rise"] = Clip([(0, arms(P(air, LL=(.16, -.92, -.1), RL=(-.2, -.95, .1), LH=45, RH=50, bend=4), .4, .2, .3), "s"),
                           (.16, arms(P(air, LL=(.38, -.68, -.09), RL=(-.14, -.9, .1), bend=9), .34, .42, .38), "o"),
                           (.5, arms(P(air, LL=(.42, -.52, -.11), RL=(.04, -.66, .13), bend=15), .34, .36, .42), "s")], .5)
    c["jump_apex"] = Clip([(0, arms(P(air, LL=(.42, -.5, -.12), RL=(.08, -.6, .14), bend=17), .34, .36, .42), "s"),
                           (.2, arms(P(air, LL=(.43, -.44, -.12), RL=(.14, -.52, .14), bend=20), .36, .3, .46), "s"),
                           (.55, arms(P(air, LL=(.34, -.62, -.12), RL=(.02, -.7, .14), bend=16), .34, .4, .5), "s")], .55)
    c["jump_fall"] = Clip([(0, arms(P(air, LL=(.32, -.7, -.12), RL=(.0, -.76, .14), bend=16, LH=16, RH=18), .34, .4, .5), "s"),
                           (.2, arms(P(air, LL=(.22, -.88, -.12), RL=(-.1, -.91, .14), bend=13, LH=8, RH=12), .34, .5, .5), "s"),
                           (.6, arms(P(air, LL=(.2, -.92, -.13), RL=(-.12, -.94, .15), bend=9, LH=4, RH=10), .32, .56, .52), "s")], .6)

    # Knees take the weight after a jump, the arms come down last. FighterModel3D shows it on the way back to idle.
    give = P(st, hip=np.array(st["hip"]) + (.0, -.19, 0), bend=st["bend"] + 15, RH=st["RH"] + 14, LK=(1, 0, -.3), RK=(1, 0, .35), look=(0, 4))
    c["land"] = Clip([(0, swung(P(give, hip=np.array(st["hip"]) + (.0, -.07, 0), bend=st["bend"] + 5), 0, .16), "s"), (.075, swung(give, 0, .02), "o"), (.16, swung(P(give, hip=np.array(st["hip"]) + (.0, -.12, 0), bend=st["bend"] + 9), 0, -.1), "s"),
                      (.29, swung(P(st, hip=np.array(st["hip"]) + (0, .012, 0), bend=st["bend"] - 1), 0, .02), "s"), (.4, st, "s")], .4)

    coil = P(st, hip=np.array(st["hip"]) + (-.05, -.09, 0), bend=st["bend"] + 9, RH=20)
    hop = P(st, Lb=1, Rb=1, hip=np.array(st["hip"]) + (-.05, .13, 0), pitch=-7, bend=st["bend"] + 10, LL=(.4, -.76, -.1), RL=(.02, -.8, .13), LH=5, RH=15)
    c["backdash"] = Clip([(0, swung(coil, 0, -.04), "s"), (.07, swung(hop, .12, .02), "o"), (.17, swung(P(hop, LL=(.34, -.86, -.12), RL=(-.12, -.88, .14)), .1, .12), "s"),
                          (.25, swung(P(coil, LF=(.34, 0, -.13), RF=(-.3, 0, .16)), -.02, .0), "i"), (.32, swung(coil, -.04, -.06), "s"), (.42, st, "s")], .42)

    # Sidestep: a quick shuffle to one side while the whole body slides over.
    for way, sign in (("step_right", 1), ("step_left", -1)):
        lead, trail = ("RF", "LF") if sign > 0 else ("LF", "RF")
        a, b, h = np.array(st[lead]), np.array(st[trail]), np.array(st["hip"])
        off = P(st, hip=h + (0, -.09, .05 * sign), roll=-7 * sign, bend=st["bend"] + 5, **{lead: a + (0, .05, .1 * sign), trail: b + (0, 0, -.06 * sign)})
        wide = P(st, hip=h + (0, -.12, .02 * sign), roll=-11 * sign, bend=st["bend"] + 7, RH=st["RH"] + 12, **{lead: a + (0, .03, .26 * sign), trail: b + (0, 0, -.26 * sign)})
        shut = P(st, hip=h + (0, -.08, -.03 * sign), roll=6 * sign, bend=st["bend"] + 4, **{lead: a + (0, 0, .08 * sign), trail: b + (0, .06, -.04 * sign)})
        def lag(p, z, up):                                   # the arms stay behind, then catch up
            return P(p, RA=np.add(p["RA"], (0, up, z * sign)), LA=np.add(p["LA"], (0, up, z * sign)), look=(0, 2), tw=p["tw"] - 40 * z * sign)
        c[way] = Clip([(0, st, "s"), (.04, lag(off, -.05, .0), "o"), (.11, lag(wide, -.12, .05), "s"), (.19, lag(shut, .07, -.03), "s"), (.32, st, "s")], .32)

    guard = {
        "ninja": P(st, RA=(.52, .02, -.42), wd=(.12, .78, -.62), hip=(-.05, -.17, 0), bend=4, g2w=0, LA=(.5, .12, .3), lpalm=.6, lc=.2),
        "wrestler": P(st, LA=(.4, .3, .3), RA=(.42, .28, -.34), LP=(.1, -1, -.1), RP=(.1, -1, .1), lc=1, rc=1, hip=(-.05, -.18, 0), bend=20, look=(0, -8)),
        "element": P(st, LA=(.66, .12, .2), RA=(.62, .02, -.25), lpalm=1, rpalm=1, hip=(-.05, -.22, 0)),
        "soldier": P(st, LA=(.5, -.05, .22), g2w=0, RA=(.05, -.6, .05), wd=(.5, -.8, .1), hip=(-.05, -.2, 0), bend=14, lc=1),
        **clips_crew.guards(),
    }[name]
    jolt = P(guard, hip=np.array(guard["hip"]) + (-.1, -.02, 0), pitch=-7, bend=guard["bend"] + 6)

    def braced(p):
        return lambda t: P(p, hip=np.array(p["hip"]) + (.010 * wave(t, 1.6), .009 * wave(t, .8), 0), bend=p["bend"] + 1.6 * wave(t - .1, .8), tw=p["tw"] + 1.6 * wave(t - .3, 1.6),
                           RA=np.add(p["RA"], (.006 * wave(t - .2, 1.6), .012 * wave(t - .16, .8), 0)), LA=np.add(p["LA"], (.006 * wave(t - .3, 1.6), .012 * wave(t - .2, .8), 0)))
    c["block"] = loop_clip(1.6, braced(guard))
    # Hits begin in the middle of the jolt: the game itself blends from the pose before.
    c["block_hit"] = steps(info["clips"]["block_hit"], (0, between(guard, jolt, .5)), (.3, jolt, "o"), (.9, between(guard, jolt, .3), "s"), (2, guard))

    # Three ways to take a hit, by its height (Fighter3D adds _upper and _lower). They go on for as long
    # as a stun may last; the game leaves them whenever it ends.
    flail = P(st, g2w=0, lc=.3, rc=.5)
    reel = dict(LF=(.2, 0, -.1), RF=(-.38, 0, .17), RH=22)
    head = P(flail, hip=(-.15, -.13, 0), pitch=-10, bend=-19, tw=15, look=(20, 30), LA=(.5, .08, -.5), RA=(.2, -.2, .6), wd=(.5, .5, .7), **reel)
    sag = P(flail, hip=(-.09, -.19, 0), pitch=3, bend=20, tw=-7, side=5, look=(-10, -18), LA=(.38, -.42, -.12), RA=(.24, -.5, .24), wd=(.7, -.2, .6), **reel)
    c["hitstun_upper"] = Clip([(0, between(st, head, .5), "s"), (.05, head, "o"), (.16, P(head, bend=-22, look=(12, 26), hip=(-.17, -.15, 0), LA=(.42, .2, -.52), RA=(.12, -.05, .66)), "s"),
                               (.42, sag, "s"), (.74, P(sag, side=-4, tw=5, bend=16, hip=(-.07, -.17, .02), look=(8, -8), LA=(.44, -.32, -.1)), "s"), (1.1, P(sag, bend=17, side=2, tw=0, hip=(-.07, -.18, 0), look=(0, -6), LA=(.46, -.26, -.06), RA=(.3, -.4, .1)), "s")], 1.1)
    gut = P(flail, hip=(-.19, -.17, 0), pitch=4, bend=42, tw=9, look=(4, -4), LA=(.36, -.52, .16), RA=(.32, -.5, -.14), wd=(.6, -.6, .5), lc=.7, rc=.8, LF=(.16, 0, -.12), RF=(-.4, 0, .17), RH=24)
    c["hitstun"] = Clip([(0, between(st, gut, .5), "s"), (.05, gut, "o"), (.17, P(gut, hip=(-.21, -.24, 0), bend=46, look=(2, -20)), "s"),
                         (.45, P(gut, hip=(-.15, -.25, .015), bend=38, tw=3, side=4, look=(-4, -22)), "s"), (.76, P(gut, hip=(-.13, -.22, -.01), bend=33, tw=6, side=-2, look=(3, -12)), "s"), (1.1, P(gut, hip=(-.11, -.2, 0), bend=28, tw=4, look=(0, -8)), "s")], 1.1)
    knees = P(flail, hip=(-.03, -.32, .02), pitch=13, bend=20, side=-10, tw=-10, look=(0, 0), LA=(.52, -.42, -.36), RA=(.12, -.4, .56), wd=(.5, -.3, .8), LF=(.12, 0, -.18), RF=(-.32, 0, .2), LH=16, RH=34, LK=(1, 0, .35), RK=(1, 0, .4))
    c["hitstun_lower"] = Clip([(0, between(st, knees, .5), "s"), (.06, knees, "o"), (.18, P(knees, hip=(.0, -.38, .03), pitch=16, bend=25, side=-12, look=(0, -14)), "s"),
                               (.46, P(knees, hip=(-.04, -.29, -.01), pitch=9, side=4, tw=4, LH=6, LK=(1, 0, -.1), LA=(.46, -.4, -.2), RA=(.24, -.46, .34)), "s"), (.78, P(knees, hip=(-.05, -.24, .01), pitch=6, side=-3, tw=0, LH=0, LK=(1, 0, -.2), RH=24, LA=(.44, -.38, -.12), RA=(.28, -.42, .22), bend=22), "s"),
                               (1.1, P(knees, hip=(-.05, -.22, 0), pitch=5, side=0, tw=0, LH=0, LK=(1, 0, -.2), RH=22, LA=(.46, -.32, -.1), RA=(.3, -.38, .16), bend=20), "s")], 1.1)
    # In the air the body goes on turning while arms and legs trail behind it.
    fly = P(st, bf=1, g2w=0, Lb=1, Rb=1, pitch=-62, hip=(-.12, -.3, 0), bend=14, LL=(.5, -.74, -.14), RL=(.32, -.88, .16),
            LA=(.62, .35, -.45), RA=(.5, .3, .55), wd=(.4, .6, .6), look=(0, -15), lc=.2)
    c["launched"] = Clip([(0, P(fly, pitch=-20, bend=30, hip=(-.1, -.12, 0), LL=(.3, -.8, -.12), RL=(.12, -.92, .14), LA=(.7, .1, -.3), RA=(.62, .05, .35)), "s"), (.12, fly, "o"),
                          (.34, P(fly, pitch=-72, bend=4, LL=(.36, -.8, -.18), RL=(.42, -.78, .2), LA=(.5, .56, -.5), RA=(.34, .52, .62), look=(6, -6)), "s"),
                          (.7, P(fly, pitch=-80, bend=-4, LL=(.24, -.88, -.2), RL=(.3, -.8, .22), LA=(.3, .7, -.55), RA=(.16, .62, .68), look=(10, 4)), "s")], .7)
    drop = -.70 if name == "soldier" else -.765
    flat = P(st, bf=1, g2w=0, Lb=1, Rb=1, pitch=-90, bend=0, hip=(0, drop, 0), LL=(-.05, -.97, -.17), RL=(-.08, -.78, .2), RK=(1, .1, .3),
             LA=(-.05, -.55, -.75), RA=(-.05, .1, .92), wd=(.05, .5, .85), look=(18, 4), lc=.2, LH=15, RH=5)
    # Down with a bump: the hips spring up once, arms and legs flop after them.
    c["lying"] = Clip([(0, P(flat, hip=(0, drop + .05, 0), bend=10, LL=(.3, -.88, -.16), RL=(.36, -.76, .18), LA=(.3, -.4, -.7), RA=(.3, .2, .8), look=(4, -10)), "s"),
                       (.07, P(flat, bend=4, LL=(.24, -.92, -.18), RL=(.3, -.78, .2), LA=(.05, -.5, -.75), RA=(.05, .12, .9), look=(8, 6)), "o"),
                       (.17, P(flat, hip=(0, drop + .055, 0), bend=9, LL=(.1, -.96, -.2), RL=(.1, -.8, .22), LA=(.12, -.52, -.72), RA=(.12, .1, .88), look=(12, -4)), "s"),
                       (.29, P(flat, LL=(-.03, -.97, -.18), RL=(-.04, -.79, .21)), "s"), (.38, P(flat, hip=(0, drop + .012, 0), bend=2), "s"), (.55, flat, "s")], .55)
    sit = P(st, bf=.5, g2w=0, pitch=-35, bend=30, hip=(-.12, -.62, 0), LF=(.3, 0, -.14), RF=(.1, 0, .17), LK=(1, .6, -.2), RK=(1, .6, .3),
            RA=(-.4, -.7, .4), LA=(.3, -.5, -.2), wd=(.7, .2, .7))
    c["get_up"] = steps(info["clips"]["get_up"], (0, P(flat, Lb=0, Rb=0, LF=(.45, 0, -.14), RF=(.3, 0, .17), LK=(1, 1, 0), RK=(1, 1, 0))),
                        (.9, sit), (2, P(low, hip=(-.02, -.3, 0))))
    # Out of a knockdown: heels over head away from the opponent, up and over toward them, or a kick off the back.
    tuck = P(flat, bend=62, look=(0, -30), LL=(.34, -.24, -.12), RL=(.36, -.27, .12), LA=(.55, -.5, -.1), RA=(.55, -.5, .1), LH=20, RH=20, lc=.8)
    c["roll_back"] = Clip([(0, flat, "s"), (.08, P(tuck, pitch=-125, hip=(0, -.6, 0)), "o"), (.2, P(tuck, pitch=-215, hip=(0, -.4, 0), look=(0, -50)), "l"),
                           (.32, P(tuck, pitch=-305, hip=(0, -.5, 0), look=(0, -50)), "l"), (.41, P(low, pitch=-352, hip=(-.02, -.42, 0)), "o"), (.5, P(st, pitch=-360), "s")], .5)
    c["roll_forward"] = Clip([(0, flat, "s"), (.09, P(tuck, pitch=0, hip=(0, -.55, 0)), "o"), (.18, P(tuck, pitch=110, hip=(0, -.45, 0)), "l"),
                              (.27, P(tuck, pitch=215, hip=(0, -.54, 0)), "l"), (.34, P(tuck, pitch=290, hip=(0, -.76, 0)), "l"),
                              (.42, P(low, pitch=362, hip=(-.02, -.44, 0)), "o"), (.5, P(st, pitch=360), "s")], .5)
    prop = dict(bf=0, g2w=0, LA=(-.55, -.7, -.45), RA=(-.55, -.7, .45), wd=(-.3, .1, .95), look=(0, 6), lpalm=0)
    coiled = P(st, Lb=1, Rb=1, pitch=-82, hip=(-.05, -.66, 0), bend=30, LL=(.45, .05, -.16), RL=(.3, .3, .12), LK=(.4, 1, -.2), RK=(.4, 1, .2), **prop)
    kick = P(coiled, pitch=-62, hip=(.14, -.42, 0), bend=4, RL=(.84, .5, .06), LL=(.5, -.6, -.14), RH=-10)
    c["rising_kick"] = steps(info["clips"]["rising_kick"], (0, flat), (.75, coiled, "o"), (1.3, kick, "l"), (2.7, P(kick, hip=(.15, -.44, 0))),
                             (4.3, P(low, hip=(.06, -.42, 0), pitch=-6, g2w=0, RA=(.12, -.74, .44), LA=(.12, -.74, -.44))), (7, st))
    duck = P(low, **{part: guard[part] for part in ("LA", "RA", "LP", "RP", "wd", "g2", "g2w", "lc", "rc", "lpalm", "rpalm", "look")})
    c["block_low"] = loop_clip(1.6, braced(duck))
    c["block_low_hit"] = steps(info["clips"]["block_hit"], (0, P(duck, hip=(-.09, -.42, 0), bend=26)), (.3, P(duck, hip=(-.13, -.44, 0), bend=30), "o"), (.9, P(duck, hip=(-.07, -.42, 0), bend=25), "s"), (2, duck))
    return c


# --- Attacks ----------------------------------------------------------------

def ninja(k):
    st = STANCE["ninja"]
    c = {}
    c["slash"] = steps(k["slash"], (0, st),
        (.75, P(st, yaw=52, tw=22, RA=(.1, .12, .15), wd=(-.35, .75, .55)), "o"),
        (1.3, P(st, yaw=6, tw=-22, hip=(.1, -.16, 0), RA=(.82, -.12, -.35), wd=(.93, -.1, -.35), LF=(.38, 0, -.1)), "l"),
        (2, P(st, yaw=-6, tw=-34, hip=(.1, -.16, 0), RA=(.55, -.35, -.75), wd=(.25, -.3, -.92), LF=(.38, 0, -.1)), "o"), (3, st))
    c["thrust"] = steps(k["thrust"], (0, st),
        (.8, P(st, yaw=55, tw=10, RA=(-.05, -.32, .02), wd=(1, .04, -.02), hip=(-.05, -.15, 0)), "o"),
        (1.25, P(st, yaw=2, tw=-20, hip=(.2, -.22, 0), RA=(.96, -.06, -.28), wd=(1, .02, 0), LF=(.52, 0, -.1), RH=30, g2w=.2), "l"),
        (2.8, P(st, yaw=0, tw=-22, hip=(.22, -.23, 0), RA=(.97, -.06, -.28), wd=(1, 0, 0), LF=(.52, 0, -.1), RH=34, g2w=.2)), (4, st))
    c["heavy_strike"] = steps(k["heavy_strike"], (0, st),
        (1.2, P(st, yaw=30, hip=(-.05, -.03, 0), bend=-12, RA=(.12, .88, -.3), wd=(-.45, .85, .05), LF=(.32, .1, -.1)), "o"),
        (1.65, P(st, yaw=25, hip=(.02, -.02, 0), bend=-14, RA=(.1, .92, -.3), wd=(-.65, .75, .05), LF=(.45, .12, -.1))),
        (2.15, P(st, yaw=8, tw=-10, hip=(.22, -.24, 0), bend=22, RA=(.86, .0, -.34), wd=(.95, .2, 0), LF=(.56, 0, -.1), RH=25), "i"),
        (3, P(st, yaw=4, tw=-12, hip=(.24, -.32, 0), bend=34, RA=(.66, -.6, -.36), wd=(.8, -.6, 0), LF=(.56, 0, -.1), RH=32), "o"),
        (4.8, P(st, yaw=4, tw=-12, hip=(.24, -.31, 0), bend=32, RA=(.64, -.62, -.36), wd=(.8, -.6, 0), LF=(.56, 0, -.1), RH=32)), (6, st))
    back = dict(RA=(-.35, -.7, .35), wd=(-.75, -.35, .5), g2w=0)
    c["shuriken"] = steps(k["shuriken"], (0, st),
        (1.4, P(st, yaw=62, tw=22, LA=(.18, .12, .6), lc=.7, **back), "o"),
        (2.05, P(st, yaw=24, tw=-14, hip=(.1, -.16, 0), LA=(.98, .08, .08), lc=0, LF=(.36, 0, -.1), **back), "l"),
        (3.1, P(st, yaw=20, tw=-16, hip=(.1, -.16, 0), LA=(.97, .0, .12), lc=0, LF=(.36, 0, -.1), **back)), (4, st))
    dash = P(st, pitch=22, hip=(.12, -.24, 0), LF=(.52, 0, -.1), RF=(-.5, 0, .12), RH=45, look=(0, 4), g2w=0, LA=(.2, -.5, .1))
    c["dash_strike"] = steps(k["dash_strike"], (0, P(dash, yaw=50, tw=15, RA=(-.45, -.55, .3), wd=(-.9, -.15, .35))),
        (.9, P(dash, yaw=48, tw=20, RA=(-.35, -.35, .4), wd=(-.8, .1, .6))),
        (1.7, P(dash, yaw=5, tw=-20, RA=(.92, -.12, -.1), wd=(.9, .05, .3)), "o"),
        (2.6, P(dash, yaw=-12, tw=-35, RA=(.5, -.1, -.8), wd=(-.1, .05, -1)), "o"),
        (3.8, P(dash, yaw=-12, tw=-35, RA=(.45, -.12, -.8), wd=(-.2, .05, -1))), (5, st))
    c["smoke_escape"] = steps(k["smoke_escape"],
        (0, P(st, hip=(0, -.42, 0), bend=30, g2w=0, LA=(.4, -.1, .4), RH=35, LK=(1, 0, -.4), RK=(1, 0, .5), **{x: back[x] for x in ("RA", "wd")})),
        (.8, P(st, hip=(-.05, -.38, 0), bend=26, g2w=0, LA=(.45, .05, .35), RH=35, LK=(1, 0, -.4), RK=(1, 0, .5), **{x: back[x] for x in ("RA", "wd")})), (2, st))
    spin = P(st, bf=1, Lb=1, Rb=1, g2w=0, hip=(0, .03, 0), bend=6, RA=(.35, -.1, .85), wd=(.35, .05, .93), LA=(.0, .1, -.9),
             LL=(.22, -.9, -.16), RL=(-.2, -.9, .16), LH=20, RH=20)
    c["whirlwind_blade"] = steps(k["whirlwind_blade"], (0, st),
        (.9, P(st, yaw=80, tw=25, hip=(0, -.2, 0), RA=(-.1, -.2, .6), wd=(-.5, .1, .85), g2w=0), "o"),
        (1.3, P(spin, yaw=-10), "l"), (4, P(spin, yaw=-350, hip=(0, .12, 0), RA=(.35, .25, .8)), "l"), (6.3, P(spin, yaw=-640), "l"),
        (7, P(st, yaw=-720 + 2, tw=-20, hip=(.2, -.28, 0), bend=20, RA=(.7, -.45, -.45), wd=(.8, -.5, -.3), LF=(.5, 0, -.1), RH=30), "o"),
        (8, P(st, yaw=-720 + 2, tw=-20, hip=(.2, -.28, 0), bend=20, RA=(.7, -.47, -.45), wd=(.8, -.5, -.3), LF=(.5, 0, -.1), RH=30)),
        (9, P(st, yaw=st["yaw"] - 720)))
    c["victory"] = Clip([(0, st, "s"), (.45, P(st, yaw=20, hip=(0, -.02, 0), bend=-6, RA=(.35, .88, .1), wd=(.1, 1, .05), g2w=0, LA=(-.05, -.75, -.4), look=(0, 14)), "o"),
        (1.3, P(st, yaw=22, hip=(0, -.02, 0), bend=-5, RA=(.33, .88, .1), wd=(.12, 1, .05), g2w=0, LA=(-.05, -.75, -.4), look=(0, 12)), "s"),
        (1.9, P(st, yaw=48, hip=(0, -.02, 0), bend=0, RA=(.2, -.85, .35), wd=(.45, -.75, .3), g2w=0, LA=(.05, -.62, -.38), LF=(.1, 0, -.12), RF=(-.1, 0, .14)), "s")], 2.0)
    return c


def wrestler(k):
    st = STANCE["wrestler"]
    fist = dict(lc=1, rc=1)
    c = {}
    c["jab"] = steps(k["jab"], (0, P(st, **fist)),
        (.75, P(st, yaw=24, LA=(.35, .02, .1), RA=(.4, .05, -.2), **fist), "o"),
        (1.15, P(st, yaw=54, tw=10, hip=(.1, -.15, 0), LA=(.99, .06, .12), RA=(.32, .12, -.22), LF=(.36, 0, -.14), **fist), "l"),
        (1.9, P(st, yaw=54, tw=10, hip=(.1, -.15, 0), LA=(.98, .06, .12), RA=(.32, .12, -.22), LF=(.36, 0, -.14), **fist)), (3, st))
    c["back_fist"] = steps(k["back_fist"], (0, st),
        (.85, P(st, yaw=62, tw=12, RA=(.25, .1, -.72), LA=(.4, -.1, .1), RP=(.3, -.3, 1), **fist), "o"),
        (1.35, P(st, yaw=-18, tw=-14, hip=(.14, -.15, 0), RA=(.97, .1, .0), LA=(.2, -.3, .0), RP=(0, -.4, 1), LF=(.38, 0, -.14), RH=30, **fist), "l"),
        (2.7, P(st, yaw=-24, tw=-16, hip=(.14, -.15, 0), RA=(.93, .08, .12), LA=(.2, -.3, .0), RP=(0, -.4, 1), LF=(.38, 0, -.14), RH=30, **fist)), (4, st))
    kick = dict(LA=(.3, .05, -.1), RA=(-.05, -.35, .45), LF=(.12, 0, -.05), LY=-35, **fist)
    c["low_kick"] = steps(k["low_kick"], (0, st),
        (.8, P(st, yaw=10, hip=(.05, -.08, 0), Rb=1, RL=(.3, -.45, .2), pitch=-4, **kick), "o"),
        (1.3, P(st, yaw=-28, hip=(.12, -.06, 0), Rb=1, RL=(.95, -.22, .0), pitch=-14, RH=15, **kick), "l"),
        (2.8, P(st, yaw=-30, hip=(.12, -.06, 0), Rb=1, RL=(.94, -.22, -.02), pitch=-14, RH=15, **kick)),
        (3.4, P(st, yaw=5, hip=(.05, -.08, 0), Rb=.8, RL=(.25, -.6, .15), **kick)), (4, st))
    c["big_boot"] = steps(k["big_boot"], (0, st),
        (1.6, P(st, yaw=8, hip=(.02, -.05, 0), Rb=1, RL=(.4, -.25, .08), bend=18, **kick), "o"),
        (2.2, P(st, yaw=-22, hip=(.16, .0, 0), Rb=1, RL=(.97, .16, .0), pitch=-26, bend=6, RH=-18, look=(0, -6), **kick), "l"),
        (3.9, P(st, yaw=-22, hip=(.18, .0, 0), Rb=1, RL=(.97, .14, .0), pitch=-26, bend=6, RH=-18, look=(0, -6), **kick)),
        (4.5, P(st, yaw=8, hip=(.06, -.05, 0), Rb=.8, RL=(.35, -.5, .1), **kick)), (5, st))
    reach = P(st, yaw=6, hip=(.2, -.2, 0), pitch=12, LA=(.88, -.12, .12), RA=(.88, -.12, -.12), LF=(.44, 0, -.16), RH=30, lc=.2, rc=.2)
    c["suplex"] = steps(k["suplex"], (0, st), (.9, reach, "o"), (1.7, P(reach, LA=(.6, -.1, .35), RA=(.6, -.1, -.35), lc=.9, rc=.9)),
        (2.5, P(st, yaw=0, hip=(.12, -.24, 0), bend=0, LA=(.5, .3, .25), RA=(.5, .3, -.25), LF=(.25, 0, -.2), RF=(-.1, 0, .2), **fist)),
        (3.4, P(st, yaw=0, hip=(.22, -.18, 0), pitch=-42, bend=-34, LA=(.05, .95, .1), RA=(.05, .95, -.1), look=(0, 60), LF=(.2, 0, -.2), RF=(-.05, 0, .2), RY=10, RH=20, LH=20, **fist)),
        (4.8, P(st, yaw=0, hip=(.24, -.24, 0), pitch=-52, bend=-40, LA=(-.35, .9, .1), RA=(-.35, .9, -.1), look=(0, 65), LF=(.2, 0, -.2), RF=(-.05, 0, .2), RY=10, RH=25, LH=25, **fist)),
        (6, st))
    c["shove_throw"] = steps(k["shove_throw"], (0, st), (.9, reach, "o"), (1.8, P(reach, hip=(.0, -.2, 0), LA=(.42, -.05, .2), RA=(.42, -.05, -.2), lc=.9, rc=.9)),
        (2.6, P(st, yaw=-2, hip=(.26, -.16, 0), pitch=14, LA=(.98, .08, .05), RA=(.98, .08, -.05), LF=(.5, 0, -.16), RH=36, lpalm=1, rpalm=1, lc=0, rc=0), "o"),
        (4, P(st, yaw=-2, hip=(.26, -.16, 0), pitch=14, LA=(.98, .06, .05), RA=(.98, .06, -.05), LF=(.5, 0, -.16), RH=36, lpalm=1, rpalm=1, lc=0, rc=0)), (5, st))
    dive = P(st, bf=1, Lb=1, Rb=1, yaw=0, pitch=72, bend=-14, hip=(0, -.2, 0), LA=(.3, .55, -.72), RA=(.3, .55, .72), LL=(-.12, -.96, -.16), RL=(-.05, -.8, .18), LH=35, RH=35, look=(0, 45), lc=0, rc=0)
    c["flying_press"] = steps(k["flying_press"], (0, st), (.9, P(st, hip=(0, -.3, 0), bend=30, LA=(-.4, -.6, -.2), RA=(-.4, -.6, .2)), "o"), (2.3, dive, "o"),
        (5.2, P(dive, pitch=84)), (6, P(st, hip=(.05, -.4, 0), bend=30, LA=(.6, -.6, -.1), RA=(.6, -.6, .1), RH=30)), (7, st))
    stand = P(st, bf=1, Lb=1, Rb=1, bend=-6, hip=(0, .12, 0), LA=(.05, .97, -.16), RA=(.05, .97, .16), LL=(.12, -.62, -.72), RL=(.12, -.62, .72),
              LH=30, RH=30, look=(0, 30), lpalm=0, rpalm=0, lc=0, rc=0, LP=(-.3, 0, -1), RP=(-.3, 0, 1))
    c["spinning_handstand"] = steps(k["spinning_handstand"], (0, st), (1, P(stand, yaw=0, pitch=180), "o"), (3.9, P(stand, yaw=-540, pitch=180), "l"),
        (5, P(st, yaw=st["yaw"] - 720, pitch=360)))
    c["spinning_handstand"].weapon = None

    def charge(t, a):                                        # running legs under a shoulder charge
        return P(st, yaw=58, pitch=30, bend=14, hip=(.08, -.2, 0), LA=(.3, -.05, .62), RA=(.25, -.45, -.2), LP=(1, -.3, -.2), look=(0, 5),
                 LF=(.42 * np.cos(a), .17 * max(0, np.sin(-a)) ** 1.6, -.1), RF=(-.42 * np.cos(a), .17 * max(0, np.sin(a)) ** 1.6, .1), LH=25 - 20 * np.sin(a), RH=25 + 20 * np.sin(a), RY=10, **fist)
    c["blazing_tackle"] = steps(k["blazing_tackle"], (0, st),
        (1.2, P(st, hip=(-.06, -.34, 0), bend=30, LA=(.35, -.5, -.25), RA=(.35, -.5, .25), RH=20, look=(0, -5), **fist), "o"),
        *[(2 + i * .25, charge(i, i * np.pi / 4), "l") for i in range(17)],
        (6.6, P(st, yaw=20, hip=(0, -.12, 0), bend=-12, LA=(.1, .45, -.6), RA=(.1, .45, .6), look=(0, 12), **fist), "o"),
        (7.4, P(st, yaw=20, hip=(0, -.12, 0), bend=-12, LA=(.1, .45, -.6), RA=(.1, .45, .6), look=(0, 12), **fist)), (8, st))
    flex = P(st, yaw=55, hip=(0, -.05, 0), bend=-6, LA=(.05, .42, -.52), RA=(.05, .42, .52), LP=(0, .1, -1), RP=(0, .1, 1), look=(35, 6), bf=0, LF=(.18, 0, -.16), RF=(-.18, 0, .18), RY=60, **fist)
    c["victory"] = Clip([(0, st, "s"), (.5, flex, "o"), (.9, P(flex, hip=(0, -.09, 0), LA=(.05, .34, -.5), RA=(.05, .34, .5)), "s"), (1.2, flex, "s"),
        (1.8, P(flex, LA=(.05, .9, -.3), RA=(.05, .9, .3)), "s")], 2.0)
    return c


def element(k):
    st = STANCE["element"]
    c = {}
    c["gust_palm"] = steps(k["gust_palm"], (0, st),
        (.8, P(st, yaw=30, LA=(.25, -.05, .2), hip=(-.05, -.17, 0)), "o"),
        (1.2, P(st, yaw=56, tw=8, hip=(.14, -.18, 0), LA=(.98, .06, .1), RA=(.05, -.35, .1), lpalm=1, LF=(.42, 0, -.12), RH=20), "l"),
        (2.8, P(st, yaw=56, tw=8, hip=(.14, -.18, 0), LA=(.98, .06, .1), RA=(.05, -.35, .1), lpalm=1, LF=(.42, 0, -.12), RH=20)), (4, st))
    c["water_whip"] = steps(k["water_whip"], (0, st),
        (.8, P(st, yaw=62, tw=20, RA=(-.35, .3, .4), LA=(.5, .1, .1), rpalm=0), "o"),
        (1.35, P(st, yaw=0, tw=-12, hip=(.12, -.18, 0), RA=(.95, .12, .05), LA=(.05, -.35, -.2), rpalm=0, LF=(.4, 0, -.12), RH=25), "l"),
        (2.6, P(st, yaw=-10, tw=-24, hip=(.12, -.18, 0), RA=(.62, -.05, -.72), LA=(-.1, -.3, -.4), rpalm=0, LF=(.4, 0, -.12), RH=25), "o"), (4, st))
    c["flame_fist"] = steps(k["flame_fist"], (0, st),
        (.8, P(st, yaw=60, tw=16, RA=(-.2, -.3, .15), LA=(.7, .05, .1), rpalm=0, rc=1, hip=(-.04, -.2, 0)), "o"),
        (1.2, P(st, yaw=-14, tw=-18, hip=(.2, -.2, 0), RA=(.99, .04, -.12), LA=(.0, -.35, .0), rpalm=0, rc=1, lc=1, lpalm=0, LF=(.48, 0, -.12), RH=35), "l"),
        (2.9, P(st, yaw=-14, tw=-18, hip=(.2, -.2, 0), RA=(.98, .04, -.12), LA=(.0, -.35, .0), rpalm=0, rc=1, lc=1, lpalm=0, LF=(.48, 0, -.12), RH=35)), (4, st))
    kick = dict(LF=(.1, 0, -.04), LY=-40, LA=(.4, .15, -.2), RA=(-.1, -.1, .6), rpalm=0, lpalm=.3)
    c["tide_ember_kick"] = steps(k["tide_ember_kick"], (0, st),
        (1.7, P(st, yaw=15, hip=(.04, -.06, 0), Rb=1, RL=(.25, -.4, .3), **kick), "o"),
        (2.3, P(st, yaw=-30, hip=(.12, -.02, 0), Rb=1, RL=(.97, .0, .0), pitch=-18, RH=20, **kick), "l"),
        (2.9, P(st, yaw=-20, hip=(.1, -.04, 0), Rb=1, RL=(.5, -.35, .1), pitch=-10, **kick)),
        (3.5, P(st, yaw=-26, hip=(.14, .02, 0), Rb=1, RL=(.84, .5, .0), pitch=-28, RH=10, **kick), "o"),
        (4.7, P(st, yaw=-26, hip=(.14, .0, 0), Rb=1, RL=(.9, .32, .0), pitch=-24, RH=10, **kick)),
        (5.4, P(st, yaw=10, hip=(.05, -.08, 0), Rb=.8, RL=(.25, -.6, .15), **kick)), (6, st))
    coil = P(st, yaw=68, tw=18, hip=(-.05, -.24, 0), LA=(.1, -.55, .68), RA=(-.22, -.5, .12), lpalm=0, rpalm=0, lc=.2, rc=.2)
    push = P(st, yaw=4, tw=-4, hip=(.2, -.24, 0), pitch=6, LA=(.95, .02, .16), RA=(.95, .02, -.16), lpalm=1, rpalm=1, LF=(.5, 0, -.13), RH=34)
    c["fireball"] = steps(k["fireball"], (0, st), (1.5, coil, "o"), (2.05, push, "l"), (3.3, push), (4, st))
    c["tidal_wave"] = steps(k["tidal_wave"], (0, st),
        (1.4, P(coil, hip=(-.08, -.36, 0), LA=(.0, -.85, .4), RA=(-.4, -.7, .2), bend=22), "o"),
        (2.2, P(st, yaw=0, hip=(.16, -.14, 0), LA=(.75, .3, .05), RA=(.75, .3, -.05), lpalm=.6, rpalm=.6, bend=-4, LF=(.44, 0, -.12), RH=30), "o"),
        (3.8, P(st, yaw=-4, hip=(.16, -.12, 0), LA=(.62, .62, .0), RA=(.62, .62, .0), lpalm=.6, rpalm=.6, bend=-8, LF=(.44, 0, -.12), RH=30)), (5, st))
    c["cyclone"] = steps(k["cyclone"], (0, st),
        (1.8, P(st, yaw=-318, hip=(0, -.01, 0), bf=1, Lb=1, Rb=1, LL=(.15, -.92, -.18), RL=(-.15, -.92, .18), LA=(.2, .1, -.85), RA=(.2, .1, .85), lpalm=0, rpalm=0), "s"),
        (2.3, P(push, yaw=-354, LA=(.88, .2, -.1), RA=(.88, -.2, .1)), "o"),
        (3.8, P(push, yaw=-354, LA=(.88, .24, -.1), RA=(.88, -.24, .1))), (5, P(st, yaw=st["yaw"] - 360)))
    c["rock_wall"] = steps(k["rock_wall"], (0, st),
        (.85, P(st, yaw=8, hip=(.05, -.46, 0), bend=38, LA=(.5, -.82, .1), RA=(.5, -.82, -.1), LF=(.34, 0, -.2), RF=(-.2, 0, .2), RH=35, lpalm=0, rpalm=0, lc=1, rc=1, LK=(1, 0, -.4), RK=(1, 0, .4)), "o"),
        (1.6, P(st, yaw=4, hip=(.08, -.14, 0), bend=-6, LA=(.66, .5, .0), RA=(.66, .5, .0), LF=(.34, 0, -.2), RF=(-.2, 0, .2), lpalm=0, rpalm=0, lc=1, rc=1), "o"),
        (3.1, P(st, yaw=4, hip=(.08, -.14, 0), bend=-6, LA=(.66, .46, .0), RA=(.66, .46, .0), LF=(.34, 0, -.2), RF=(-.2, 0, .2), lpalm=0, rpalm=0, lc=1, rc=1)), (4, st))
    hover = P(st, yaw=12, Lb=1, Rb=1, hip=(0, .16, 0), LL=(.1, -.9, -.1), RL=(-.12, -.72, .12), LH=35, RH=35, bend=-10, LA=(.2, .8, -.35), RA=(.2, .8, .35), lpalm=.4, rpalm=.4, look=(0, 10))
    c["four_element_orb"] = steps(k["four_element_orb"], (0, st), (.8, P(coil, hip=(0, -.3, 0)), "o"), (1.7, hover, "s"), (2.6, P(hover, hip=(-.05, .2, 0))),
        (3.05, push, "i"), (5.9, P(push, hip=(.22, -.25, 0))), (7, st))
    calm = P(st, yaw=38, hip=(0, -.02, 0), bend=0, LF=(.08, 0, -.12), RF=(-.08, 0, .14), LA=(.42, -.12, .42), RA=(.42, -.12, -.42), lpalm=.9, rpalm=.9, lc=0, rc=0)
    c["victory"] = Clip([(0, st, "s"), (.6, P(calm, LA=(.05, .75, -.55), RA=(.05, .75, .55)), "s"), (1.3, calm, "s"), (1.9, P(calm, bend=24, look=(0, -20)), "s")], 2.0)
    return c


def soldier(k):
    st = STANCE["soldier"]
    free = dict(g2w=0)
    c = {}
    c["knife_stab"] = steps(k["knife_stab"], (0, P(st, LA=(.5, .0, .1), RA=(.3, -.3, -.1), wd=(.9, .3, 0), **free)),
        (.75, P(st, yaw=56, tw=14, LA=(.6, .1, .1), RA=(-.1, -.1, .2), wd=(.98, .1, 0), **free), "o"),
        (1.15, P(st, yaw=-12, tw=-16, hip=(.18, -.14, 0), LA=(.15, .0, .0), RA=(.98, .05, -.12), wd=(1, .05, 0), LF=(.44, 0, -.11), RH=32, **free), "l"),
        (1.9, P(st, yaw=-12, tw=-16, hip=(.18, -.14, 0), LA=(.15, .0, .0), RA=(.97, .05, -.12), wd=(1, .05, 0), LF=(.44, 0, -.11), RH=32, **free)),
        (3, P(st, LA=(.5, .0, .1), RA=(.3, -.3, -.1), wd=(.9, .3, 0), **free)), weapon="blade")
    c["elbow"] = steps(k["elbow"], (0, P(st, LA=(.5, .0, .1), **free)),
        (.8, P(st, yaw=58, tw=12, LA=(.55, .1, .1), RA=(.1, .0, -.2), RP=(-.6, .2, 1), **free), "o"),
        (1.3, P(st, yaw=-26, tw=-18, hip=(.26, -.16, 0), LA=(.2, -.1, .1), RA=(.32, .12, -.42), RP=(1, .2, .3), LF=(.5, 0, -.11), RH=35, **free), "l"),
        (2.8, P(st, yaw=-28, tw=-18, hip=(.26, -.16, 0), LA=(.2, -.1, .1), RA=(.32, .12, -.42), RP=(1, .2, .3), LF=(.5, 0, -.11), RH=35, **free)),
        (4, P(st, LA=(.5, .0, .1), **free)), weapon=None)
    up = dict(RA=(.2, -.3, -.25), wd=(.55, .55, -.6), LF=(.12, 0, -.05), LY=-30)
    c["front_kick"] = steps(k["front_kick"], (0, st), (.85, P(st, yaw=10, hip=(.03, -.05, 0), Rb=1, RL=(.4, -.35, .08), **up), "o"),
        (1.3, P(st, yaw=-14, hip=(.16, -.03, 0), Rb=1, RL=(.97, -.06, .0), pitch=-16, RH=-15, **up), "l"),
        (2.9, P(st, yaw=-14, hip=(.17, -.03, 0), Rb=1, RL=(.97, -.07, .0), pitch=-16, RH=-15, **up)),
        (3.5, P(st, yaw=8, hip=(.05, -.05, 0), Rb=.8, RL=(.3, -.55, .1), **up)), (4, st))
    c["rifle_butt"] = steps(k["rifle_butt"], (0, st),
        (1.6, P(st, yaw=58, tw=16, hip=(-.04, -.08, 0), RA=(.0, .1, .1), wd=(.55, .8, -.25)), "o"),
        (2.2, P(st, yaw=-20, tw=-16, hip=(.24, -.16, 0), RA=(.74, .12, -.2), wd=(-.62, .72, -.3), LF=(.5, 0, -.11), RH=34), "l"),
        (3.9, P(st, yaw=-22, tw=-16, hip=(.24, -.16, 0), RA=(.74, .08, -.22), wd=(-.65, .7, -.3), LF=(.5, 0, -.11), RH=34)), (5, st))
    aim = P(st, yaw=46, hip=(0, -.12, 0), bend=6, RA=(.3, -.06, -.16), wd=(1, 0, 0), RP=(-.2, -.7, .8), look=(0, 0))
    kickback = P(aim, hip=(-.03, -.12, 0), RA=(.24, -.04, -.16), wd=(1, .05, 0))
    burst = [(0, P(aim, wd=(1, -.1, 0)))]
    for s in (1, 2, 3):
        burst += [(s, aim, "s"), (s + .3, kickback, "o")]
    c["rifle_burst"] = steps(k["rifle_burst"], *burst, (4, aim), (5, st))
    c["grenade"] = steps(k["grenade"], (0, P(st, LA=(.4, .0, .1), RA=(.0, .0, .2), **free)),
        (.65, P(st, yaw=62, tw=16, LA=(.75, .3, .1), RA=(-.55, .4, .2), bend=-8, **free), "o"),
        (1.05, P(st, yaw=-8, tw=-14, hip=(.14, -.12, 0), LA=(.1, -.3, -.2), RA=(.75, .55, .0), LF=(.42, 0, -.11), RH=30, rc=.1, **free), "l"),
        (1.8, P(st, yaw=-14, tw=-20, hip=(.16, -.16, 0), bend=20, LA=(.0, -.3, -.2), RA=(.6, -.4, -.3), LF=(.42, 0, -.11), RH=30, rc=.1, **free), "o"),
        (3, P(st, **free)), weapon=None)
    tube = P(st, yaw=40, hip=(0, -.14, 0), bend=4, RA=(.3, .14, -.05), wd=(1, 0, 0), RP=(.1, -.9, .6), g2=.24, look=(0, 0))
    c["rocket_launcher"] = steps(k["rocket_launcher"], (0, P(tube, wd=(.8, .5, 0), RA=(.25, -.1, 0))), (1.4, tube, "o"), (3, tube),
        (3.3, P(tube, hip=(-.12, -.14, 0), pitch=-9, wd=(1, .12, 0), RF=(-.32, 0, .14)), "o"), (4.4, tube), (5, P(tube, wd=(.9, .2, 0))))
    hold = P(st, yaw=44, hip=(0, -.17, 0), bend=10, RA=(.08, -.82, .08), wd=(1, .02, -.05), g2=.34, look=(0, -3), LF=(.3, 0, -.14), RF=(-.32, 0, .18))
    gun = [(0, P(hold, wd=(1, -.2, -.05))), (.8, hold, "o")]
    for s in range(1, 6):
        gun += [(s, hold, "s"), (s + .3, P(hold, hip=(-.03, -.165, 0), RA=(.03, -.8, .08), wd=(1, .05, -.05)), "o")]
    c["minigun"] = steps(k["minigun"], *gun, (7, hold))
    kneel = P(st, yaw=30, hip=(-.02, -.43, 0), bend=20, LF=(.3, 0, -.14), RF=(-.32, 0, .16), RH=62, LA=(.95, .1, .1), lc=.4, RA=(.15, -.75, .1), RK=(1, -.4, .4), look=(0, 4), **free)
    barrage = [(0, P(st, **free)), (1.6, kneel, "o")]
    for s in range(2, 8):
        barrage += [(s, kneel, "s"), (s + .35, P(kneel, bend=25, hip=(-.05, -.45, 0)), "o")]
    c["missile_barrage"] = steps(k["missile_barrage"], *barrage, (9, P(st, **free)), weapon=None)
    c["victory"] = Clip([(0, st, "s"), (.5, P(st, yaw=22, hip=(0, -.02, 0), bend=-8, RA=(.15, .9, .05), wd=(.35, .92, .1), g2w=0, LA=(.05, -.65, -.4), look=(0, 12)), "o"),
        (1.0, P(st, yaw=22, hip=(0, -.05, 0), bend=-4, RA=(.18, .75, .05), wd=(.4, .9, .1), g2w=0, LA=(.05, -.65, -.4), look=(0, 10)), "s"),
        (1.4, P(st, yaw=22, hip=(0, -.02, 0), bend=-8, RA=(.15, .92, .05), wd=(.35, .92, .1), g2w=0, LA=(.05, -.65, -.4), look=(0, 12)), "s"),
        (1.9, P(st, yaw=30, hip=(0, -.02, 0), bend=0, RA=(.2, -.5, -.2), wd=(.7, -.55, -.4), LF=(.1, 0, -.12), RF=(-.1, 0, .14)), "s")], 2.0)
    return c


MOVES = {"ninja": ninja, "wrestler": wrestler, "element": element, "soldier": soldier, **clips_crew.MOVES}


# --- Upper and lower versions -------------------------------------------------

def tilted(p, angle, sink, amount):
    """The same pose aimed higher or lower. Planted feet stay where they are."""
    whole = np.radians(angle * amount)

    def turn(v, a=whole):
        return (v[0] * np.cos(a) - v[1] * np.sin(a), v[0] * np.sin(a) + v[1] * np.cos(a), v[2])
    over = {part: turn(p[part]) for part in ("LA", "RA", "wd", "lwd")}
    for leg, free in (("LL", "Lb"), ("RL", "Rb")):
        if p[free] > 0 and p["bf"] == 0:                    # a kick follows, a planted leg does not
            # A leg that points forward never goes past upright, where the knee would turn round.
            shares = [turn(p[leg], whole * share) for share in (1, .8, .6, .4, .2, 0)]
            steep = .55 * np.linalg.norm(p[leg])
            over[leg] = next((v for v in shares if v[0] >= steep or v[1] < 0), p[leg]) if p[leg][0] > 0 else shares[0]
    if not (p["Lb"] > 0 and p["Rb"] > 0):
        over["hip"] = (p["hip"][0], max(p["hip"][1] - sink * amount, -.5), p["hip"][2])
        over["bend"] = p["bend"] + (13 if sink > 0 else -7) * amount
        if sink > 0:
            over["LK"], over["RK"] = (1, 0, -.35), (1, 0, .4)
    return P(p, **over)


def aimed(clip, info, upper):
    """Shots only tip a little: the projectile finds its own height."""
    shoots = bool(info["spawn"]) and info["active"][0] < 0
    angle = (14 if shoots else 30) if upper else (-12 if shoots else -46)
    sink = -.02 if upper else (.24 if shoots else .3)
    if clip.func:                                             # a recording
        first, last = clips_mocap.live_steps(info)
        times = (0, first / info["fps"], (last + 1) / info["fps"], clip.length)
        return Clip(None, clip.length, weapon=clip.weapon, real=clip.real, func=lambda t: tilted(clip.func(t), angle, sink, float(np.interp(t, times, (.5, 1, 1, .35)))))
    last = len(clip.keys) - 1
    keys = [(t, tilted(p, angle, sink, .5 if i == 0 else (.35 if i == last else 1)), ease) for i, (t, p, ease) in enumerate(clip.keys)]
    return Clip(keys, clip.length, weapon=clip.weapon)


# Moves with a single height are drawn the way they look.
ONE_HEIGHT = ("elbow_strike", "calf_kick", "double_leg_takedown", "takedown_slam", "ankle_pick",
              "cable_trip", "clinch_shock", "clinch_discharge", "shadow_sweep", "shadow_throw", "shadow_drop", "chop_block",
              "ground_stomp", "powerbomb", "powerbomb_slam", "undertow", "undertow_flip", "ice_patch", "rifle_sweep", "combat_throw",
              "combat_slam", "sprawl_stance", "low_jab", "low_cross", "low_hammerfist", "ankle_kick", "low_sweep", "rising_high_kick", "hubcap_roll", "collar_crusher", "collar_headbutt", "serpent_rune",
              "levitate_slam", "levitate_drop", "laser_sweep", "magnet_grab", "magnet_slam", "energy_shield", "shield_burst", "dragon_tail")


def lingering(clip):
    """The winner shifts their weight and looks around while the result is shown."""
    end = clip.keys[-1][1]
    t, h = clip.length, np.asarray(end["hip"], float)
    over = P(end, hip=h + (.02, -.01, .035), yaw=end["yaw"] + 5, tw=end["tw"] - 5, look=np.add(end["look"], (14, 2)), bend=end["bend"] - 2)
    return Clip(clip.keys + [(t + .9, over, "s"), (t + 1.5, P(over, bend=end["bend"]), "s"), (t + 2.4, P(end, hip=h + (-.01, 0, -.02), yaw=end["yaw"] - 3, look=np.add(end["look"], (-6, 0))), "s"), (t + 3.2, end, "s")], t + 3.2, weapon=clip.weapon)


def all_clips(name, info):
    known, st = info["clips"], STANCE[name]
    moves = {**MOVES[name](known), **clips_direction.MAKERS[name](known, st), **clips_pairs.kicks(known, st)}
    if name in clips_pairs.MAKERS:
        moves.update(clips_pairs.MAKERS[name](known, st))
    shared = common(name, info)
    moves["victory"] = lingering(moves["victory"])
    real = clips_mocap.MAKERS[name](known, st, info["walk"] * .0075, info["run"] * .0075, {**shared, **moves}) if name in clips_mocap.MAKERS else {}
    old = {}
    for clip in real:                                        # TEMPORARY: the hand-made ones, to compare (F8 in a match)
        here = moves if clip in moves else shared
        old[clip + "_old"] = here[clip]
        if here is moves and "active" in known.get(clip, {}):
            old[clip + "_upper_old"], old[clip + "_lower_old"] = (aimed(here[clip], known[clip], up) for up in (True, False))
        real[clip].weapon = here[clip].weapon
        here[clip] = real[clip]
    for move in [m for m in moves if m != "victory"]:
        if move in ONE_HEIGHT:
            moves[move + "_upper"] = moves[move + "_lower"] = moves[move]
            continue
        moves[move + "_upper"] = aimed(moves[move], info["clips"][move], True)
        moves[move + "_lower"] = aimed(moves[move], info["clips"][move], False)
    return {**shared, **moves, **old, **clips_ultimate.MAKERS[name](STANCE[name]), **clips_scene.all_clips(name, STANCE[name])}
"""Clips made from recordings of real people (mocap.py). They replace the hand-made ones of
the same name; those stay in the model with "_old" at the end, for comparing them in the game.

An attack is played by the game slower before and after the strike (Fighter3D.STRIKE_FRAME and
TAKE_BACK), so the recording is squeezed into the clip the other way round, and looks right."""
import importlib
import os
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

import mocap
import motion
from clip_tools import Clip, P
from pose import DEFAULT

# The same as in Fighter3D.
STRIKE_FRAME = dict(light=10, heavy=12, pair=12, quick=10, shot=15, heavy_shot=15)       # quick: a light key in a stance
QUICKEST = 1.3
TAKE_BACK = dict(light=.42, heavy=.46, heavy_shot=.46)
FIST = dict(lc=1, rc=1)
ANGLES = ("LY", "RY", "yaw")


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Take:
    def __init__(self, name, mirror=False):
        self.rows = mocap.load(name)
        self.strike = float(self.rows.pop("strike"))
        self.length = (len(self.rows["yaw"]) - 1) / mocap.RATE
        if mirror:
            self.rows = mirrored(self.rows)

    def at(self, t):
        x = np.clip(t, 0, self.length) * mocap.RATE
        i = min(int(x), len(self.rows["yaw"]) - 2)
        return {k: v[i] + (v[i + 1] - v[i]) * (x - i) for k, v in self.rows.items()}


def mirrored(rows):
    """Left and right the other way round."""
    out = {}
    for k, v in rows.items():
        to = {"L": "R", "R": "L"}.get(k[0], k[0]) + k[1:] if len(k) == 2 and k[0] in "LR" else k
        if k in ("yaw", "roll", "tw", "side", "LY", "RY"):
            v = -v
        elif k == "look":
            v = v * [-1, 1]
        elif v.ndim == 2:
            v = v * [1, 1, -1]
        out[to] = v
    return out


def moved(p, by):
    """The whole body somewhere else on the floor (forward, right)."""
    step = np.array([by[0], 0, by[1]])
    return P(p, hip=np.add(p["hip"], step), LF=np.add(p["LF"], step), RF=np.add(p["RF"], step))


def turned(p, angle):
    """The whole body, feet included, turned that many degrees to the right."""
    a = np.radians(angle)

    def around(v):
        return np.array([v[0] * np.cos(a) - v[2] * np.sin(a), v[1], v[0] * np.sin(a) + v[2] * np.cos(a)])
    return {**p, **{k: p[k] + angle for k in ANGLES}, **{k: around(p[k]) for k in ("hip", "LF", "RF", "LL", "RL", "LA", "RA", "LP", "RP")}}


def lerp(a, b, share, own=None):
    """From a to b; own: other shares for single numbers."""
    own = own or {}
    return {k: np.asarray(a[k], float) + (np.asarray(b[k], float) - np.asarray(a[k], float)) * own.get(k, share) for k in DEFAULT}


def live_steps(info):
    """First and last step at which a move strikes, fires or, if it does neither, has its effect."""
    if info["active"][0] >= 0:
        return info["active"]
    return (info["spawn"][0], info["spawn"][-1]) if info["spawn"] else (info["n"] // 2, info["n"] // 2)


def shown(info, kind):
    """Clip time -> the time that the player sees, as Fighter3D stretches it. "free": it does not."""
    first, last = live_steps(info)
    if kind == "free":
        return (lambda t: t), first / info["fps"], info["n"] / info["fps"]
    live = (last + 1) / info["fps"]
    waits = min(first, info["lsteps"][0]) if info["lunge"][1] else first      # a leap only waits before it leaves the floor
    before, rest = waits / info["fps"], (first - waits) / info["fps"]
    back = TAKE_BACK.get(kind, 1.0)
    longer = max(((STRIKE_FRAME[kind] - 1) / 60 - rest) / before, 1 / QUICKEST) if before else 1.0

    def real(t):
        return min(t, before) * longer + min(max(t - before, 0), live - before) + max(t - live, 0) / back
    return real, before * longer + rest, real(info["n"] / info["fps"])


def attack(take, info, st, kind, before, after, hold=.05, late=.045, plant="R", leave=.45, settle=.5, change=None, own=None, planted=True, back=0.0):
    """take: its name, or a Take. before, after: seconds of the recording on both sides of the strike. The planted foot
    stands where it stands in the stance; leave and settle: the share of the windup and of the
    way back in which the body goes over from the stance to the recording and back.
    back: metres that he steps back meanwhile, so that a kick lands with the foot and not the shin."""
    take = Take(take) if isinstance(take, str) else take
    real, windup, whole = shown(info, kind)
    hit = windup + late
    when = PchipInterpolator([0, hit * .5, hit, hit + hold, whole], [-before, -before * .42, 0, hold * .35, after])
    at_hit = take.at(take.strike)
    here, there = np.asarray(st[plant + "F"], float), at_hit[plant + "F"]
    here = here - [back, 0, 0]
    by = (here[0] - there[0], here[2] - there[2])
    turns = {k: 360 * np.round((np.asarray(st[k], float) - at_hit[k]) / 360) for k in ANGLES}

    def body(t):
        r = real(t)
        m = {**DEFAULT, **FIST, **take.at(take.strike + float(when(r)))}
        m = moved({**m, **{k: m[k] + turns[k] for k in ANGLES}}, by)
        m["look"] = np.asarray(m["look"]) * .35                        # eyes on the opponent
        if change:
            m = change(m, r - hit)
        m[plant + "F"] = here if planted else m[plant + "F"]
        going = smooth(r / (hit * leave)) if r < hit else 1.0
        coming = 1 - smooth((r - (whole - (whole - hit) * settle)) / ((whole - hit) * settle)) if r > hit else 1.0
        share = min(going, coming)
        return lerp(st, m, share, own(share, r - hit) if own else None)

    # A foot that changes place while the body goes over takes a step.
    times = np.linspace(0, info["n"] / info["fps"], 61)
    path = {foot: np.array([body(t)[foot] for t in times]) for foot in ("LF", "RF")}
    lifts = {}
    for foot, way in path.items():
        speed = np.linalg.norm(np.gradient(way[:, [0, 2]], [real(t) for t in times], axis=0), axis=1)
        lifts[foot] = np.clip(speed - .25, 0, 1.6) * .035

    def pose(t):
        p = body(t)
        for foot, lift in lifts.items():
            spot = np.array(p[foot], float)
            spot[1] = max(spot[1], np.interp(t, times, lift))
            p[foot] = spot
        return p
    return Clip(None, info["n"] / info["fps"], func=pose, real=True)


def ring(rows, length, over):
    """A piece of a recording that ends where it begins: the end fades into what came before."""
    n, m = int(length * mocap.RATE), int(over * mocap.RATE)
    fade = smooth(np.arange(m) / m)
    out = {}
    for k, v in rows.items():
        x = v[m:m + n].copy()
        f = fade.reshape(-1, *[1] * (v.ndim - 1))
        x[-m:] = x[-m:] * (1 - f) + v[:m] * f
        out[k] = x
    return out


def guard(st, take="guard", lively=1.0, hands=1.0):
    """How a boxer waits: the stance stays that of the fighter, all its small movements are real.
    lively, hands: how large they are, compared with the recording."""
    take = Take(take) if isinstance(take, str) else take
    over = .5
    length = take.length - over
    rows = {k: v - np.linspace(0, 1, len(v)).reshape(-1, *[1] * (v.ndim - 1)) * (v[-1] - v[0]) for k, v in take.rows.items()}
    middle = (rows["LF"] + rows["RF"]) / 2
    rows["hip"] = rows["hip"] - middle * [1, 0, 1]
    rows = ring(rows, length, over)
    share = dict(hip=.8, yaw=.7, pitch=.8, roll=.8, bend=.8, tw=.8, side=.8, LA=.8, RA=.8, LP=.5, RP=.5, look=.4, LH=.6, RH=.6)
    off = {k: (rows[k] - rows[k].mean(0)) * by * lively * (hands if k in ARMS else 1) for k, by in share.items()}

    def pose(t):
        x = (t % length) * mocap.RATE
        n = len(off["yaw"])
        i, part = int(x) % n, x % 1
        d = {k: v[i] * (1 - part) + v[(i + 1) % n] * part for k, v in off.items()}
        p = P(st, **{k: np.asarray(st[k], float) + v for k, v in d.items()})
        p["LH"], p["RH"] = max(p["LH"], 0), max(p["RH"], 0)
        return p
    return Clip(None, length, True, func=pose, real=True)


def on_floor(rows):
    """For gaits. Some people walk a few centimetres above the floor that the cameras saw. And the
    heel is worked out from where a foot points: one that stands on its toes points anywhere, so it jumped."""
    out = dict(rows)
    for foot in "LR":
        angle, spot = np.radians(rows[foot + "Y"]), rows[foot + "F"]
        ahead = .15 * np.stack([np.cos(angle) - 1, 0 * angle, np.sin(angle)], -1)
        out[foot + "F"] = spot + ahead - [0, max(np.percentile(spot[:, 1], 4), 0), 0]
    return out


def walk(st, speed, share=.45, name="walk", swagger=1.0):
    """One double step of a real walk at the speed of the fighter, with the hands up. It begins
    with the left foot in front, like all gaits. share: how much the arms swing; swagger: how
    much hips and shoulders turn, compared with the recording."""
    rows = on_floor(Take(name).rows)
    ahead = rows["LF"][:, 0] - rows["RF"][:, 0]
    n = len(ahead)
    peaks = [i for i in range(12, n - 12) if ahead[i] == ahead[max(i - 40, 0):i + 40].max() and ahead[i] > .3]
    first, last = peaks[0], peaks[1]
    over = 10
    count = last - first
    pace = (rows["hip"][last, 0] - rows["hip"][first, 0]) / (count / mocap.RATE)
    length = count / mocap.RATE * pace / speed
    drift = rows["hip"][first, 0] + pace * (np.arange(n) - first) / mocap.RATE
    flat = {k: v.copy() for k, v in rows.items()}
    side = (rows["LF"][:, 2] + rows["RF"][:, 2])[first:last].mean() / 2
    for key in ("hip", "LF", "RF"):                          # on a moving floor
        flat[key][:, 0] -= drift
        flat[key][:, 2] -= side
    # The end glides into the frames before the beginning.
    f = smooth(np.arange(over) / over)
    loop = {}
    for key, v in flat.items():
        x = v[first:last].copy()
        g = f.reshape(-1, *[1] * (v.ndim - 1))
        x[-over:] = x[-over:] * (1 - g) + v[first - over:first] * g
        loop[key] = x
    middle = loop["hip"][:, 0].mean()
    mean = {key: v.mean(0) for key, v in loop.items()}

    def pose(t):
        x = (t % length) / length * count
        i, part = int(x) % count, x % 1
        m = {key: v[i] * (1 - part) + v[(i + 1) % count] * part for key, v in loop.items()}
        d = {key: m[key] - mean[key] for key in m}
        for key in ("yaw", "tw", "roll", "side"):
            d[key] = d[key] * swagger
        p = P(st, yaw=st["yaw"] * .55 + d["yaw"], tw=d["tw"], pitch=d["pitch"] + 3, roll=d["roll"], side=d["side"], bend=st["bend"] + d["bend"],
              look=np.asarray(d["look"]) * .3, LY=-4, RY=8, LH=m["LH"], RH=m["RH"], LK=(1, 0, -.12), RK=(1, 0, .15),
              LF=m["LF"] - [middle, 0, 0], RF=m["RF"] - [middle, 0, 0], hip=(d["hip"][0], m["hip"][1] - .045, d["hip"][2]))
        for hand, sign in (("LA", 1), ("RA", 1)):            # a guard sways less than hanging arms
            p[hand] = np.asarray(st[hand], float) + d[hand] * [share * .35, share * .5, share * .3]
        return p
    return Clip(None, length, True, func=pose, real=True)


# --- Hits: no recording, but springs. The blow moves the trunk; head, hands and hips are
# thrown about by it, each as heavy and as stiff as it is, until they come to rest.

def spring(times, blow, stiff, drag, rest=0.0, delay=0.0):
    """Where something ends up that is pushed at once (units a second) and pulled back to `rest`."""
    x, v, out, dt = 0.0, 0.0, [], 1 / 960
    clock, i = 0.0, 0
    pushed = False
    for t in times:
        while clock < t:
            if not pushed and clock >= delay:
                v, pushed = v + blow, True
            v += ((rest if pushed else 0.0) - x) * stiff * dt - v * drag * dt
            x += v * dt
            clock += dt
        out.append(x)
    return np.array(out)


def struck(st, where):
    """where: "upper" snaps the head back, "middle" folds the body, "lower" takes the legs away."""
    length = 1.1
    t = np.linspace(0, length, 133)
    s = lambda *a, **k: spring(t, *a, **k)
    if where == "upper":
        track = dict(bend=s(-760, 190, 15, -9), pitch=s(-300, 150, 14, -5), tw=s(330, 160, 13, 6), side=s(130, 160, 14, 4), hipx=s(-2.9, 110, 14, -.1), hipy=s(-.6, 120, 13, -.05),
                     nod=s(1050, 210, 14, 10, delay=.012), turn=s(520, 170, 13, 8, delay=.012), lx=s(-2.6, 90, 9, -.1, delay=.03), ly=s(2.6, 90, 9, -.16, delay=.03), rx=s(-2.0, 90, 9, -.08, delay=.04), ry=s(2.0, 85, 9, -.2, delay=.04), out=s(4.6, 95, 10, .16, delay=.03))
    elif where == "middle":
        track = dict(bend=s(520, 170, 15, 13), pitch=s(60, 140, 14, 3), tw=s(90, 150, 13, 3), side=s(-50, 150, 13, -2), hipx=s(-2.9, 120, 15, -.12), hipy=s(-1.1, 120, 13, -.07),
                     nod=s(-420, 200, 14, -10, delay=.03), turn=s(-60, 170, 13, 0, delay=.03), lx=s(1.5, 85, 9, -.12, delay=.02), ly=s(-4.2, 90, 10, -.3, delay=.03), rx=s(1.3, 85, 9, -.06, delay=.03), ry=s(-3.8, 90, 10, -.28, delay=.04), out=s(.3, 95, 10, -.06, delay=.03))
    else:
        track = dict(bend=s(200, 150, 14, 6), pitch=s(170, 140, 13, 5), tw=s(-140, 150, 13, -3), side=s(-190, 150, 13, -4), hipx=s(-.6, 110, 14, -.04), hipy=s(-3.0, 115, 13, -.08),
                     nod=s(-170, 190, 14, -6, delay=.03), turn=s(-120, 170, 13, 0, delay=.03), lx=s(.9, 85, 9, -.08, delay=.03), ly=s(-3.2, 85, 9, -.24, delay=.04), rx=s(-1.5, 85, 9, -.1, delay=.03), ry=s(-1.6, 85, 9, -.2, delay=.05), out=s(3.0, 90, 9, .08, delay=.03))
    # The rear foot steps back under the falling body, the front one is dragged after it.
    back = {"upper": .16, "middle": .17, "lower": .06}[where]

    def pose(now):
        at = {key: float(np.interp(now, t, v)) for key, v in track.items()}
        step, drag = smooth((now - .05) / .16), smooth((now - .16) / .2)
        lift = .07 * np.sin(np.pi * np.clip((now - .05) / .16, 0, 1))
        a, b = np.array(st["RF"], float), np.array(st["LF"], float)
        return P(st, bend=st["bend"] + at["bend"], pitch=st["pitch"] + at["pitch"], tw=st["tw"] + at["tw"], side=st["side"] + at["side"], look=(at["turn"], at["nod"]),
                 hip=np.asarray(st["hip"], float) + (at["hipx"], at["hipy"], .02 * at["side"] / 10), LA=np.asarray(st["LA"], float) + (at["lx"], at["ly"], -at["out"]), RA=np.asarray(st["RA"], float) + (at["rx"], at["ry"], at["out"]),
                 LP=(-.1, -1, -.45 - at["out"]), RP=(-.1, -1, .45 + at["out"]), RF=a + (-back * step, lift, .02 * step), LF=b + (-back * .8 * drag, .015 * np.sin(np.pi * np.clip((now - .16) / .2, 0, 1)), 0),
                 RH=np.clip(st["RH"] + 14 * step, 0, 50), LH=12 * np.sin(np.pi * np.clip((now - .1) / .3, 0, 1)), lc=.8, rc=.8, LK=(1, 0, -.15 if where != "lower" else .3 - .45 * smooth(now / .5)), RK=(1, 0, .3))
    return Clip(None, length, func=pose)

# --- The other moves: pieces of recordings on top of a base ---------------------
# The base is the stance or the hand-made clip; "since" counts the seconds that the player
# sees, from the strike on.

LEGS = ("LF", "RF", "LY", "RY", "LH", "RH", "LK", "RK", "Lb", "Rb", "LL", "RL")
ARMS = ("LA", "RA", "LP", "RP")


def by_hand(clip):
    """The poses of a hand-made clip, as a function of the clip time."""
    if clip.func:
        return clip.func
    times = np.linspace(0, clip.length, int(clip.length * 120) + 2)
    poses = motion.poses(clip, times, True)

    def at(t):
        x = np.clip(t / clip.length, 0, 1) * (len(times) - 1)
        i = min(int(x), len(times) - 2)
        return lerp(poses[i], poses[i + 1], x - i)
    return at


def taken(m, base, share, *parts):
    """These parts of a pose from another one."""
    return {**m, **{k: np.asarray(m[k], float) * (1 - share) + np.asarray(base[k], float) * share for k in parts}}


def tilt(m, leg, by):
    """A kicking leg that many degrees lower."""
    a = np.radians(-by) * m[leg + "b"]
    x, y, z = m[leg + "L"]
    return {**m, leg + "L": np.array([x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a), z])}


def window(since, start, full, fade, end):
    """0 -> 1 between start and full, 1 -> 0 between fade and end."""
    return smooth((since - start) / (full - start)) * (1 - smooth((since - fade) / (end - fade)))


def play(info, st, kind, take, before, after, change=None, base=None, going=None, coming=None, hold=.05, late=.03, spin=0, legs=False, roam=.3, at=0.0, plant=None):
    """One recorded strike. base: what it grows out of and goes back to (clip time -> pose);
    going: seconds before the strike between which the body leaves the base; coming: the same
    for the way back; spin: full turns to the right; legs: the base keeps the legs; roam: how
    much of the way that the recorded person travels is kept; at: strikes that much later in the recording; plant: "L" or "R", the foot that stays where it is."""
    real, windup, whole = shown(info, kind)
    hit = windup + late
    base = base or (lambda t: st)
    before, after = min(before, take.strike + at), min(after, take.length - take.strike - at)
    when = PchipInterpolator([0, hit * .5, hit, hit + hold, max(whole, hit + hold + .05)], [-before, -before * .45, 0, hold * .5, after])
    g = going or (-hit, -hit * .35)
    g = (max(g[0], -hit), max(g[1], -hit * .55))              # a short windup still begins in the base
    c = coming or (hold + (whole - hit) * .3, whole - hit)
    strike = take.strike + at
    first, struck_at = take.at(strike - before), take.at(strike)
    start = first if spin else struck_at                      # whole turns, so that it begins the way the stance faces
    turns = {"yaw": 360 * np.round((float(st["yaw"]) - start["yaw"]) / 360)}
    for k in ("LY", "RY"):
        turns[k] = 360 * np.round((start["yaw"] + turns["yaw"] - start[k]) / 360)
    mark = struck_at["hip"][[0, 2]]
    home = np.asarray(st["hip"], float)

    def pose(t):
        r = real(t)
        since = r - hit
        m = {**DEFAULT, **FIST, **take.at(strike + float(when(r)))}
        m = {**m, **{k: m[k] + turns[k] for k in ANGLES}}
        way = np.asarray(m["hip"])[[0, 2]] - mark
        if plant:
            m = moved(m, (np.asarray(st[plant + "F"], float) - m[plant + "F"])[[0, 2]])
        else:
            m = moved(m, home[[0, 2]] + way * roam + [.06, 0] - way - mark)
        m["look"] = np.asarray(m["look"]) * .35
        b = base(t)
        if legs:
            m = {**taken(m, b, 1, *LEGS), "hip": np.asarray(b["hip"], float)}
        if change:
            m = change(m, since, b)
        a = smooth((since - g[0]) / (g[1] - g[0]))
        z = smooth((since - c[0]) / (c[1] - c[0]))
        if spin and z > 0:
            b = P(b, **{k: b[k] + 360 * spin for k in ANGLES})
        return lerp(b, m, min(a, 1 - z))
    return Clip(None, info["n"] / info["fps"], func=stepping(pose, info["n"] / info["fps"], real), real=True)


def stepping(pose, length, real):
    """A foot that slides over the floor while the body goes over from one thing to the other takes a step."""
    times = np.linspace(0, length, 91)
    seen = [real(t) for t in times]
    lifts = {}
    for foot in ("LF", "RF"):
        way = np.array([pose(t)[foot] for t in times], float)
        speed = np.linalg.norm(np.gradient(way[:, [0, 2]], seen, axis=0), axis=1)
        lifts[foot] = np.clip(speed - .3, 0, 1.8) * .035

    def stepped(t):
        p = dict(pose(t))
        for foot, lift in lifts.items():
            spot = np.array(p[foot], float)
            spot[1] = max(spot[1], np.interp(t, times, lift))
            p[foot] = spot
        return p
    return stepped


def chain(info, st, kind, parts, rate=1.6, mix=.05, before=.16, after=.12, base=None, change=None, late=.02, hold=0.0):
    """Several recorded strikes in a row, as far apart as Hitbox3D lets them hit.
    hold: seconds for which each of them stays where it landed.
    parts: (take, change of the pose or None, seconds after its strike at which it lands)."""
    real, windup, whole = shown(info, kind)
    first, last = live_steps(info)
    every = (last - first + 1) / info["hits"] * .8 / info["fps"]
    hits = [windup + late + every * i for i in range(len(parts))]
    base = base or (lambda t: st)

    def single(i, r):
        take, own, at = parts[i]
        since = r - hits[i]
        far = np.clip((since - np.clip(since, 0, hold)) * rate, -before if i else -max(before, .22), after)
        m = {**DEFAULT, **FIST, **take.at(take.strike + at + far)}
        there = take.at(take.strike + at)
        m = {**m, **{k: m[k] + 360 * np.round((float(st[k]) - there[k]) / 360) for k in ANGLES}}
        m = moved(m, np.asarray(st["hip"], float)[[0, 2]] + [.08, 0] - there["hip"][[0, 2]])
        m["look"] = np.asarray(m["look"]) * .3
        return own(m, since) if own else m

    def pose(t):
        r = real(t)
        m = single(0, r)
        for i in range(1, len(parts)):
            m = lerp(m, single(i, r), smooth((r - (hits[i] - every / 2) + mix) / (2 * mix)))
        b = base(t)
        if change:
            m = change(m, r, b, hits)
        a = smooth(r / (hits[0] * .6))
        z = smooth((r - hits[-1] - .08) / max(whole - hits[-1] - .08, .05))
        return lerp(b, m, min(a, 1 - z))
    return Clip(None, info["n"] / info["fps"], func=stepping(pose, info["n"] / info["fps"], real), real=True)


def alive(base, share=1.0, length=2.0, take="guard", until=None):
    """The small movements of the waiting boxer on top of another pose. until: length of the
    clip if it is no loop; they come and go, so that it begins and ends in its own pose."""
    take = Take(take) if isinstance(take, str) else take
    over = take.length - length
    rows = {k: v - np.linspace(0, 1, len(v)).reshape(-1, *[1] * (v.ndim - 1)) * (v[-1] - v[0]) for k, v in take.rows.items()}
    rows["hip"] = rows["hip"] - (rows["LF"] + rows["RF"]) / 2 * [1, 0, 1]
    rows = ring(rows, length, over)
    by = dict(hip=.7, yaw=.6, pitch=.7, roll=.7, bend=.8, tw=.7, side=.7, LA=.6, RA=.6)
    off = {k: (rows[k] - rows[k].mean(0)) * v * share for k, v in by.items()}

    def pose(t):
        x = (t % length) * mocap.RATE
        n = len(off["yaw"])
        i, part = int(x) % n, x % 1
        p = base(t)
        now = window(t, 0, .25, until - .25, until) if until else 1.0
        return P(p, **{k: np.asarray(p[k], float) + now * (v[i] * (1 - part) + v[(i + 1) % n] * part) for k, v in off.items()})
    return pose


def gait(st, take, speed, sink, arms=1.0, turn=1.0, wide=1.0, lean=0.0):
    """One double step of a recording as a loop, at the speed of the fighter (see walk)."""
    rows = on_floor(take.rows)
    ahead = rows["LF"][:, 0] - rows["RF"][:, 0]
    n = len(ahead)
    peaks = [i for i in range(9, n - 9) if ahead[i] == ahead[max(i - 30, 0):i + 30].max() and ahead[i] > .2]
    first, last = peaks[0], peaks[1]
    over = 8
    count = last - first
    pace = (rows["hip"][last, 0] - rows["hip"][first, 0]) / (count / mocap.RATE)
    length = count / mocap.RATE * pace / speed
    drift = rows["hip"][first, 0] + pace * (np.arange(n) - first) / mocap.RATE
    off = (rows["hip"][last, 2] - rows["hip"][first, 2]) / count * (np.arange(n) - first) + rows["hip"][first:last, 2].mean()
    flat = {k: v.copy() for k, v in rows.items()}
    for key in ("hip", "LF", "RF"):
        flat[key][:, 0] -= drift
        flat[key][:, 2] -= off
    f = smooth(np.arange(over) / over)
    loop = {}
    for key, v in flat.items():
        x = v[first:last].copy()
        w = f.reshape(-1, *[1] * (v.ndim - 1))
        x[-over:] = x[-over:] * (1 - w) + v[first - over:first] * w
        loop[key] = x
    mean = {key: v.mean(0) for key, v in loop.items()}

    def pose(t):
        x = (t % length) / length * count
        i, part = int(x) % count, x % 1
        m = {**DEFAULT, **FIST, **{key: v[i] * (1 - part) + v[(i + 1) % count] * part for key, v in loop.items()}}
        m = moved(m, (-mean["hip"][0], 0))
        m["hip"] = np.asarray(m["hip"]) + [0, -sink, 0]
        m["yaw"], m["pitch"] = m["yaw"] - mean["yaw"] + st["yaw"] * (1 - turn), m["pitch"] + lean
        m["look"] = (np.asarray(m["look"]) - mean["look"]) * .3
        m.update(LY=-4, RY=8, LK=(1, 0, -.12), RK=(1, 0, .15))      # a foot in the air points anywhere, and the knee would follow it
        for foot in ("LF", "RF"):
            m[foot] = np.asarray(m[foot]) * [1, 1, wide]
        if arms < 1:
            for hand in ("LA", "RA"):
                m[hand] = np.asarray(st[hand], float) + (m[hand] - mean[hand]) * [arms * .8, arms, arms * .6]
            m["LP"], m["RP"] = st["LP"], st["RP"]
            m["bend"] = st["bend"] + m["bend"] - mean["bend"]
        return P(st, **{k: m[k] for k in m})
    return Clip(None, length, True, func=pose, real=True)


def jolted(rest, length, low=False):
    """A blow on the guard: pushed back and pressed together, then steady again."""
    t = np.linspace(0, max(length, .5), 61)
    back, press, arms = spring(t, -6.2, 260, 24), spring(t, 640, 240, 22), spring(t, -6.5, 300, 24, delay=.004)

    def pose(now):
        x, b, a = (float(np.interp(now, t, v)) for v in (back, press, arms))
        return P(rest, hip=np.asarray(rest["hip"], float) + (x, x * .25, 0), bend=rest["bend"] + b * (.6 if low else 1), pitch=rest["pitch"] + x * 40,
                 LA=np.asarray(rest["LA"], float) + (a, -a * .25, 0), RA=np.asarray(rest["RA"], float) + (a, -a * .25, 0), look=np.add(rest["look"], (0, b * .5)), RH=rest["RH"] - x * 90)
    return Clip(None, length, func=pose)


def guarded(m, st, left, right):
    """The people in the recordings let the hand that does not strike sink: a fighter keeps his guard."""
    return taken(taken(m, st, left, "LA", "LP"), st, right, "RA", "RP")


def waits(st, old, take="guard"):
    """What everyone does the same way: crouching, guarding and being hit."""
    still = {name: (lambda p: lambda t: p)(old[name].func(0)) for name in ("crouch", "block", "block_low")}
    return {
        "crouch": Clip(None, 2.0, True, func=alive(still["crouch"], .8, take=take), real=True),
        "block": Clip(None, 2.0, True, func=alive(still["block"], .7, take=take), real=True), "block_low": Clip(None, 2.0, True, func=alive(still["block_low"], .7, take=take), real=True),
        "block_hit": jolted(still["block"](0), old["block_hit"].length), "block_low_hit": jolted(still["block_low"](0), old["block_low_hit"].length, True),
        "hitstun": struck(st, "middle"), "hitstun_upper": struck(st, "upper"), "hitstun_lower": struck(st, "lower"),
    }


def mo(k, st, speed, run, old):
    """old: his hand-made clips, for legs, crouches and everything else that no recording shows."""
    def hands_up(m, left, right):
        return guarded(m, st, left, right)

    def jab(m, since):                                       # before the recorded one came a right
        return hands_up(m, 0, .65 + .35 * smooth((-.02 - since) / .07))

    def cross(m, since):
        return hands_up(m, .5, 0)

    def over_the_top(m, since):
        """The recorded punch is straight: this one is swung over the shoulder, so that it can be seen coming."""
        high = np.exp(-((since + .125) / .065) ** 2)
        m = {**m, "RA": m["RA"] * (1 - .55 * high) + np.array([-.12, .62, .5]) * .75 * high, "RP": m["RP"] * (1 - high) + np.array([-.3, .2, 1]) * high, "tw": m["tw"] + 9 * high}
        # He walked on after it. The rear foot stays, and comes back to its place on the floor.
        back = smooth((since - .1) / .14)
        for part in ("RH", "RY", "RK"):
            m[part] = np.asarray(m[part]) * (1 - back) + np.asarray(st[part], float) * back
        return hands_up(m, .4, 0)

    def kick(lower, guard):
        """He kicks at the head: this many degrees lower. guard: how far both hands go to the stance."""
        def change(m, since):
            a = np.radians(-lower) * m["Rb"]
            x, y, z = m["RL"]
            return hands_up({**m, "RL": np.array([x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a), z])}, guard, guard)
        return change

    hand = {name: by_hand(clip) for name, clip in old.items() if name in ("elbow_strike", "lunging_uppercut", "guard_splitter", "blitz_hook", "fake_shot", "dirty_boxing", "low_jab", "low_cross",
                                                                          "low_hammerfist", "ankle_kick", "rising_high_kick", "ground_and_pound", "sprawl_stance", "cage_blitz")}

    def low_kick(lower, sink, upright=.5):
        """A kick at the head, aimed at the legs instead: the standing knee bends and the body stays over it."""
        def change(m, since, b):
            near = window(since, -.3, -.05, .12, .5)
            m = tilt(m, "R", lower * near)
            m = {**m, "roll": m["roll"] * (1 - upright * near), "side": m["side"] * (1 - upright * near), "hip": np.asarray(m["hip"]) - [0, sink * near, 0], "LH": m["LH"] * (1 - near)}
            return hands_up(m, .45, .45)
        return change

    def folded(m, since, b):
        """The point of the elbow strikes: the arm stays folded, the body is that of a cross."""
        return hands_up(taken(m, b, 1, "RA", "RP"), .5, 0)

    def from_below(arm, high):
        """An uppercut: the other hand stays at the chin."""
        def change(m, since, b):
            other = "L" if arm == "R" else "R"
            m = taken(m, st, .7, other + "A", other + "P")
            m[arm + "A"] = np.asarray(m[arm + "A"]) + [0, high * window(since, -.05, .03, .1, .3), 0]
            m["bend"] = m["bend"] * .6 + b["bend"] * .4
            return m
        return change

    def collar(m, since):
        """The left hand holds the neck, the right one digs."""
        return {**m, "LA": np.array([.7, .3, .16]), "LP": np.array([.3, 0, -1]), "lc": .8}

    def crouched(arm, down):
        """A punch out of the stance on all fours: the back stays low, the fist goes to the legs."""
        def change(m, since, b):
            m = taken(m, b, .85, "pitch", "bend", "roll", "side")
            other = "R" if arm == "L" else "L"
            m = taken(m, b, .75, other + "A", other + "P")
            m[arm + "A"] = np.asarray(m[arm + "A"]) + [0, -down * window(since, -.12, 0, .08, .3), 0]
            return m
        return change

    def hammer(m, since, b):
        m = taken(m, b, .8, "LA", "LP")
        return {**m, "tw": b["tw"] * .8, "yaw": b["yaw"], "pitch": m["pitch"] * .5 + b["pitch"] * .4, "bend": m["bend"] * .7}

    def held_knee(m, since, b):
        """The knee is the weapon: the leg that would kick on stays folded. The jump itself is in the move data."""
        up = max(float(m["hip"][1]) - .02, 0)
        m = {**m, "hip": np.asarray(m["hip"]) - [0, up, 0]}
        for foot in ("LF", "RF"):
            m[foot] = np.asarray(m[foot]) - [0, up, 0]
        w = window(since, -.06, 0, .16, .34)
        m["Rb"] = max(m["Rb"], w)
        return {**taken(m, dict(RL=(.5, -.1, .06), RK=(1, .7, .05)), w, "RL", "RK"), "RH": 25}

    def push(m, since, b):
        """The hips go after the foot: a shove, not a snap."""
        w = window(since, -.12, .03, .14, .4)
        m = tilt(m, "R", 22 * w)
        m = hands_up({**m, "pitch": m["pitch"] - 12 * w, "hip": np.asarray(m["hip"]) + [.1 * w, 0, 0]}, .5, .3)
        return moved(m, (-.24, 0))                             # the foot has to land, not the shin

    def over_top(m, since, b):
        """The fist comes down instead of around."""
        high, down = np.exp(-((since + .1) / .07) ** 2), window(since, -.03, .06, .16, .32)
        m = {**m, "RA": np.asarray(m["RA"]) + np.array([-.15, .6, 0]) * high + np.array([-.1, -.3, -.05]) * down, "bend": m["bend"] + 16 * down, "RL": m["RL"], "Rb": 0, "Lb": 0}
        return {**m, "RF": np.asarray(m["RF"]) * [1, .2, 1]}

    def grounded(m, since, b):
        """After the turn he jumped on: here both feet stay down."""
        return {**m, "Rb": 0, "Lb": 0, "RF": np.asarray(m["RF"]) * [1, .25, 1], "LF": np.asarray(m["LF"]) * [1, .25, 1], "hip": np.minimum(m["hip"], [9, -.04, 9])}

    def shove(m, since, b):
        w = window(since, -.12, -.02, .1, .35)
        return hands_up({**m, "lpalm": w, "lc": 1 - w}, 0, .7)

    pounding = Take("pound")
    right_low, left_low = (lambda m, since: {**taken(m, st, .6, "LA", "LP"), "yaw": -8.0, "tw": -14.0}), (lambda m, since: {**taken(m, st, .6, "RA", "RP"), "yaw": 40.0, "tw": 14.0})

    def on_the_floor(m, r, b, hits):
        out = {**taken(m, b, 1, *LEGS), "hip": np.asarray(b["hip"], float)}
        return {**out, "bend": 44.0, "pitch": min(m["pitch"], 14.0) * .5, "side": 0.0, "roll": 0.0, "look": (0, -16)}

    def trunk_only(m, r, b, hits):
        return {**taken(m, b, 1, *LEGS), "hip": np.asarray(b["hip"], float)}

    turned = lambda leg, by: (lambda m, since: hands_up(tilt(m, leg, by), .5, .5))

    # Left, right, left, right as they were thrown, and an uppercut with the left to end it.
    blitz = k["cage_blitz"]
    boxer, last_one = Take("combination"), Take("uppercut", True)
    first, last = blitz["active"]
    every = (last - first + 1) / blitz["hits"] * .8 / blitz["fps"]
    lands = [first / blitz["fps"] + .02 + every * i for i in range(5)]
    clock = PchipInterpolator([0, *lands[:4], lands[4], blitz["n"] / blitz["fps"]], [-.2, .01, .13, .385, .575, .66, .9])
    there, end = boxer.at(boxer.strike + .385), last_one.at(last_one.strike + .06)
    legs_of_blitz = hand["cage_blitz"]

    def cage_blitz(t):
        b = legs_of_blitz(t)
        m = {**DEFAULT, **FIST, **boxer.at(boxer.strike + float(clock(t)))}
        m["yaw"] += 360 * np.round((st["yaw"] - there["yaw"]) / 360)
        up = {**DEFAULT, **FIST, **last_one.at(last_one.strike + .06 + np.clip((t - lands[4]) * 1.6, -.24, .14))}
        up["yaw"] += 360 * np.round((st["yaw"] - end["yaw"]) / 360)
        m = lerp(m, hands_up(up, 0, .6), smooth((t - lands[4] + .1) / .07))
        m = {**taken(m, b, 1, *LEGS), "hip": np.asarray(b["hip"], float), "look": (0, 0)}
        whole = blitz["n"] / blitz["fps"]
        return lerp(b, m, min(smooth(t / .1), 1 - smooth((t - lands[4] - .12) / (whole - lands[4] - .12))))

    more = {
        "run": gait(st, Take("run", True), run, .05, lean=9),
        "walk_back": gait(st, Take("walk_back"), -speed * .8, .05, arms=.45, turn=.45),
        "sprawl_stance": Clip(None, old["sprawl_stance"].length, func=alive(hand["sprawl_stance"], .9), real=True),
        # Punches
        "stiff_arm": play(k["stiff_arm"], st, "heavy", Take("jab_two"), .3, .16, change=shove),
        "lunging_uppercut": play(k["lunging_uppercut"], st, "heavy", Take("uppercut"), .42, .4, change=from_below("R", .3), base=hand["lunging_uppercut"], legs=True, at=.05),
        "guard_splitter": play(k["guard_splitter"], st, "pair", Take("uppercut"), .42, .4, change=from_below("R", .42), base=hand["guard_splitter"], legs=True, at=.07),
        "blitz_hook": play(k["blitz_hook"], st, "heavy", Take("hook_wide", True), .42, .42, change=lambda m, since, b: hands_up(m, 0, .6), base=hand["blitz_hook"], legs=True, at=.03),
        "fake_shot": play(k["fake_shot"], st, "pair", Take("hook", True), .3, .4, change=lambda m, since, b: hands_up(m, 0, .6), base=hand["fake_shot"], legs=True, at=.04, going=(-.2, -.1)),
        "elbow_strike": play(k["elbow_strike"], st, "pair", Take("cross"), .24, .3, change=folded, base=hand["elbow_strike"], legs=True),
        "dirty_boxing": chain(k["dirty_boxing"], st, "pair", [(Take("uppercut"), collar, .04), (Take("uppercut"), collar, .07)], rate=1.8, base=hand["dirty_boxing"], change=trunk_only),
        "cage_blitz": Clip(None, blitz["n"] / blitz["fps"], func=cage_blitz, real=True),
        "spinning_backfist": play(k["spinning_backfist"], st, "heavy", Take("spin_fist"), .7, .12, change=grounded, spin=1, going=(-.24, -.15), coming=(.1, .32), roam=.15),
        "spinning_hammerfist": play(k["spinning_hammerfist"], st, "pair", Take("spin_fist_high"), .7, .12, change=over_top, spin=1, going=(-.24, -.15), coming=(.12, .34), roam=.15),
        "ground_and_pound": chain(k["ground_and_pound"], st, "pair", [(pounding, right_low, .06), (Take("pound", True), left_low, .06)], rate=2.2, base=hand["ground_and_pound"], change=on_the_floor),
        # Out of the stance on all fours
        "low_jab": play(k["low_jab"], st, "quick", Take("jab"), .2, .3, change=crouched("L", .52), base=hand["low_jab"], legs=True),
        "low_cross": play(k["low_cross"], st, "quick", Take("cross"), .24, .32, change=crouched("R", .52), base=hand["low_cross"], legs=True),
        "low_hammerfist": play(k["low_hammerfist"], st, "pair", pounding, .4, .4, change=hammer, base=hand["low_hammerfist"], legs=True, at=.05),
        "ankle_kick": play(k["ankle_kick"], st, "quick", Take("ball_kick"), .26, .3, change=low_kick(16, .3), base=hand["ankle_kick"], plant="L"),
        "rising_high_kick": play(k["rising_high_kick"], st, "pair", Take("roundhouse_low"), .4, .6, change=lambda m, since, b: hands_up(m, .3, .3), base=hand["rising_high_kick"], plant="L", going=(-.22, -.08)),
        # Kicks
        "calf_kick": play(k["calf_kick"], st, "pair", Take("roundhouse"), .42, .62, change=low_kick(68, .1, .7), plant="L"),
        "teep_kick": play(k["teep_kick"], st, "pair", Take("push_kick"), .34, .45, change=push, plant="L", hold=.12, late=.02, at=.03),
        "switch_kicks": chain(k["switch_kicks"], st, "pair", [(Take("roundhouse"), turned("R", 48), .02), (Take("roundhouse_left"), turned("L", 34), .02), (Take("roundhouse_low"), turned("R", 14), .02)], rate=2.4, mix=.045),
        "flying_switch_knee": play(k["flying_switch_knee"], st, "pair", Take("jump_knee"), .5, .6, change=held_knee, roam=.1),
    }
    return {
        **more, **waits(st, old),
        "idle": guard(st),
        "walk": walk(st, speed),
        "power_jab": attack("jab", k["power_jab"], st, "light", .20, .30, change=jab),
        "straight_cross": attack("cross", k["straight_cross"], st, "light", .24, .32, change=cross),
        "overhand_right": attack("power_right", k["overhand_right"], st, "heavy", .34, .42, hold=.09, change=over_the_top),
        "snap_kick": attack("front_kick", k["snap_kick"], st, "light", .30, .36, plant="L", late=.035, settle=.8, back=.3, change=kick(13, .5)),
        "side_kick": attack("side_kick", k["side_kick"], st, "light", .30, .38, plant="L", late=.035, settle=.8, back=.15, change=kick(4, .3)),
        "roundhouse": attack("roundhouse", k["roundhouse"], st, "heavy", .42, .75, plant="L", back=.15, change=kick(15, .35)),
    }


def sami(k, st, speed, run, old):
    """A street brawler: he swaggers, swings wide, and nobody ever taught him how to kick."""
    def jab(m, since):
        """In the recording the right follows at once, so the left never gets quite long."""
        long = window(since, -.06, 0, .05, .16)
        return guarded({**m, "LA": m["LA"] * (1 + long * (.99 / np.linalg.norm(m["LA"]) - 1))}, st, 0, .75)

    def body(m, since):                                      # and here a left came before
        return guarded(m, st, .8, 0)

    def haymaker(m, since):
        """Swung from far behind, for everyone to see, and so hard that it carries him round."""
        far, through = np.exp(-((since + .15) / .08) ** 2), window(since, .03, .16, .24, .5)
        m = {**m, "RA": m["RA"] * (1 - .8 * far) + np.array([-.5, .22, .62]) * .8 * far, "RP": m["RP"] * (1 - far) + np.array([-.3, .1, 1]) * far, "tw": m["tw"] + 14 * far - 16 * through, "yaw": m["yaw"] - 14 * through}
        m["RA"] = m["RA"] * (1 - through) + np.array([.62, -.12, -.62]) * through
        return guarded(m, st, .55, 0)

    def kick(lower, left, right):
        def change(m, since):
            return guarded(tilt(m, "R", lower), st, left, right)
        return change

    hand = {name: by_hand(clip) for name, clip in old.items() if name in k or name == "victory"}
    HELD = ("wd", "lwd", "wu", "lwu", "lc", "rc", "lpalm", "rpalm")

    def armed(lift, until):
        """What he holds points where the hand-made clip has it, and the left arm does the same.
        lift: how much higher the fist is when it lands, until that many seconds later."""
        def change(m, since, b):
            m = taken(m, b, 1, *HELD, "LA", "LP")
            return {**m, "RA": np.asarray(m["RA"]) + np.array([.1, lift, 0]) * window(since, -.07, 0, until, until + .14)}
        return change

    def low_swing(m, since, b):
        """The same swing as low as he can, to let something roll."""
        m = taken(m, b, 1, *HELD, "bend", "pitch", "LA", "LP")
        return {**m, "RA": np.asarray(m["RA"]) * [.8, .4, .8] + np.array([0, -.82, 0])}

    def both_up(m, since, b):
        """The arms swing up from below as before a jump, with a blade in each hand."""
        up = window(since, -.04, .1, .3, .6)
        m = taken(m, b, 1, *HELD)
        for arm, out in (("LA", -.14), ("RA", .14)):
            v = np.asarray(m[arm])
            m[arm] = v * (1 - up) + np.array([.42, .82, out]) * up
        return m

    def thrown_high(m, since, b):
        m = taken(m, b, 1, *HELD, "LA", "LP")
        return {**m, "RA": np.asarray(m["RA"]) + [0, .4 * window(since, -.4, -.24, -.13, -.05), 0], "look": (0, 6)}

    def landed(m, since, b):
        """The jump itself is in the move data: here the body stays at its height."""
        up = max(float(m["hip"][1]) - .04, 0)
        return {**m, "hip": np.asarray(m["hip"]) - [0, up, 0], "LF": np.asarray(m["LF"]) - [0, up, 0], "RF": np.asarray(m["RF"]) - [0, up, 0]}

    def sideways(m, since, b):
        return moved(guarded(m, st, .2, .2), (-.12, 0))

    def body_only(m, r, b, hits):
        return {**taken(m, b, 1, *LEGS, *HELD), "hip": np.asarray(b["hip"], float)}

    def long(limb, whole=.97, lower=0):
        """The arm or leg that strikes gets quite straight: the recording goes on too soon."""
        def change(m, since):
            w = window(since, -.05, -.005, .035, .09)
            m = {**m, limb: np.asarray(m[limb]) * (1 + w * max(whole / np.linalg.norm(m[limb]) - 1, 0))}
            return guarded(tilt(m, limb[0], lower), st, .4, .4) if limb[1] == "L" else m
        return change

    def dropped(m, since, b):
        """The arms lift it as high as they can and throw it down."""
        up = window(since, -.2, -.02, .06, .2)
        m = taken(m, b, 1, *HELD)
        return {**m, **{arm: np.asarray(m[arm]) + [-.12 * up, .5 * up, 0] for arm in ("LA", "RA")}}

    boxer = Take("combination", True)                          # Mo's Cage Blitz the other way round
    fists, feet = Take("fists"), Take("kick_combo")

    # Arms up at once, to the camera: after a round there are two seconds. If there are more, he
    # shows his muscles, one arm and the other, and then the crowd who is the best.
    cheer, flex, proud = Take("cheer"), Take("flex"), hand["victory"]
    whole = old["victory"].length

    def shows(take, at, since):
        m, there = {**DEFAULT, **FIST, **take.at(at + since)}, take.at(at)
        for k in ANGLES:
            m[k] -= 360 * np.round(there[k] / 360)
        return turned({**moved(m, -there["hip"][[0, 2]]), "look": np.asarray(m["look"]) * .5}, 58)

    def victory(t):
        m = lerp(shows(cheer, .3, min(t, 1.3)), shows(flex, 1.0, max(t - 1.4, 0) * 1.1), smooth((t - 1.4) / .4))
        return lerp(lerp(st, m, smooth(t / .3)), proud(whole), smooth((t - (whole - 1.5)) / .6))

    loose = Take("guard_loose", True)
    calm = lambda name: alive(hand[name], take=loose, until=old[name].length)

    return {
        **waits(st, old, loose),
        # From other keys and directions
        "backhand": play(k["backhand"], st, "heavy", Take("backfist", True), .3, .3, change=lambda m, since, b: guarded(m, st, 0, .8), base=hand["backhand"], legs=True),
        "gut_punch": play(k["gut_punch"], st, "heavy", Take("gut"), .34, .42, change=lambda m, since, b: guarded(m, st, .6, 0), base=hand["gut_punch"], legs=True),
        "running_haymaker": play(k["running_haymaker"], st, "heavy", Take("step_through"), .5, .6, base=hand["running_haymaker"], going=(-.2, -.12), roam=.2),
        "dagger_throw": play(k["dagger_throw"], st, "heavy_shot", Take("overhead_two"), .34, .34, change=armed(.32, .02), base=hand["dagger_throw"], legs=True, late=0, at=-.035),
        # Pairs
        "brass_flurry": chain(k["brass_flurry"], st, "pair", [(fists, long("RA"), 0), (fists, long("LA"), .117), (fists, long("RA"), .7)], rate=2.2, before=.18, hold=.03, base=hand["brass_flurry"], change=body_only),
        "dagger_rush": chain(k["dagger_rush"], st, "pair", [(boxer, long(arm), at) for arm, at in (("RA", 0), ("LA", .133), ("RA", .383), ("LA", .567))], rate=1.8, before=.14, hold=.025, base=hand["dagger_rush"], change=body_only),
        "twin_fang": play(k["twin_fang"], st, "pair", Take("arms_up"), .4, .5, change=both_up, base=hand["twin_fang"], legs=True, late=.06),
        "crowbar": play(k["crowbar"], st, "pair", Take("overhead"), .42, .3, change=armed(.36, .1), base=hand["crowbar"], legs=True, late=.015, coming=(.12, .32)),
        "street_kicks": chain(k["street_kicks"], st, "pair", [(feet, long("RL", .98, 12), 0), (feet, long("LL", .98), .525), (feet, long("RL", .98, -14), 1.07)], rate=2.4, mix=.045, hold=.03),
        "exhaust_kick": play(k["exhaust_kick"], st, "pair", Take("side_high"), .42, .6, change=sideways, plant="L", hold=.09),
        "burnout": play(k["burnout"], st, "pair", Take("spin_kick", True), .55, .5, change=landed, spin=-1, late=.05, roam=.1, going=(-.28, -.12), coming=(.2, .45)),
        "hubcap_roll": play(k["hubcap_roll"], st, "shot", Take("wide_swing", True), .3, .3, change=low_swing, base=hand["hubcap_roll"], legs=True, late=.01),
        # He calls his cars: up with the arm, and down
        "chevy_bolt": play(k["chevy_bolt"], st, "shot", Take("overhead"), .5, .1, change=thrown_high, base=calm("chevy_bolt"), legs=True, late=.02, coming=(.03, .16)),
        "bolt_drop": play(k["bolt_drop"], st, "shot", Take("overhead"), .55, .4, change=thrown_high, base=hand["bolt_drop"], legs=True, late=.16),
        "bolt_rampage": play(k["bolt_rampage"], st, "free", Take("overhead"), .5, .1, change=thrown_high, base=calm("bolt_rampage"), legs=True, late=.02, coming=(.03, .16)),
        "tire_drop": play(k["tire_drop"], st, "shot", Take("lift_drop"), .5, .85, change=dropped, base=hand["tire_drop"], legs=True, late=0, hold=.03, coming=(.1, .26)),
        "nitro": play(k["nitro"], st, "free", Take("cheer"), .5, .5, base=hand["nitro"], legs=True, late=0, hold=.1),
        "victory": Clip(None, whole, func=victory, real=True),
        "idle": guard(st, loose, 1.3, hands=.35),
        "walk": walk(st, speed, .8, "swagger", 1.25),
        "run": gait(st, Take("run", True), run, .06, lean=13),
        "walk_back": gait(st, Take("walk_back"), -speed * .8, .05, arms=.6, turn=.6),
        "knuckle_jab": attack("brawl_jab", k["knuckle_jab"], st, "light", .24, .12, late=.015, change=jab),
        "body_blow": attack("brawl_body", k["body_blow"], st, "light", .2, .3, change=body),
        "iron_haymaker": attack("brawl_swing", k["iron_haymaker"], st, "heavy", .36, .45, hold=.09, change=haymaker),
        "snap_kick": attack("street_kick", k["snap_kick"], st, "light", .36, .42, plant="L", late=.035, settle=.8, back=.15, change=kick(0, .4, .3)),
        "side_kick": attack(Take("street_side", True), k["side_kick"], st, "light", .34, .42, plant="L", late=.035, settle=.8, back=.15, change=kick(0, .4, .3)),
        "roundhouse": attack(Take("street_round", True), k["roundhouse"], st, "heavy", .42, .75, plant="L", back=.15, change=kick(7, .2, .2)),
    }


def recorded(name):
    """The clips of a fighter whose recordings are in recorded/<name>_<part>.py. Each of these files has
    its own TAKES (see mocap.py) and a function `clips` with the arguments of mo() and sami().
    The environment variable PARTS leaves out the others, for working on one of them."""
    def make(k, st, speed, run, old):
        out, only = {}, os.environ.get("PARTS", "")
        for file in sorted((Path(__file__).resolve().parent / "recorded").glob(name + "_*.py")):
            if only and file.stem not in only.split(","):
                continue
            made = importlib.import_module("recorded." + file.stem).clips(k, st, speed, run, dict(old))
            assert not set(made) & set(out), (file.stem, set(made) & set(out))
            out.update(made)
        return out
    return make


MAKERS = {"mo": mo, "sami": sami, "belal": recorded("belal"), "abumeshal": recorded("abumeshal"), "rabaa": recorded("rabaa")}

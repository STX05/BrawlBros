"""Small helpers shared by the clip files."""
import numpy as np

from pose import DEFAULT

TAU = np.pi * 2


def P(base, **over):
    unknown = set(over) - set(DEFAULT)
    assert not unknown, unknown
    return {**base, **over}


def between(a, b, share):
    """The pose that far on the way from a to b."""
    return {k: np.asarray(a[k], float) * (1 - share) + np.asarray(b[k], float) * share for k in a}


def swung(p, forward=0.0, up=0.0, bend=0.0):
    """Arms (and what they hold) left behind by a quick move of the body."""
    return P(p, RA=np.add(p["RA"], (forward, up, 0)), LA=np.add(p["LA"], (forward * .8, up * 1.15, 0)), wd=np.add(p["wd"], (0, up * 1.2, 0)), bend=p["bend"] + bend)


class Clip:
    """real: comes from a recording, so elbows and knees already point where they should."""
    def __init__(self, keys, length, loop=False, weapon="default", func=None, real=False):
        self.keys, self.length, self.loop, self.weapon, self.func, self.real = keys, length, loop, weapon, func, real


def loop_clip(length, func):
    return Clip(None, length, True, func=func)


def steps(info, *keys, weapon="default"):
    """keys: (step time, pose[, ease])."""
    out = [(k[0] / info["fps"], k[1], k[2] if len(k) > 2 else "s") for k in keys]
    return Clip(out, info["n"] / info["fps"], weapon=weapon)
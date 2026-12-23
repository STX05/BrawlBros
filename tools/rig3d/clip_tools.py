"""Small helpers shared by the clip files."""
import numpy as np

from pose import DEFAULT

TAU = np.pi * 2


def P(base, **over):
    unknown = set(over) - set(DEFAULT)
    assert not unknown, unknown
    return {**base, **over}


class Clip:
    def __init__(self, keys, length, loop=False, weapon="default", func=None):
        self.keys, self.length, self.loop, self.weapon, self.func = keys, length, loop, weapon, func


def loop_clip(length, func):
    return Clip(None, length, True, func=func)


def steps(info, *keys, weapon="default"):
    """keys: (step time, pose[, ease])."""
    out = [(k[0] / info["fps"], k[1], k[2] if len(k) > 2 else "s") for k in keys]
    return Clip(out, info["n"] / info["fps"], weapon=weapon)
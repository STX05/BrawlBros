"""Key poses -> flowing motion. The poses and their times stay as written in the clip
files; this decides how the body travels between them:
  - speed carries on through a pose that lies on the way, and only comes to rest where
    the movement turns round or holds;
  - a strike keeps its speed up to the hit, runs over a little and settles;
  - hips lead and the free arm follows;
  - a planted foot that changes place takes a step instead of sliding;
  - joints that would flip round in a single frame turn over a few.
"""
import numpy as np

from pose import DEFAULT

NAMES = list(DEFAULT)
SIZE = {k: np.size(DEFAULT[k]) for k in NAMES}
START = dict(zip(NAMES, np.cumsum([0] + [SIZE[k] for k in NAMES])))
WIDTH = sum(SIZE.values())

# Speed at the start and end of a segment, as a multiple of its average speed.
SLOPE = {"s": (0, 0), "o": (3, 0), "i": (0, 2), "l": (1, 1)}
FROM_REST = 1.6              # "o" sets off this fast from a standstill
CARRY = .3                   # share of a strike's speed left after the hit
OVERRUN = .16                # it runs over by at most this share of the way it came
LEAD = {"hip": .012, "yaw": .012, "bend": -.008, "side": -.008, "lc": -.02, "rc": -.02}      # seconds
FREE_ARM = -.024
STEP_LIFT, STEP_HEEL = .07, 22


def cols(name):
    return slice(START[name], START[name] + SIZE[name])


def flatten(p):
    return np.concatenate([np.ravel(np.asarray(p[k], float)) for k in NAMES])


def unflatten(row):
    return {k: (row[START[k]] if np.ndim(DEFAULT[k]) == 0 else row[cols(k)]) for k in NAMES}


class Track:
    """The curve through the keys: [(time, pose, ease used to arrive)]."""

    def __init__(self, keys):
        self.t = np.array([k[0] for k in keys], float)
        self.x = np.array([flatten(k[1]) for k in keys])
        n = len(keys)
        self.out, self.into = np.zeros((n, WIDTH)), np.zeros((n, WIDTH))      # speed after and before each key
        if n < 2:
            return
        h = np.maximum(np.diff(self.t), 1e-6)[:, None]
        way = np.diff(self.x, axis=0)
        speed = way / h
        ease = [k[2] for k in keys[1:]]
        begin = np.array([SLOPE[e][0] for e in ease], float)[:, None]
        end = np.array([SLOPE[e][1] for e in ease], float)[:, None]
        self.out[0] = np.minimum(begin[0], FROM_REST) * speed[0]
        self.into[-1] = 0
        for i in range(1, n - 1):
            a, b = speed[i - 1], speed[i]
            low = np.minimum(np.abs(a), np.abs(b))
            on = (a * b > 0) & (low > .12 * np.abs(a))                         # the pose lies on the way
            wanted = np.maximum(np.maximum(end[i - 1] * np.abs(a), begin[i] * np.abs(b)), 2 * np.abs(a * b) / np.maximum(np.abs(a) + np.abs(b), 1e-9))
            flow = np.sign(a) * np.minimum(wanted, 2.6 * low)
            hold = np.abs(b) < .3 * np.abs(a)                                  # the pose is held afterwards
            hit = end[i - 1] > 0
            run_over = np.sign(a) * np.minimum(CARRY * np.abs(a) * end[i - 1], OVERRUN * np.abs(way[i - 1]) / (.148 * h[i]))
            rest_in = np.where(hold & hit, end[i - 1] * a, 0)
            rest_out = np.where(hold & hit, run_over, np.minimum(begin[i], FROM_REST) * b)
            self.into[i] = np.where(on, flow, rest_in)
            self.out[i] = np.where(on, flow, rest_out)

    def at(self, times):
        times = np.clip(np.asarray(times, float), self.t[0], self.t[-1])
        if len(self.t) < 2:
            return np.repeat(self.x[:1], len(times), 0)
        i = np.clip(np.searchsorted(self.t, times, "right") - 1, 0, len(self.t) - 2)
        h = np.maximum(self.t[i + 1] - self.t[i], 1e-6)[:, None]
        u = np.clip((times - self.t[i])[:, None] / h, 0, 1)
        u2, u3 = u * u, u * u * u
        return ((2 * u3 - 3 * u2 + 1) * self.x[i] + (u3 - 2 * u2 + u) * h * self.out[i]
                + (3 * u2 - 2 * u3) * self.x[i + 1] + (u3 - u2) * h * self.into[i + 1])


def poses(clip, times):
    """The pose at every time, ready for the solver."""
    track = Track(clip.keys)
    rows = track.at(times)
    end = track.t[-1]
    quiet = np.clip(np.minimum(times, end - times) / .06, 0, 1)                # no shift at either end
    shift = dict(LEAD)
    far = {limb: track.x[:, START[limb]].max() for limb in ("LA", "RA", "LL", "RL")}
    strikes = far["LA"] >= .8 or far["RA"] >= .8 or far["LL"] >= .7 or far["RL"] >= .7
    for arm, others in (("LA", ("LP", "lpalm")), ("RA", ("RP", "rpalm"))):
        if strikes and far[arm] < .8 and not (arm == "RA" and track.x[:, START["g2w"]].max() > 0):
            shift.update({part: FREE_ARM for part in (arm, *others)})          # this arm does not strike
    if track.x[:, START["g2w"]].max() > 0:
        shift.pop("LA", None)
    for part, by in shift.items():
        rows[:, cols(part)] = track.at(times + by * quiet)[:, cols(part)]
    for part in ("lc", "rc", "lpalm", "rpalm", "g2w", "Lb", "Rb", "bf"):
        rows[:, cols(part)] = np.clip(rows[:, cols(part)], 0, 1)
    step_over(track, times, rows)
    return [unflatten(row) for row in rows]


def step_over(track, times, rows):
    """Lifts a foot that moves from one place on the floor to another."""
    for foot, free, heel in (("LF", "Lb", "LH"), ("RF", "Rb", "RH")):
        at = track.x[:, cols(foot)]
        loose = track.x[:, START[free]]
        for i in range(len(track.t) - 1):
            way = at[i + 1] - at[i]
            length = np.hypot(way[0], way[2])
            if length < .05 or abs(at[i][1]) > 1e-6 or abs(at[i + 1][1]) > 1e-6 or loose[i] > 0 or loose[i + 1] > 0:
                continue
            now = (times >= track.t[i]) & (times <= track.t[i + 1])
            done = np.clip(((rows[now][:, cols(foot)] - at[i]) @ way) / (way @ way), 0, 1)
            arc = 4 * done * (1 - done)
            rows[now, START[foot] + 1] += arc * min(.32 * length, STEP_LIFT)
            rows[now, START[heel]] += arc * STEP_HEEL * min(length / .2, 1)


# --- Joints ------------------------------------------------------------------

SOFT, SLOW = .0075, .038     # seconds: smoothing of everything, and of a flipping joint
FLIP = 16.0                  # radians a second more than the hand or foot explains


def blur(track, dt, width, loop):
    """Weighted average over time; `width` may differ from frame to frame."""
    n = len(track)
    gap = np.arange(n)[None, :] - np.arange(n)[:, None]
    if loop:
        gap = (gap + n // 2) % n - n // 2
    weight = np.exp(-.5 * (gap * dt / np.maximum(width, 1e-4)[:, None]) ** 2)
    return weight @ track / weight.sum(1, keepdims=True)


def turn_speed(q, dt, loop):
    after = np.roll(q, -1, 0) if loop else np.vstack([q[1:], q[-1:]])
    return 2 * np.arccos(np.clip(np.abs((q * after).sum(1)), 0, 1)) / dt


def settle_joints(quats, hips, ends, bones, dt, loop):
    """quats: frames x bones x 4. ends: {bone: how fast its hand or foot moves}."""
    n = len(quats)
    even = np.full(n, SOFT)
    out = np.empty_like(quats)
    for i, bone in enumerate(bones):
        q = quats[:, i].copy()
        flips = np.sum(q * np.roll(q, 1, 0), 1) < 0
        flips[0] = False
        q *= np.where(np.cumsum(flips) % 2, -1, 1)[:, None]
        if bone in ends:
            for _ in range(2):
                extra = turn_speed(q, dt, loop) - ends[bone] / .13
                if extra.max() <= FLIP or (loop and (q[0] * q[-1]).sum() < 0):
                    break
                near = blur(np.clip((extra - FLIP) / FLIP, 0, 1)[:, None], dt, np.full(n, .02), loop)[:, 0]
                q = blur(q, dt, SOFT + (SLOW - SOFT) * np.clip(near * 6, 0, 1), loop)
                q /= np.linalg.norm(q, axis=1, keepdims=True)
        if loop and (q[0] * q[-1]).sum() < 0:                 # a full turn per loop: leave it
            out[:, i] = q
            continue
        q = blur(q, dt, even, loop)
        out[:, i] = q / np.linalg.norm(q, axis=1, keepdims=True)
    return out, blur(hips, dt, even, loop)

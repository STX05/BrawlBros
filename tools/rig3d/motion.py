"""Key poses -> flowing motion. The poses and their times stay as written in the clip
files; this decides how the body travels between them:
  - a strike gets at least STRIKE_TIME, taken from the windup, so that the eye can follow it;
  - in a spin the arms, legs and head are carried round by the body;
  - hands and feet swing in arcs instead of cutting straight past the shoulder or hip;
  - speed carries on through a pose that lies on the way, and only comes to rest where
    the movement turns round or holds;
  - a strike keeps its speed up to the hit, runs over a little and settles;
  - hips lead and the free arm follows;
  - a planted foot that changes place takes a step instead of sliding;
  - a pose that is held breathes and gives a little, and a kick folds before the foot comes down;
  - elbows and knees swing round instead of flipping (settle_poles), and joints that
    would still turn over in a single frame take a few.
"""
import numpy as np
from scipy.spatial.transform import Rotation as R

from clip_tools import between
from pose import DEFAULT, chest_turn, head_turn, hips_turn, mix, vec

NAMES = list(DEFAULT)
SIZE = {k: np.size(DEFAULT[k]) for k in NAMES}
START = dict(zip(NAMES, np.cumsum([0] + [SIZE[k] for k in NAMES])))
WIDTH = sum(SIZE.values())

# Speed at the start and end of a segment, as a multiple of its average speed.
SLOPE = {"s": (0, 0), "o": (3, 0), "i": (0, 2), "l": (1, 1)}
FROM_REST = 1.6              # "o" sets off this fast from a standstill
CARRY = .3                   # share of a strike's speed left after the hit
OVERRUN = .16                # it runs over by at most this share of the way it came
LEAD = {"hip": .016, "yaw": .016, "pitch": .008, "bend": -.012, "side": -.012, "look": .01, "lc": -.024, "rc": -.024}      # seconds
FREE_ARM = -.034
STEP_LIFT, STEP_HEEL = .07, 22
STRIKE_TIME = .075           # seconds from the windup to the hit
QUICK = .17                  # a windup and strike shorter than this get a smaller windup
SPIN = 125                   # degrees between two keys that make a clip a spin
ARC = .7                     # 0 = straight lines, 1 = full arcs
BREATH = 1.7                 # seconds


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


def paced(keys):
    """Windups end a little sooner where the strike would be over in a frame or two, and
    are smaller where there is hardly time for them."""
    out = [list(k) for k in keys]
    for i in range(2, len(out)):
        if out[i][2] in "li" and out[i - 1][2] in "os" and out[i - 2][2] in "os":
            start, whole = out[i - 2][0], out[i][0] - out[i - 2][0]
            missing = STRIKE_TIME - (out[i][0] - out[i - 1][0])
            if missing > 0:
                out[i - 1][0] = max(out[i - 1][0] - missing, min(start + .42 * whole, out[i - 1][0]))
            if whole < QUICK:
                out[i - 1][1] = between(out[i - 2][1], out[i - 1][1], .35 + .65 * whole / QUICK)
    return out


def folded(keys):
    """A stretched leg bends again before its foot goes back to the floor."""
    out = [keys[0]]
    for key in keys[1:]:
        before, now = out[-1][1], key[1]
        gap = key[0] - out[-1][0]
        for leg, free in (("RL", "Rb"), ("LL", "Lb")):
            if gap > .12 and before[free] == 1 and now[free] == 0 and np.linalg.norm(before[leg]) > .8 and before["bf"] == 0 and before["Lb"] + before["Rb"] == 1:
                half = unflatten((flatten(before) + flatten(now)) / 2)
                reach = np.asarray(before[leg], float)
                out.append((out[-1][0] + .4 * gap, {**half, free: 1, leg: reach * (.42, .42, .5) + (0, -.36, 0), "bend": half["bend"] + 4}, "s"))
        out.append(key)
    return out


# Which way a hand or foot may go round the shoulder or hip if its path leads through it, and
# the pole of its elbow. Hands also try the side away from the elbow; the calmer way is taken.
ROUND = {"LA": ((.3, -.7, -.6), "LP"), "RA": ((.3, -.7, .6), "RP"), "LL": ((1, .2, -.2), "LK"), "RL": ((1, .2, .2), "RK")}
CLEAR = .32                  # and how far from it (arm or leg lengths)
AIMS = ("LA", "RA", "LP", "RP", "wd", "wu", "lwd", "lwu")
LEGS = (("LL", "LK", "LY", "Lb"), ("RL", "RK", "RY", "Rb"))
TURN = ("yaw", "pitch", "roll", "bend", "tw", "side")


def unvec(v):
    return np.array([v[2], v[1], -v[0]])


def spins(keys):
    """Also true for a body that gets up or lies down: some of its directions turn with it, some do not."""
    return any(a[1]["bf"] != b[1]["bf"] for a, b in zip(keys, keys[1:])) or any(abs(a[1][part] - b[1][part]) > SPIN for a, b in zip(keys, keys[1:]) for part in ("yaw", "pitch"))


def to_body(p):
    """The same pose with all directions as the chest and the hips see them."""
    hips = hips_turn(p)
    chest = hips * chest_turn(p)
    face, out = mix(R.identity(), chest, p["bf"]), dict(p)
    for part in AIMS:
        out[part] = unvec(chest.inv().apply(face.apply(vec(p[part]))))
    face = mix(R.identity(), hips, p["bf"])
    for leg, knee, yaw, free in LEGS:
        out[leg] = unvec(hips.inv().apply(face.apply(vec(p[leg]))))
        foot = R.from_euler("Y", -p[yaw], degrees=True)
        out[knee] = unvec(hips.inv().apply(mix(foot, foot * face, p[free]).apply(vec(p[knee]))))
    out["head"], out["headw"], out["bf"] = head_turn(p, hips, chest), 1, 0
    return out


def from_body(p):
    hips = hips_turn(p)
    chest, out = hips * chest_turn(p), dict(p)
    for part in AIMS:
        out[part] = unvec(chest.apply(vec(p[part])))
    for leg, knee, yaw, free in LEGS:
        out[leg] = unvec(hips.apply(vec(p[leg])))
        out[knee] = unvec(R.from_euler("Y", p[yaw], degrees=True).apply(hips.apply(vec(p[knee]))))
    return out


def poses(clip, times, rounded=True):
    """The pose at every time, ready for the solver. rounded: hands and feet go round the shoulder and hip."""
    keys = paced(clip.keys)
    turning = spins(keys)
    if turning:
        keys = [(k[0], to_body(k[1]), k[2]) for k in keys]
    track = Track(folded(keys))
    rows = track.at(times)
    swing_round(track, times, rows, rounded)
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
        late = times + by * quiet
        moved = track.at(late)
        swing_round(track, late, moved, rounded)
        rows[:, cols(part)] = moved[:, cols(part)]
    for part in ("lc", "rc", "lpalm", "rpalm", "g2w", "Lb", "Rb", "bf"):
        rows[:, cols(part)] = np.clip(rows[:, cols(part)], 0, 1)
    step_over(track, times, rows)
    held(track, times, rows)
    out = [unflatten(row) for row in rows]
    return [from_body(p) for p in out] if turning else out


def swing_round(track, times, rows, rounded):
    """Keeps hands and feet on an arc round the shoulder or hip, and turns weapons, elbows
    and knees evenly, where the straight way would pass close to the middle."""
    seg = np.clip(np.searchsorted(track.t, times, "right") - 1, 0, len(track.t) - 2) if len(track.t) > 1 else None
    if seg is None:
        return
    for part in ("LA", "RA", "LL", "RL", "wd", "lwd", "LP", "RP", "LK", "RK"):
        c = cols(part)
        for i in np.unique(seg):
            a, b = track.x[i, c], track.x[i + 1, c]
            la, lb = np.linalg.norm(a), np.linalg.norm(b)
            way = b - a
            if way @ way < 1e-4 or la < .05 or lb < .05:
                continue
            angle = np.arccos(np.clip(a @ b / (la * lb), -1, 1))
            now = seg == i
            x = rows[now][:, c]
            done = np.clip((x - a) @ way / (way @ way), 0, 1)[:, None]
            size = np.linalg.norm(x, axis=1, keepdims=True)
            wanted = la + (lb - la) * done
            if part in ROUND:
                path = np.linspace(a, b, 21)
                short = min(CLEAR, la, lb) - np.linalg.norm(path, axis=1).min()
                if short > .02 and rounded:
                    short *= np.clip((track.t[i + 1] - track.t[i]) / .16, .5, 1)      # no time to go far round
                    x = x + detour(part, a, b, track.x[i], track.x[i + 1]) * short * 4 * done * (1 - done)
                elif angle < 2.6:
                    x = x * (1 + ARC * np.clip(wanted / np.maximum(size, .05) - 1, 0, .7))
            elif 1.0 < angle < 3.0:
                share = min((angle - 1.0) / .8, 1)
                even = (np.sin((1 - done) * angle) * a / la + np.sin(done * angle) * b / lb) / np.sin(angle)
                x = x / np.maximum(size, 1e-6) * (1 - share) + even * share
            else:
                continue
            rows[now, c] = x


def detour(part, a, b, before, after):
    """The direction in which a hand or foot goes round. An elbow is calm as long as the
    hand does not pass right through the direction the elbow points to."""
    simple, pole = ROUND[part]
    p, q = before[cols(pole)], after[cols(pole)]
    way, share = b - a, np.linspace(0, 1, 15)[:, None]
    poles = p + (q - p) * share
    best, calm = None, -1
    for aim in [np.array(simple, float)] + ([np.array([.4, 0, 0]) - (p + q) / max(np.linalg.norm(p + q), .1)] if part in ("LA", "RA") else []):
        out = aim - way * (aim @ way) / (way @ way)
        out /= max(np.linalg.norm(out), .2)
        path = a + way * share + out * CLEAR * 4 * share * (1 - share)
        apart = np.linalg.norm(np.cross(path, poles), axis=1) / np.maximum(np.linalg.norm(path, axis=1) * np.linalg.norm(poles, axis=1), 1e-6)
        if apart.min() > calm:
            best, calm = out, apart.min()
    return best


def held(track, times, rows):
    """Nobody stands like a statue: while a pose is held, the body sinks into it,
    a stretched limb gives a little, and long poses breathe."""
    for i in range(len(track.t) - 1):
        a, b = track.x[i], track.x[i + 1]
        span = track.t[i + 1] - track.t[i]
        move = max(np.abs(b[cols(part)] - a[cols(part)]).max() for part in ("hip", "LA", "RA", "LL", "RL", "LF", "RF"))
        turn = max(abs(b[START[part]] - a[START[part]]) for part in TURN)
        if span < .1 or move > .07 or turn > 9:
            continue
        now = (times >= track.t[i]) & (times <= track.t[i + 1])
        t = times[now] - track.t[i]
        give = np.sin(np.pi * t / span) ** 2 * min(span / .3, 1)
        room = np.clip(np.minimum(t, span - t) / .3, 0, 1)
        room = room * room * (3 - 2 * room) * np.clip((span - .5) / .5, 0, 1)
        breath, late = room * np.sin(2 * np.pi * t / BREATH), room * np.sin(2 * np.pi * t / BREATH - .9)
        free = a[START["Lb"]] > 0 and a[START["Rb"]] > 0
        rows[now, START["hip"] + 1] += (0 if free else -.012 * give) + (.012 if free else .006) * breath
        rows[now, START["bend"]] += 2.0 * give - 1.6 * breath
        rows[now, START["tw"]] += 1.5 * give + .8 * late
        rows[now, START["look"] + 1] += 1.2 * late
        for limb, loose in (("LA", None), ("RA", None), ("LL", "Lb"), ("RL", "Rb")):
            if loose and a[START[loose]] < 1:
                continue
            c = cols(limb)
            if np.linalg.norm(a[c]) > .75:
                rows[now, c] = rows[now][:, c] * (1 - .05 * give[:, None])
            rows[now, START[limb] + 1] += -.012 * give + .016 * late


def step_over(track, times, rows):
    """Lifts a foot that moves from one place on the floor to another. If there is
    time, the two feet go one after the other: nobody hovers over the floor."""
    def goes(foot, free, i):
        a, b = track.x[i, cols(foot)], track.x[i + 1, cols(foot)]
        planted = abs(a[1]) < 1e-6 and abs(b[1]) < 1e-6 and track.x[i, START[free]] == 0 and track.x[i + 1, START[free]] == 0
        return np.hypot(b[0] - a[0], b[2] - a[2]) if planted else 0
    for i in range(len(track.t) - 1):
        left, right = goes("LF", "Lb", i), goes("RF", "Rb", i)
        span = track.t[i + 1] - track.t[i]
        if min(left, right) < .05 or span < .2:
            continue
        now = (times >= track.t[i]) & (times <= track.t[i + 1])
        u = (times[now] - track.t[i]) / span
        for foot, turn, first in (("LF", "LY", left >= right), ("RF", "RY", right > left)):
            share = np.clip(u / .55 if first else (u - .45) / .55, 0, 1)
            share = share * share * (3 - 2 * share)
            for part in (foot, turn):
                a, b = track.x[i, cols(part)], track.x[i + 1, cols(part)]
                rows[now, cols(part)] = a + (b - a) * share[:, None]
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


# --- Elbows and knees ---------------------------------------------------------

SWIVEL = 13.0                # radians a second an elbow or knee may swing round its limb
SURE, UNSURE = .010, .055    # seconds: smoothing where it is slow and where it is too fast


def settle_poles(along, poles, bent, dt, loop, down=None):
    """Where the elbow (or knee) of a limb points, without flips. along: from the
    shoulder to the hand; poles: the wanted directions, at right angles to it; bent: how
    far the joint sticks out, since a straight limb has no wish of its own.
    down: the way an elbow goes round if both ways are equally far."""
    n = len(along)
    if loop:
        along, poles, bent = (np.concatenate([x[:-1]] * 3) for x in (along, poles, bent))
    m = len(along)
    frame = np.empty((m, 3))
    frame[0] = poles[0]
    for i in range(1, m):                                     # carried along without turning
        a, b, u = along[i - 1], along[i], frame[i - 1]
        u = u - (b @ u) / max(1 + a @ b, 1e-3) * (a + b)
        u -= b * (b @ u)
        frame[i] = u / max(np.linalg.norm(u), 1e-9)
    across = np.cross(along, frame)
    angle = np.arctan2((poles * across).sum(1), (poles * frame).sum(1))
    step = (np.diff(angle) + np.pi) % (2 * np.pi) - np.pi
    if down is not None:
        for i in np.nonzero(np.abs(step) > 2.2)[0]:
            middle = angle[i] + step[i] / 2
            if (np.cos(middle) * frame[i] + np.sin(middle) * across[i]) @ down < 0:
                step[i] -= np.sign(step[i]) * 2 * np.pi
    angle = np.concatenate([angle[:1], angle[0] + np.cumsum(step)])
    weight = .08 + np.clip(bent, 0, 1)
    gap = (np.arange(m)[None, :] - np.arange(m)[:, None]) * dt
    width = np.full(m, SURE)
    out = angle
    for _ in range(5):
        near = np.exp(-.5 * (gap / width[:, None]) ** 2) * weight
        out = near @ angle / near.sum(1)
        fast = np.abs(np.gradient(out, dt)) > SWIVEL
        if not fast.any():
            break
        grow = np.exp(-.5 * (gap / .03) ** 2)[:, fast].max(1)
        width = np.maximum(width, SURE + (np.minimum(width * 1.9, UNSURE) - SURE) * grow)
    if loop:
        k = slice(n - 1, 2 * n - 1)
        out, frame, across = out[k], frame[k], across[k]
    turned = np.cos(out)[:, None] * frame + np.sin(out)[:, None] * across
    return turned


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


def roughness(quats, ends, dt):
    """How far a joint turns, or changes its turning, at the worst moment (degrees in a 60th
    of a second), and how much a hand or foot is jerked. ends: their places in every frame."""
    jerk = max(np.linalg.norm(np.diff(np.array(at), 2, axis=0), axis=1).max() for at in ends) / (dt * 60) ** 2
    turn = 2 * np.degrees(np.arccos(np.clip(np.abs((quats[1:] * quats[:-1]).sum(2)), 0, 1)))
    return (turn.max() + np.abs(np.diff(turn, axis=0)).max()) / dt / 60 + 120 * jerk


def lift(sunk, dt):
    """Raises the body where it would dip into the floor, starting a little before."""
    if sunk.max() < .002:
        return sunk * 0
    gap = (np.arange(len(sunk))[None, :] - np.arange(len(sunk))[:, None]) * dt
    need = np.where(np.abs(gap) < .035, sunk[None, :], 0).max(1)
    near = np.exp(-.5 * (gap / .016) ** 2)
    return near @ need / near.sum(1)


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

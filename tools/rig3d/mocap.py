"""Recordings of real people -> poses for the clips (see pose.py). Every frame becomes the same
numbers that the hand-made clips are written in, so feet stay on the floor, both hands find a
weapon, attacks can be aimed high and low, and a clip begins and ends in the fighter's stance.

    python tools/rig3d/mocap.py <folder with the .bvh files> [belal_basics ...]

reads the takes listed in TAKES and writes mocap/takes.npz, which build.py uses; with names of
files in recorded/, it does the same for the TAKES in each of them (mocap/<name>.npz). The .bvh
files are not in the project: they are the CMU recordings, free for any use (mocap/CREDITS.md).
"""
import importlib
import os
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R

FOLDER = Path(__file__).resolve().parent / "mocap"
FILE = FOLDER / "takes.npz"
RATE = 120
LEG = .77                   # hip to ankle in metres, about the same for everyone
SIDES = (("L", "Left", 1), ("R", "Right", -1))
SMOOTH = 1.2                 # frames; the cameras see joints tremble a little
POLE = 4                     # the same for where an elbow or knee points: the straighter, the less it counts

# name: (file, first frame, frame of the strike or None, last frame, what sets the direction)
# "L"/"R" + "Hand"/"Foot": that limb points forward in the frame of the strike; "hips": the way they face on average.
TAKES = {
    "guard": ("13_17", 3606, None, 3906, "hips"),             # a boxer waiting for an opening
    "walk": ("08_10", 1, None, 274, "hips"),
    "jab": ("14_03", 5340, 5395, 5460, "LHand"),
    "power_right": ("13_17", 3310, 3368, 3440, "RHand"),
    "cross": ("14_01", 2560, 2608, 2660, "RHand"),
    "roundhouse": ("135_07", 690, 770, 890, "RFoot"),
    "front_kick": ("135_04", 310, 373, 450, "RFoot"),
    "side_kick": ("135_11", 835, 881, 965, "RFoot"),
    "run": ("09_01", 1, None, 148, "hips"),
    "walk_back": ("113_01", 80, None, 420, "hips"),
    "roundhouse_low": ("135_07", 40, 116, 200, "RFoot"),
    "roundhouse_left": ("135_07", 360, 440, 520, "LFoot"),
    "ball_kick": ("74_05", 110, 180, 260, "RFoot"),            # at a football: long and low
    "push_kick": ("135_04", 740, 810, 880, "RFoot"),
    "spin_fist": ("90_05", 130, 232, 275, "RHand"),            # the turn before a jumping kick, the arm flung out ahead
    "spin_fist_high": ("90_06", 286, 388, 430, "RHand"),
    "jump_knee": ("75_16", 160, 231, 310, "RFoot"),            # before a jumping kick unfolds
    "uppercut": ("15_13", 940, 1000, 1050, "RHand"),
    "hook": ("15_13", 1165, 1235, 1290, "RHand"),              # the leading hand: mirrored it is a left hook
    "hook_wide": ("15_13", 4475, 4548, 4600, "RHand"),
    "jab_two": ("14_03", 1075, 1126, 1180, "LHand"),
    "pound": ("86_06", 5735, 5803, 5860, "hips"),              # both fists down on something
    "combination": ("14_03", 4935, 4980, 5110, "LHand"),      # left, right, left, right at 0, 16, 46 and 68 frames
    # Sami: people who box and kick for fun, not masters
    "guard_loose": ("15_13", 3390, None, 3810, "hips"),       # right foot in front: mirrored
    "swagger": ("07_11", 130, None, 315, "hips"),              # a walk with a lot of shoulder in it
    "brawl_jab": ("13_18", 2835, 2880, 2925, "LHand"),
    "brawl_swing": ("13_18", 2840, 2906, 2975, "RHand"),       # the elbow comes round high and wide
    "brawl_body": ("14_03", 3230, 3286, 3340, "RHand"),        # bent over, at the ribs
    "street_kick": ("86_06", 3430, 3508, 3600, "RFoot"),       # leans back, arms anywhere
    "street_side": ("143_24", 236, 298, 372, "LFoot"),
    "street_round": ("135_07", 1050, 1121, 1240, "LFoot"),
    "step_through": ("111_19", 80, 155, 250, "RHand"),         # a punch with a whole step in it
    "fists": ("79_08", 190, 232, 345, "RHand"),                # right, left, right at 0, 18 and 84 frames
    "kick_combo": ("141_14", 262, 296, 470, "RFoot"),          # right, left, right at 0, 61 and 126 frames
    "gut": ("02_05", 1115, 1190, 1260, "RHand"),
    "wide_swing": ("14_01", 2850, 2913, 2970, "LHand"),        # right across the body
    "backfist": ("135_02", 1260, 1324, 1400, "RHand"),
    "side_high": ("135_11", 540, 605, 700, "RFoot"),
    "spin_kick": ("90_06", 330, 431, 520, "LFoot"),            # jumps and turns
    "overhead": ("86_06", 4795, 4890, 4950, "RHand"),
    "overhead_two": ("86_06", 4590, 4680, 4745, "RHand"),
    "arms_up": ("13_39", 95, 158, 230, "hips"),                # the swing of a jump
    "lift_drop": ("86_08", 1090, 1178, 1290, "hips"),
    "cheer": ("79_69", 315, 392, 470, "hips"),
    "flex": ("79_94", 240, None, 760, "hips"),
}


class Bvh:
    """Joint positions and rotations in the world. The first frame is a T-pose that faces +Z."""

    def __init__(self, path):
        head, motion = Path(path).read_text().split("MOTION")
        names, parent, offset, channels, stack = [], [], [], [], []
        for line in head.splitlines():
            word = line.split()
            if not word:
                continue
            if word[0] in ("ROOT", "JOINT", "End"):
                names.append(word[1] if word[0] != "End" else names[stack[-1]] + "_end")
                parent.append(stack[-1] if stack else -1)
                offset.append(None)
                channels.append([])
            elif word[0] == "{":
                stack.append(len(names) - 1)
            elif word[0] == "}":
                stack.pop()
            elif word[0] == "OFFSET":
                offset[stack[-1]] = np.array(word[1:], float)
            elif word[0] == "CHANNELS":
                channels[stack[-1]] = word[2:]
        rows = np.array([line.split() for line in motion.strip().splitlines()[2:] if line.strip()], float)
        self.count, self.pos, self.rot, at = len(rows), {}, {}, 0
        for i, name in enumerate(names):
            place, order, angles = np.tile(offset[i], (self.count, 1)), "", []
            for channel in channels[i]:
                if channel.endswith("position"):
                    place[:, "XYZ".index(channel[0])] = rows[:, at]
                else:
                    order += channel[0]
                    angles.append(rows[:, at])
                at += 1
            turn = R.from_euler(order, np.array(angles).T, degrees=True) if order else R.identity(self.count)
            if parent[i] < 0:
                self.pos[name], self.rot[name] = place, turn
            else:
                up = names[parent[i]]
                self.pos[name], self.rot[name] = self.pos[up] + self.rot[up].apply(place), self.rot[up] * turn


def fur(v):
    """x, y, z -> forward, up, right."""
    return np.stack([v[..., 2], v[..., 1], -v[..., 0]], -1)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def read(body, first, strike, last, aim):
    """The frames first..last as arrays, one per number of a pose."""
    span = np.arange(first, last + 1)
    if aim == "hips":
        way = np.mean([(body.rot["Hips"][t] * body.rot["Hips"][0].inv()).apply([0, 0, 1]) for t in span[::6]], 0)
    else:
        side = {"L": "Left", "R": "Right"}[aim[0]]
        way = body.pos[side + aim[1:]][strike] - body.pos[side + ("Arm" if aim[1:] == "Hand" else "UpLeg")][strike]
    turn = R.from_euler("Y", -np.arctan2(way[0], way[2]))
    at = lambda name: gaussian_filter1d(turn.apply(body.pos[name][span]), SMOOTH, axis=0)
    rot = lambda name: turn * body.rot[name][span] * body.rot[name][0].inv()
    long = lambda a, b: np.linalg.norm(body.pos[a][0] - body.pos[b][0])
    leg = long("LeftUpLeg", "LeftLeg") + long("LeftLeg", "LeftFoot")
    k = LEG / leg
    out = {}
    hips, chest, head = rot("Hips"), rot("Spine1"), rot("Head")
    e = hips.as_euler("YXZ", degrees=True)
    out["yaw"], out["pitch"], out["roll"] = -e[:, 0], e[:, 1], -e[:, 2]
    third = R.from_rotvec((hips.inv() * chest).as_rotvec() / 3).as_euler("YXZ", degrees=True) * 3
    out["tw"], out["bend"], out["side"] = -third[:, 0], third[:, 1], -third[:, 2]
    e = head.as_euler("YXZ", degrees=True)
    out["look"] = np.stack([-e[:, 0], -e[:, 1]], -1)
    sockets = (at("LeftUpLeg") + at("RightUpLeg")) / 2 * k
    floor = min(np.percentile(body.pos[s + "ToeBase"][1:, 1], 2) for s in ("Left", "Right")) * k
    feet = []
    for key, side, sign in SIDES:
        shoulder, elbow, wrist = at(side + "Arm"), at(side + "ForeArm"), at(side + "Hand")
        reach = long(side + "Arm", side + "ForeArm") + long(side + "ForeArm", side + "Hand")
        out[key + "A"] = fur(wrist - shoulder) / reach
        line = unit(wrist - shoulder)
        off = elbow - shoulder - line * np.sum((elbow - shoulder) * line, -1, keepdims=True)
        out[key + "P"] = fur(unit(gaussian_filter1d(off, POLE, axis=0)))
        hip, knee, ankle, toe = at(side + "UpLeg"), at(side + "Leg"), at(side + "Foot"), at(side + "ToeBase")
        out[key + "L"] = fur(ankle - hip) / leg
        point = toe - ankle
        rest = body.pos[side + "ToeBase"][0] - body.pos[side + "Foot"][0]
        fall = np.degrees(np.arctan2(-point[:, 1], np.linalg.norm(point[:, [0, 2]], axis=1)) - np.arctan2(-rest[1], np.hypot(rest[0], rest[2])))
        heading = np.degrees(np.unwrap(np.arctan2(-point[:, 0], point[:, 2])))
        out[key + "Y"], out[key + "H"] = heading, fall
        line = unit(ankle - hip)
        off = knee - hip - line * np.sum((knee - hip) * line, -1, keepdims=True)
        out[key + "K"] = fur(R.from_euler("Y", heading[:, None], degrees=True).apply(unit(gaussian_filter1d(off, POLE, axis=0))))      # as the foot sees it
        # The ball of the foot carries the weight: a flat foot stands behind it.
        flat = R.from_euler("Y", -heading[:, None], degrees=True).apply(np.array([0, 0, .15]))
        foot = toe * k - flat
        foot[:, 1] = np.maximum(toe[:, 1] * k - floor, 0)
        feet.append(foot)
        out[key + "F"] = fur(foot)
        out[key + "b"] = np.clip((foot[:, 1] - .12) / .2, 0, 1)
    middle = (feet[0] + feet[1]) / 2
    zero = np.array([middle[0, 0], 0, middle[0, 2]])
    # Their hips are as far below those of the T-pose as the recorded ones.
    upright = (body.pos["LeftUpLeg"][0, 1] - body.pos["LeftToeBase"][0, 1]) * k
    out["hip"] = fur(sockets - zero - [0, floor + upright, 0])
    for key in ("LF", "RF"):
        out[key] = out[key] - fur(zero)
    return out


def store(folder, takes=None, file=FILE):
    takes = TAKES if takes is None else takes
    data, bodies = {}, {}
    for name, (source, first, strike, last, aim) in takes.items():
        if source not in bodies:
            bodies[source] = Bvh(Path(folder) / (source + ".bvh"))
        for key, value in read(bodies[source], first, strike, last, aim).items():
            data[f"{name}/{key}"] = value.astype(np.float32)
        data[f"{name}/strike"] = np.array(((strike if strike is not None else first) - first) / RATE)
    file.parent.mkdir(exist_ok=True)
    fresh = file.with_suffix(".new")                          # never half a file for someone who reads it meanwhile
    with open(fresh, "wb") as out:
        np.savez_compressed(out, **data)
    os.replace(fresh, file)
    print(f"{file.name}: {len(takes)} takes, {file.stat().st_size // 1024} KB")


_known = {}


def load(name):
    """The arrays of a take, wherever it is stored."""
    if name not in _known:
        for file in sorted(FOLDER.glob("*.npz")):
            with np.load(file) as data:
                for key in data.files:
                    if key.startswith(name + "/"):
                        _known.setdefault(name, {})[key.split("/")[1]] = data[key].astype(float)
            if name in _known:
                break
        else:
            raise KeyError(f"no recording called {name}")
    return {key: value.copy() for key, value in _known[name].items()}


if __name__ == "__main__":
    if len(sys.argv) == 2:
        store(sys.argv[1])
    for part in sys.argv[2:]:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        store(sys.argv[1], importlib.import_module("recorded." + part).TAKES, FOLDER / (part + ".npz"))

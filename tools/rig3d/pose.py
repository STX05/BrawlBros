"""Pose description -> bone rotations.

A pose is a dict of numbers/vectors. Directions are (forward, up, right) as the
fighter sees them; angles are degrees, yaw is positive to the fighter's right.
"""
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.spatial.transform import Slerp

from rig import BONES, INDEX, PARENT

DEFAULT = dict(
    hip=(0, 0, 0), yaw=0, pitch=0, roll=0,          # pelvis offset (m) and turn
    bend=0, tw=0, side=0,                           # spine
    look=(0, 0),                                    # head yaw, pitch
    LA=(.1, -.95, -.2), RA=(.1, -.95, .2),          # hands from the shoulder, in arm lengths
    LP=(-.25, -1, -.4), RP=(-.25, -1, .4),          # where the elbows point
    LF=(0, 0, -.11), RF=(0, 0, .11),                # feet on the ground (m)
    LY=-8, RY=8, LH=0, RH=0,                        # foot yaw, heel lift
    Lb=0, Rb=0, LL=(0, -.97, -.05), RL=(0, -.97, .05),   # 1 = leg follows LL/RL from the hip, in leg lengths
    LK=(1, 0, -.15), RK=(1, 0, .15),                # where the knees point
    bf=0,                                           # 1 = hand/leg/weapon directions turn with the body
    lc=.3, rc=.3,                                   # finger curl
    lpalm=0, rpalm=0,                               # 1 = open palm pushed forward
    wd=(1, 0, 0), wu=(0, 1, 0),                     # weapon direction and top
    g2=0, g2w=0,                                    # second hand: distance along weapon, weight
    lwd=(1, 0, 0), lwu=(0, 1, 0),                   # the same for an item in the left hand
    head=(0, 0, 0), headw=0,                        # 1 = the head turns with the chest, by this much (motion.py sets it)
)
ID = R.identity()
# Ways of holding things (Clip.weapon):
#   "blade"   right hand, leaves the thumb side of the fist
#   "gun"     right hand, points where the knuckles point
#   "dual"    a blade in each hand
#   "fist"    worn over the knuckles of both hands
#   "laptop"  rests on the open left palm, right hand free
#   "bow"     upright in the left hand, pointing along wd; the right hand pulls


def vec(v):
    return np.array([-v[2], v[1], v[0]], float)


def unit(v):
    return v / max(np.linalg.norm(v), 1e-9)


def frame(z, y):
    """Rotation whose Z axis is z and whose Y axis leans toward y."""
    z = unit(z)
    x = np.cross(y, z)
    if np.linalg.norm(x) < 1e-4:
        x = np.cross([1.0, 0, .01], z)
    x = unit(x)
    return R.from_matrix(np.column_stack([x, np.cross(z, x), z]))


def mix(a, b, t):
    if t <= 0:
        return a
    if t >= 1:
        return b
    return Slerp([0, 1], R.concatenate([a, b]))(t)


def above_floor(y, least, room=.03):
    """y, but never below `least`, easing in over the last centimetres."""
    if y > least + room:
        return y
    return least + room * np.exp((y - least - room) / room)


def deg(x):
    return np.radians(x)


def hips_turn(p):
    return R.from_euler("YXZ", [-p["yaw"], p["pitch"], -p["roll"]], degrees=True)


def chest_turn(p):
    """The upper chest as seen from the hips."""
    third = R.from_euler("YXZ", [-p["tw"] / 3, p["bend"] / 3, -p["side"] / 3], degrees=True)
    return third * third * third


def head_turn(p, hips, chest):
    """The head as seen from the chest, no further than a neck can turn."""
    look = mix(ID, hips, p["bf"]) * R.from_euler("YX", [-p["look"][0], -p["look"][1]], degrees=True)
    turn = (chest.inv() * look).as_rotvec()
    size = np.linalg.norm(turn)
    return turn * deg(70) / size if size > deg(70) else turn


class Solver:
    def __init__(self, joints):
        self.j = joints
        self.rest = {}
        self.poles = None               # where elbows and knees have to point, by upper bone
        self.seen = {}                  # the way of each limb, its pole and how far it is bent
        for s in ("Left", "Right"):
            for a, b, pole in ((s + "UpperArm", s + "LowerArm", (0, 0, -1)), (s + "LowerArm", s + "Hand", (0, 0, -1)),
                               (s + "Hand", s + "MiddleProximal", (0, 0, -1)),
                               (s + "UpperLeg", s + "LowerLeg", (0, 0, 1)), (s + "LowerLeg", s + "Foot", (0, 0, 1))):
                d = unit(joints[b] - joints[a])
                self.rest[a] = frame(d, -np.array(pole, float)).inv()
        # Knuckles forward, thumb side up.
        self.grip = {s: frame(joints[s + "MiddleProximal"] - joints[s + "Hand"], np.array([0, 0, 1.0])) for s in ("Left", "Right")}
        self.arm = {s: [np.linalg.norm(joints[s + "LowerArm"] - joints[s + "UpperArm"]), np.linalg.norm(joints[s + "Hand"] - joints[s + "LowerArm"])] for s in ("Left", "Right")}
        self.leg = {s: [np.linalg.norm(joints[s + "LowerLeg"] - joints[s + "UpperLeg"]), np.linalg.norm(joints[s + "Foot"] - joints[s + "LowerLeg"])] for s in ("Left", "Right")}

    def limb(self, a, b, root, target, pole, lengths, soft=.05):
        """Two-bone IK. Returns the two world rotations and the end point."""
        l1, l2 = lengths
        to = target - root
        dist = np.linalg.norm(to)
        # Slows down just before the limb is straight, or the elbow and knee would snap.
        whole, room = l1 + l2, (l1 + l2) * soft
        if dist > whole - room:
            dist = whole - room * np.exp(-(dist - whole + room) / room)
        dist = np.clip(dist, abs(l1 - l2) + .02, whole * .998)
        t = unit(to)
        if self.poles:
            pole = self.poles[a]
        p = pole - t * (pole @ t)
        p = unit(p) if np.linalg.norm(p) > 1e-4 else unit(np.cross(t, [1, 0, 0]))
        along = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
        out = np.sqrt(max(l1 * l1 - along * along, 0))
        self.seen[a] = (t, p, out / l1)
        mid = root + t * along + p * out
        end = root + t * dist
        # Bending always folds away from the pole, so -pole is the roll reference.
        ra = frame(mid - root, -p + t * .001) * self.rest[a]
        rb = frame(end - mid, -p + t * .001) * self.rest[b]
        return ra, rb, end

    def hand(self, side, fore, elbow_roll, p, face, weapon):
        """World rotation of a hand."""
        name = side + "Hand"
        base = elbow_roll
        if weapon == "blade":
            thumb = unit(face.apply(vec(p["wd"])))
            d = fore - thumb * (fore @ thumb)
            if np.linalg.norm(d) < .75:                     # thrust: keep the wrist believable
                d = unit(d) * .75 if np.linalg.norm(d) > .05 else np.array([0, -.75, 0])
                d = unit(d + fore * .65)
            return frame(d, thumb) * self.rest[name]
        if weapon == "gun":
            return frame(face.apply(vec(p["wd"])), face.apply(vec(p["wu"]))) * self.rest[name]
        palm = p["lpalm" if side == "Left" else "rpalm"]
        if palm > 0:
            inward = np.array([-1.0 if side == "Left" else 1.0, .15, 0])
            open_palm = frame(np.array([0, 1.0, .35]), inward) * self.rest[name]
            base = mix(base, open_palm, palm)
        return base

    def solve(self, p, weapon=None):
        """Returns {bone: world rotation}, hips position, hands and feet seen from their shoulder and hip."""
        j, rot, pos = self.j, {}, {}
        hips = hips_turn(p)
        rot["Hips"] = hips
        pos["Hips"] = j["Hips"] + vec(p["hip"])
        third = R.from_euler("YXZ", [-p["tw"] / 3, p["bend"] / 3, -p["side"] / 3], degrees=True)
        for bone in ("Spine", "Chest", "UpperChest"):
            parent = BONES[INDEX[bone]][1]
            rot[bone] = rot[parent] * third
        face = mix(ID, hips, p["bf"])
        rel = p["head"] if p["headw"] > 0 else head_turn(p, hips, rot["UpperChest"])
        rot["Neck"] = rot["UpperChest"] * R.from_rotvec(rel * .4)
        rot["Head"] = rot["UpperChest"] * R.from_rotvec(rel)

        def place(bone):
            parent = BONES[INDEX[bone]][1]
            pos[bone] = pos[parent] + rot[parent].apply(j[bone] - j[parent])
            return pos[bone]

        for bone in ("Spine", "Chest", "UpperChest", "Neck", "Head"):
            place(bone)
        # Right arm first: the left one may have to reach for its weapon.
        arm_face = mix(ID, rot["UpperChest"], p["bf"])
        hold_right = {"dual": "blade", "fist": None, "laptop": None, "bow": None}.get(weapon, weapon)
        for s, k in (("Right", "R"), ("Left", "L")):
            place(s + "Shoulder")
            want = arm_face.apply(vec(p[k + "A"]))
            rest_dir = unit(j[s + "UpperArm"] - j[s + "Shoulder"])
            chest = rot["UpperChest"]
            rest_world = chest.apply(rest_dir)
            pull = np.cross(rest_world, want) * .3
            rot[s + "Shoulder"] = R.from_rotvec(pull) * chest
            shoulder = place(s + "UpperArm")
            length = sum(self.arm[s])
            target = shoulder + want * length
            if s == "Left" and p["g2w"] > 0:
                on_weapon = grip + weapon_rot.apply([0, 0, p["g2"]]) - grip_arm
                target = target * (1 - p["g2w"]) + on_weapon * p["g2w"]
            pole = arm_face.apply(vec(p[k + "P"]))
            ra, rb, end = self.limb(s + "UpperArm", s + "LowerArm", shoulder, target, pole, self.arm[s])
            rot[s + "UpperArm"] = ra
            pos[s + "LowerArm"] = shoulder + ra.apply(j[s + "LowerArm"] - j[s + "UpperArm"])
            pos[s + "Hand"] = pos[s + "LowerArm"] + rb.apply(j[s + "Hand"] - j[s + "LowerArm"])
            fore = unit(pos[s + "Hand"] - pos[s + "LowerArm"])
            if s == "Right":
                rh = self.hand(s, fore, rb, p, arm_face, hold_right)
            elif weapon == "dual":
                rh = self.hand(s, fore, rb, {**p, "wd": p["lwd"]}, arm_face, "blade")
            elif weapon == "laptop":                        # palm up under the keyboard
                rh = frame(arm_face.apply(vec(p["lwd"])), arm_face.apply(vec((0, 0, -1)))) * self.rest["LeftHand"]
            elif weapon == "bow":                           # around the grip, thumb up
                rh = self.hand(s, fore, rb, {**p, "wd": p["wu"]}, arm_face, "blade")
            elif p["g2w"] > 0 and weapon == "blade":
                rh = mix(rb, self.hand(s, fore, rb, p, arm_face, weapon), p["g2w"])
            elif p["g2w"] > 0 and weapon == "gun":          # support hand under the barrel
                under = frame(weapon_rot.apply([-.55, .25, .8]), weapon_rot.apply([.3, .5, .4])) * self.rest["LeftHand"]
                rh = mix(rb, under, p["g2w"])
            else:
                rh = self.hand(s, fore, rb, p, arm_face, None)
            rot[s + "Hand"] = rh
            # The forearm shares half of the wrist's twist.
            twist = (rh * rb.inv()).as_rotvec() @ fore
            rot[s + "LowerArm"] = R.from_rotvec(fore * np.clip(twist, -2, 2) * .5) * rb
            sign = -1 if s == "Left" else 1
            curl = p["lc" if s == "Left" else "rc"]
            across = unit(np.array([0, 0, 1.0]) - unit(j[s + "MiddleProximal"] - j[s + "Hand"]) * unit(j[s + "MiddleProximal"] - j[s + "Hand"])[2])
            rot[s + "MiddleProximal"] = rh * R.from_rotvec(across * sign * deg(75 * curl))
            rot[s + "MiddleIntermediate"] = rot[s + "MiddleProximal"] * R.from_rotvec(across * sign * deg(85 * curl))
            rot[s + "ThumbProximal"] = rh * R.from_rotvec(across * -sign * deg(22 * curl))
            if s == "Right":
                weapon_rot = frame(arm_face.apply(vec(p["wd"])), arm_face.apply(vec(p["wu"])))
                rot["RightGrip"] = rh * self.grip[s] if weapon == "fist" else weapon_rot
                arm_vec = rh.apply(j["RightGrip"] - j["RightHand"])
                grip = pos["RightHand"] + arm_vec
                grip_arm = arm_vec
                if weapon == "gun":
                    grip_arm = weapon_rot.apply([.0, -.075, .02])
            else:
                rot["LeftGrip"] = rh
                if weapon == "fist":
                    rot["LeftGrip"] = rh * self.grip[s]
                elif weapon == "bow":
                    rot["LeftGrip"] = weapon_rot
                elif weapon in ("dual", "laptop"):
                    rot["LeftGrip"] = frame(arm_face.apply(vec(p["lwd"])), arm_face.apply(vec(p["lwu"])))

        feet = {}
        for s, k, yk, hk in (("Left", "L", "LY", "LH"), ("Right", "R", "RY", "RH")):
            hip = place(s + "UpperLeg")
            ankle, toe = j[s + "Foot"], j[s + "Toes"]
            turn = R.from_euler("Y", -p[yk], degrees=True)
            tilt = turn * R.from_euler("X", p[hk], degrees=True)
            spot = vec(p[k + "F"])
            flat = np.array([0, ankle[1], 0]) + spot
            ball = flat + turn.apply(toe - ankle)
            ground = ball - tilt.apply(toe - ankle) if p[hk] > 0 else flat          # toes up: stays on the heel
            free = hip + face.apply(vec(p[k + "L"])) * sum(self.leg[s])
            b = p[k + "b"]
            target = ground * (1 - b) + free * b
            if b > 0:
                target[1] += (above_floor(target[1], ankle[1]) - target[1]) * min(b * 3, 1)
            pole = mix(turn, turn * face, b).apply(vec(p[k + "K"]))
            ra, rb, end = self.limb(s + "UpperLeg", s + "LowerLeg", hip, target, pole, self.leg[s], .02)
            rot[s + "UpperLeg"], rot[s + "LowerLeg"] = ra, rb
            feet[s + "Foot"] = end - hip
            loose = rb * R.from_euler("X", p[hk] + 12, degrees=True)
            foot = mix(tilt, loose, b)
            low = end[1] + foot.apply(toe - ankle)[1] - toe[1]
            if b > 0 and low < 0:                                 # toes through the floor: flatten the foot
                flat_low = end[1] + turn.apply(toe - ankle)[1] - toe[1]
                foot = mix(foot, turn, np.clip(low / min(low - flat_low, -1e-6), 0, 1))
            rot[s + "Foot"] = foot
            lift = np.clip(p[hk], 0, 55) * (1 - b)
            rot[s + "Toes"] = rot[s + "Foot"] * R.from_euler("X", -lift, degrees=True)
        ends = {s + "Hand": pos[s + "Hand"] - pos[s + "UpperArm"] for s in ("Left", "Right")}
        # How far the head or a hand is in the floor. Only for bodies that no foot holds.
        crown = pos["Head"][1] + rot["Head"].apply([0, .1, .01])[1] - .125
        lowest = min(crown, pos["LeftHand"][1] - .05, pos["RightHand"][1] - .05)
        self.sunk = max(-lowest, 0) * min(p["Lb"], p["Rb"])
        return rot, pos["Hips"], {**ends, **feet}

    def local(self, p, weapon=None):
        """Local quaternions (bones x 4), the hips translation, and the ends from solve()."""
        rot, hips, ends = self.solve(p, weapon)
        out = np.zeros((len(BONES), 4))
        for i, (bone, parent) in enumerate(BONES):
            out[i] = (rot[parent].inv() * rot[bone] if parent else rot[bone]).as_quat()
        return out, hips, ends


"""Turns a static A-pose .glb into skeleton + skin weights (no animation here). Of a
skeleton that a model brings along only the head is used: it knows where the jaw
ends and the neck begins, but with the rest of it bodies stretched more.

Model space: +X = the character's left, +Y = up, +Z = the way they face.
Everything leaves this file in metres with the feet at y = 0.
"""
import json
import struct
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra

ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT / "assets" / "models"
PAINTED = Path(__file__).resolve().parent / "paint" / "painted"
HEIGHT = 1.8
VOXEL = 0.006

# Joints picked on the front view of each source model (its own units, left side;
# the right side mirrors it). Depth is measured from the mesh. "painted"
# models came without colours and are read from paint/painted (see paint/paint.py).
JOINTS = {
    "ninja": dict(file="ninja/ninja.glb", hips=.02, spine=.075, chest=.15, upper=.225, neck=.315, head=.36,
                  hip=(.06, -.02), knee=(.09, -.235), ankle=(.10, -.44), ball=(.113, -.485),
                  shoulder=(.112, .262), elbow=(.178, .125), wrist=(.213, -.005), knuckle=(.228, -.045), tip=(.215, -.085),
                  thumb=((.200, -.02), (.192, -.052)), head_radius=None),
    "wrestler": dict(file="wrestler/wrestler.glb", hips=.03, spine=.085, chest=.155, upper=.225, neck=.325, head=.365,
                     hip=(.055, .0), knee=(.09, -.225), ankle=(.103, -.44), ball=(.12, -.485),
                     shoulder=(.122, .262), elbow=(.168, .13), wrist=(.203, -.01), knuckle=(.218, -.055), tip=(.192, -.1),
                     thumb=((.19, -.015), (.175, -.06)), head_radius=None),
    "element": dict(file="element/element.glb", hips=.02, spine=.075, chest=.145, upper=.215, neck=.3, head=.342,
                    hip=(.055, -.015), knee=(.095, -.225), ankle=(.108, -.44), ball=(.122, -.485),
                    shoulder=(.108, .25), elbow=(.163, .115), wrist=(.205, -.005), knuckle=(.218, -.04), tip=(.205, -.085),
                    thumb=((.188, -.01), (.18, -.048)), head_radius=None),
    "soldier": dict(file="soldier/soldier.glb", hips=.03, spine=.085, chest=.16, upper=.235, neck=.335, head=.372,
                    hip=(.055, .0), knee=(.085, -.2), ankle=(.1, -.43), ball=(.108, -.485),
                    shoulder=(.122, .272), elbow=(.203, .14), wrist=(.252, .02), knuckle=(.274, -.02), tip=(.258, -.065),
                    thumb=((.235, .0), (.228, -.035)), head_radius=(.072, .1)),
    "mo": dict(file="Mo/Mo2.glb", painted=True, hips=.02, spine=.08, chest=.15, upper=.225, neck=.325, head=.357,
               hip=(.055, -.015), knee=(.086, -.21), ankle=(.1, -.44), ball=(.115, -.485),
               shoulder=(.12, .265), elbow=(.15, .125), wrist=(.172, .005), knuckle=(.187, -.045), tip=(.167, -.088),
               thumb=((.158, -.02), (.146, -.055)), head_radius=None),
    "belal": dict(file="Belal/Belal2.glb", painted=True, hips=.02, spine=.08, chest=.15, upper=.225, neck=.325, head=.36,
                  hip=(.055, -.01), knee=(.088, -.205), ankle=(.1, -.435), ball=(.118, -.485),
                  shoulder=(.118, .265), elbow=(.155, .14), wrist=(.187, .02), knuckle=(.2, -.03), tip=(.178, -.075),
                  thumb=((.168, -.005), (.155, -.042)), head_radius=None),
    "sami": dict(file="Sami/Sami2.glb", painted=True, hips=.02, spine=.08, chest=.15, upper=.22, neck=.318, head=.357,
                 hip=(.06, -.02), knee=(.095, -.21), ankle=(.108, -.428), ball=(.126, -.485),
                 shoulder=(.118, .255), elbow=(.166, .13), wrist=(.206, .01), knuckle=(.222, -.035), tip=(.208, -.085),
                 thumb=((.192, -.012), (.184, -.05)), head_radius=None),
    "rabaa": dict(file="Rabaa/Rabaa2.glb", painted=True, hips=.02, spine=.08, chest=.15, upper=.225, neck=.325, head=.362,
                  hip=(.055, -.01), knee=(.086, -.21), ankle=(.1, -.428), ball=(.114, -.485),
                  shoulder=(.115, .262), elbow=(.163, .13), wrist=(.193, .02), knuckle=(.207, -.035), tip=(.193, -.083),
                  thumb=((.176, -.01), (.168, -.05)), head_radius=None),
    "abumeshal": dict(file="AbuMeshal/AbuMeshal2.glb", painted=True, hips=.02, spine=.08, chest=.15, upper=.225, neck=.325, head=.362,
                      hip=(.06, -.01), knee=(.092, -.21), ankle=(.108, -.428), ball=(.123, -.485),
                      shoulder=(.122, .265), elbow=(.17, .135), wrist=(.212, .02), knuckle=(.227, -.03), tip=(.208, -.08),
                      thumb=((.192, -.005), (.179, -.045)), head_radius=None),
}

# (bone, parent). Names follow Godot's SkeletonProfileHumanoid; the *Grip bones
# are extra and carry held weapons.
BONES = [("Hips", None), ("Spine", "Hips"), ("Chest", "Spine"), ("UpperChest", "Chest"), ("Neck", "UpperChest"), ("Head", "Neck")]
for _s in ("Left", "Right"):
    BONES += [(_s + "Shoulder", "UpperChest"), (_s + "UpperArm", _s + "Shoulder"), (_s + "LowerArm", _s + "UpperArm"),
              (_s + "Hand", _s + "LowerArm"), (_s + "MiddleProximal", _s + "Hand"), (_s + "MiddleIntermediate", _s + "MiddleProximal"),
              (_s + "ThumbProximal", _s + "Hand"), (_s + "Grip", _s + "Hand"),
              (_s + "UpperLeg", "Hips"), (_s + "LowerLeg", _s + "UpperLeg"), (_s + "Foot", _s + "LowerLeg"), (_s + "Toes", _s + "Foot")]
INDEX = {name: i for i, (name, _) in enumerate(BONES)}
PARENT = [INDEX.get(p, -1) for _, p in BONES]


class Glb:
    def __init__(self, path):
        raw = path.read_bytes()
        size = struct.unpack_from("<I", raw, 12)[0]
        self.json = json.loads(raw[20:20 + size])
        self.bin = bytearray(raw[20 + size + 8:])

    def read(self, i):
        a = self.json["accessors"][i]
        v = self.json["bufferViews"][a["bufferView"]]
        dtype = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]]
        width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        out = np.frombuffer(bytes(self.bin), dtype, a["count"] * width, start)
        return out.reshape(-1, width) if width > 1 else out

    def add(self, array, kind, component, target=None, bounds=False):
        array = np.ascontiguousarray(array)
        while len(self.bin) % 4:
            self.bin.append(0)
        view = {"buffer": 0, "byteOffset": len(self.bin), "byteLength": array.nbytes}
        if target:
            view["target"] = target
        self.bin += array.tobytes()
        self.json["bufferViews"].append(view)
        acc = {"bufferView": len(self.json["bufferViews"]) - 1, "componentType": component, "count": len(array), "type": kind}
        if bounds:
            flat = array.reshape(len(array), -1)
            acc["min"], acc["max"] = flat.min(0).tolist(), flat.max(0).tolist()
        self.json["accessors"].append(acc)
        return len(self.json["accessors"]) - 1

    def save(self, path):
        while len(self.bin) % 4:
            self.bin.append(0)
        self.json["buffers"] = [{"byteLength": len(self.bin)}]
        text = json.dumps(self.json, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        total = 12 + 8 + len(text) + 8 + len(self.bin)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(struct.pack("<4sII", b"glTF", 2, total) + struct.pack("<I4s", len(text), b"JSON") + text
                         + struct.pack("<I4s", len(self.bin), b"BIN\0") + bytes(self.bin))


class Volume:
    """Solid voxel copy of the mesh, used to measure distances inside the body."""

    def __init__(self, verts, tris):
        self.origin = verts.min(0) - VOXEL * 3
        shape = np.ceil((verts.max(0) - self.origin) / VOXEL).astype(int) + 4
        grid = np.zeros(shape, bool)
        a, b, c = (verts[tris[:, k]] for k in range(3))
        longest = max(np.linalg.norm(b - a, axis=1).max(), np.linalg.norm(c - a, axis=1).max())
        n = int(np.ceil(longest / (VOXEL * 0.6))) + 1
        for i in range(n + 1):
            for j in range(n + 1 - i):
                self._mark(grid, a + (b - a) * (i / n) + (c - a) * (j / n))
        self.solid = ndimage.binary_fill_holes(ndimage.binary_closing(grid, iterations=1))
        self.ids = np.full(shape, -1, np.int32)
        self.ids[self.solid] = np.arange(self.solid.sum())
        self.graph = self._link()

    def _mark(self, grid, points):
        grid[tuple(self.cell(points).T)] = True

    def cell(self, points):
        return np.floor((points - self.origin) / VOXEL).astype(int)

    def _link(self):
        rows, cols, dist = [], [], []
        for d in [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) > (0, 0, 0)]:
            src = tuple(slice(max(0, -k), min(n, n - k)) for k, n in zip(d, self.ids.shape))
            dst = tuple(slice(max(0, k), min(n, n + k)) for k, n in zip(d, self.ids.shape))
            p, q = self.ids[src], self.ids[dst]
            both = (p >= 0) & (q >= 0)
            rows.append(p[both]); cols.append(q[both])
            dist.append(np.full(both.sum(), VOXEL * np.sqrt(sum(k * k for k in d))))
        r, c, w = map(np.concatenate, (rows, cols, dist))
        n = self.solid.sum()
        return coo_matrix((w, (r, c)), (n, n)).tocsr()

    def depth(self, x, y, near=0.0):
        """Middle of the solid run along Z at (x, y), closest to depth `near`."""
        best = None
        for r in range(0, 5):
            for dx in range(-r, r + 1):
                i, j, _ = self.cell(np.array([x + dx * VOXEL, y, 0]))
                lab, n = ndimage.label(self.solid[i, j])
                for s in ndimage.find_objects(lab):
                    mid = self.origin[2] + (s[0].start + s[0].stop) / 2 * VOXEL
                    if best is None or abs(mid - near) < abs(best - near):
                        best = mid
            if best is not None:
                return best
        return near

    def distances(self, a, b):
        """Shortest way through the body from every voxel to the bone a-b."""
        line = a + (b - a) * np.linspace(0, 1, 24)[:, None]
        ids = self.ids[tuple(self.cell(line).T)]
        ids = np.unique(ids[ids >= 0])
        if len(ids) == 0:
            centers = np.argwhere(self.solid) * VOXEL + self.origin
            ids = np.array([np.linalg.norm(centers - line.mean(0), axis=1).argmin()])
        return dijkstra(self.graph, directed=False, indices=ids, min_only=True)


def place_joints(cfg, vol):
    j = {}
    back = -0.012                                            # spine sits behind the middle
    for bone, key in [("Hips", "hips"), ("Spine", "spine"), ("Chest", "chest"), ("UpperChest", "upper"), ("Neck", "neck"), ("Head", "head")]:
        j[bone] = np.array([0, cfg[key], np.clip(vol.depth(0, cfg[key]) + back, -.035, .02)])
    for side, sx in (("Left", 1), ("Right", -1)):
        def at(key, near=0.0):
            x, y = cfg[key]
            return np.array([sx * x, y, vol.depth(sx * x, y, near)])
        shoulder = at("shoulder", -.02)
        j[side + "UpperArm"] = shoulder
        j[side + "Shoulder"] = np.array([sx * .03, shoulder[1] + .015, shoulder[2] * .5])
        j[side + "LowerArm"] = at("elbow", -.02)
        j[side + "Hand"] = at("wrist", .02)
        j[side + "MiddleProximal"] = at("knuckle", .04)
        tip = at("tip", .05)
        j[side + "MiddleIntermediate"] = j[side + "MiddleProximal"] * .5 + tip * .5
        j[side + "MiddleIntermediate"][0] += sx * .006
        j[side + "Tip"] = tip
        t0, t1 = cfg["thumb"]
        z = j[side + "MiddleProximal"][2] + .02
        j[side + "ThumbProximal"] = np.array([sx * t0[0], t0[1], vol.depth(sx * t0[0], t0[1], z)])
        j[side + "ThumbTip"] = np.array([sx * t1[0], t1[1], vol.depth(sx * t1[0], t1[1], z)])
        # Palm centre, on the inner side of the hand.
        j[side + "Grip"] = j[side + "Hand"] * .25 + j[side + "MiddleProximal"] * .75 + np.array([-sx * .016, -.006, 0])
        j[side + "UpperLeg"] = at("hip", -.01)
        j[side + "LowerLeg"] = at("knee")
        j[side + "Foot"] = at("ankle", -.02)
        x, y = cfg["ball"]
        j[side + "Toes"] = np.array([sx * x, y, .045])
        j[side + "ToeTip"] = np.array([sx * (x + .01), y, .085])
    return j


TAILS = {"Hips": "Spine", "Spine": "Chest", "Chest": "UpperChest", "UpperChest": "Neck", "Neck": "Head"}
for _s in ("Left", "Right"):
    TAILS.update({_s + "Shoulder": _s + "UpperArm", _s + "UpperArm": _s + "LowerArm", _s + "LowerArm": _s + "Hand",
                  _s + "Hand": _s + "MiddleProximal", _s + "MiddleProximal": _s + "MiddleIntermediate",
                  _s + "MiddleIntermediate": _s + "Tip", _s + "ThumbProximal": _s + "ThumbTip",
                  _s + "UpperLeg": _s + "LowerLeg", _s + "LowerLeg": _s + "Foot", _s + "Foot": _s + "Toes", _s + "Toes": _s + "ToeTip"})


def near_line(p, points, radius):
    hit = np.zeros(len(p), bool)
    for a, b in zip(points[:-1], points[1:]):
        a, b = np.array(a), np.array(b)
        t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        hit |= np.linalg.norm(p - (a + t[:, None] * (b - a)), axis=1) < radius
    return hit


def skin(name, cfg, verts, tris, joints, vol, own_head=None):
    weld, back = np.unique(np.round(verts, 5), axis=0, return_inverse=True)
    back = back.ravel()
    cells = vol.cell(weld)
    ids = vol.ids[tuple(cells.T)]
    bones = [b for b, _ in BONES if not b.endswith("Grip")]
    dist = np.full((len(weld), len(BONES)), np.inf)
    for bone in bones:
        tail = joints["Head"] + np.array([0, .1, 0]) if bone == "Head" else joints[TAILS[bone]]
        head = joints[bone]
        if bone == "Hips":                       # the pelvis is wide, not a line
            d = np.minimum(vol.distances(joints["LeftUpperLeg"] * [.6, 1, 1] + [0, .03, 0], joints["RightUpperLeg"] * [.6, 1, 1] + [0, .03, 0]),
                           vol.distances(head, tail))
        else:
            d = vol.distances(head, tail)
        dist[:, INDEX[bone]] = np.where(ids >= 0, d[np.maximum(ids, 0)], np.inf)
    for side in ("Left", "Right"):               # the ribcage must not follow a raised arm
        sh = joints[side + "UpperArm"]
        inside = np.clip((abs(sh[0]) + .004 - np.abs(weld[:, 0])) / .03, 0, 1) * np.clip((sh[1] + .01 - weld[:, 1]) / .05, 0, 1)
        for bone in ("UpperArm", "LowerArm", "Hand"):
            dist[:, INDEX[side + bone]] *= 1 + 1.1 * inside
    w = 1.0 / np.maximum(dist, .004) ** 6
    w[~np.isfinite(w)] = 0
    lonely = w.sum(1) <= 0
    w[lonely, INDEX["Hips"]] = 1
    w /= w.sum(1, keepdims=True)

    # Soften the borders between bones along the surface.
    t = back[tris]
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    e = np.concatenate([e, e[:, ::-1]])
    adj = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(weld),) * 2).tocsr()
    adj.data[:] = 1
    degree = np.maximum(np.asarray(adj.sum(1)), 1)
    for _ in range(6):
        w = w * .4 + (adj @ w) / degree * .6

    # The head turns as one solid piece.
    y0 = cfg["head"]
    ramp = np.clip((weld[:, 1] - (y0 - .028)) / .034, 0, 1)
    if cfg["head_radius"]:
        rx, rz = cfg["head_radius"]
        ramp[(weld[:, 0] / rx) ** 2 + ((weld[:, 2] - .01) / rz) ** 2 > 1.12] = 0
    if own_head is not None:                     # faces reach below the head's joint, collars above it
        share = np.zeros(len(weld))
        np.maximum.at(share, back, own_head)
        ramp = np.clip((share - .55) / .4, 0, 1)
    w *= (1 - ramp)[:, None]
    w[:, INDEX["Head"]] += ramp

    # Small loose pieces, like buckles and chain links, do not bend.
    if cfg.get("painted"):
        _, piece = connected_components(adj, directed=False)
        for i in range(piece.max() + 1):
            part = piece == i
            if np.ptp(weld[part], axis=0).max() < .07:
                w[part] = w[part].mean(0)
                if own_head is not None and share[part].mean() > .3:             # eyes, brows and teeth
                    rigid(w, part, "Head")

    # Gear that is fused to the mesh but must not bend.
    if name == "ninja":
        rigid(w, near_line(weld, [(.03, .178, .118), (.088, .075, .066), (.15, -.05, -.02), (.222, -.238, -.112)], .024), "Hips")
    if name == "soldier":
        rifle = near_line(weld, [(-.13, .385, -.112), (.205, -.055, -.112)], .05) & (weld[:, 2] < -.078)
        rigid(w, rifle | (weld[:, 2] < -.1), "UpperChest")

    top = np.argsort(-w, axis=1)[:, :4]
    tw = np.take_along_axis(w, top, 1)
    tw[tw < .01] = 0
    tw /= tw.sum(1, keepdims=True)
    return top[back].astype(np.uint8), tw[back].astype(np.float32)


def rigid(w, mask, bone):
    w[mask] = 0
    w[mask, INDEX[bone]] = 1


def build(name):
    """Returns (glb with skin, joint positions in metres)."""
    cfg = JOINTS[name]
    glb = Glb(PAINTED / f"{name}.glb" if cfg.get("painted") else MODELS / cfg["file"])
    prim = glb.json["meshes"][0]["primitives"][0]
    verts = glb.read(prim["attributes"]["POSITION"]).astype(np.float64)
    tris = glb.read(prim["indices"]).astype(np.int64).reshape(-1, 3)
    vol = Volume(verts, tris)
    joints = place_joints(cfg, vol)
    own_head = None
    if cfg.get("painted"):
        names = [glb.json["nodes"][j]["name"] for j in glb.json["skins"][0]["joints"]]
        is_head = np.array([n == "Head" for n in names])
        own_head = (glb.read(prim["attributes"]["WEIGHTS_0"]) * is_head[glb.read(prim["attributes"]["JOINTS_0"])]).sum(1)
    bone_ids, weights = skin(name, cfg, verts, tris, joints, vol, own_head)

    floor = verts[:, 1].min()
    to_m = lambda p: (p - np.array([0, floor, 0])) * HEIGHT
    joints = {k: to_m(v) for k, v in joints.items()}
    prim["attributes"]["POSITION"] = glb.add(to_m(verts).astype(np.float32), "VEC3", 5126, 34962, True)
    prim["attributes"]["JOINTS_0"] = glb.add(bone_ids, "VEC4", 5121, 34962)
    prim["attributes"]["WEIGHTS_0"] = glb.add(weights, "VEC4", 5126, 34962)

    nodes = []
    for i, (bone, parent) in enumerate(BONES):
        offset = joints[bone] - (joints[parent] if parent else 0)
        node = {"name": bone, "translation": offset.tolist()}
        kids = [k for k, p in enumerate(PARENT) if p == i]
        if kids:
            node["children"] = kids
        nodes.append(node)
    inverse = np.tile(np.eye(4, dtype=np.float32), (len(BONES), 1, 1))
    for i, (bone, _) in enumerate(BONES):
        inverse[i, 3, :3] = -joints[bone]                    # column-major
    nodes.append({"name": "Body", "mesh": 0, "skin": 0})
    nodes.append({"name": "Armature", "children": [0, len(BONES)]})
    glb.json["nodes"] = nodes
    glb.json["skins"] = [{"joints": list(range(len(BONES))), "inverseBindMatrices": glb.add(inverse, "MAT4", 5126), "skeleton": 0}]
    glb.json["scenes"] = [{"nodes": [len(BONES) + 1]}]
    glb.json["scene"] = 0
    return glb, joints